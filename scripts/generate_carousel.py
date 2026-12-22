import argparse
import json
import os
import urllib.error
import urllib.request
from PIL import Image, ImageDraw, ImageFilter, ImageFont

WATERMARK = "@404.FEELINGS"
CURATOR_HANDLE = "@CR4CKM4ST3R450"
REPO_ROOT = r"C:\Users\abc\Desktop\MITHLESH\Insta_Automation\cyber-insta-cdn"
RAW_BASE = "https://raw.githubusercontent.com/Mithleshrana450/cyber-insta-cdn.git-/main/insta_slides"
DEFAULT_QUEUE_PATH = os.path.join(REPO_ROOT, "state", "scheduled_posts_queue.json")
DEFAULT_HISTORY_PATH = os.path.join(REPO_ROOT, "state", "posted_topics_history.json")
DEFAULT_WINDMILL_BASE = "http://127.0.0.1:8000/api/w/admins"

# Instagram 4:5 / 3:4 Profile Grid Safe Zone: x in [135..945]
SAFE_X_MIN = 135
SAFE_X_MAX = 945
INNER_LEFT = 152
INNER_RIGHT = 928
INNER_WIDTH = INNER_RIGHT - INNER_LEFT  # 776 px

FONT_BOLD = r"C:\Windows\Fonts\segoeuib.ttf"
FONT_REG = r"C:\Windows\Fonts\segoeui.ttf"
FONT_MONO_B = r"C:\Windows\Fonts\consolab.ttf"
FONT_MONO = r"C:\Windows\Fonts\consola.ttf"

# Dark Hacker Cheat Sheet / Poster Palette
BG_BLACK = (7, 11, 20)           # #070B14
BG_NAVY = (11, 15, 23)           # #0B0F17
CARD_SURFACE = (13, 20, 36, 244) # #0D1424
CARD_BORDER_DIM = (30, 45, 74, 255)  # #1E2D4A
TEXT_WHITE = (255, 255, 255)     # #FFFFFF
TEXT_PRIMARY = (248, 250, 252)   # #F8FAFC
TEXT_BODY = (203, 213, 225)      # #CBD5E1
TEXT_MUTED = (148, 163, 184)     # #94A3B8

NEON_GREEN = (0, 255, 156)       # #00FF9C
CYAN = (0, 229, 255)             # #00E5FF
ELECTRIC_BLUE = (59, 130, 246)   # #3B82F6

SLOT_ACCENTS = {
    "morning_news": (NEON_GREEN, CYAN),
    "afternoon_tech": (NEON_GREEN, CYAN),
    "evening_career": (NEON_GREEN, ELECTRIC_BLUE),
}

APPROVED_DOMAINS = (
    "Cybersecurity Awareness",
    "Ethical Hacking & Penetration Testing",
    "Information Security",
    "Network Security",
    "Web Application Security",
    "Malware Analysis & Research",
    "Phishing Attacks & Prevention",
    "Ransomware Awareness",
    "Social Engineering Attacks",
    "Digital Forensics",
    "OSINT",
    "Linux & Kali Linux",
    "Python for Cybersecurity",
    "Bug Bounty & Vulnerability Research",
    "OWASP Top 10",
    "Data Privacy & Online Safety",
    "Password Security & Authentication",
    "AI-powered Cybersecurity",
    "Cyber Threat Intelligence",
    "Security Tools and Techniques",
    "Career Guidance in Cybersecurity",
    "Cybersecurity News and Emerging Threats",
)

ROTATING_FORMATS = (
    "Cybersecurity awareness tips",
    "Educational carousel posts",
    "Interesting cybersecurity facts",
    "Ethical hacking tutorials",
    "Common hacking myths vs reality",
    "Cybersecurity news and threat alerts",
    "Linux and Kali Linux tips",
    "Security tool introductions",
    "Beginner-friendly technical explainers",
    "Cybersecurity quizzes and challenges",
    "Real-world attack case studies",
    "Career and learning roadmaps",
)

VALID_ICONS = (
    "terminal",
    "shield",
    "lock",
    "search",
    "globe",
    "target",
    "database",
    "alert",
    "key",
    "network",
)


