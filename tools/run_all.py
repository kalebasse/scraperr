"""
Master Runner — Executes all scrapers then aggregates results.
Usage: python tools/run_all.py
"""

import sys
import os
import traceback

sys.path.insert(0, os.path.dirname(__file__))


def run_all():
    """Run all scrapers then aggregate."""
    print("=" * 60)
    print("  SCRAPERR — Welcome to Benin Tourism Dashboard")
    print("  Running all scrapers...")
    print("=" * 60)

    scrapers = [
        ("Google News", "scrape_google_news", "main"),
        ("Bénin Tourisme", "scrape_benin_tourisme", "main"),
        ("Reddit", "scrape_reddit", "main"),
        ("YouTube", "scrape_youtube", "main"),
        ("NewsData", "scrape_newsdata", "main"),
    ]

    results = {}
    for name, module_name, func_name in scrapers:
        print(f"\n{'─' * 40}")
        print(f"  ▸ {name}")
        print(f"{'─' * 40}")
        try:
            module = __import__(module_name)
            func = getattr(module, func_name)
            items = func()
            results[name] = len(items) if items else 0
        except Exception as e:
            print(f"  ✘ ERROR in {name}: {e}")
            traceback.print_exc()
            results[name] = f"ERROR: {e}"

    # Aggregate
    print(f"\n{'─' * 40}")
    print(f"  ▸ Aggregating...")
    print(f"{'─' * 40}")
    try:
        from aggregate import main as agg_main
        feed = agg_main()
    except Exception as e:
        print(f"  ✘ ERROR in Aggregator: {e}")
        traceback.print_exc()

    # Summary
    print(f"\n{'=' * 60}")
    print(f"  RESULTS SUMMARY")
    print(f"{'=' * 60}")
    for name, count in results.items():
        status = f"✔ {count} items" if isinstance(count, int) else f"✘ {count}"
        print(f"  {name:20s} {status}")
    print(f"{'=' * 60}")
    print(f"  Dashboard feed: dashboard_feed.json")
    print(f"{'=' * 60}")


if __name__ == "__main__":
    run_all()
