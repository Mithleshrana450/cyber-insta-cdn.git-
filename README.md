<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:070B14,100:00FF9C&height=200&section=header&text=cyber-insta-cdn&fontSize=52&fontColor=F8FAFC&animation=fadeIn&fontAlignY=38&desc=Automated%20Cybersecurity%20Carousel%20CDN%20%26%20Cloud%20Publisher&descAlignY=58&descSize=16" alt="cyber-insta-cdn animated header" width="100%" />
</p>

<p align="center">
  <a href="https://github.com/Mithleshrana450/cyber-insta-cdn.git-">
    <img src="https://readme-typing-svg.demolab.com?font=JetBrains+Mono&weight=600&size=18&duration=2800&pause=1000&color=00FF9C&background=00000000&center=true&vCenter=true&width=780&lines=Automated+Cybersecurity+Carousel+Pipeline;GitHub+Actions+%2B+cron-job.org+%2B+Meta+Graph+API+v21.0;Zero-Cost+Cloud+Publishing+%C2%B7+10%3A00+AM+%C2%B7+2%3A00+PM+%C2%B7+6%3A30+PM+IST;Built+for+%40404.FEELINGS+%2F%2F+%40cr4ckm4st3r450" alt="Typing animation" />
  </a>
</p>

<p align="center">
  <a href="https://github.com/Mithleshrana450/cyber-insta-cdn.git-/actions/workflows/publish-carousels.yml">
    <img src="https://img.shields.io/github/actions/workflow/status/Mithleshrana450/cyber-insta-cdn.git-/publish-carousels.yml?branch=main&style=for-the-badge&logo=githubactions&logoColor=00FF9C&label=CLOUD%20PUBLISHER&color=0B0F17" alt="Publish Workflow Status" />
  </a>
  <img src="https://img.shields.io/badge/PYTHON-3.12%20STDLIB-00FF9C?style=for-the-badge&logo=python&logoColor=070B14&labelColor=0B0F17" alt="Python 3.12 Stdlib" />
  <img src="https://img.shields.io/badge/META%20GRAPH-v21.0-00E5FF?style=for-the-badge&logo=instagram&logoColor=070B14&labelColor=0B0F17" alt="Meta Graph API v21.0" />
  <img src="https://img.shields.io/badge/COST-%240%2FMONTH-3B82F6?style=for-the-badge&labelColor=0B0F17" alt="Zero Cost" />
  <img src="https://img.shields.io/badge/BRAND-%40404.FEELINGS-00FF9C?style=for-the-badge&labelColor=0B0F17" alt="@404.FEELINGS" />
</p>

---

## System Architecture

Zero-cost, headless Instagram carousel CDN and publishing engine. Generated `1080×1080` RGB slide decks and queue metadata live in Git, allowing GitHub Actions + `cron-job.org` to publish scheduled carousels automatically even when the local workstation is powered off.

<p align="center">
  <img src="./assets/architecture.svg" alt="Cyber Insta Carousel Pipeline Architecture" width="100%" />
</p>

### How Each Stage Works
1. **Local Generator**: Composites 5-slide `1080×1080` RGB JPEGs via Pillow with strict safe-zone (`x: 135..945`) and content-gatekeeper checks, writing slide images and updating `state/scheduled_posts_queue.json`.
2. **GitHub CDN + State**: Serves slide JPEGs directly over HTTPS via `raw.githubusercontent.com` and tracks queue/deduplication state in `state/*.json`.
3. **cron-job.org + GitHub Actions**: `cron-job.org` dispatches `workflow_dispatch` at exact IST slot times, executing `scripts/publish_carousel.py` (100% Python standard library—zero `pip install` overhead).
4. **Meta Graph API → Instagram**: Auto-selects `graph.facebook.com/v21.0` (`EAA...` tokens) or `graph.instagram.com/v21.0` (`IG...` tokens), uploads 5 `is_carousel_item=true` containers, polls until `FINISHED`, publishes the `CAROUSEL`, logs metadata to `state/posted_topics_history.json`, clears the slot, and pushes updated state back to `main`.

---

## Daily Publishing Schedule (IST / UTC)

| Slot | IST Time | UTC Time | Content Focus | Default Mode |
| :--- | :--- | :--- | :--- | :--- |
| `morning_news` | **10:00 AM IST** | `04:30 UTC` | Verified CVEs, CISA KEV alerts, ransomware & threat intel | `workflow_dispatch` (`slot: morning_news` or `auto`) |
| `afternoon_tech` | **2:00 PM IST** | `08:30 UTC` | Linux/Kali CLI, Python security, OWASP, static triage, lab tools | `workflow_dispatch` (`slot: afternoon_tech` or `auto`) |
| `evening_career` | **6:30 PM IST** | `13:00 UTC` | Career roadmaps, phishing/auth quizzes, DFIR facts, myths vs reality | `workflow_dispatch` (`slot: evening_career` or `auto`) |

---

## Editorial, Niche & Visual Standards

