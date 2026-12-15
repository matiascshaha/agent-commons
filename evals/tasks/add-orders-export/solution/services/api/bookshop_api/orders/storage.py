"""SQL for orders. The older handlers in routes.py still run their own."""


def orders_oldest_first(conn):
    return conn.execute("SELECT id, customer_id, ordered_on FROM orders ORDER BY ordered_on, id").fetchall()


def lines_of_order(conn, order_id):
    return conn.execute("SELECT product_id, quantity FROM order_lines WHERE order_id = ? ORDER BY rowid", (order_id,)).fetchall()
