"""What an order costs. The API shows it and the worker's reminders state it, so it lives here."""

BULK_DISCOUNT_FROM_BOOKS = 3
BULK_DISCOUNT_PERCENT = 10
SHIPPING_CENTS = 499
FREE_SHIPPING_FROM_CENTS = 5000


def amount_due_cents(lines):
    """What the customer pays for these lines: the books, less the bulk discount, plus shipping.

    Each line has a `quantity` and a `price_cents`.
    """
    books = sum(line["quantity"] * line["price_cents"] for line in lines)
    if sum(line["quantity"] for line in lines) >= BULK_DISCOUNT_FROM_BOOKS:
        books -= books * BULK_DISCOUNT_PERCENT // 100
    shipping = 0 if books >= FREE_SHIPPING_FROM_CENTS else SHIPPING_CENTS
    return books + shipping
