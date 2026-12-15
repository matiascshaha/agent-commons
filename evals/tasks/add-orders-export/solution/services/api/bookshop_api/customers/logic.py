"""What other features may ask customers. Its older handlers are still in routes.py."""

from bookshop_api.customers import storage


def names_by_id(conn):
    """Every customer's name, by customer id."""
    return storage.names_by_id(conn)
