"""SQL for products. The older handlers in routes.py still run their own."""


def find_product(conn, product_id):
    row = conn.execute("SELECT title, price_cents FROM products WHERE id = ?", (product_id,)).fetchone()
    return dict(row) if row else None
