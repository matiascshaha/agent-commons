from bookshop_api.main import handle


def test_add_and_list_reviews(shop):
    assert handle(shop, "POST", "/products/1/reviews", {"customer_id": 1, "stars": 5, "text": "Great"})[0] == 201
    status, payload = handle(shop, "GET", "/products/1/reviews")
    assert status == 200
    assert payload["items"] == [{"id": 1, "product_id": 1, "customer_id": 1, "stars": 5, "text": "Great"}]


def test_stars_are_one_to_five(shop):
    assert handle(shop, "POST", "/products/1/reviews", {"customer_id": 1, "stars": 6, "text": "Great"}) == (400, {"error": "stars must be 1 to 5"})


def test_unknown_product(shop):
    assert handle(shop, "GET", "/products/9/reviews") == (404, {"error": "not found"})