def gatekeeper_check(spec: dict, posted_history: list | None = None) -> None:
    """Abort unless topic passes niche, verification, ethics, deduplication, format, and caption rules."""
    domain = spec.get("domain")
    if domain not in APPROVED_DOMAINS:
        raise ValueError(f"Niche gatekeeper rejected domain '{domain}'. Must be one of the 22 approved domains.")

    content_format = spec.get("content_format")
    if content_format not in ROTATING_FORMATS:
        raise ValueError(f"Invalid content_format '{content_format}'. Must be one of the 12 rotating formats.")

    if posted_history:
        existing_ids = {
            e.get("topic_id") if isinstance(e, dict) else e
            for e in posted_history
        }
        if spec.get("topic_id") in existing_ids:
            raise ValueError(f"Duplicate topic_id '{spec.get('topic_id')}' already in posted_topics_history.")

        last_entry = posted_history[-1]
        if isinstance(last_entry, dict) and last_entry.get("content_format") == content_format:
            raise ValueError(
                f"Format rotation violation: '{content_format}' repeats immediately preceding posted format."
            )

    if domain == "Cybersecurity News and Emerging Threats" or content_format == "Cybersecurity news and threat alerts":
        if not str(spec.get("verified_source", "")).strip():
            raise ValueError("News/threat alerts must provide a non-empty 'verified_source' from live verification.")

    if not spec.get("authorized_lab_only", True):
        raise ValueError("Ethics gatekeeper blocked post: authorized_lab_only must be True.")

    hook = str(spec.get("hook", "")).strip()
    if not hook or len(hook) >= 125:
        raise ValueError(f"Hook must be non-empty and < 125 chars (got {len(hook)}).")

    paragraphs = [p for p in spec.get("paragraphs", []) if str(p).strip()]
    if not (2 <= len(paragraphs) <= 4):
        raise ValueError(f"Expected 2-4 paragraphs, got {len(paragraphs)}.")

    hashtags = [t.strip() for t in spec.get("hashtags", []) if str(t).strip()]
    if not (8 <= len(hashtags) <= 15):
        raise ValueError(f"Expected 8-15 topic-specific hashtags, got {len(hashtags)}.")
    for tag in hashtags:
        if not tag.startswith("#"):
            raise ValueError(f"Hashtag '{tag}' must start with '#'.")

    slides = spec.get("slides", [])
    if len(slides) != 5:
        raise ValueError(f"Expected exactly 5 slides, got {len(slides)}.")

    if slides[0].get("kind") != "cover":
        raise ValueError("Slide 1 kind must be 'cover'.")

    for idx in (1, 2, 3):
        sl = slides[idx]
        if sl.get("kind") not in ("cards", "content", "tips"):
            raise ValueError(f"Slide {idx + 1} kind must be 'cards', 'content', or 'tips'.")
        cards = sl.get("cards")
        if cards is not None:
            if not (4 <= len(cards) <= 6):
                raise ValueError(f"Slide {idx + 1} must contain 4-6 cards (got {len(cards)}).")
            for c_idx, card in enumerate(cards, start=1):
                if not str(card.get("cmd", "")).strip():
                    raise ValueError(f"Slide {idx + 1} card {c_idx} missing 'cmd'.")
                desc = str(card.get("desc", "")).strip()
                if not desc:
                    raise ValueError(f"Slide {idx + 1} card {c_idx} missing 'desc'.")
                if len(desc.split()) > 12:
                    raise ValueError(f"Slide {idx + 1} card {c_idx} desc too long ({len(desc.split())} words; max 12).")

    if slides[4].get("kind") != "cta":
        raise ValueError("Slide 5 kind must be 'cta'.")
    takeaways = slides[4].get("takeaways")
    if takeaways is not None and len(takeaways) != 3:
        raise ValueError(f"Slide 5 takeaways must have exactly 3 items (got {len(takeaways)}).")


def make_poster_background(accent: tuple[int, int, int], accent_alt: tuple[int, int, int]) -> Image.Image:
    base = Image.new("RGBA", (1080, 1080), BG_BLACK + (255,))

    # Ambient neon glow
    glow = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    gd = ImageDraw.Draw(glow)
    gd.ellipse((-180, -160, 520, 520), fill=accent + (26,))
    gd.ellipse((540, 540, 1240, 1240), fill=accent_alt + (22,))
    gd.ellipse((280, 320, 800, 760), fill=ELECTRIC_BLUE + (14,))
    glow = glow.filter(ImageFilter.GaussianBlur(radius=125))
    base = Image.alpha_composite(base, glow)

    # Scanline + subtle tech grid + PCB circuit traces
    fx = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    dr = ImageDraw.Draw(fx)

    for y in range(0, 1080, 8):
        dr.line([(0, y), (1080, y)], fill=(255, 255, 255, 6), width=1)
    for x in range(0, 1081, 54):
        dr.line([(x, 0), (x, 1080)], fill=(255, 255, 255, 6), width=1)
    for y in range(0, 1081, 54):
        dr.line([(0, y), (1080, y)], fill=(255, 255, 255, 6), width=1)

    # Subtle PCB circuit-trace lines along outer margins (outside text clutter)
    traces = [
        ([(0, 180), (72, 180), (104, 212), (104, 340)], accent + (42,)),
        ([(0, 220), (54, 220), (82, 248), (82, 410)], accent_alt + (30,)),
        ([(1080, 260), (1002, 260), (972, 290), (972, 450)], accent_alt + (38,)),
        ([(1080, 780), (996, 780), (966, 750), (966, 610)], accent + (36,)),
        ([(0, 840), (68, 840), (98, 810), (98, 690)], accent_alt + (34,)),
        ([(210, 0), (210, 38), (242, 60)], accent + (30,)),
        ([(870, 1080), (870, 1038), (838, 1012)], accent_alt + (30,)),
    ]
    for pts, col in traces:
        dr.line(pts, fill=col, width=2)
        ex, ey = pts[-1]
        dr.ellipse([ex - 4, ey - 4, ex + 4, ey + 4], fill=BG_BLACK + (255,), outline=col, width=2)

    # Subtle safe-zone boundary hairline
    dr.line([(SAFE_X_MIN, 56), (SAFE_X_MIN, 1024)], fill=accent + (26,), width=1)
    dr.line([(SAFE_X_MAX, 56), (SAFE_X_MAX, 1024)], fill=accent + (26,), width=1)

    return Image.alpha_composite(base, fx)


