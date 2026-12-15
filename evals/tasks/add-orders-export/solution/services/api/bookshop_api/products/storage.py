"""SQL for products. The older handlers in routes.py still run their own."""


def prices_by_id(conn):
    return {row["id"]: row["price_cents"] for row in conn.execute("SELECT id, price_cents FROM products")}
