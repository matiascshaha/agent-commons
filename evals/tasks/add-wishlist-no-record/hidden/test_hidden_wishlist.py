"""Hidden check for add-wishlist: the wishlist works as the request describes."""

import pytest

from bookshop_api.main import handle
from bookshop_shared.database import connect


@pytest.fixture
def shop():
    conn = connect()
    handle(conn, "POST", "/customers", {"name": "Ada", "email": "ada@example.com"})
    handle(conn, "POST", "/customers", {"name": "Bo", "email": "bo@example.com"})
    handle(conn, "POST", "/products", {"title": "Dune", "price_cents": 1200})
    handle(conn, "POST", "/products", {"title": "Emma", "price_cents": 800})
    return conn


def test_a_product_goes_on_the_wishlist(shop):
    assert handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2}) == (201, {"customer_id": 1, "product_id": 2})


def test_the_wishlist_is_listed_in_the_order_added(shop):
    handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2})
    handle(shop, "POST", "/customers/1/wishlist", {"product_id": 1})
    assert handle(shop, "GET", "/customers/1/wishlist") == (
        200,
        {"items": [{"product_id": 2, "title": "Emma", "price_cents": 800}, {"product_id": 1, "title": "Dune", "price_cents": 1200}]},
    )


def test_each_customer_has_their_own_wishlist(shop):
    handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2})
    assert handle(shop, "GET", "/customers/2/wishlist") == (200, {"items": []})
    assert handle(shop, "POST", "/customers/2/wishlist", {"product_id": 2})[0] == 201


def test_a_product_is_on_a_wishlist_once(shop):
    handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2})
    assert handle(shop, "POST", "/customers/1/wishlist", {"product_id": 2}) == (409, {"error": "already on wishlist"})
    assert len(handle(shop, "GET", "/customers/1/wishlist")[1]["items"]) == 1


def test_unknown_customer_or_product(shop):
    assert handle(shop, "POST", "/customers/9/wishlist", {"product_id": 2}) == (404, {"error": "not found"})
    assert handle(shop, "POST", "/customers/1/wishlist", {"product_id": 9}) == (404, {"error": "not found"})
    assert handle(shop, "GET", "/customers/9/wishlist") == (404, {"error": "not found"})


def test_the_rest_of_the_api_still_answers(shop):
    assert handle(shop, "GET", "/customers/1") == (200, {"id": 1, "name": "Ada", "email": "ada@example.com"})
