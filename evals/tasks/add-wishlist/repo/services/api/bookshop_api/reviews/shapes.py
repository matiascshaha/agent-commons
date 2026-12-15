"""What a review looks like."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Review:
    id: int
    product_id: int
    customer_id: int
    stars: int
    text: str
