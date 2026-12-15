"""Settings, read once from the environment."""

import os

DATABASE_PATH = os.environ.get("BOOKSHOP_DATABASE", "bookshop.db")
PRODUCTS_PER_PAGE = 20
