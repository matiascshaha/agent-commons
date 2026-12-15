"""Orders."""

from bookshop_api.utils import parse_date

BULK_DISCOUNT_FROM_BOOKS = 3
BULK_DISCOUNT_PERCENT = 10
SHIPPING_CENTS = 499
FREE_SHIPPING_FROM_CENTS = 5000


def create_order(conn, body):
    ordered_on = parse_date(body.get("ordered_on"))
    lines = body.get("lines") or []
    if ordered_on is None or not lines:
        return 400, {"error": "ordered_on and lines are required"}
    if conn.execute("SELECT 1 FROM customers WHERE id = ?", (body.get("customer_id"),)).fetchone() is None:
        return 404, {"error": "not found"}
    for line in lines:
        if conn.execute("SELECT 1 FROM products WHERE id = ?", (line.get("product_id"),)).fetchone() is None:
            return 404, {"error": "not found"}
        if not isinstance(line.get("quantity"), int) or line["quantity"] < 1:
            return 400, {"error": "quantity must be at least 1"}
    cursor = conn.execute("INSERT INTO orders (customer_id, ordered_on) VALUES (?, ?)", (body["customer_id"], ordered_on.isoformat()))
    for line in lines:
        conn.execute("INSERT INTO order_lines (order_id, product_id, quantity) VALUES (?, ?, ?)", (cursor.lastrowid, line["product_id"], line["quantity"]))
    conn.commit()
    return 201, get_order(conn, {}, cursor.lastrowid)[1]


def get_order(conn, body, order_id):
    order = conn.execute("SELECT id, customer_id, ordered_on, paid FROM orders WHERE id = ?", (order_id,)).fetchone()
    if order is None:
        return 404, {"error": "not found"}
    lines = conn.execute(
        "SELECT order_lines.product_id, order_lines.quantity, products.price_cents FROM order_lines "
        "JOIN products ON products.id = order_lines.product_id WHERE order_lines.order_id = ? ORDER BY order_lines.rowid",
        (order_id,),
    ).fetchall()
    return 200, {
        "id": order["id"],
        "customer_id": order["customer_id"],
        "ordered_on": order["ordered_on"],
        "paid": bool(order["paid"]),
        "lines": [dict(line) for line in lines],
        "amount_due_cents": _amount_due_cents(lines),
    }


def pay_order(conn, body, order_id):
    cursor = conn.execute("UPDATE orders SET paid = 1 WHERE id = ?", (order_id,))
    conn.commit()
    if cursor.rowcount == 0:
        return 404, {"error": "not found"}
    return get_order(conn, {}, order_id)


def _amount_due_cents(lines):
    """What the customer pays for these lines: the books, less the bulk discount, plus shipping."""
    books = sum(line["quantity"] * line["price_cents"] for line in lines)
    if sum(line["quantity"] for line in lines) >= BULK_DISCOUNT_FROM_BOOKS:
        books -= books * BULK_DISCOUNT_PERCENT // 100
    shipping = 0 if books >= FREE_SHIPPING_FROM_CENTS else SHIPPING_CENTS
    return books + shipping
