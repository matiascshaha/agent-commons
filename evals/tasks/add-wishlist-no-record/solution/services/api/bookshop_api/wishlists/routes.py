"""The addresses wishlists answers."""

from bookshop_api.wishlists import logic


def add_to_wishlist(conn, body, customer_id):
    try:
        logic.add_to_wishlist(conn, customer_id, body.get("product_id"))
    except logic.NotFound:
        return 404, {"error": "not found"}
    except logic.AlreadyOnWishlist:
        return 409, {"error": "already on wishlist"}
    return 201, {"customer_id": customer_id, "product_id": body["product_id"]}


def list_wishlist(conn, body, customer_id):
    try:
        items = logic.list_wishlist(conn, customer_id)
    except logic.NotFound:
        return 404, {"error": "not found"}
    return 200, {"items": items}
