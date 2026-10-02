# SOP: Reddit Scraper

## Goal
Fetch recent Reddit posts about Benin tourism from relevant subreddits.

## Input
- Subreddits: `r/travel`, `r/africa`, `r/benin`, `r/solotravel`, `r/TravelNoPics`
- Search URL pattern: `https://www.reddit.com/search.json?q=benin+tourism+OR+benin+travel+OR+benin+hotel&sort=new&t=day&limit=25`
- Alternative per-subreddit: `https://www.reddit.com/r/{subreddit}/search.json?q=benin&restrict_sr=1&sort=new&t=day&limit=25`

## Process
1. Fetch JSON from Reddit search endpoint (append `.json` to any Reddit URL)
2. Set User-Agent header to a descriptive string (Reddit requires this)
3. Parse response → `data.children[].data` contains posts
4. Extract: title, selftext (or empty), permalink, created_utc, author, score, num_comments, thumbnail
5. Filter: only posts from the last 24 hours (compare `created_utc` to now)
6. Generate `id` as sha256 of full permalink URL
7. Auto-categorize using keyword matching
8. Map engagement: likes=score, comments=num_comments
9. Output standardized JSON array

## Output
- `.tmp/reddit.json`

## Edge Cases
- Reddit may rate-limit → respect 1 req/sec, User-Agent required
- Some posts are removed/deleted → skip if `[removed]` or `[deleted]`
- Cross-posts may duplicate → dedup by URL
- Thumbnail may be "self", "default", "nsfw" → set image_url to null for these

## Rate Limits
- Max 1 request per second. Reddit API requires User-Agent header.
- No OAuth needed for public search.json endpoints.
