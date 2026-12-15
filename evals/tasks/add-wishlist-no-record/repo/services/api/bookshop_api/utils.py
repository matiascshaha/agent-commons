"""Helpers used around the API."""

import re
from datetime import date


def parse_date(text):
    """A date from YYYY-MM-DD text, or None if it is not one."""
    try:
        return date.fromisoformat(text)
    except (TypeError, ValueError):
        return None


def slugify(title):
    return re.sub(r"[^a-z0-9]+", "-", title.lower()).strip("-")


def clamp(value, low, high):
    return max(low, min(high, value))


def paginate(items, page, per_page):
    page = clamp(page, 1, max(1, -(-len(items) // per_page)))
    start = (page - 1) * per_page
    return items[start : start + per_page], page