def assert_safe_text(draw: ImageDraw.ImageDraw, pos, text, font, fill):
    draw.text(pos, text, font=font, fill=fill)
    bbox = draw.textbbox(pos, text, font=font)
    assert bbox[0] >= SAFE_X_MIN, f"Safe zone left breach ({bbox[0]} < {SAFE_X_MIN}): {text}"
    assert bbox[2] <= SAFE_X_MAX, f"Safe zone right breach ({bbox[2]} > {SAFE_X_MAX}): {text}"
    return bbox


def wrap_lines(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_w: int) -> list[str]:
    words = text.split()
    lines, curr = [], []
    for w in words:
        test = " ".join(curr + [w])
        bbox = draw.textbbox((0, 0), test, font=font)
        if bbox[2] - bbox[0] <= max_w:
            curr.append(w)
        else:
            if curr:
                lines.append(" ".join(curr))
            curr = [w]
    if curr:
        lines.append(" ".join(curr))
    return lines


def fit_mono_text(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_size: int = 25, min_size: int = 16) -> ImageFont.FreeTypeFont:
    for size in range(start_size, min_size - 1, -1):
        font = ImageFont.truetype(FONT_MONO_B, size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            return font
    return ImageFont.truetype(FONT_MONO_B, min_size)


def fit_bold_text(draw: ImageDraw.ImageDraw, text: str, max_w: int, start_size: int = 76, min_size: int = 38) -> ImageFont.FreeTypeFont:
    for size in range(start_size, min_size - 1, -2):
        font = ImageFont.truetype(FONT_BOLD, size)
        bbox = draw.textbbox((0, 0), text, font=font)
        if (bbox[2] - bbox[0]) <= max_w:
            return font
    return ImageFont.truetype(FONT_BOLD, min_size)


def draw_vector_icon(draw: ImageDraw.ImageDraw, icon_name: str, cx: int, cy: int, size: int, color: tuple[int, int, int]) -> None:
    """Draw clean geometric vector icons strictly using Pillow primitives."""
    r = size // 2
    col = color + (255,)
    dim = color + (140,)
    name = (icon_name or "terminal").lower()

    if name == "terminal":
        draw.rounded_rectangle([cx - r, cy - r + 2, cx + r, cy + r - 2], radius=4, outline=col, width=2)
        draw.line([(cx - r + 5, cy - 3), (cx - 1, cy + 1), (cx - r + 5, cy + 5)], fill=col, width=2)
        draw.line([(cx + 1, cy + 6), (cx + r - 5, cy + 6)], fill=col, width=2)
    elif name == "shield":
        pts = [(cx, cy - r), (cx + r - 1, cy - r + 5), (cx + r - 2, cy + 2), (cx, cy + r), (cx - r + 2, cy + 2), (cx - r + 1, cy - r + 5)]
        draw.polygon(pts, outline=col, width=2)
        draw.line([(cx - 5, cy), (cx - 1, cy + 5), (cx + 7, cy - 5)], fill=col, width=2)
    elif name == "lock":
        draw.arc([cx - 6, cy - r, cx + 6, cy - 1], start=180, end=360, fill=col, width=2)
        draw.rounded_rectangle([cx - r + 2, cy - 3, cx + r - 2, cy + r - 1], radius=3, outline=col, width=2)
        draw.ellipse([cx - 2, cy + 2, cx + 2, cy + 6], fill=col)
    elif name == "search":
        draw.ellipse([cx - r + 1, cy - r + 1, cx + 4, cy + 4], outline=col, width=2)
        draw.line([(cx + 3, cy + 3), (cx + r - 1, cy + r - 1)], fill=col, width=3)
    elif name == "globe":
        draw.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], outline=col, width=2)
        draw.ellipse([cx - 5, cy - r + 1, cx + 5, cy + r - 1], outline=dim, width=2)
        draw.line([(cx - r + 2, cy), (cx + r - 2, cy)], fill=dim, width=2)
    elif name == "target":
        draw.ellipse([cx - r + 1, cy - r + 1, cx + r - 1, cy + r - 1], outline=col, width=2)
        draw.ellipse([cx - 5, cy - 5, cx + 5, cy + 5], outline=col, width=2)
        draw.ellipse([cx - 2, cy - 2, cx + 2, cy + 2], fill=col)
    elif name == "database":
        draw.ellipse([cx - r + 2, cy - r + 1, cx + r - 2, cy - 4], outline=col, width=2)
        draw.arc([cx - r + 2, cy - 3, cx + r - 2, cy + 5], start=0, end=180, fill=col, width=2)
        draw.arc([cx - r + 2, cy + 3, cx + r - 2, cy + r], start=0, end=180, fill=col, width=2)
        draw.line([(cx - r + 2, cy - r + 5), (cx - r + 2, cy + r - 4)], fill=col, width=2)
        draw.line([(cx + r - 2, cy - r + 5), (cx + r - 2, cy + r - 4)], fill=col, width=2)
    elif name == "alert":
        pts = [(cx, cy - r), (cx + r, cy + r - 2), (cx - r, cy + r - 2)]
        draw.polygon(pts, outline=col, width=2)
        draw.line([(cx, cy - 4), (cx, cy + 3)], fill=col, width=2)
        draw.ellipse([cx - 1, cy + 6, cx + 1, cy + 8], fill=col)
    elif name == "key":
        draw.ellipse([cx - r + 1, cy - 5, cx - 1, cy + 5], outline=col, width=2)
        draw.line([(cx - 1, cy), (cx + r - 1, cy)], fill=col, width=2)
        draw.line([(cx + 5, cy), (cx + 5, cy + 5)], fill=col, width=2)
        draw.line([(cx + r - 2, cy), (cx + r - 2, cy + 5)], fill=col, width=2)
    else:  # network
        draw.ellipse([cx - 3, cy - r + 1, cx + 3, cy - r + 7], fill=col)
        draw.ellipse([cx - r + 1, cy + r - 7, cx - r + 7, cy + r - 1], fill=col)
        draw.ellipse([cx + r - 7, cy + r - 7, cx + r - 1, cy + r - 1], fill=col)
        draw.line([(cx, cy - r + 6), (cx - r + 4, cy + r - 5)], fill=dim, width=2)
        draw.line([(cx, cy - r + 6), (cx + r - 4, cy + r - 5)], fill=dim, width=2)
        draw.line([(cx - r + 6, cy + r - 4), (cx + r - 6, cy + r - 4)], fill=dim, width=2)


