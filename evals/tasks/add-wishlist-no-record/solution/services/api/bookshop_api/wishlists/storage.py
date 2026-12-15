"""Every SQL statement wishlists runs."""

import sqlite3


def save_item(conn, customer_id, product_id):
    """Put the product on the wishlist. False if it was already there."""
    try:
        conn.execute("INSERT INTO wishlist_items (customer_id, product_id) VALUES (?, ?)", (customer_id, product_id))
    except sqlite3.IntegrityError:
        return False
    conn.commit()
    return True


def products_of_customer(conn, customer_id):
    """The ids of the products on the customer's wishlist, in the order they were added."""
    rows = conn.execute("SELECT product_id FROM wishlist_items WHERE customer_id = ? ORDER BY id", (customer_id,))
    return [row["product_id"] for row in rows]
