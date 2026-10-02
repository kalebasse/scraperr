# Task Plan — Scraperr

Status: **PHASE 1 (Blueprint) — Discovery complete. Blueprint PENDING APPROVAL.**

---

## Discovery Answers

### 🎯 North Star
Build a gorgeous, interactive dashboard that automatically collects and displays the latest 24-hour tourism content about the Republic of Benin from multiple sources — covering policies, regulations, hotels, restaurants, lounges, bars, tour guides, agencies, festivals, and everything related to promoting, visiting, and staying in Benin.

### 🔗 Integrations
- Web scraping (Google News RSS, government sites, tourism portals)
- Google Sheets / Google Drive (export/save capability)
- Notion (future integration)
- Slack (notifications)
- Email (SMTP/SendGrid for alerts)
- Supabase (future — persistent database)
- Reddit, YouTube (via APIs)

### 📦 Source of Truth
- **Now:** The scraped data feeds the dashboard directly (JSON files in `.tmp/`)
- **Later:** Supabase database connected to the website

### 📤 Delivery Payload
- Beautiful interactive web dashboard (primary)
- Runs every 24 hours
- Only shows new content (dedup across runs)
- Ability to save/bookmark findings

### ⚖️ Behavioral Rules
- Deduplicate data across runs
- Respect robots.txt and rate limits
- Run headlessly (no browser UI required for scraping)
- Handle pagination automatically
- Design must be gorgeous, interactive, premium

---

## Phases

- [x] Protocol 0: Initialize project memory (files created)
- [ ] **B — Blueprint** ← WE ARE HERE
  - [x] Discovery Questions answered (5)
  - [ ] JSON Data Schema defined in CLAUDE.md (Input / Output)
  - [x] Research: sources, APIs, constraints reviewed (see findings.md)
  - [ ] Blueprint approved by user
- [ ] L — Link: verify APIs and .env credentials, minimal handshake scripts in tools/
- [ ] A — Architect: SOPs in architecture/, deterministic tools in tools/
- [ ] S — Stylize: dashboard UI, payload formatting
- [ ] T — Trigger: 24h cron, cloud deploy, maintenance log

---

## Blueprint (MVP Scope)

### Scraping Engine (Python, in `tools/`)
Build atomic, testable scrapers for these sources:

| # | Source | Tool File | Method |
|---|---|---|---|
| 1 | Google News (FR) | `scrape_google_news_fr.py` | RSS XML parse |
| 2 | Google News (EN) | `scrape_google_news_en.py` | RSS XML parse |
| 3 | benintourisme.bj | `scrape_benin_tourisme.py` | BeautifulSoup HTML |
| 4 | Reddit | `scrape_reddit.py` | Public JSON endpoint |
| 5 | YouTube | `scrape_youtube.py` | YouTube Data API v3 |
| 6 | NewsData.io | `scrape_newsdata.py` | REST API |

Each scraper outputs a **standardized JSON** to `.tmp/` following the schema in CLAUDE.md.

### Aggregator (Python, in `tools/`)
- `aggregate.py` — Merges all `.tmp/*.json` into a single `dashboard_feed.json`
- Deduplicates by URL + title similarity
- Sorts by publish date (newest first)
- Tags categories: policy, hotel, restaurant, festival, etc.

### Dashboard (HTML/CSS/JS)
- Single-page app: `index.html`, `index.css`, `app.js`
- Dark mode, glassmorphism, Google Fonts (Inter)
- Source filters (sidebar)
- Category filters (tags)
- Search bar
- Save/bookmark functionality (localStorage → Supabase later)
- Responsive (mobile + desktop)
- Card-based layout with hover animations
- Auto-refreshes from `dashboard_feed.json`

### Deferred (Phase 2+)
- Supabase persistence
- Slack/Email notifications
- Notion sync
- Social media (FB, IG, TikTok, X) — requires paid APIs
- Google Sheets export

---

## Gate
No scripts in `tools/` until: ~~Discovery answered~~ ✅ + schema defined in CLAUDE.md ✅ + Blueprint approved here ❌ PENDING.
