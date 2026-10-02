"""
Shared utilities for Scraperr tools.
Provides: hashing, categorization, datetime helpers, JSON I/O.
"""

import hashlib
import json
import os
import re
from datetime import datetime, timezone, timedelta

# ---------------------------------------------------------------------------
# Category taxonomy (from CLAUDE.md)
# ---------------------------------------------------------------------------
CATEGORY_KEYWORDS = {
    "policy": [
        "politique", "loi", "règlement", "regulation", "policy", "law", "visa",
        "government", "gouvernement", "ministère", "ministry", "décret", "decree",
        "réforme", "reform", "législation", "legislation"
    ],
    "hotel": [
        "hôtel", "hotel", "hébergement", "accommodation", "lodge", "resort",
        "auberge", "guesthouse", "airbnb", "chambre", "room", "suite"
    ],
    "restaurant": [
        "restaurant", "gastronomie", "cuisine", "food", "dining", "chef",
        "plat", "dish", "menu", "repas", "meal", "saveur", "flavor"
    ],
    "lounge": [
        "lounge", "salon", "bar lounge", "rooftop", "terrace", "terrasse"
    ],
    "bar": [
        "bar", "nightlife", "club", "vie nocturne", "cocktail", "pub",
        "boîte de nuit", "nightclub"
    ],
    "tour_guide": [
        "guide", "tour guide", "excursion", "visite guidée", "guided tour",
        "safari", "randonnée", "hiking", "trek"
    ],
    "agency": [
        "agence", "agency", "tour operator", "voyagiste", "travel agency",
        "agence de voyage", "opérateur", "operator"
    ],
    "festival": [
        "festival", "fête", "événement", "event", "célébration", "vodun",
        "vaudou", "voodoo", "carnaval", "carnival", "masque", "mask",
        "cérémonie", "ceremony", "tradition"
    ],
    "transport": [
        "transport", "vol", "flight", "aéroport", "airport", "taxi",
        "bus", "train", "route", "road", "compagnie aérienne", "airline"
    ],
    "culture": [
        "culture", "musée", "museum", "patrimoine", "heritage", "art",
        "histoire", "history", "monument", "palais", "palace", "abomey",
        "ouidah", "ganvié", "temple", "sculpture"
    ],
}


def generate_id(url: str) -> str:
    """Generate a deterministic ID from a URL using SHA-256."""
    return hashlib.sha256(url.strip().encode("utf-8")).hexdigest()[:16]


def categorize(title: str, description: str = "") -> list:
    """Auto-categorize an item based on keyword matching in title + description."""
    text = f"{title} {description}".lower()
    categories = []
    for cat, keywords in CATEGORY_KEYWORDS.items():
        for kw in keywords:
            if kw.lower() in text:
                categories.append(cat)
                break
    if not categories:
        categories = ["general"]
    return categories


def is_within_24h(dt: datetime) -> bool:
    """Check if a datetime is within the last 24 hours."""
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=timezone.utc)
    now = datetime.now(timezone.utc)
    return (now - dt) < timedelta(hours=24)


def now_iso() -> str:
    """Return current UTC time as ISO 8601 string."""
    return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%SZ")


def parse_rfc2822(date_str: str) -> datetime:
    """Parse RFC 2822 date (e.g., from RSS feeds)."""
    from email.utils import parsedate_to_datetime
    try:
        return parsedate_to_datetime(date_str)
    except Exception:
        return datetime.now(timezone.utc)


def save_json(data: list, filepath: str) -> None:
    """Save a list of items to a JSON file."""
    os.makedirs(os.path.dirname(filepath), exist_ok=True)
    with open(filepath, "w", encoding="utf-8") as f:
        json.dump(data, f, ensure_ascii=False, indent=2)


def load_json(filepath: str) -> list:
    """Load a JSON file. Returns empty list if file doesn't exist or is corrupted."""
    try:
        with open(filepath, "r", encoding="utf-8") as f:
            return json.load(f)
    except (FileNotFoundError, json.JSONDecodeError):
        return []


def build_item(
    source: str,
    source_label: str,
    title: str,
    url: str,
    description: str = "",
    image_url: str = None,
    author: str = None,
    published_at: str = None,
    language: str = "en",
    engagement: dict = None,
    raw_metadata: dict = None,
) -> dict:
    """Build a standardized scraped item dict per CLAUDE.md schema."""
    if published_at is None:
        published_at = now_iso()
    return {
        "id": generate_id(url),
        "source": source,
        "source_label": source_label,
        "title": title.strip() if title else "",
        "description": (description or "").strip()[:500],
        "url": url.strip(),
        "image_url": image_url,
        "author": author,
        "published_at": published_at,
        "scraped_at": now_iso(),
        "language": language,
        "categories": categorize(title, description),
        "engagement": engagement or {
            "likes": None,
            "comments": None,
            "shares": None,
            "views": None,
        },
        "raw_metadata": raw_metadata or {},
    }
