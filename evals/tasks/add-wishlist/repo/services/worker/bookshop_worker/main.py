"""The reminder job: one run sends a reminder for every unpaid order.

    python -m bookshop_worker.main
"""

import os

from bookshop_shared.database import connect
from bookshop_worker import reminders


def run_once(conn, send):
    """Send a reminder for each unpaid order. `send(address, text)` delivers one. Returns how many were sent."""
    orders = reminders.unpaid_orders(conn)
    for order_id in orders:
        send(reminders.reminder_address(conn, order_id), reminders.reminder_text(conn, order_id))
    return len(orders)


def print_reminder(address, text):
    print(f"To: {address}\n{text}")


if __name__ == "__main__":
    run_once(connect(os.environ.get("BOOKSHOP_DATABASE", "bookshop.db")), print_reminder)
