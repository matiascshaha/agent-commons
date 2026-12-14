"""Reading characters from the database."""

from characters.shapes import Character
from database.connection import connect


def load_character(character_id: int) -> Character | None:
    row = connect().execute("SELECT id, name, greeting FROM characters WHERE id = ?", (character_id,)).fetchone()
    return Character(**row) if row else None