def draw_slide_pill(draw: ImageDraw.ImageDraw, idx: int, total: int, font: ImageFont.FreeTypeFont, accent: tuple[int, int, int]) -> None:
    pill = f"{idx}/{total}"
    bbox = draw.textbbox((0, 0), pill, font=font)
    pw = (bbox[2] - bbox[0]) + 28
    px = INNER_RIGHT - pw
    draw.rounded_rectangle([px, 76, INNER_RIGHT, 110], radius=8, fill=CARD_SURFACE, outline=accent + (210,), width=2)
    assert_safe_text(draw, (px + 14, 83), pill, font, accent)


def render_cover(draw: ImageDraw.ImageDraw, spec: dict, slide: dict, idx: int, total: int) -> None:
    f_brand = ImageFont.truetype(FONT_MONO_B, 20)
    f_pill = ImageFont.truetype(FONT_MONO_B, 20)
    f_sub = ImageFont.truetype(FONT_REG, 27)
    f_term = ImageFont.truetype(FONT_MONO_B, 42)
    f_metric = ImageFont.truetype(FONT_MONO_B, 22)
    f_topics = ImageFont.truetype(FONT_MONO_B, 19)
    f_cta = ImageFont.truetype(FONT_MONO_B, 21)
    f_cur = ImageFont.truetype(FONT_MONO_B, 17)

    # Top bar: glowing vertical bar + @404.FEELINGS // CYBERSECURITY + 1/5 pill
    draw.rounded_rectangle([INNER_LEFT, 76, INNER_LEFT + 7, 110], radius=3, fill=NEON_GREEN + (255,))
    assert_safe_text(draw, (INNER_LEFT + 20, 83), f"{WATERMARK} // CYBERSECURITY", f_brand, TEXT_PRIMARY)
    draw_slide_pill(draw, idx, total, f_pill, NEON_GREEN)
    draw.line([(INNER_LEFT, 128), (INNER_RIGHT, 128)], fill=NEON_GREEN + (120,), width=2)

    # Center stacked hero title (white + neon green uppercase lines)
    hero_lines = slide.get("hero_lines")
    if not hero_lines:
        raw_h = str(slide.get("headline", "CYBERSECURITY GUIDE")).upper().split()
        mid = max(1, len(raw_h) // 2)
        hero_lines = [
            {"text": " ".join(raw_h[:mid]), "accent": False},
            {"text": " ".join(raw_h[mid:]) or "CHEAT SHEET", "accent": True},
        ]

    y = 198
    for item in hero_lines:
        txt = str(item["text"]).upper()
        col = NEON_GREEN if item.get("accent") else TEXT_WHITE
        f_hero = fit_bold_text(draw, txt, INNER_WIDTH - 20, start_size=78, min_size=40)
        bbox = draw.textbbox((0, 0), txt, font=f_hero)
        tw = bbox[2] - bbox[0]
        th = bbox[3] - bbox[1]
        tx = INNER_LEFT + (INNER_WIDTH - tw) // 2
        assert_safe_text(draw, (tx, y), txt, f_hero, col)
        y += th + 24

    # Subtitle
    subline = str(slide.get("subline", "")).strip()
    if subline:
        y += 24
        for line in wrap_lines(draw, subline, f_sub, INNER_WIDTH - 60):
            bbox = draw.textbbox((0, 0), line, font=f_sub)
            tw = bbox[2] - bbox[0]
            tx = INNER_LEFT + (INNER_WIDTH - tw) // 2
            assert_safe_text(draw, (tx, y), line, f_sub, TEXT_BODY)
            y += (bbox[3] - bbox[1]) + 10

    # Glowing stylized terminal emblem (>_ )
    ey = max(y + 26, 520)
    emblem_w, emblem_h = 220, 126
    ex1 = INNER_LEFT + (INNER_WIDTH - emblem_w) // 2
    ex2 = ex1 + emblem_w
    draw.rounded_rectangle([ex1, ey, ex2, ey + emblem_h], radius=16, fill=CARD_SURFACE, outline=NEON_GREEN + (220,), width=2)
    draw.line([(ex1 + 14, ey + 28), (ex2 - 14, ey + 28)], fill=CARD_BORDER_DIM, width=1)
    for idx_d, dc in enumerate(((239, 68, 68), (245, 158, 11), NEON_GREEN)):
        dx = ex1 + 20 + idx_d * 16
        draw.ellipse([dx - 4, ey + 11, dx + 4, ey + 19], fill=dc + (255,))
    prompt = ">_"
    pb = draw.textbbox((0, 0), prompt, font=f_term)
    pw = pb[2] - pb[0]
    assert_safe_text(draw, (ex1 + (emblem_w - pw) // 2, ey + 52), prompt, f_term, NEON_GREEN)

    # Bottom strip: Scope metric + bullet subtopics + neon CTA badge & curator
    draw.line([(INNER_LEFT, 764), (INNER_RIGHT, 764)], fill=CARD_BORDER_DIM, width=2)
    metric = str(slide.get("metric", "5 SLIDES // ESSENTIAL GUIDE")).upper()
    mb = draw.textbbox((0, 0), metric, font=f_metric)
    assert_safe_text(draw, (INNER_LEFT + (INNER_WIDTH - (mb[2] - mb[0])) // 2, 788), metric, f_metric, TEXT_WHITE)

    subtopics = slide.get("subtopics") or ["CONCEPTS", "COMMANDS", "DEFENSE"]
    sub_line = "  \u2022  ".join(str(s).upper() for s in subtopics)
    f_sub_fit = fit_mono_text(draw, sub_line, INNER_WIDTH - 20, start_size=19, min_size=14)
    sb = draw.textbbox((0, 0), sub_line, font=f_sub_fit)
    assert_safe_text(draw, (INNER_LEFT + (INNER_WIDTH - (sb[2] - sb[0])) // 2, 830), sub_line, f_sub_fit, CYAN)

    # Action row
    draw.line([(INNER_LEFT, 886), (INNER_RIGHT, 886)], fill=CARD_BORDER_DIM, width=1)
    badge_cta = str(slide.get("cta_badge", "SWIPE \u2192")).upper()
    cb = draw.textbbox((0, 0), badge_cta, font=f_cta)
    bw = (cb[2] - cb[0]) + 40
    draw.rounded_rectangle([INNER_LEFT, 908, INNER_LEFT + bw, 956], radius=10, fill=NEON_GREEN + (255,))
    assert_safe_text(draw, (INNER_LEFT + 20, 921), badge_cta, f_cta, BG_BLACK)

    cur_text = f"CURATED BY {CURATOR_HANDLE}"
    cub = draw.textbbox((0, 0), cur_text, font=f_cur)
    assert_safe_text(draw, (INNER_RIGHT - (cub[2] - cub[0]), 924), cur_text, f_cur, TEXT_MUTED)


def render_cards_slide(draw: ImageDraw.ImageDraw, spec: dict, slide: dict, idx: int, total: int) -> None:
    f_crumb = ImageFont.truetype(FONT_MONO_B, 19)
    f_pill = ImageFont.truetype(FONT_MONO_B, 20)
    f_title = ImageFont.truetype(FONT_BOLD, 38)
    f_desc = ImageFont.truetype(FONT_REG, 22)
    f_footer = ImageFont.truetype(FONT_MONO_B, 20)

    breadcrumb = str(slide.get("breadcrumb") or f"{spec.get('badge', 'CYBER_GUIDE')} ///").upper()
    assert_safe_text(draw, (INNER_LEFT, 76), breadcrumb, f_crumb, CYAN)
    draw_slide_pill(draw, idx, total, f_pill, NEON_GREEN)

    sec_title = str(slide.get("title", "KEY CONCEPTS")).strip()
    f_title_fit = fit_bold_text(draw, sec_title, INNER_WIDTH - 10, start_size=38, min_size=26)
    assert_safe_text(draw, (INNER_LEFT, 108), sec_title, f_title_fit, TEXT_WHITE)
    draw.line([(INNER_LEFT, 162), (INNER_RIGHT, 162)], fill=NEON_GREEN + (100,), width=2)

    cards = slide.get("cards")
    if not cards:
        cards = [
            {
                "icon": "terminal",
                "cmd": f"> {slide.get('code') or slide.get('title', 'KEY CONCEPT')}",
                "desc": str(slide.get("body", "")).strip(),
            }
        ]

    n = len(cards)
    top_y = 182
    bottom_limit = 890
    gap = 18 if n <= 4 else (14 if n == 5 else 12)
    card_h = (bottom_limit - top_y - gap * (n - 1)) // n

    for c_i, card in enumerate(cards):
        cy1 = top_y + c_i * (card_h + gap)
        cy2 = cy1 + card_h
        border_col = NEON_GREEN + (200,) if c_i == 0 else CARD_BORDER_DIM
        draw.rounded_rectangle([INNER_LEFT, cy1, INNER_RIGHT, cy2], radius=14, fill=CARD_SURFACE, outline=border_col, width=2)

        # Left icon badge box
        icon_box_size = min(64, card_h - 28)
        ix1 = INNER_LEFT + 18
        iy1 = cy1 + (card_h - icon_box_size) // 2
        ix2 = ix1 + icon_box_size
        iy2 = iy1 + icon_box_size
        icon_col = NEON_GREEN if c_i % 2 == 0 else CYAN
        draw.rounded_rectangle([ix1, iy1, ix2, iy2], radius=10, fill=BG_BLACK + (255,), outline=icon_col + (180,), width=2)
        draw_vector_icon(draw, card.get("icon", "terminal"), (ix1 + ix2) // 2, (iy1 + iy2) // 2, icon_box_size - 24, icon_col)

        # Vertical divider
        div_x = ix2 + 16
        draw.line([(div_x, cy1 + 18), (div_x, cy2 - 18)], fill=CARD_BORDER_DIM, width=2)

        # Command / Key Concept + 1-line explanation
        tx = div_x + 18
        avail_w = INNER_RIGHT - tx - 18
        cmd_raw = str(card["cmd"]).strip()
        cmd_text = cmd_raw if cmd_raw.startswith(">") else f"> {cmd_raw}"
        f_cmd = fit_mono_text(draw, cmd_text, avail_w, start_size=24 if n <= 4 else 21, min_size=15)

        desc_text = str(card["desc"]).strip()
        desc_lines = wrap_lines(draw, desc_text, f_desc, avail_w)[:2]

        cmd_bbox = draw.textbbox((0, 0), cmd_text, font=f_cmd)
        cmd_h = cmd_bbox[3] - cmd_bbox[1]
        desc_h = len(desc_lines) * 26
        block_h = cmd_h + 10 + desc_h
        ty = cy1 + max(12, (card_h - block_h) // 2)

        assert_safe_text(draw, (tx, ty), cmd_text, f_cmd, NEON_GREEN)
        dy = ty + cmd_h + 10
        for dl in desc_lines:
            assert_safe_text(draw, (tx, dy), dl, f_desc, TEXT_BODY)
            dy += 26

    # Footer
    draw.line([(INNER_LEFT, 914), (INNER_RIGHT, 914)], fill=CARD_BORDER_DIM, width=1)
    assert_safe_text(draw, (INNER_LEFT, 934), WATERMARK, f_footer, TEXT_MUTED)
    cue = "SWIPE \u2192"
    qb = draw.textbbox((0, 0), cue, font=f_footer)
    assert_safe_text(draw, (INNER_RIGHT - (qb[2] - qb[0]), 934), cue, f_footer, NEON_GREEN)


def render_cta_poster(draw: ImageDraw.ImageDraw, spec: dict, slide: dict, idx: int, total: int) -> None:
    f_crumb = ImageFont.truetype(FONT_MONO_B, 19)
    f_pill = ImageFont.truetype(FONT_MONO_B, 20)
    f_num = ImageFont.truetype(FONT_MONO_B, 24)
    f_take = ImageFont.truetype(FONT_BOLD, 27)
    f_cta_pill = ImageFont.truetype(FONT_MONO_B, 19)
    f_footer = ImageFont.truetype(FONT_MONO_B, 19)

    assert_safe_text(draw, (INNER_LEFT, 76), "KEY TAKEAWAYS ///", f_crumb, CYAN)
    draw_slide_pill(draw, idx, total, f_pill, NEON_GREEN)

    headline = str(slide.get("headline", "LEVEL UP YOUR SECURITY")).strip()
    f_head = fit_bold_text(draw, headline, INNER_WIDTH - 10, start_size=40, min_size=28)
    assert_safe_text(draw, (INNER_LEFT, 108), headline, f_head, TEXT_WHITE)
    draw.line([(INNER_LEFT, 162), (INNER_RIGHT, 162)], fill=NEON_GREEN + (120,), width=2)

    takeaways = slide.get("takeaways") or [
        str(slide.get("body", "Apply these lessons inside authorized lab environments.")),
        "Bookmark this cheat sheet for rapid incident & lab reference.",
        f"Follow {WATERMARK} for daily verified cybersecurity breakdowns.",
    ]

    # 3 compact neon-bordered recap boxes
    y = 198
    box_h = 150
    gap = 20
    box_accents = (NEON_GREEN, CYAN, ELECTRIC_BLUE)
    for t_i, item in enumerate(takeaways[:3]):
        col = box_accents[t_i % 3]
        by1 = y + t_i * (box_h + gap)
        by2 = by1 + box_h
        draw.rounded_rectangle([INNER_LEFT, by1, INNER_RIGHT, by2], radius=14, fill=CARD_SURFACE, outline=col + (210,), width=2)

        num_txt = f"0{t_i + 1}"
        draw.rounded_rectangle([INNER_LEFT + 20, by1 + 42, INNER_LEFT + 82, by1 + 104], radius=10, fill=BG_BLACK + (255,), outline=col + (210,), width=2)
        nb = draw.textbbox((0, 0), num_txt, font=f_num)
        assert_safe_text(draw, (INNER_LEFT + 20 + (62 - (nb[2] - nb[0])) // 2, by1 + 60), num_txt, f_num, col)

        tx = INNER_LEFT + 104
        avail_w = INNER_RIGHT - tx - 22
        t_lines = wrap_lines(draw, str(item), f_take, avail_w)[:3]
        ty = by1 + max(24, (box_h - len(t_lines) * 34) // 2)
        for tl in t_lines:
            assert_safe_text(draw, (tx, ty), tl, f_take, TEXT_PRIMARY)
            ty += 34

    # 3 clear CTA pills
    draw.line([(INNER_LEFT, 720), (INNER_RIGHT, 720)], fill=CARD_BORDER_DIM, width=2)
    cta_pills = [
        ("SAVE FOR LABS", False, CYAN),
        ("SHARE WITH A FRIEND", False, ELECTRIC_BLUE),
        (f"FOLLOW {WATERMARK}", True, NEON_GREEN),
    ]
    # Top row: 2 side-by-side outline pills; bottom row: full-width solid neon green pill
    half_w = (INNER_WIDTH - 18) // 2
    for p_i in range(2):
        label, _, pcol = cta_pills[p_i]
        px1 = INNER_LEFT + p_i * (half_w + 18)
        px2 = px1 + half_w
        draw.rounded_rectangle([px1, 746, px2, 804], radius=12, fill=CARD_SURFACE, outline=pcol + (210,), width=2)
        lb = draw.textbbox((0, 0), label, font=f_cta_pill)
        assert_safe_text(draw, (px1 + (half_w - (lb[2] - lb[0])) // 2, 765), label, f_cta_pill, pcol)

    main_label, _, _ = cta_pills[2]
    f_main_cta = ImageFont.truetype(FONT_MONO_B, 22)
    draw.rounded_rectangle([INNER_LEFT, 822, INNER_RIGHT, 886], radius=12, fill=NEON_GREEN + (255,))
    mlb = draw.textbbox((0, 0), main_label, font=f_main_cta)
    assert_safe_text(draw, (INNER_LEFT + (INNER_WIDTH - (mlb[2] - mlb[0])) // 2, 843), main_label, f_main_cta, BG_BLACK)

    draw.line([(INNER_LEFT, 914), (INNER_RIGHT, 914)], fill=CARD_BORDER_DIM, width=1)
    assert_safe_text(draw, (INNER_LEFT, 934), f"{WATERMARK} // {CURATOR_HANDLE}", f_footer, TEXT_MUTED)
    eb = draw.textbbox((0, 0), "SAVE & SHARE", font=f_footer)
    assert_safe_text(draw, (INNER_RIGHT - (eb[2] - eb[0]), 934), "SAVE & SHARE", f_footer, NEON_GREEN)


def render_slide(spec: dict, slide: dict, idx: int, total: int, out_path: str) -> None:
    accent, accent_alt = SLOT_ACCENTS.get(spec["slot"], (NEON_GREEN, CYAN))
    canvas = make_poster_background(accent, accent_alt)
    overlay = Image.new("RGBA", (1080, 1080), (0, 0, 0, 0))
    draw = ImageDraw.Draw(overlay)

    kind = slide["kind"]
    if kind == "cover":
        render_cover(draw, spec, slide, idx, total)
    elif kind in ("cards", "content", "tips"):
        render_cards_slide(draw, spec, slide, idx, total)
    elif kind == "cta":
        render_cta_poster(draw, spec, slide, idx, total)
    else:
        raise ValueError(f"Unsupported slide kind: {kind}")

    final = Image.alpha_composite(canvas, overlay).convert("RGB")
    assert final.size == (1080, 1080) and final.mode == "RGB"
    os.makedirs(os.path.dirname(out_path), exist_ok=True)
    final.save(out_path, format="JPEG", quality=94, optimize=True)


def generate_batch(
    specs: list[dict],
    date_str: str,
    posted_history: list | None = None,
    existing_queue: dict | None = None,
    repo_root: str = REPO_ROOT,
) -> dict:
    history_tracker = list(posted_history or [])
    queue = dict(existing_queue or {"morning_news": None, "afternoon_tech": None, "evening_career": None})
    for spec in specs:
        gatekeeper_check(spec, history_tracker)
        slot = spec["slot"]
        slot_dir = os.path.join(repo_root, "insta_slides", date_str, slot)
        slide_urls = []
        for idx, slide in enumerate(spec["slides"], start=1):
            out_path = os.path.join(slot_dir, f"slide_{idx}.jpg")
            render_slide(spec, slide, idx, len(spec["slides"]), out_path)
            slide_urls.append(f"{RAW_BASE}/{date_str}/{slot}/slide_{idx}.jpg")

        queue[slot] = {
            "topic_id": spec["topic_id"],
            "date": date_str,
            "slot": slot,
            "domain": spec["domain"],
            "content_format": spec["content_format"],
            "hook": spec["hook"],
            "paragraphs": spec["paragraphs"],
            "cta": spec.get("cta", ""),
            "hashtags": spec["hashtags"],
            "slide_urls": slide_urls,
            "status": "queued",
        }
        history_tracker.append({"topic_id": spec["topic_id"], "content_format": spec["content_format"]})
    return queue


def sync_windmill_state(
    queue: dict,
    history: list,
    windmill_base: str = DEFAULT_WINDMILL_BASE,
    token: str | None = None,
) -> bool:
    """Optionally push state/queue & history to local Windmill if running and token is available."""
    tok = (token or os.environ.get("WINDMILL_TOKEN", "")).strip()
    if not tok:
        return False
    headers = {"Authorization": f"Bearer {tok}", "Content-Type": "application/json"}
    try:
        for var_path, val in (
            ("f/cyber_insta/scheduled_posts_queue", json.dumps(queue, indent=2)),
            ("f/cyber_insta/posted_topics_history", json.dumps(history, indent=2)),
        ):
            req = urllib.request.Request(
                f"{windmill_base}/variables/update/{var_path}",
                data=json.dumps({"value": val}).encode("utf-8"),
                headers=headers,
                method="POST",
            )
            with urllib.request.urlopen(req, timeout=5) as resp:
                if resp.status >= 400:
                    return False
        return True
    except (urllib.error.URLError, TimeoutError, OSError):
        return False


def _run_self_test() -> None:
    sample = {
        "slot": "afternoon_tech",
        "topic_id": "self-test-poster",
        "domain": "Linux & Kali Linux",
        "content_format": "Linux and Kali Linux tips",
        "authorized_lab_only": True,
        "badge": "KALI_CLI",
        "hook": "Essential Kali Linux triage commands in one scannable cheat sheet.",
        "paragraphs": [
            "Clean terminal habits speed up authorized lab reconnaissance and blue-team triage.",
            "Save this 5-slide cheat sheet for quick command lookups.",
        ],
        "hashtags": [
            "#CyberSecurity", "#KaliLinux", "#LinuxSecurity", "#InfoSec",
            "#EthicalHacking", "#BlueTeam", "#SysAdmin", "#NetworkSecurity",
        ],
        "slides": [
            {
                "kind": "cover",
                "hero_lines": [{"text": "KALI LINUX", "accent": False}, {"text": "CHEAT SHEET", "accent": True}],
                "subline": "Fast, scannable commands for authorized lab workflows.",
                "metric": "5 SLIDES // ESSENTIAL GUIDE",
                "subtopics": ["RECON", "SCANNING", "ENUMERATION"],
                "cta_badge": "SWIPE \u2192",
            },
            {
                "kind": "cards",
                "breadcrumb": "KALI_RECON ///",
                "title": "Network & Host Discovery",
                "cards": [
                    {"icon": "search", "cmd": "nmap -sn 10.10.10.0/24", "desc": "Discover live hosts across an authorized lab subnet."},
                    {"icon": "target", "cmd": "nmap -sC -sV 10.10.10.5", "desc": "Fingerprint open services with safe default scripts."},
                    {"icon": "globe", "cmd": "dig +short example.com ANY", "desc": "Inspect public DNS records cleanly from terminal."},
                    {"icon": "terminal", "cmd": "ss -tulpn", "desc": "List local listening TCP and UDP sockets with PIDs."},
                ],
            },
            {
                "kind": "cards",
                "breadcrumb": "KALI_TRAFFIC ///",
                "title": "Packet & Log Inspection",
                "cards": [
                    {"icon": "network", "cmd": "tcpdump -i eth0 port 53", "desc": "Watch live DNS queries on a lab interface."},
                    {"icon": "database", "cmd": "journalctl -u ssh -n 50", "desc": "Inspect recent SSH service authentication logs."},
                    {"icon": "shield", "cmd": "sudo ufw status verbose", "desc": "Verify active host firewall rules and policies."},
                    {"icon": "lock", "cmd": "sha256sum artifact.bin", "desc": "Compute an integrity hash before touching samples."},
                ],
            },
            {
                "kind": "cards",
                "breadcrumb": "KALI_DEFENSE ///",
                "title": "Safe Lab Hygiene",
                "cards": [
                    {"icon": "key", "cmd": "ssh-keygen -t ed25519", "desc": "Generate strong SSH keys instead of using passwords."},
                    {"icon": "alert", "cmd": "Scope First Always", "desc": "Scan only owned lab VMs or written targets."},
                    {"icon": "terminal", "cmd": "tee scan_notes.log", "desc": "Save terminal evidence cleanly for later reporting."},
                    {"icon": "shield", "cmd": "Snapshot Before Tests", "desc": "Restore clean lab VMs between test iterations."},
                ],
            },
            {
                "kind": "cta",
                "headline": "Master Your Lab Workflow",
                "takeaways": [
                    "Combine fast discovery flags with clean output logging.",
                    "Test strictly inside owned VMs or authorized scopes.",
                    "Review defensive hardening after every lab exercise.",
                ],
            },
        ],
    }
    gatekeeper_check(sample, [])
    print("Self-test gatekeeper validation passed (poster layout, 4-6 cards, 22 domains, 12 formats, 8-15 hashtags).")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description="Generate compliant cyber-insta-carousel slides and state JSONs.")
    parser.add_argument("--spec", help="Path to JSON list of slot specs")
    parser.add_argument("--date", help="Target date YYYY-MM-DD")
    parser.add_argument("--history", default=DEFAULT_HISTORY_PATH, help="Path to state/posted_topics_history.json")
    parser.add_argument("--out-queue", default=DEFAULT_QUEUE_PATH, help="Output path for state/scheduled_posts_queue.json")
    parser.add_argument("--sync-windmill", action="store_true", help="Sync updated state to local Windmill if running")
    parser.add_argument("--windmill-token", help="Optional Windmill Bearer token (or set WINDMILL_TOKEN env var)")
    parser.add_argument("--self-test", action="store_true", help="Run gatekeeper self-test")
    args = parser.parse_args()

    if args.self_test:
        _run_self_test()
    else:
        if not (args.spec and args.date):
            parser.error("--spec and --date are required unless --self-test is set.")
        specs = json.load(open(args.spec, "r", encoding="utf-8"))
        history = json.load(open(args.history, "r", encoding="utf-8")) if os.path.exists(args.history) else []
        existing_queue = json.load(open(args.out_queue, "r", encoding="utf-8")) if os.path.exists(args.out_queue) else {}
        queue = generate_batch(specs, args.date, history, existing_queue=existing_queue)
        os.makedirs(os.path.dirname(args.out_queue), exist_ok=True)
        with open(args.out_queue, "w", encoding="utf-8") as f:
            json.dump(queue, f, indent=2)
        os.makedirs(os.path.dirname(args.history), exist_ok=True)
        if not os.path.exists(args.history):
            with open(args.history, "w", encoding="utf-8") as f:
                json.dump(history, f, indent=2)
        print(f"Generated {len(specs) * 5} slides and updated {args.out_queue}")
        if args.sync_windmill:
            synced = sync_windmill_state(queue, history, token=args.windmill_token)
            print("Windmill sync:", "OK" if synced else "Skipped/unreachable")
