"""What other features may ask products. Its older handlers are still in routes.py."""

from bookshop_api.products import storage


def prices_by_id(conn):
    """Every product's price_cents, by product id."""
    return storage.prices_by_id(conn)
