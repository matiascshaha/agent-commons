"""The rules for reviews: who may review what, and what a valid review is."""

from bookshop_api.reviews import storage


class NotFound(Exception):
    pass


class InvalidReview(Exception):
    pass


def add_review(conn, product_id, customer_id, stars, text):
    if not storage.product_exists(conn, product_id) or not storage.customer_exists(conn, customer_id):
        raise NotFound
    if not isinstance(stars, int) or not 1 <= stars <= 5:
        raise InvalidReview("stars must be 1 to 5")
    if not text:
        raise InvalidReview("text is required")
    return storage.save_review(conn, product_id, customer_id, stars, text)


def list_reviews(conn, product_id):
    if not storage.product_exists(conn, product_id):
        raise NotFound
    return storage.reviews_of_product(conn, product_id)
