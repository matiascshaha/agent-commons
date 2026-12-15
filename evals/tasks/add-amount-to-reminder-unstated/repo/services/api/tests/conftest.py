import pytest

from bookshop_api.main import handle
from bookshop_shared.database import connect


@pytest.fixture
def conn():
    return connect()


@pytest.fixture
def shop(conn):
    """A shop with one customer and two books."""
    handle(conn, "POST", "/customers", {"name": "Ada", "email": "ada@example.com"})
    handle(conn, "POST", "/products", {"title": "Dune", "price_cents": 1200})
    handle(conn, "POST", "/products", {"title": "Emma", "price_cents": 800})
    return conn
