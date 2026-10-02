"""
Bénin Tourisme Scraper — Scrapes the official benintourisme.bj portal.
See: architecture/sop_benin_tourisme.md
"""

import sys
import os
import requests
from bs4 import BeautifulSoup
from datetime import datetime, timezone

sys.path.insert(0, os.path.dirname(__file__))
from utils import build_item, save_json, now_iso

OUTPUT_FILE = os.path.join(os.path.dirname(__file__), "..", ".tmp", "benin_tourisme.json")
BASE_URL = "https://benintourisme.bj"

HEADERS = {
    "User-Agent": "ScrapperBot/1.0 (Welcome to Benin Tourism Dashboard)",
    "Accept-Language": "fr-FR,fr;q=0.9,en;q=0.8",
    "Accept": "text/html,application/xhtml+xml",
}


def scrape_benin_tourisme() -> list:
    """Scrape benintourisme.bj for latest tourism content."""
    print(f"[benin_tourisme] Fetching: {BASE_URL}")
    items = []

    try:
        resp = requests.get(BASE_URL, headers=HEADERS, timeout=15)
        resp.raise_for_status()
    except requests.RequestException as e:
        print(f"[benin_tourisme] WARNING: Could not fetch site — {e}")
        save_json([], OUTPUT_FILE)
        return []

    soup = BeautifulSoup(resp.text, "lxml")

    # Try multiple CSS selectors that tourism sites commonly use
    selectors = [
        "article",
        ".post",
        ".news-item",
        ".card",
        ".blog-post",
        ".actualite",
        ".article-item",
        "[class*='article']",
        "[class*='news']",
        "[class*='post']",
        "[class*='card']",
    ]

    seen_urls = set()
    for selector in selectors:
        elements = soup.select(selector)
        for el in elements:
            # Find the link
            link_el = el.find("a", href=True)
            if not link_el:
                continue
            href = link_el["href"]
            if href.startswith("/"):
                href = BASE_URL + href
            if not href.startswith("http"):
                continue
            if href in seen_urls:
                continue
            seen_urls.add(href)

            # Find title
            title_el = el.find(["h1", "h2", "h3", "h4", "h5"])
            if not title_el:
                title_el = link_el
            title = title_el.get_text(strip=True) if title_el else ""
            if not title or len(title) < 5:
                continue

            # Find description
            desc_el = el.find("p")
            description = desc_el.get_text(strip=True) if desc_el else ""

            # Find image
            img_el = el.find("img", src=True)
            image_url = None
            if img_el:
                img_src = img_el["src"]
                if img_src.startswith("/"):
                    img_src = BASE_URL + img_src
                if img_src.startswith("http"):
                    image_url = img_src

            item = build_item(
                source="benin_tourisme",
                source_label="Bénin Tourisme",
                title=title,
                url=href,
                description=description,
                image_url=image_url,
                author="Bénin Tourisme (Officiel)",
                published_at=now_iso(),  # No reliable date on scraped pages
                language="fr",
            )
            items.append(item)

    # Also scrape direct links from nav/menus for key pages
    for a in soup.find_all("a", href=True):
        href = a["href"]
        text = a.get_text(strip=True)
        if href.startswith("/"):
            href = BASE_URL + href
        if not href.startswith("http") or href in seen_urls:
            continue
        # Only capture links with meaningful text about tourism topics
        tourism_keywords = ["actualit", "news", "événement", "event", "festival",
                           "hôtel", "hotel", "restaurant", "guide", "patrimoine",
                           "heritage", "culture", "découvrir", "discover"]
        if any(kw in text.lower() or kw in href.lower() for kw in tourism_keywords):
            if len(text) > 5:
                seen_urls.add(href)
                item = build_item(
                    source="benin_tourisme",
                    source_label="Bénin Tourisme",
                    title=text,
                    url=href,
                    description="",
                    language="fr",
                    author="Bénin Tourisme (Officiel)",
                )
                items.append(item)

    print(f"[benin_tourisme] Found {len(items)} items")
    save_json(items, OUTPUT_FILE)
    return items


def main():
    return scrape_benin_tourisme()


if __name__ == "__main__":
    main()
