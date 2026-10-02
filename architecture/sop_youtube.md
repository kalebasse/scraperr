# SOP: YouTube Scraper

## Goal
Fetch recent YouTube videos about Benin tourism using the YouTube Data API v3.

## Input
- API Key: from `.env` (`YOUTUBE_API_KEY`)
- Search endpoint: `https://www.googleapis.com/youtube/v3/search`
- Params: `q=benin+tourism|tourisme+benin`, `type=video`, `order=date`, `publishedAfter={24h ago ISO}`, `maxResults=25`, `part=snippet`

## Process
1. Load API key from `.env`
2. If no API key → skip gracefully, return empty array, log warning
3. Build search request with params
4. Parse response → `items[].snippet` contains title, description, publishedAt, thumbnails, channelTitle
5. Build video URL from `items[].id.videoId` → `https://youtube.com/watch?v={videoId}`
6. Generate `id` as sha256 of video URL
7. Auto-categorize using keyword matching
8. Map engagement: views/likes/comments not available from search endpoint (would need extra API call — skip for MVP)
9. Output standardized JSON array

## Output
- `.tmp/youtube.json`

## Edge Cases
- No API key → return empty array, log "YOUTUBE_API_KEY not set"
- API quota exceeded → return empty, log warning
- Some videos may be region-locked → include anyway (dashboard shows metadata)

## Rate Limits
- 100 units per search request. Daily quota: 10,000 units. One search per run = 100 units.
