"""Saving and reading chat messages."""

from chat.shapes import Message
from database.connection import connect


def save_message(message: Message) -> None:
    with connect() as connection:
        connection.execute("INSERT INTO messages (character_id, author, text) VALUES (?, ?, ?)", (message.character_id, message.author, message.text))


def load_messages(character_id: int) -> list[Message]:
    rows = connect().execute("SELECT character_id, author, text FROM messages WHERE character_id = ? ORDER BY id", (character_id,))
    return [Message(**row) for row in rows]
