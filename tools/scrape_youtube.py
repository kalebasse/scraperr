"""
YouTube Scraper — Fetches recent Benin tourism videos via YouTube Data API v3.
Requires YOUTUBE_API_KEY in .env. Gracefully skips if not set.
See: architecture/sop_youtube.md
"""

import sys
import os
import requests
from datetime import datetime, timezone, timedelta

sys.path.insert(0, os.path.dirname(__file__))
from utils import build_item, save_json, now_iso

# Load .env
from dotenv import load_dotenv
load_dotenv(os.path.join(os.path.dirname(__file__), "..", ".env"))

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "..", ".tmp", "youtube.json")
API_KEY = os.getenv("YOUTUBE_API_KEY", "")
SEARCH_ENDPOINT = "https://www.googleapis.com/youtube/v3/search"

QUERIES = [
    "benin tourism",
    "tourisme benin",
    "visit benin",
    "benin travel vlog",
    "cotonou benin",
]


def scrape_youtube() -> list:
    """Fetch recent YouTube videos about Benin tourism."""
    if not API_KEY:
        print("[youtube] WARNING: YOUTUBE_API_KEY not set in .env — skipping")
        save_json([], OUTPUT_FILE)
        return []

    # 24h ago in ISO format
    published_after = (datetime.now(timezone.utc) - timedelta(hours=24)).strftime("%Y-%m-%dT%H:%M:%SZ")

    seen_ids = set()
    items = []

    for query in QUERIES:
        print(f"[youtube] Searching: '{query}'")
        params = {
            "key": API_KEY,
            "q": query,
            "type": "video",
            "order": "date",
            "publishedAfter": published_after,
            "maxResults": 10,
            "part": "snippet",
            "relevanceLanguage": "en",
        }

        try:
            resp = requests.get(SEARCH_ENDPOINT, params=params, timeout=10)
            if resp.status_code == 403:
                print(f"[youtube] WARNING: API quota exceeded or key invalid")
                break
            resp.raise_for_status()
            data = resp.json()
        except requests.RequestException as e:
            print(f"[youtube] WARNING: Search failed for '{query}' — {e}")
            continue

        for entry in data.get("items", []):
            video_id = entry.get("id", {}).get("videoId", "")
            if not video_id or video_id in seen_ids:
                continue
            seen_ids.add(video_id)

            snippet = entry.get("snippet", {})
            url = f"https://www.youtube.com/watch?v={video_id}"

            # Best thumbnail
            thumbs = snippet.get("thumbnails", {})
            image_url = (
                thumbs.get("high", {}).get("url")
                or thumbs.get("medium", {}).get("url")
                or thumbs.get("default", {}).get("url")
            )

            published_at = snippet.get("publishedAt", now_iso())

            item = build_item(
                source="youtube",
                source_label="YouTube",
                title=snippet.get("title", ""),
                url=url,
                description=snippet.get("description", ""),
                image_url=image_url,
                author=snippet.get("channelTitle", None),
                published_at=published_at,
                language="en",
                raw_metadata={
                    "channel_id": snippet.get("channelId", ""),
                    "video_id": video_id,
                },
            )
            items.append(item)

    print(f"[youtube] Found {len(items)} videos from last 24h")
    save_json(items, OUTPUT_FILE)
    return items


def main():
    return scrape_youtube()


if __name__ == "__main__":
    main()
