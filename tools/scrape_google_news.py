"""
Google News RSS Scraper — Fetches Benin tourism articles from Google News.
Supports both French and English feeds.
See: architecture/sop_google_news.md
"""

import sys
import os
import feedparser

sys.path.insert(0, os.path.dirname(__file__))
from utils import build_item, save_json, is_within_24h, parse_rfc2822, now_iso

FEEDS = {
    "google_news_fr": {
        "url": "https://news.google.com/rss/search?q=tourisme+benin+OR+tourism+benin+OR+voyage+benin&hl=fr&gl=BJ&ceid=BJ:fr",
        "label": "Google News (FR)",
        "lang": "fr",
        "output": os.path.join(os.path.dirname(__file__), "..", ".tmp", "google_news_fr.json"),
    },
    "google_news_en": {
        "url": "https://news.google.com/rss/search?q=benin+tourism+OR+benin+travel+OR+benin+hotel+OR+visit+benin&hl=en&gl=US&ceid=US:en",
        "label": "Google News (EN)",
        "lang": "en",
        "output": os.path.join(os.path.dirname(__file__), "..", ".tmp", "google_news_en.json"),
    },
}


def scrape_feed(feed_key: str) -> list:
    """Scrape a single Google News RSS feed."""
    config = FEEDS[feed_key]
    print(f"[{feed_key}] Fetching: {config['url']}")

    feed = feedparser.parse(config["url"])

    if feed.bozo and not feed.entries:
        print(f"[{feed_key}] WARNING: Feed parse error — {feed.bozo_exception}")
        return []

    items = []
    for entry in feed.entries:
        # Parse publish date
        pub_date_str = entry.get("published", "")
        pub_dt = parse_rfc2822(pub_date_str) if pub_date_str else None

        # Filter: only last 24 hours
        if pub_dt and not is_within_24h(pub_dt):
            continue

        published_at = pub_dt.strftime("%Y-%m-%dT%H:%M:%SZ") if pub_dt else now_iso()

        # Extract source from title (Google News appends " - Source Name")
        title = entry.get("title", "")
        author = None
        if " - " in title:
            parts = title.rsplit(" - ", 1)
            title = parts[0]
            author = parts[1] if len(parts) > 1 else None

        item = build_item(
            source=feed_key,
            source_label=config["label"],
            title=title,
            url=entry.get("link", ""),
            description=entry.get("summary", ""),
            image_url=None,  # Google News RSS doesn't include images
            author=author,
            published_at=published_at,
            language=config["lang"],
        )
        items.append(item)

    print(f"[{feed_key}] Found {len(items)} articles from last 24h (of {len(feed.entries)} total)")
    save_json(items, config["output"])
    return items


def main():
    """Run both FR and EN scrapers."""
    all_items = []
    for key in FEEDS:
        try:
            items = scrape_feed(key)
            all_items.extend(items)
        except Exception as e:
            print(f"[{key}] ERROR: {e}")
    print(f"\n[google_news] Total: {len(all_items)} articles scraped")
    return all_items


if __name__ == "__main__":
    main()
