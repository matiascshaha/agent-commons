"""SQL for orders. The older handlers in routes.py still run their own."""


def orders_oldest_first(conn):
    """Every order with its customer's name, oldest first."""
    return conn.execute(
        "SELECT orders.id, orders.ordered_on, customers.name AS customer_name FROM orders "
        "JOIN customers ON customers.id = orders.customer_id ORDER BY orders.ordered_on, orders.id"
    ).fetchall()


def lines_of_order(conn, order_id):
    return conn.execute(
        "SELECT order_lines.product_id, order_lines.quantity, products.price_cents FROM order_lines "
        "JOIN products ON products.id = order_lines.product_id WHERE order_lines.order_id = ? ORDER BY order_lines.rowid",
        (order_id,),
    ).fetchall()
