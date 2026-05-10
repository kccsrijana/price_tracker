# 📚 Books Price Tracker

A production-style data extraction pipeline that scrapes product listings from [books.toscrape.com](https://books.toscrape.com), normalizes the data, stores it in SQLite, and runs automated QA checks.

Built as a portfolio project demonstrating skills relevant to data extraction engineering roles.

---

## Features

- **Scraping** — Paginated scraper using `requests` + `BeautifulSoup`
- **Data Normalization** — Pydantic models validate and clean all scraped data
- **Storage** — SQLite with upsert logic (no duplicates on re-runs)
- **QA Pipeline** — 7 automated checks for data integrity
- **Test Suite** — 15+ unit and integration tests with `pytest`

---

## Project Structure

```
price_tracker/
├── main.py              # Entry point
├── requirements.txt
├── data/
│   └── books.db         # SQLite database (auto-created)
├── scraper/
│   ├── scraper.py       # Scraping logic + pagination
│   ├── models.py        # Pydantic data models
│   ├── database.py      # SQLite read/write layer
│   └── qa.py            # QA checks
└── tests/
    └── test_pipeline.py # Full test suite
```

---

## Quickstart

```bash
# Install dependencies
pip install -r requirements.txt

# Run the full pipeline (scrape → store → QA)
python main.py

# Run the test suite
pytest tests/ -v
```

---

## Sample Output

```
==================================================
  Books Price Tracker
==================================================

[1/3] Initializing database...
  ✅ Database ready

[2/3] Scraping books.toscrape.com (5 pages)...
  Scraping page 1: https://books.toscrape.com/catalogue/page-1.html
    → Found 20 books
  ...
  ✅ Saved 100 books to database

[3/3] Running QA checks...

==================================================
  QA REPORT
==================================================
  Total books in DB : 100
  Checks passed     : 7
  Checks failed     : 0
--------------------------------------------------
  ✅  Minimum record count
  ✅  No missing titles
  ✅  All prices positive
  ✅  Ratings in range 1–5
  ✅  All URLs are HTTPS
  ✅  Prices in expected range (£0–£100)
  ✅  No duplicate URLs
==================================================

  🎉 All checks passed! Data pipeline is healthy.
```

---

## Tech Stack

| Tool | Purpose |
|------|---------|
| `requests` | HTTP requests |
| `beautifulsoup4` | HTML parsing |
| `pydantic` | Data validation & normalization |
| `sqlite3` | Local storage (stdlib) |
| `pytest` | Testing |
