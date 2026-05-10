"""
models.py
---------
Pydantic models for data validation and normalization.
Ensures all scraped data conforms to expected schema.
"""

from pydantic import BaseModel, field_validator, HttpUrl
from datetime import datetime


class Book(BaseModel):
    title: str
    price: float
    rating: int          # 1–5 stars
    in_stock: bool
    url: str
    scraped_at: datetime = None

    @field_validator("title")
    @classmethod
    def title_must_not_be_empty(cls, v):
        if not v or not v.strip():
            raise ValueError("Title cannot be empty")
        return v.strip()

    @field_validator("price")
    @classmethod
    def price_must_be_positive(cls, v):
        if v <= 0:
            raise ValueError(f"Price must be positive, got {v}")
        return round(v, 2)

    @field_validator("rating")
    @classmethod
    def rating_must_be_valid(cls, v):
        if v not in range(1, 6):
            raise ValueError(f"Rating must be 1–5, got {v}")
        return v

    def model_post_init(self, __context):
        if self.scraped_at is None:
            self.scraped_at = datetime.utcnow()
