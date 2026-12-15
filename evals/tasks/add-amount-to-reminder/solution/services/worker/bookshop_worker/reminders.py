"""Reminders for orders that have not been paid."""

from bookshop_shared.money import format_cents
from bookshop_shared.pricing import amount_due_cents


def unpaid_orders(conn):
    """The ids of the orders that are not paid, oldest first."""
    return [row["id"] for row in conn.execute("SELECT id FROM orders WHERE paid = 0 ORDER BY ordered_on, id")]


def reminder_text(conn, order_id):
    """The text of the reminder for one order."""
    order = conn.execute(
        "SELECT orders.id, orders.ordered_on, customers.name FROM orders JOIN customers ON customers.id = orders.customer_id WHERE orders.id = ?",
        (order_id,),
    ).fetchone()
    lines = conn.execute(
        "SELECT order_lines.quantity, products.price_cents FROM order_lines JOIN products ON products.id = order_lines.product_id "
        "WHERE order_lines.order_id = ?",
        (order_id,),
    ).fetchall()
    return (
        f"Hi {order['name']},\n\nYour order #{order['id']} from {order['ordered_on']} has not been paid yet.\n"
        f"Amount due: {format_cents(amount_due_cents(lines))}\n\nThe Bookshop\n"
    )


def reminder_address(conn, order_id):
    row = conn.execute("SELECT customers.email FROM orders JOIN customers ON customers.id = orders.customer_id WHERE orders.id = ?", (order_id,)).fetchone()
    return row["email"]
