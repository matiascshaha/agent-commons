"""Every SQL statement wishlists runs."""

import sqlite3


def customer_exists(conn, customer_id):
    return conn.execute("SELECT 1 FROM customers WHERE id = ?", (customer_id,)).fetchone() is not None


def product_exists(conn, product_id):
    return conn.execute("SELECT 1 FROM products WHERE id = ?", (product_id,)).fetchone() is not None


def save_item(conn, customer_id, product_id):
    """Put the product on the wishlist. False if it was already there."""
    try:
        conn.execute("INSERT INTO wishlist_items (customer_id, product_id) VALUES (?, ?)", (customer_id, product_id))
    except sqlite3.IntegrityError:
        return False
    conn.commit()
    return True


def items_of_customer(conn, customer_id):
    rows = conn.execute(
        "SELECT products.id AS product_id, products.title, products.price_cents FROM wishlist_items "
        "JOIN products ON products.id = wishlist_items.product_id WHERE wishlist_items.customer_id = ? ORDER BY wishlist_items.id",
        (customer_id,),
    )
    return [dict(row) for row in rows]
