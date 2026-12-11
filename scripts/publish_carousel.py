import argparse
import json
import os
import subprocess
import sys
import time
import urllib.error
import urllib.parse
import urllib.request

VALID_SLOTS = ("morning_news", "afternoon_tech", "evening_career")
REPO_ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
QUEUE_PATH = os.path.join(REPO_ROOT, "state", "scheduled_posts_queue.json")
HISTORY_PATH = os.path.join(REPO_ROOT, "state", "posted_topics_history.json")


def select_graph_base(access_token: str) -> str:
    if access_token.startswith("IG"):
        return "https://graph.instagram.com/v21.0"
    return "https://graph.facebook.com/v21.0"


def http_request(url: str, method: str = "GET", form_data: dict | None = None, timeout: int = 30) -> dict:
    data_bytes = None
    headers = {}
    if form_data is not None:
        data_bytes = urllib.parse.urlencode(form_data).encode("utf-8")
        headers["Content-Type"] = "application/x-www-form-urlencoded"
    req = urllib.request.Request(url, data=data_bytes, headers=headers, method=method)
    try:
        with urllib.request.urlopen(req, timeout=timeout) as resp:
            body = resp.read().decode("utf-8")
            return json.loads(body) if body else {}
    except urllib.error.HTTPError as exc:
        err_body = exc.read().decode("utf-8", errors="replace")
        print(f"[Meta API error] {method} {url.split('?')[0]} HTTP {exc.code}: {err_body}", file=sys.stderr)
        raise RuntimeError(f"HTTP {exc.code}: {err_body}") from exc


def format_caption(payload: dict) -> str:
    hook = str(payload.get("hook", "")).strip()
    if not hook:
        raise ValueError("Payload missing non-empty 'hook'")
    if len(hook) >= 125:
        trimmed = hook[:121].rsplit(" ", 1)[0].rstrip(".,;:-")
        hook = f"{trimmed}..." if trimmed else hook[:124]

    paragraphs = [str(p).strip() for p in payload.get("paragraphs", []) if str(p).strip()]
    if len(paragraphs) < 2:
        raise ValueError(f"Expected 2-4 paragraphs, got {len(paragraphs)}")
    paragraphs = paragraphs[:4]

    cta = str(payload.get("cta", "")).strip()
    body_blocks = list(paragraphs)
    if cta and cta not in body_blocks:
        body_blocks.append(cta)

    raw_tags = [str(t).strip() for t in payload.get("hashtags", []) if str(t).strip()]
    seen = set()
    hashtags = []
    for raw in raw_tags:
        tag = raw if raw.startswith("#") else f"#{raw}"
        if tag.lower() not in seen:
            seen.add(tag.lower())
            hashtags.append(tag)
    if not (8 <= len(hashtags) <= 15):
        raise ValueError(f"Expected 8-15 unique hashtags, got {len(hashtags)}")

    return "\n\n".join([hook, *body_blocks, " ".join(hashtags)])


def poll_container(graph_base: str, container_id: str, access_token: str, timeout_s: int = 120, interval_s: int = 3) -> None:
    deadline = time.time() + timeout_s
    last_status = None
    qs = urllib.parse.urlencode({"fields": "status_code,status", "access_token": access_token})
    url = f"{graph_base}/{container_id}?{qs}"
    while time.time() < deadline:
        data = http_request(url, method="GET", timeout=15)
        status_code = data.get("status_code")
        last_status = data
        if status_code == "FINISHED":
            return
        if status_code in ("ERROR", "EXPIRED"):
            raise RuntimeError(f"Container {container_id} failed: {data}")
        time.sleep(interval_s)
    raise TimeoutError(f"Timed out waiting for container {container_id}; last status={last_status}")


def git_commit_and_push_state(slot: str, topic_id: str | None) -> None:
    def run_git(*args: str, check: bool = True) -> subprocess.CompletedProcess:
        return subprocess.run(["git", "-C", REPO_ROOT, *args], check=check, text=True, capture_output=True)

    name_check = run_git("config", "--get", "user.name", check=False)
    if name_check.returncode != 0 or not name_check.stdout.strip():
        run_git("config", "user.name", "github-actions[bot]")
        run_git("config", "user.email", "41898282+github-actions[bot]@users.noreply.github.com")

    run_git("add", "state/scheduled_posts_queue.json", "state/posted_topics_history.json")
    diff = run_git("diff", "--cached", "--quiet", check=False)
    if diff.returncode == 0:
        print("[git] No state changes to commit.")
        return

    msg = f"chore(state): mark {slot} ({topic_id or 'unknown'}) published"
    run_git("commit", "-m", msg)
    run_git("pull", "--rebase", "origin", "main")
    run_git("push", "origin", "main")
    print(f"[git] Pushed state update: {msg}")


