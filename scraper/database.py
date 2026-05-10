"""
database.py
-----------
Handles SQLite storage for scraped Book records.
"""

import sqlite3
from pathlib import Path
from .models import Book

DB_PATH = Path(__file__).parent.parent / "data" / "books.db"


def get_connection(db_path: Path = DB_PATH) -> sqlite3.Connection:
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(db_path)
    conn.row_factory = sqlite3.Row
    return conn


def init_db(db_path: Path = DB_PATH):
    """Create tables if they don't exist."""
    with get_connection(db_path) as conn:
        conn.execute("""
            CREATE TABLE IF NOT EXISTS books (
                id          INTEGER PRIMARY KEY AUTOINCREMENT,
                title       TEXT NOT NULL,
                price       REAL NOT NULL,
                rating      INTEGER NOT NULL,
                in_stock    INTEGER NOT NULL,
                url         TEXT UNIQUE NOT NULL,
                scraped_at  TEXT NOT NULL
            )
        """)
        conn.commit()


def upsert_book(book: Book, db_path: Path = DB_PATH):
    """Insert or update a book record (keyed by URL)."""
    with get_connection(db_path) as conn:
        conn.execute("""
            INSERT INTO books (title, price, rating, in_stock, url, scraped_at)
            VALUES (?, ?, ?, ?, ?, ?)
            ON CONFLICT(url) DO UPDATE SET
                title      = excluded.title,
                price      = excluded.price,
                rating     = excluded.rating,
                in_stock   = excluded.in_stock,
                scraped_at = excluded.scraped_at
        """, (
            book.title,
            book.price,
            int(book.in_stock),
            book.rating,
            book.url,
            book.scraped_at.isoformat(),
        ))
        conn.commit()


def fetch_all_books(db_path: Path = DB_PATH) -> list[dict]:
    """Return all books as a list of dicts."""
    with get_connection(db_path) as conn:
        rows = conn.execute("SELECT * FROM books ORDER BY price ASC").fetchall()
    return [dict(row) for row in rows]


def count_books(db_path: Path = DB_PATH) -> int:
    with get_connection(db_path) as conn:
        return conn.execute("SELECT COUNT(*) FROM books").fetchone()[0]
