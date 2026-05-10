"""
scraper.py
----------
Scrapes product listings from books.toscrape.com and returns
normalized Book records. Handles pagination automatically.
"""

import requests
from bs4 import BeautifulSoup
from typing import Generator
from .models import Book

BASE_URL = "https://books.toscrape.com/catalogue/"
START_URL = "https://books.toscrape.com/catalogue/page-1.html"

RATING_MAP = {
    "One": 1,
    "Two": 2,
    "Three": 3,
    "Four": 4,
    "Five": 5,
}


def get_page(url: str) -> BeautifulSoup:
    """Fetch a page and return parsed HTML."""
    response = requests.get(url, timeout=10)
    response.raise_for_status()
    return BeautifulSoup(response.text, "html.parser")


def parse_book(article) -> Book | None:
    """Parse a single book <article> element into a Book model."""
    try:
        title = article.h3.a["title"].strip()

        price_text = article.select_one(".price_color").text.strip()
        # Remove currency symbol (£ or Â£) and convert
        price = float(price_text.replace("Â", "").replace("£", "").strip())

        rating_class = article.p["class"][1]  # e.g. "Three"
        rating = RATING_MAP.get(rating_class, 0)

        availability_text = article.select_one(".availability").text.strip().lower()
        in_stock = "in stock" in availability_text

        relative_url = article.h3.a["href"].replace("../", "")
        product_url = BASE_URL + relative_url

        return Book(
            title=title,
            price=price,
            rating=rating,
            in_stock=in_stock,
            url=product_url,
        )
    except Exception as e:
        print(f"  [WARN] Failed to parse book: {e}")
        return None


def scrape_page(url: str) -> tuple[list[Book], str | None]:
    """
    Scrape a single page. Returns (books, next_page_url).
    next_page_url is None if there's no next page.
    """
    soup = get_page(url)
    articles = soup.select("article.product_pod")
    books = [b for article in articles if (b := parse_book(article)) is not None]

    next_btn = soup.select_one("li.next a")
    next_url = BASE_URL + next_btn["href"] if next_btn else None

    return books, next_url


def scrape_all(max_pages: int = 5) -> Generator[Book, None, None]:
    """
    Scrape up to max_pages pages and yield Book objects.
    Default is 5 pages (~100 books) — good for a demo run.
    """
    url = START_URL
    page_num = 1

    while url and page_num <= max_pages:
        print(f"  Scraping page {page_num}: {url}")
        books, next_url = scrape_page(url)
        print(f"    → Found {len(books)} books")
        yield from books
        url = next_url
        page_num += 1