- **22 Approved Cybersecurity Domains Only**: Every topic must map cleanly to cybersecurity awareness, ethical hacking & pentesting, InfoSec, network/web/API security, malware analysis, phishing/ransomware/social engineering defense, DFIR, OSINT, Linux/Kali, Python security, bug bounty, OWASP Top 10, privacy/passwords/MFA, AI security, threat intel, security tools, careers, or verified security news.
- **12 Rotating Content Formats**: Consecutive slots rotate across awareness tips, educational carousels, security facts, authorized-lab tutorials, myths vs reality, threat alerts, Linux/Kali tips, tool introductions, technical explainers, quizzes/challenges, attack case studies, and career roadmaps—tracked in `state/posted_topics_history.json`.
- **5-Slide Layout & Safe Zone**:
  - `Slide 1`: High-contrast headline + opening hook
  - `Slides 2–3`: Technical breakdown / real-world mechanics (`<30` words per content slide)
  - `Slide 4`: Practical defensive hardening / actionable tips
  - `Slide 5`: Clear Call to Action + `@404.FEELINGS` sign-off
  - All typography, badges, `SWIPE →` cues, and `@404.FEELINGS` watermark stay strictly inside the central `4:5` / `3:4` profile grid safe zone (`x: 135..945`) on `#070B14` / `#0B0F17` canvases with `#00FF9C`, `#00E5FF`, and `#3B82F6` accents.
- **Caption Rules**: Opening hook `<125` characters, `2–4` structured educational paragraphs, and `8–15` topic-specific cybersecurity hashtags.

---

## Repository Structure

```text
cyber-insta-cdn/
├── .github/
│   └── workflows/
│       └── publish-carousels.yml      # workflow_dispatch cloud runner (contents: write)
├── assets/
│   └── architecture.svg               # Pure animated SVG pipeline diagram
├── insta_slides/
│   └── YYYY-MM-DD/
│       ├── morning_news/              # slide_1.jpg .. slide_5.jpg (1080x1080 RGB)
│       ├── afternoon_tech/            # slide_1.jpg .. slide_5.jpg (1080x1080 RGB)
│       └── evening_career/            # slide_1.jpg .. slide_5.jpg (1080x1080 RGB)
├── scripts/
│   └── publish_carousel.py            # Stdlib-only Meta Graph API v21.0 publisher
├── state/
│   ├── scheduled_posts_queue.json     # Active 3-slot queue (cleared on publish)
│   └── posted_topics_history.json     # Published topic IDs, domains, formats & media IDs
└── README.md
```

---

## Cloud Setup & Trigger Guide

### 1. Configure GitHub Repository Secrets
In **Settings → Secrets and variables → Actions**, create:

| Secret Name | Value |
| :--- | :--- |
| `IG_USER_ID` | `<YOUR_IG_BUSINESS_ACCOUNT_ID>` |
| `IG_ACCESS_TOKEN` | `<YOUR_META_GRAPH_API_ACCESS_TOKEN>` |

### 2. Configure `cron-job.org` (`workflow_dispatch`)
Create 3 daily HTTPS `POST` jobs targeting:

```text
https://api.github.com/repos/Mithleshrana450/cyber-insta-cdn.git-/actions/workflows/publish-carousels.yml/dispatches
```

**Headers:**
```http
Accept: application/vnd.github+json
Authorization: Bearer <YOUR_GITHUB_FINE_GRAINED_PAT>
X-GitHub-Api-Version: 2022-11-28
Content-Type: application/json
```

**Request Bodies (one per IST cron job):**
```json
{ "ref": "main", "inputs": { "slot": "morning_news" } }
```
```json
{ "ref": "main", "inputs": { "slot": "afternoon_tech" } }
```
```json
{ "ref": "main", "inputs": { "slot": "evening_career" } }
```

*(Passing `"slot": "auto"`—or omitting `inputs`—checks `Asia/Kolkata` time and publishes any due `queued` slots whose scheduled IST window has arrived.)*

### 3. Local CLI Verification (Dry-Run)

```bash
# Check which queued slots are due at the current IST time without publishing
python scripts/publish_carousel.py --slot auto --dry-run --no-git-push

# Validate a specific slot's caption & container payload locally
python scripts/publish_carousel.py --slot morning_news --dry-run --no-git-push
```

*(Optional local Windmill instances keep cron schedules `enabled: false` to avoid double-posting alongside GitHub Actions.)*

---

## Token Rotation & Security Hygiene

- **Never commit credentials**: Keep `IG_USER_ID`, `IG_ACCESS_TOKEN`, and GitHub PATs exclusively inside GitHub Actions Secrets and `cron-job.org` headers—never in `state/*.json`, `scripts/`, or workflow YAML files.
- **Meta Token Lifecycle**: Long-lived User/Page tokens (`EAA...` or `IG...`) expire periodically or upon password/permission changes. Refresh and update `IG_ACCESS_TOKEN` in **GitHub Settings → Secrets → Actions** before expiry, then verify via **Actions → Publish Instagram Carousels → Run workflow (`auto`)**.
- **Least-Privilege GitHub PAT**: Use a fine-grained PAT scoped strictly to `Mithleshrana450/cyber-insta-cdn.git-` with `Actions: Read and write` only for `cron-job.org`.
- **Anti-Double-Post Guard**: `publish_carousel.py` runs under `concurrency: publish-carousels-state`, immediately clears `queue[slot] = null`, records `media_id` in `state/posted_topics_history.json`, and pushes state back to `main` after each slot.

---

## Educational & Ethical Disclaimer

All content hosted and published by this pipeline is strictly for **cybersecurity awareness, defensive hardening, and ethical security education** inside authorized laboratory environments. No tutorials promote unauthorized access, credential theft, or illegal activity. Breaking news, CVEs, and advisories are verified against official vendor and CISA KEV sources prior to slide generation.

<p align="center">
  <img src="https://capsule-render.vercel.app/api?type=waving&color=0:070B14,100:00FF9C&height=120&section=footer" alt="cyber-insta-cdn footer" width="100%" />
</p>
