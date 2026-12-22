---
name: cyber-insta-carousel
description: Generate, validate, composite, push, and queue 3 daily 5-slide Instagram cybersecurity carousels (@404.FEELINGS / @cr4ckm4st3r450) using strict 22-domain niche gatekeeping, 12 rotating formats, Pillow, GitHub raw CDN, GitHub Actions cloud scheduling, and Windmill.
---

# Cyber Insta Carousel Pipeline (`@404.FEELINGS` / `@cr4ckm4st3r450`)

Automated daily workflow for producing, verifying, hosting, and scheduling three 5-slide cybersecurity Instagram carousels (15 slides total per day) using `scripts/generate_carousel.py` and Git-backed queue state for cloud publishing via GitHub Actions.

## Configuration & Paths

- **Brand Handles**: `@404.FEELINGS` (primary watermark) / `@cr4ckm4st3r450` (Instagram Business Account)
- **Local CDN Repo**: `C:\Users\abc\Desktop\MITHLESH\Insta_Automation\cyber-insta-cdn`
- **Slide Output Directory**: `C:\Users\abc\Desktop\MITHLESH\Insta_Automation\cyber-insta-cdn\insta_slides\YYYY-MM-DD\<slot>\`
- **Public Raw Base URL**: `https://raw.githubusercontent.com/Mithleshrana450/cyber-insta-cdn.git-/main`
  - Slide URL format: `https://raw.githubusercontent.com/Mithleshrana450/cyber-insta-cdn.git-/main/insta_slides/YYYY-MM-DD/<slot>/slide_<1..5>.jpg`
- **Git-Backed State Files (Primary Cloud Source of Truth)**:
  - `C:\Users\abc\Desktop\MITHLESH\Insta_Automation\cyber-insta-cdn\state\scheduled_posts_queue.json`
  - `C:\Users\abc\Desktop\MITHLESH\Insta_Automation\cyber-insta-cdn\state\posted_topics_history.json`
- **Cloud Scheduler & Publisher**:
  - `.github/workflows/publish-carousels.yml` (runs automatically on GitHub Actions even when local PC is shut down)
  - `scripts/publish_carousel.py` (stdlib-only Instagram Graph API publisher)
- **Generator Script**: `C:\Users\abc\.gemini\skills\cyber-insta-carousel\scripts\generate_carousel.py`
- **Playwright Profile**: `C:\Users\abc\Desktop\MITHLESH\Insta_Automation\playwright-profile`
- **Windmill (Optional Local Manual Runner)**: `http://localhost:8000` (REST API at `http://127.0.0.1:8000/api/w/admins/*`, script `f/cyber_insta/post_daily_learning`, cron schedules kept `enabled: false` to prevent double-posting).

---

## 1. Strict Content Niche & Gatekeeper Check (22 Approved Domains Only)

Every carousel topic **MUST** map directly to one of these **22 approved domains**:

1. `Cybersecurity Awareness`
2. `Ethical Hacking & Penetration Testing`
3. `Information Security`
4. `Network Security`
5. `Web Application Security`
6. `Malware Analysis & Research`
7. `Phishing Attacks & Prevention`
8. `Ransomware Awareness`
9. `Social Engineering Attacks`
10. `Digital Forensics`
11. `OSINT`
12. `Linux & Kali Linux`
13. `Python for Cybersecurity`
14. `Bug Bounty & Vulnerability Research`
15. `OWASP Top 10`
16. `Data Privacy & Online Safety`
17. `Password Security & Authentication`
18. `AI-powered Cybersecurity`
19. `Cyber Threat Intelligence`
20. `Security Tools and Techniques`
21. `Career Guidance in Cybersecurity`
22. `Cybersecurity News and Emerging Threats`

### Mandatory Gatekeeper Rules
- **Niche Gatekeeper**: Before drafting any slide, explicitly validate the topic's `domain` against the 22 approved domains above. If the primary subject is unrelated (motivational quotes, lifestyle, entertainment, politics, generic non-security tech), **abort immediately** and pick a valid cybersecurity topic.
- **Factuality & Live Verification**: Never fabricate news, CVEs, breach figures, or statistics. Verify breaking news, CVEs, and advisories via live web/feed checks before generating.
- **Safety & Ethics**: Never promote illegal hacking, credential theft, or unauthorized access. Keep all offensive/pentesting tutorials strictly within authorized lab or educational environments.
- **Deduplication**: Read `state/posted_topics_history.json` (and `f/cyber_insta/posted_topics_history` if Windmill is running) plus active `state/scheduled_posts_queue.json` entries; skip any duplicate `topic_id` or overlapping subject.

---

## 2. Brand Identity & Writing Style

- **Voice**: Ethical Hacker & Security Researcher sharing knowledge, cybersecurity awareness, ethical hacking education, and responsible security research insights (`@404.FEELINGS` / `@cr4ckm4st3r450`).
- **Tone**: Professional, modern, technically accurate, beginner-accessible simple English with exact security terminology, strong attention-grabbing hooks, and concrete practical takeaways.
- **Avoid**: Fluff, filler, exaggerated/misleading claims, or excessive emojis.

---

## 3. 12 Rotating Content Formats & Daily Schedule

Rotate across these **12 formats** and record `content_format` in `state/posted_topics_history.json` so consecutive slots never repeat the immediately preceding format(s):

1. `Cybersecurity awareness tips`
2. `Educational carousel posts`
3. `Interesting cybersecurity facts`
4. `Ethical hacking tutorials` *(authorized lab context only)*
5. `Common hacking myths vs reality`
6. `Cybersecurity news and threat alerts`
7. `Linux and Kali Linux tips`
8. `Security tool introductions`
9. `Beginner-friendly technical explainers`
10. `Cybersecurity quizzes and challenges`
11. `Real-world attack case studies`
12. `Career and learning roadmaps`

