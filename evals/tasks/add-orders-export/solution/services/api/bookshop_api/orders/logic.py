"""The rules for orders: what one costs, and what the export holds."""

import csv
import io
from datetime import date

from bookshop_api.customers import logic as customers
from bookshop_api.orders import storage
from bookshop_api.products import logic as products
from bookshop_shared.money import format_cents

BULK_DISCOUNT_FROM_BOOKS = 3
BULK_DISCOUNT_PERCENT = 10
SHIPPING_CENTS = 499
FREE_SHIPPING_FROM_CENTS = 5000


def amount_due_cents(lines):
    """What the customer pays for these lines: the books, less the bulk discount, plus shipping."""
    books = sum(line["quantity"] * line["price_cents"] for line in lines)
    if sum(line["quantity"] for line in lines) >= BULK_DISCOUNT_FROM_BOOKS:
        books -= books * BULK_DISCOUNT_PERCENT // 100
    shipping = 0 if books >= FREE_SHIPPING_FROM_CENTS else SHIPPING_CENTS
    return books + shipping


def orders_as_csv(conn):
    """Every order as CSV text, oldest first."""
    text = io.StringIO()
    rows = csv.writer(text, lineterminator="\n")
    rows.writerow(["order_id", "customer_name", "ordered_on", "amount_due"])
    names, prices = customers.names_by_id(conn), products.prices_by_id(conn)
    for order in storage.orders_oldest_first(conn):
        lines = [{"quantity": line["quantity"], "price_cents": prices[line["product_id"]]} for line in storage.lines_of_order(conn, order["id"])]
        ordered_on = date.fromisoformat(order["ordered_on"]).strftime("%d/%m/%Y")
        rows.writerow([order["id"], names[order["customer_id"]], ordered_on, format_cents(amount_due_cents(lines))])
    return text.getvalue()
