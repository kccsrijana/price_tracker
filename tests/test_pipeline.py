"""
tests/test_pipeline.py
----------------------
Unit + integration tests for the price tracker pipeline.
Run: pytest tests/ -v
"""

import pytest
import tempfile
from pathlib import Path
from datetime import datetime

from scraper.models import Book
from scraper.database import init_db, upsert_book, fetch_all_books, count_books
from scraper.qa import run_qa


# ── Fixtures ─────────────────────────────────────────────────────────────────

@pytest.fixture
def tmp_db(tmp_path):
    """A fresh temporary SQLite database for each test."""
    db = tmp_path / "test.db"
    init_db(db)
    return db


def make_book(**kwargs) -> Book:
    defaults = dict(
        title="Test Book",
        price=9.99,
        rating=4,
        in_stock=True,
        url="https://books.toscrape.com/catalogue/test-book_1/index.html",
        scraped_at=datetime.utcnow(),
    )
    defaults.update(kwargs)
    return Book(**defaults)


# ── Model validation tests ────────────────────────────────────────────────────

class TestBookModel:
    def test_valid_book_passes(self):
        book = make_book()
        assert book.title == "Test Book"
        assert book.price == 9.99

    def test_price_rounded_to_2_decimals(self):
        book = make_book(price=9.999)
        assert book.price == 10.0

    def test_empty_title_raises(self):
        with pytest.raises(Exception):
            make_book(title="")

    def test_zero_price_raises(self):
        with pytest.raises(Exception):
            make_book(price=0)

    def test_negative_price_raises(self):
        with pytest.raises(Exception):
            make_book(price=-5.0)

    def test_invalid_rating_raises(self):
        with pytest.raises(Exception):
            make_book(rating=6)

    def test_zero_rating_raises(self):
        with pytest.raises(Exception):
            make_book(rating=0)

    def test_scraped_at_auto_set(self):
        book = make_book()
        assert isinstance(book.scraped_at, datetime)


# ── Database tests ────────────────────────────────────────────────────────────

class TestDatabase:
    def test_insert_and_retrieve(self, tmp_db):
        book = make_book()
        upsert_book(book, tmp_db)
        books = fetch_all_books(tmp_db)
        assert len(books) == 1
        assert books[0]["title"] == "Test Book"

    def test_upsert_updates_existing(self, tmp_db):
        book = make_book(price=9.99)
        upsert_book(book, tmp_db)
        updated = make_book(price=14.99)  # same URL, new price
        upsert_book(updated, tmp_db)
        books = fetch_all_books(tmp_db)
        assert len(books) == 1
        assert books[0]["price"] == 14.99

    def test_count_books(self, tmp_db):
        for i in range(3):
            book = make_book(
                title=f"Book {i}",
                url=f"https://books.toscrape.com/catalogue/book-{i}/index.html"
            )
            upsert_book(book, tmp_db)
        assert count_books(tmp_db) == 3

    def test_books_sorted_by_price(self, tmp_db):
        for price, i in [(20.0, 1), (5.0, 2), (12.0, 3)]:
            upsert_book(make_book(
                title=f"Book {i}",
                price=price,
                url=f"https://books.toscrape.com/catalogue/book-{i}/index.html"
            ), tmp_db)
        books = fetch_all_books(tmp_db)
        prices = [b["price"] for b in books]
        assert prices == sorted(prices)


# ── QA tests ─────────────────────────────────────────────────────────────────

class TestQA:
    def _populate(self, tmp_db, n=15):
        for i in range(n):
            upsert_book(make_book(
                title=f"Book {i}",
                price=round(5.0 + i * 1.5, 2),
                url=f"https://books.toscrape.com/catalogue/book-{i}/index.html"
            ), tmp_db)

    def test_all_checks_pass_with_good_data(self, tmp_db):
        self._populate(tmp_db)
        report = run_qa(db_path=tmp_db)
        assert report["failed"] == 0

    def test_fails_with_too_few_records(self, tmp_db):
        upsert_book(make_book(), tmp_db)  # only 1 book
        report = run_qa(db_path=tmp_db)
        failed = [c for c in report["checks"] if c["status"] == "FAIL"]
        names = [c["name"] for c in failed]
        assert "Minimum record count" in names

    def test_report_structure(self, tmp_db):
        self._populate(tmp_db)
        report = run_qa(db_path=tmp_db)
        assert "total_books" in report
        assert "checks" in report
        assert "passed" in report
        assert "failed" in report
