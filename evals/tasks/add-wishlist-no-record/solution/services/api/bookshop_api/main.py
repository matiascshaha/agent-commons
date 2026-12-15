"""The bookshop API: finds the handler for a request and calls it.

    status, payload = handle(conn, "GET", "/customers/1")
"""

from bookshop_api.customers import routes as customers
from bookshop_api.orders import routes as orders
from bookshop_api.products import routes as products
from bookshop_api.reviews import routes as reviews
from bookshop_api.wishlists import routes as wishlists

ROUTES = [
    ("POST", "/customers", customers.create_customer),
    ("GET", "/customers/{customer_id}", customers.get_customer),
    ("POST", "/products", products.create_product),
    ("GET", "/products", products.list_products),
    ("POST", "/orders", orders.create_order),
    ("GET", "/orders/{order_id}", orders.get_order),
    ("POST", "/orders/{order_id}/pay", orders.pay_order),
    ("POST", "/products/{product_id}/reviews", reviews.add_review),
    ("GET", "/products/{product_id}/reviews", reviews.list_reviews),
    ("POST", "/customers/{customer_id}/wishlist", wishlists.add_to_wishlist),
    ("GET", "/customers/{customer_id}/wishlist", wishlists.list_wishlist),
]


def handle(conn, method, path, body=None):
    """Answer one request. Returns the status and the payload."""
    for route_method, pattern, handler in ROUTES:
        params = match(pattern, path)
        if route_method == method and params is not None:
            return handler(conn, body or {}, **params)
    return 404, {"error": "not found"}


def match(pattern, path):
    """The ids in `path` if it fits `pattern`, or None. An id is a whole number."""
    expected, actual = pattern.strip("/").split("/"), path.strip("/").split("/")
    if len(expected) != len(actual):
        return None
    params = {}
    for name, value in zip(expected, actual, strict=True):
        if name.startswith("{"):
            if not value.isdigit():
                return None
            params[name[1:-1]] = int(value)
        elif name != value:
            return None
    return params
