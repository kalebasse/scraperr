# SOP: Google News RSS Scraper

## Goal
Fetch the latest Benin tourism articles from Google News via RSS feed (both FR and EN).

## Input
- RSS Feed URL (FR): `https://news.google.com/rss/search?q=tourisme+benin+OR+tourism+benin&hl=fr&gl=BJ&ceid=BJ:fr`
- RSS Feed URL (EN): `https://news.google.com/rss/search?q=benin+tourism+OR+benin+travel+OR+benin+hotel&hl=en&gl=US&ceid=US:en`

## Process
1. Fetch RSS XML using `feedparser`
2. Parse each `<item>` entry → extract title, link, pubDate, source, description
3. Filter: only items from the last 24 hours
4. Generate `id` as sha256 of the URL
5. Auto-categorize using keyword matching against title + description
6. Output standardized JSON array per CLAUDE.md schema

## Output
- `.tmp/google_news_fr.json` or `.tmp/google_news_en.json`

## Edge Cases
- Google News URLs are encoded redirects → store the Google redirect URL (resolving is rate-limited)
- RSS may return empty if no recent articles → output empty array, do not error
- Some entries lack description → set to empty string
- pubDate format: RFC 2822 (e.g., "Thu, 01 Oct 2026 10:00:00 GMT")

## Rate Limits
- Max 1 request per feed per run. No pagination needed (RSS returns ~100 items max).
