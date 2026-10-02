# SOP: NewsData.io Scraper

## Goal
Fetch Benin-specific news articles from NewsData.io API.

## Input
- API Key: from `.env` (`NEWSDATA_API_KEY`)
- Endpoint: `https://newsdata.io/api/1/news`
- Params: `apikey={key}`, `q=benin tourism OR tourisme benin`, `country=bj`, `language=en,fr`

## Process
1. Load API key from `.env`
2. If no API key → skip gracefully, return empty array, log warning
3. Build request with params
4. Parse response → `results[]` contains title, link, description, pubDate, image_url, source_id, creator
5. Filter: only items from the last 24 hours
6. Generate `id` as sha256 of article link
7. Auto-categorize using keyword matching
8. Output standardized JSON array

## Output
- `.tmp/newsdata.json`

## Edge Cases
- No API key → return empty array, log "NEWSDATA_API_KEY not set"
- Free tier: 200 req/day, 10 articles/req → sufficient for daily scrape
- Some articles lack image → set image_url to null
- API may return duplicates of Google News results → dedup handled by aggregator

## Rate Limits
- 200 requests/day on free tier. 1 request per run.
