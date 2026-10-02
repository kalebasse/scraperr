# Project Constitution — Scraperr

> Law. Only update when a schema changes, a rule is added, or architecture is modified.
> Planning files (task_plan.md, findings.md, progress.md) are memory.

## Status
Blueprint phase. Schema DEFINED below. Awaiting Blueprint approval before coding begins.

---

## Data Schemas

### Input — Raw Scraped Item (per source)
Each scraper MUST output an array of objects conforming to this shape:

```json
{
  "id": "string (sha256 hash of url)",
  "source": "google_news_fr | google_news_en | benin_tourisme | reddit | youtube | newsdata",
  "source_label": "Google News (FR) | Google News (EN) | Bénin Tourisme | Reddit | YouTube | NewsData",
  "title": "string",
  "description": "string (max 500 chars, truncated)",
  "url": "string (canonical URL to original content)",
  "image_url": "string | null",
  "author": "string | null",
  "published_at": "ISO 8601 datetime string (UTC)",
  "scraped_at": "ISO 8601 datetime string (UTC)",
  "language": "fr | en | other",
  "categories": ["policy", "hotel", "restaurant", "lounge", "bar", "tour_guide", "agency", "festival", "transport", "culture", "general"],
  "engagement": {
    "likes": "number | null",
    "comments": "number | null",
    "shares": "number | null",
    "views": "number | null"
  },
  "raw_metadata": {}
}
```

### Output — Dashboard Feed (`dashboard_feed.json`)
The aggregator produces this file, consumed by the dashboard:

```json
{
  "meta": {
    "generated_at": "ISO 8601 datetime string (UTC)",
    "total_items": "number",
    "sources_scraped": ["string"],
    "new_items_count": "number",
    "dedup_removed_count": "number"
  },
  "items": [
    { /* ... Raw Scraped Item shape ... */ }
  ],
  "saved_items": [
    { /* ... Raw Scraped Item shape, bookmarked by user ... */ }
  ]
}
```

### Category Taxonomy
Items are auto-tagged using keyword matching against title + description:

| Category Key | Keywords (FR + EN) |
|---|---|
| `policy` | politique, loi, règlement, regulation, policy, law, visa, government |
| `hotel` | hôtel, hotel, hébergement, accommodation, lodge, resort |
| `restaurant` | restaurant, gastronomie, cuisine, food, dining |
| `lounge` | lounge, salon, bar lounge |
| `bar` | bar, nightlife, club, vie nocturne |
| `tour_guide` | guide, tour guide, excursion, visite guidée |
| `agency` | agence, agency, tour operator, voyagiste |
| `festival` | festival, fête, événement, event, célébration, vodun |
| `transport` | transport, vol, flight, aéroport, airport, taxi |
| `culture` | culture, musée, museum, patrimoine, heritage, art |
| `general` | (fallback when no keyword matches) |

---

## Behavioral Rules
1. **Deduplication**: Items are deduped by `id` (sha256 of URL). If same URL seen across runs, skip.
2. **Freshness**: Only items from the last 24 hours are shown in the main feed.
3. **Rate Limiting**: Max 1 request/second per source. Respect robots.txt.
4. **Error Handling**: On scraper failure, log error to progress.md, continue with other sources. Dashboard shows partial data rather than crashing.
5. **No Hallucination**: Scrapers output raw data only. No AI-generated summaries or fake content.
6. **Saved Items**: Bookmarked items persist across runs (localStorage now, Supabase later).

## Architectural Invariants
- A.N.T. 3 layers: `architecture/` (SOPs, markdown) → navigation (routing/decisions) → `tools/` (deterministic, atomic, testable Python).
- If logic changes, update the SOP in `architecture/` BEFORE the code.
- Secrets live only in `.env`. Intermediates live only in `.tmp/`.
- Project is "Complete" only when the payload is in its final cloud destination.
- Self-annealing: on tool failure → analyze trace, patch, test, then record the learning in the relevant SOP.
- Dashboard reads ONLY from `dashboard_feed.json`. Never calls APIs directly.

## Maintenance Log
- 2026-10-01: Schema v1 defined. Blueprint phase.