def publish_slot(slot: str, git_push: bool = True) -> dict:
    if slot not in VALID_SLOTS:
        raise ValueError(f"Invalid slot '{slot}'. Expected one of {VALID_SLOTS}")

    if not os.path.exists(QUEUE_PATH):
        raise FileNotFoundError(f"Queue state file not found: {QUEUE_PATH}")

    with open(QUEUE_PATH, "r", encoding="utf-8") as f:
        queue = json.load(f)
    if not isinstance(queue, dict):
        raise ValueError("state/scheduled_posts_queue.json must be a JSON object keyed by slot")

    payload = queue.get(slot)
    if not payload:
        print(f"[skip] No queued carousel for slot '{slot}'.")
        return {"status": "skipped", "slot": slot}

    ig_user_id = os.environ.get("IG_USER_ID", "").strip()
    access_token = os.environ.get("IG_ACCESS_TOKEN", "").strip()
    if not ig_user_id or not access_token:
        raise EnvironmentError("IG_USER_ID and IG_ACCESS_TOKEN environment variables are required.")

    graph_base = select_graph_base(access_token)
    print(f"[publish] Slot={slot} GraphBase={graph_base}")

    caption = format_caption(payload)
    slide_urls = payload.get("slide_urls") or []
    if len(slide_urls) < 2 or len(slide_urls) > 10:
        raise ValueError(f"Carousel requires 2-10 slides, got {len(slide_urls)}")

    child_ids = []
    for idx, img_url in enumerate(slide_urls, start=1):
        print(f"[child:{idx}] Creating container for {img_url}")
        resp = http_request(
            f"{graph_base}/{ig_user_id}/media",
            method="POST",
            form_data={
                "image_url": str(img_url).strip(),
                "is_carousel_item": "true",
                "access_token": access_token,
            },
        )
        child_id = resp["id"]
        poll_container(graph_base, child_id, access_token)
        child_ids.append(child_id)

    carousel_resp = http_request(
        f"{graph_base}/{ig_user_id}/media",
        method="POST",
        form_data={
            "media_type": "CAROUSEL",
            "children": ",".join(child_ids),
            "caption": caption,
            "access_token": access_token,
        },
    )
    carousel_id = carousel_resp["id"]
    poll_container(graph_base, carousel_id, access_token)

    publish_resp = http_request(
        f"{graph_base}/{ig_user_id}/media_publish",
        method="POST",
        form_data={
            "creation_id": carousel_id,
            "access_token": access_token,
        },
    )
    media_id = publish_resp["id"]
    print(f"[published] Slot={slot} media_id={media_id}")

    history = []
    if os.path.exists(HISTORY_PATH):
        with open(HISTORY_PATH, "r", encoding="utf-8") as f:
            loaded = json.load(f)
            if isinstance(loaded, list):
                history = loaded

    topic_id = payload.get("topic_id")
    existing_ids = {e.get("topic_id") if isinstance(e, dict) else e for e in history}
    if topic_id and topic_id not in existing_ids:
        entry = {
            "topic_id": topic_id,
            "date": payload.get("date"),
            "slot": slot,
            "media_id": media_id,
        }
        if payload.get("domain"):
            entry["domain"] = payload["domain"]
        if payload.get("content_format"):
            entry["content_format"] = payload["content_format"]
        history.append(entry)
        with open(HISTORY_PATH, "w", encoding="utf-8") as f:
            json.dump(history, f, indent=2)
            f.write("\n")

    queue[slot] = None
    with open(QUEUE_PATH, "w", encoding="utf-8") as f:
        json.dump(queue, f, indent=2)
        f.write("\n")

    if git_push:
        git_commit_and_push_state(slot, topic_id)

    return {
        "status": "published",
        "slot": slot,
        "topic_id": topic_id,
        "media_id": media_id,
        "carousel_id": carousel_id,
        "children": child_ids,
    }


def main() -> None:
    parser = argparse.ArgumentParser(description="Publish queued Instagram carousel via Meta Graph API (stdlib only).")
    parser.add_argument("--slot", required=True, choices=VALID_SLOTS, help="Daily slot to publish")
    parser.add_argument("--no-git-push", action="store_true", help="Do not commit/push updated state files")
    args = parser.parse_args()

    result = publish_slot(args.slot, git_push=not args.no_git_push)
    print(json.dumps(result, indent=2))


if __name__ == "__main__":
    main()
