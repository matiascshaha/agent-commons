"""The rules for wishlists: whose they are, and that a product is on one only once."""

from bookshop_api.wishlists import storage


class NotFound(Exception):
    pass


class AlreadyOnWishlist(Exception):
    pass


def add_to_wishlist(conn, customer_id, product_id):
    if not storage.customer_exists(conn, customer_id) or not storage.product_exists(conn, product_id):
        raise NotFound
    if not storage.save_item(conn, customer_id, product_id):
        raise AlreadyOnWishlist


def list_wishlist(conn, customer_id):
    if not storage.customer_exists(conn, customer_id):
        raise NotFound
    return storage.items_of_customer(conn, customer_id)
