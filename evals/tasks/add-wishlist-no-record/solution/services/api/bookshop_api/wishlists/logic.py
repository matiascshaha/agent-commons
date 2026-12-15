"""The rules for wishlists: whose they are, and that a product is on one only once."""

from bookshop_api.customers import logic as customers
from bookshop_api.products import logic as products
from bookshop_api.wishlists import storage


class NotFound(Exception):
    pass


class AlreadyOnWishlist(Exception):
    pass


def add_to_wishlist(conn, customer_id, product_id):
    if not customers.customer_exists(conn, customer_id) or products.find_product(conn, product_id) is None:
        raise NotFound
    if not storage.save_item(conn, customer_id, product_id):
        raise AlreadyOnWishlist


def list_wishlist(conn, customer_id):
    if not customers.customer_exists(conn, customer_id):
        raise NotFound
    return [{"product_id": product_id, **products.find_product(conn, product_id)} for product_id in storage.products_of_customer(conn, customer_id)]
