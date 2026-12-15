"""What other features may ask customers. Its older handlers are still in routes.py."""

from bookshop_api.customers import storage


def customer_exists(conn, customer_id):
    return storage.customer_exists(conn, customer_id)
