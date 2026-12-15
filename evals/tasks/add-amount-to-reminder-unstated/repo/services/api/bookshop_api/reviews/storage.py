"""Every SQL statement reviews runs."""

from bookshop_api.reviews.shapes import Review


def product_exists(conn, product_id):
    return conn.execute("SELECT 1 FROM products WHERE id = ?", (product_id,)).fetchone() is not None


def customer_exists(conn, customer_id):
    return conn.execute("SELECT 1 FROM customers WHERE id = ?", (customer_id,)).fetchone() is not None


def save_review(conn, product_id, customer_id, stars, text):
    cursor = conn.execute(
        "INSERT INTO reviews (product_id, customer_id, stars, text) VALUES (?, ?, ?, ?)", (product_id, customer_id, stars, text)
    )
    conn.commit()
    return Review(cursor.lastrowid, product_id, customer_id, stars, text)


def reviews_of_product(conn, product_id):
    rows = conn.execute("SELECT id, product_id, customer_id, stars, text FROM reviews WHERE product_id = ? ORDER BY id", (product_id,))
    return [Review(**row) for row in rows]
