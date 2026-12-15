"""Products."""

from bookshop_api.config import PRODUCTS_PER_PAGE
from bookshop_api.utils import paginate, slugify


def create_product(conn, body):
    title, price_cents = body.get("title"), body.get("price_cents")
    if not title or not isinstance(price_cents, int) or price_cents < 0:
        return 400, {"error": "title and price_cents are required"}
    cursor = conn.execute("INSERT INTO products (title, price_cents) VALUES (?, ?)", (title, price_cents))
    conn.commit()
    return 201, {"id": cursor.lastrowid, "title": title, "slug": slugify(title), "price_cents": price_cents}


def list_products(conn, body):
    rows = conn.execute("SELECT id, title, price_cents FROM products ORDER BY title").fetchall()
    items, page = paginate([dict(row) | {"slug": slugify(row["title"])} for row in rows], body.get("page", 1), PRODUCTS_PER_PAGE)
    return 200, {"items": items, "page": page}
