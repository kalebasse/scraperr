# SOP: Bénin Tourisme Scraper

## Goal
Scrape the official Benin tourism portal (benintourisme.bj) for latest news, events, and tourism content.

## Input
- URL: `https://benintourisme.bj` (headlines/news section)
- Fallback: `https://benin.bj` (government portal)

## Process
1. Fetch page HTML using `requests` with appropriate headers (User-Agent, Accept-Language: fr)
2. Parse with BeautifulSoup (lxml parser)
3. Find article/news elements (likely `.post`, `.article`, `.news-item` or similar)
4. Extract: title, URL, date, image, description
5. Filter: only items from the last 24 hours (if date available)
6. Generate `id` as sha256 of the URL
7. Auto-categorize using keyword matching
8. Output standardized JSON array

## Output
- `.tmp/benin_tourisme.json`

## Edge Cases
- Site may be down or slow → timeout after 10s, return empty array
- Dates may be in French format ("1er octobre 2026") → parse with locale awareness
- No API available → HTML structure may change → log warnings if expected selectors not found
- robots.txt must be checked first

## Rate Limits
- 1 request per run. Be polite — include 2s delay between requests if multiple pages.

## Learnings
- (to be updated after first successful scrape)
