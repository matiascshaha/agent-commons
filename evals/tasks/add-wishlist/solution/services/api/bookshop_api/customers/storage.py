"""SQL for customers. The older handlers in routes.py still run their own."""


def customer_exists(conn, customer_id):
    return conn.execute("SELECT 1 FROM customers WHERE id = ?", (customer_id,)).fetchone() is not None
