"""The decisions chat makes: what gets saved, and what a new chat starts with."""

from characters.logic import get_character
from chat import storage
from chat.shapes import Message


def send_message(character_id: int, text: str) -> list[Message]:
    character = get_character(character_id)  # chat asks characters; it never reads their table
    if not storage.load_messages(character_id):
        storage.save_message(Message(character_id, character.name, character.greeting))
    storage.save_message(Message(character_id, "you", text))
    return storage.load_messages(character_id)
