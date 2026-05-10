"""
qa.py
-----
Quality assurance checks for scraped data.
Catches missing data, corrupt values, and regressions.
"""

from .database import fetch_all_books


def run_qa(db_path=None) -> dict:
    """
    Run all QA checks against the stored books.
    Returns a report dict with pass/fail status per check.
    """
    kwargs = {"db_path": db_path} if db_path else {}
    books = fetch_all_books(**kwargs)

    report = {
        "total_books": len(books),
        "checks": [],
        "passed": 0,
        "failed": 0,
    }

    def check(name: str, condition: bool, detail: str = ""):
        status = "PASS" if condition else "FAIL"
        report["checks"].append({"name": name, "status": status, "detail": detail})
        if condition:
            report["passed"] += 1
        else:
            report["failed"] += 1

    # 1. At least some books exist
    check(
        "Minimum record count",
        len(books) >= 10,
        f"Found {len(books)} books (need ≥ 10)"
    )

    # 2. No missing titles
    missing_titles = [b for b in books if not b.get("title")]
    check(
        "No missing titles",
        len(missing_titles) == 0,
        f"{len(missing_titles)} books with empty titles"
    )

    # 3. All prices are positive
    bad_prices = [b for b in books if b.get("price", 0) <= 0]
    check(
        "All prices positive",
        len(bad_prices) == 0,
        f"{len(bad_prices)} books with invalid prices"
    )

    # 4. Ratings are in range 1–5
    bad_ratings = [b for b in books if b.get("rating") not in range(1, 6)]
    check(
        "Ratings in range 1–5",
        len(bad_ratings) == 0,
        f"{len(bad_ratings)} books with out-of-range ratings"
    )

    # 5. All URLs start with https
    bad_urls = [b for b in books if not b.get("url", "").startswith("https")]
    check(
        "All URLs are HTTPS",
        len(bad_urls) == 0,
        f"{len(bad_urls)} books with invalid URLs"
    )

    # 6. Price range sanity (£0–£100 for this site)
    out_of_range = [b for b in books if not (0 < b.get("price", 0) <= 100)]
    check(
        "Prices in expected range (£0–£100)",
        len(out_of_range) == 0,
        f"{len(out_of_range)} books outside expected price range"
    )

    # 7. No duplicate URLs
    urls = [b["url"] for b in books]
    check(
        "No duplicate URLs",
        len(urls) == len(set(urls)),
        f"{len(urls) - len(set(urls))} duplicate URLs found"
    )

    return report


def print_qa_report(report: dict):
    print("\n" + "=" * 50)
    print("  QA REPORT")
    print("=" * 50)
    print(f"  Total books in DB : {report['total_books']}")
    print(f"  Checks passed     : {report['passed']}")
    print(f"  Checks failed     : {report['failed']}")
    print("-" * 50)
    for c in report["checks"]:
        icon = "✅" if c["status"] == "PASS" else "❌"
        print(f"  {icon}  {c['name']}")
        if c["detail"]:
            print(f"       → {c['detail']}")
    print("=" * 50 + "\n")
