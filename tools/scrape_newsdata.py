"""
NewsData.io Scraper — Fetches Benin-specific news from NewsData.io API.
Requires NEWSDATA_API_KEY in .env. Gracefully skips if not set.
See: architecture/sop_newsdata.md
"""

import sys
import os
import requests
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from utils import build_item, save_json, is_within_24h, now_iso

# Load .env
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "..", ".tmp", "newsdata.json")
API_KEY = os.getenv("NEWSDATA_API_KEY", "")
ENDPOINT = "https://newsdata.io/api/1/news"


def scrape_newsdata() -> list:
    """Fetch Benin news from NewsData.io."""
    if not API_KEY:
        print("[newsdata] WARNING: NEWSDATA_API_KEY not set in .env — skipping")
        save_json([], OUTPUT_FILE)
        return []

    print(f"[newsdata] Fetching Benin news...")

    params = {
        "apikey": API_KEY,
        "q": "benin tourism OR tourisme benin OR benin travel",
        "country": "bj",
        "language": "en,fr",
    }

    try:
        resp = requests.get(ENDPOINT, params=params, timeout=15)
        resp.raise_for_status()
        data = resp.json()
    except requests.RequestException as e:
        print(f"[newsdata] WARNING: API request failed — {e}")
        save_json([], OUTPUT_FILE)
        return []

    if data.get("status") != "success":
        print(f"[newsdata] WARNING: API returned status={data.get('status')}")
        save_json([], OUTPUT_FILE)
        return []

    items = []
    for article in data.get("results", []):
        # Parse published date
        pub_date_str = article.get("pubDate", "")
        try:
            pub_dt = datetime.fromisoformat(pub_date_str.replace("Z", "+00:00"))
        except (ValueError, AttributeError):
            pub_dt = datetime.now(timezone.utc)

        # Filter: only last 24 hours
        if not is_within_24h(pub_dt):
            continue

        url = article.get("link", "")
        if not url:
            continue

        # Detect language
        lang = article.get("language", "en")
        if lang not in ("fr", "en"):
            lang = "en"

        # Creator can be a list
        creator = article.get("creator", None)
        if isinstance(creator, list):
            creator = ", ".join(creator)

        item = build_item(
            source="newsdata",
            source_label="NewsData",
            title=article.get("title", ""),
            url=url,
            description=article.get("description", ""),
            image_url=article.get("image_url", None),
            author=creator,
            published_at=pub_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
            language=lang,
            raw_metadata={
                "source_id": article.get("source_id", ""),
                "country": article.get("country", []),
                "category": article.get("category", []),
            },
        )
        items.append(item)

    print(f"[newsdata] Found {len(items)} articles from last 24h")
    save_json(items, OUTPUT_FILE)
    return items


def main():
    return scrape_newsdata()


if __name__ == "__main__":
    main()