### Daily Slots (IST / UTC)
1. **`morning_news`** — **10:00 AM IST** (`30 4 * * *` UTC) — Verified CVEs, threat intelligence, ransomware/phishing alerts, or emerging security news.
2. **`afternoon_tech`** — **2:00 PM IST / 14:00** (`30 8 * * *` UTC) — Linux/Kali CLI tips, security tools, Python security, OWASP/Web/Network mechanics, or lab tutorials.
3. **`evening_career`** — **6:30 PM IST / 18:30** (`0 13 * * *` UTC) — Cybersecurity career roadmaps, study guides, quizzes/challenges, myths vs reality, or awareness principles.

---

## 4. Mandatory Post & Slide Structure (Cheat Sheet / Poster Layout)

### 5-Slide Poster & Card Layout
- **Slide 1 (Cover Poster)**: Top bar with glowing `#00FF9C` bar + `@404.FEELINGS // CYBERSECURITY` + `1/5` pill; center stacked uppercase hero title mixing `#FFFFFF` & `#00FF9C` + glowing `>_` terminal emblem; bottom scope metric, bullet-separated subtopics, solid neon `SWIPE →` badge, and `CURATED BY @CR4CKM4ST3R450`.
- **Slides 2–4 (Structured Command / Concept Cards)**: Monospace breadcrumb (`Topic_Title ///` in `#00E5FF`) + bold section title + `2/5`–`4/5` pill; **4–6 stacked horizontal rounded cards** (`#0D1424` fill, `#00FF9C`/`#1E2D4A` border) each containing a Pillow geometric vector icon badge (`terminal`, `shield`, `lock`, `search`, `globe`, `target`, `database`, `alert`, `key`, `network`), vertical divider, bold `> command / key concept` in `#00FF9C`, and a crisp 1-line explanation in `#CBD5E1` (max 12 words per card description).
- **Slide 5 (Summary / CTA Poster)**: Matching dark poster with a **3-point key takeaway recap** inside compact neon-bordered boxes plus 3 CTA pills (`SAVE FOR LABS`, `SHARE WITH A FRIEND`, and solid `#00FF9C` `FOLLOW @404.FEELINGS`).

### Caption Requirements
- `hook`: `<125` characters (powerful opening hook before Instagram's "...more" fold).
- `paragraphs`: `2` to `4` concise paragraphs covering a structured educational summary, practical takeaways, and a clear CTA (or provide `cta` separately).
- `hashtags`: **8 to 15** topic-specific cybersecurity hashtags (e.g., `#CyberSecurity #EthicalHacking #InfoSec #CyberAwareness #PenetrationTesting #KaliLinux #LinuxSecurity #MalwareAnalysis #NetworkSecurity #BugBounty #OWASP #DigitalForensics #OnlineSafety`).

---

## 5. Visual Design Specification

Run `scripts/generate_carousel.py` (or Pillow compositor following these exact parameters):
- **Canvas & Format**: `1080x1080` px, `RGB` mode, JPEG (`slide_1.jpg`–`slide_5.jpg`, quality 94).
- **Safe Zone (`4:5` / `3:4` Grid Compatibility)**: Keep **all** text, badges, icons, cards, dividers, `@404.FEELINGS` watermark, and `→` swipe cues strictly inside **`x: 135..945`** (`INNER_LEFT=152`, `INNER_RIGHT=928`). Programmatically assert text bounding boxes never cross `x < 135` or `x > 945`.
- **Palette & Canvas Textures**:
  - Background: `#070B14` deep navy/black with subtle PCB circuit-trace lines, solder-pad nodes, soft scanline grid, and ambient glow.
  - Card Surfaces: Elevated `#0D1424` with `#00FF9C` (neon green), `#00E5FF` (cyan), `#3B82F6` (electric blue), and `#1E2D4A` borders.
  - Text: Crisp `#FFFFFF` / `#F8FAFC` headings, `#00FF9C` commands, `#CBD5E1` explanations, and `#94A3B8` metadata.

---

## 6. Commit Slides & State to GitHub, Verify HTTP 200, and Sync Windmill

1. Run `generate_carousel.py` so it writes:
   - `insta_slides/YYYY-MM-DD/<slot>/slide_<1..5>.jpg` (15 JPEGs)
   - `state/scheduled_posts_queue.json` (merging new slots cleanly)
   - `state/posted_topics_history.json` (ensuring valid JSON array exists)
2. Inside `C:\Users\abc\Desktop\MITHLESH\Insta_Automation\cyber-insta-cdn`:
   - Pull latest `origin main` first (`git pull --rebase origin main`) so cloud state updates are never overwritten.
   - Stage `insta_slides/YYYY-MM-DD/`, `state/scheduled_posts_queue.json`, and `state/posted_topics_history.json`.
   - Commit on branch `main` and push to `origin main`.
3. Verify all **15** public raw URLs return **HTTP 200**:
   - `https://raw.githubusercontent.com/Mithleshrana450/cyber-insta-cdn.git-/main/insta_slides/YYYY-MM-DD/<slot>/slide_<1..5>.jpg`
4. **Sync Windmill (if running)**: If `http://127.0.0.1:8000` is reachable and a Windmill token is configured, update `f/cyber_insta/scheduled_posts_queue` and `f/cyber_insta/posted_topics_history` so manual one-click Windmill runs stay in sync. Keep Windmill schedules `enabled: false` so GitHub Actions remains the sole automated scheduler.
