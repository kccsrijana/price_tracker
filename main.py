"""
main.py
-------
Entry point for the Books Price Tracker.
Run: python main.py
"""

from scraper import scrape_all, init_db, upsert_book, run_qa, print_qa_report


def main():
    print("=" * 50)
    print("  Books Price Tracker")
    print("=" * 50)

    # 1. Initialize DB
    print("\n[1/3] Initializing database...")
    init_db()
    print("  ✅ Database ready")

    # 2. Scrape
    print("\n[2/3] Scraping books.toscrape.com (5 pages)...")
    total = 0
    for book in scrape_all(max_pages=5):
        upsert_book(book)
        total += 1
    print(f"  ✅ Saved {total} books to database")

    # 3. QA
    print("\n[3/3] Running QA checks...")
    report = run_qa()
    print_qa_report(report)

    if report["failed"] == 0:
        print("  🎉 All checks passed! Data pipeline is healthy.\n")
    else:
        print(f"  ⚠️  {report['failed']} check(s) failed. Review the report above.\n")


if __name__ == "__main__":
    main()
