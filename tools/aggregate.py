"""
Aggregator — Merges all .tmp/*.json scraper outputs into dashboard_feed.json.
Handles deduplication, sorting, and metadata generation.
See: architecture/sop_aggregator.md
"""

import sys
import os
import json
import re
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from utils import load_json, now_iso

TMP_DIR = os.path.join(os.path.dirname(__file__), "..", ".tmp")
OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "..", "dashboard_feed.json")

# Expected source files
SOURCE_FILES = [
    "google_news_fr.json",
    "google_news_en.json",
    "benin_tourisme.json",
    "reddit.json",
    "youtube.json",
    "newsdata.json",
]


def normalize_title(title: str) -> str:
    """Normalize a title for dedup comparison."""
    text = title.lower().strip()
    text = re.sub(r"[^\w\s]", "", text)  # Remove punctuation
    text = re.sub(r"\s+", " ", text)     # Collapse whitespace
    return text


def deduplicate(items: list) -> tuple:
    """Deduplicate items by ID and normalized title. Returns (unique_items, removed_count)."""
    seen_ids = set()
    seen_titles = set()
    unique = []
    removed = 0

    for item in items:
        item_id = item.get("id", "")
        norm_title = normalize_title(item.get("title", ""))

        # Skip if same ID or very similar title
        if item_id in seen_ids:
            removed += 1
            continue
        if norm_title and norm_title in seen_titles:
            removed += 1
            continue

        seen_ids.add(item_id)
        if norm_title:
            seen_titles.add(norm_title)
        unique.append(item)

    return unique, removed


def aggregate() -> dict:
    """Merge all scraper outputs into a single dashboard feed."""
    print("[aggregator] Merging all sources...")

    # Load all source files
    all_items = []
    sources_scraped = []

    for filename in SOURCE_FILES:
        filepath = os.path.join(TMP_DIR, filename)
        items = load_json(filepath)
        if items:
            source_name = filename.replace(".json", "")
            sources_scraped.append(source_name)
            print(f"  [{source_name}] {len(items)} items")
        all_items.extend(items)

    print(f"[aggregator] Total raw items: {len(all_items)}")

    # Deduplicate
    unique_items, dedup_count = deduplicate(all_items)
    print(f"[aggregator] After dedup: {len(unique_items)} items ({dedup_count} removed)")

    # Sort by published_at (newest first)
    unique_items.sort(
        key=lambda x: x.get("published_at", ""),
        reverse=True,
    )

    # Load previous saved items
    saved_items = []
    if os.path.exists(OUTPUT_FILE):
        try:
            with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
                prev = json.load(f)
                saved_items = prev.get("saved_items", [])
        except (json.JSONDecodeError, KeyError):
            saved_items = []

    # Determine new items (items not in previous run)
    prev_ids = set()
    if os.path.exists(OUTPUT_FILE):
        try:
            with open(OUTPUT_FILE, "r", encoding="utf-8") as f:
                prev = json.load(f)
                prev_ids = {item["id"] for item in prev.get("items", [])}
        except (json.JSONDecodeError, KeyError):
            prev_ids = set()

    new_count = sum(1 for item in unique_items if item["id"] not in prev_ids)

    # Mark new items
    for item in unique_items:
        item["is_new"] = item["id"] not in prev_ids

    # Build output
    feed = {
        "meta": {
            "generated_at": now_iso(),
            "total_items": len(unique_items),
            "sources_scraped": sources_scraped,
            "new_items_count": new_count,
            "dedup_removed_count": dedup_count,
        },
        "items": unique_items,
        "saved_items": saved_items,
    }

    # Write output
    with open(OUTPUT_FILE, "w", encoding="utf-8") as f:
        json.dump(feed, f, ensure_ascii=False, indent=2)

    print(f"[aggregator] Dashboard feed written: {OUTPUT_FILE}")
    print(f"  Total: {len(unique_items)} | New: {new_count} | Saved: {len(saved_items)}")
    return feed


def main():
    return aggregate()


if __name__ == "__main__":
    main()
