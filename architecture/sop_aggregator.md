# SOP: Aggregator

## Goal
Merge all scraped `.tmp/*.json` files into a single `dashboard_feed.json` for the dashboard.

## Input
- All JSON files in `.tmp/`: google_news_fr.json, google_news_en.json, benin_tourisme.json, reddit.json, youtube.json, newsdata.json

## Process
1. Read all `.tmp/*.json` files
2. Merge all items into a single list
3. Deduplicate:
   - Primary: by `id` (sha256 of URL)
   - Secondary: by title similarity (>90% match via simple normalization)
4. Sort by `published_at` (newest first)
5. Count stats: total items, new items (not in previous run), deduped count
6. Load previous saved_items from existing `dashboard_feed.json` (if exists)
7. Build output JSON per CLAUDE.md schema (meta + items + saved_items)
8. Write to `dashboard_feed.json` in project root

## Output
- `dashboard_feed.json` (project root — consumed by dashboard)

## Edge Cases
- If a `.tmp/*.json` file is missing or corrupted → skip it, log warning
- If no items found across all sources → output empty items array with meta
- Previous `dashboard_feed.json` may not exist on first run → initialize saved_items as empty
- Title dedup: normalize by lowercasing, removing punctuation, trimming whitespace

## Dedup Logic
```
normalized = title.lower().strip().replace(punctuation, "")
if normalized already seen → skip
```
