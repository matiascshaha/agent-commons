"""What other features may ask products. Its older handlers are still in routes.py."""

from bookshop_api.products import storage


def find_product(conn, product_id):
    """The product's title and price_cents, or None if there is no such product."""
    return storage.find_product(conn, product_id)
