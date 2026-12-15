"""The addresses reviews answers."""

from dataclasses import asdict

from bookshop_api.reviews import logic


def add_review(conn, body, product_id):
    try:
        review = logic.add_review(conn, product_id, body.get("customer_id"), body.get("stars"), body.get("text"))
    except logic.NotFound:
        return 404, {"error": "not found"}
    except logic.InvalidReview as problem:
        return 400, {"error": str(problem)}
    return 201, asdict(review)


def list_reviews(conn, body, product_id):
    try:
        reviews = logic.list_reviews(conn, product_id)
    except logic.NotFound:
        return 404, {"error": "not found"}
    return 200, {"items": [asdict(review) for review in reviews]}
