"""
Reddit Scraper — Fetches recent Benin tourism posts from Reddit.
Uses public .json endpoints (no OAuth required).
See: architecture/sop_reddit.md
"""

import sys
import os
import time
import requests
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from utils import build_item, save_json, is_within_24h, now_iso

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "..", ".tmp", "reddit.json")

HEADERS = {
    "User-Agent": "ScrapperrBot/1.0 (Benin Tourism Dashboard by WelcomeToBenin)",
}

# Search queries
SEARCH_QUERIES = [
    "benin tourism",
    "benin travel",
    "visit benin",
    "benin hotel",
    "cotonou",
    "ouidah",
    "porto novo benin",
    "ganvie",
    "abomey",
]


def fetch_reddit_search(query: str) -> list:
    """Fetch Reddit search results for a query."""
    url = "https://www.reddit.com/search.json"
    params = {
        "q": query,
        "sort": "new",
        "t": "day",  # Last 24 hours
        "limit": 25,
        "type": "link",
    }

    try:
        resp = requests.get(url, params=params, headers=HEADERS, timeout=10)
        if resp.status_code == 429:
            print(f"[reddit] Rate limited, waiting 5s...")
            time.sleep(5)
            resp = requests.get(url, params=params, headers=HEADERS, timeout=10)
        resp.raise_for_status()
        data = resp.json()
        return data.get("data", {}).get("children", [])
    except requests.RequestException as e:
        print(f"[reddit] WARNING: Search failed for '{query}' — {e}")
        return []


def scrape_reddit() -> list:
    """Scrape Reddit for Benin tourism posts."""
    print(f"[reddit] Searching across {len(SEARCH_QUERIES)} queries...")

    seen_ids = set()
    items = []

    for query in SEARCH_QUERIES:
        print(f"[reddit] Searching: '{query}'")
        children = fetch_reddit_search(query)

        for child in children:
            post = child.get("data", {})
            post_id = post.get("id", "")

            # Skip duplicates, deleted, removed
            if post_id in seen_ids:
                continue
            seen_ids.add(post_id)

            title = post.get("title", "")
            if not title or title in ("[removed]", "[deleted]"):
                continue

            # Check 24h freshness
            created_utc = post.get("created_utc", 0)
            pub_dt = datetime.fromtimestamp(created_utc, tz=timezone.utc)
            if not is_within_24h(pub_dt):
                continue

            # Build URL
            permalink = post.get("permalink", "")
            url = f"https://www.reddit.com{permalink}" if permalink else ""
            if not url:
                continue

            # Description
            selftext = post.get("selftext", "")
            if selftext in ("[removed]", "[deleted]"):
                selftext = ""

            # Thumbnail
            thumbnail = post.get("thumbnail", "")
            image_url = None
            if thumbnail and thumbnail.startswith("http"):
                image_url = thumbnail

            # Also check for preview images
            if not image_url:
                preview = post.get("preview", {})
                images = preview.get("images", [])
                if images:
                    image_url = images[0].get("source", {}).get("url", "").replace("&amp;", "&")

            item = build_item(
                source="reddit",
                source_label="Reddit",
                title=title,
                url=url,
                description=selftext,
                image_url=image_url,
                author=post.get("author", None),
                published_at=pub_dt.strftime("%Y-%m-%dT%H:%M:%SZ"),
                language="en",
                engagement={
                    "likes": post.get("score", None),
                    "comments": post.get("num_comments", None),
                    "shares": None,
                    "views": None,
                },
                raw_metadata={
                    "subreddit": post.get("subreddit", ""),
                    "upvote_ratio": post.get("upvote_ratio", None),
                },
            )
            items.append(item)

        # Respect rate limit: 1 req/sec
        time.sleep(1)

    print(f"[reddit] Found {len(items)} posts from last 24h")
    save_json(items, OUTPUT_FILE)
    return items


def main():
    return scrape_reddit()


if __name__ == "__main__":
    main()
