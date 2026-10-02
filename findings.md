# Findings — Scraperr

Research, discoveries, constraints. Updated 2026-10-01.

## Environment
- Working dir: /Volumes/TRANSE_SD02/1.PROJECTS/Site_Web/Scraperr
- Target: Benin Republic Tourism Intelligence Dashboard
- Stack: HTML/CSS/JS dashboard + Python scraping tools
- Future persistence: Supabase (deferred — Phase 2+)

---

## Research: Data Sources for Benin Tourism

### Tier 1 — Reliable & Free (No API key or free tier)
| Source | Method | Notes |
|---|---|---|
| **Google News RSS** | RSS/XML feed | `https://news.google.com/rss/search?q=tourisme+benin&hl=fr&gl=BJ&ceid=BJ:fr` — free, no auth, XML parse with BeautifulSoup |
| **benintourisme.bj** | Web scrape (BeautifulSoup/Playwright) | Official Benin tourism portal. Has news/headlines section. No public API. |
| **benin.bj** | Web scrape | Government portal with tourism news |
| **Google News RSS (EN)** | RSS/XML feed | `q=benin+tourism&hl=en&gl=US&ceid=US:en` for English-language coverage |

### Tier 2 — APIs (Free tier available, key required)
| Source | Method | Notes |
|---|---|---|
| **NewsData.io** | REST API | Filter `country=bj`, free tier: 200 req/day, 10 articles/req. Good for Benin-specific news. |
| **Reddit** | Reddit JSON (append `.json` to any URL) | Search `r/travel`, `r/africa`, `r/benin` for "benin tourism". No OAuth needed for public read. |
| **YouTube Data API v3** | REST API | Search `benin tourism` — free 10,000 units/day. Key required. |

### Tier 3 — Social Media (Complex, requires paid APIs or workarounds)
| Source | Constraint | Recommended Approach |
|---|---|---|
| **Facebook** | No public scraping API since 2018. Graph API requires app review. | Use Google News to catch FB-shared articles. Or Apify Facebook Scraper (paid). |
| **Instagram** | No public API for search. Aggressive anti-bot. | Apify Instagram Scraper (paid) or skip for MVP. |
| **TikTok** | No public search API. | Apify TikTok Scraper (paid) or skip for MVP. |
| **X (Twitter)** | API is paid ($100/mo minimum). | Use Nitter mirrors or skip for MVP. |
| **Forbes** | No API. Articles indexed by Google News. | Google News RSS will capture Forbes articles about Benin tourism. |

### Tier 4 — Statistical/Economic Data
| Source | Method | Notes |
|---|---|---|
| **World Bank API** | REST API, free | Tourism receipts, international arrivals for Benin |
| **Africa API** | REST API, free | Tourism statistics for Benin |
| **Benin Open Data Portal** | Web/API | `benin.opendataforafrica.org` |

---

## Constraints

### Technical
- Social media platforms (FB, IG, TikTok, X) are hostile to scraping. MVP should focus on Tier 1 + Tier 2 sources.
- Google News RSS is the single best aggregator — it catches articles from Forbes, government sources, and shared social media links.
- Reddit `.json` endpoint is free and reliable for public subreddit data.
- YouTube Data API has a 10k unit/day quota — sufficient for daily scraping.

### Legal
- Must respect robots.txt for all scraped sites.
- NewsAPI free tier is dev-only (not for production). NewsData.io is more permissive.
- Google News RSS is public and free to consume.
- Reddit public data is accessible without OAuth.

### Design
- Dashboard must be: dark mode, glassmorphism, gorgeous, interactive.
- CSS: `backdrop-filter: blur()`, semi-transparent cards, smooth gradients, micro-animations.
- Typography: Google Fonts (Inter or Outfit).
- Mobile-responsive.

---

## Key URLs
- benintourisme.bj — Official tourism portal
- benin.bj — Government portal
- tourismebenin.com — Tourism resource
- news.google.com/rss/search?q=tourisme+benin — Google News RSS
- newsdata.io — News API
