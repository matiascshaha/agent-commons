from characters import storage
from characters.shapes import Character


class UnknownCharacter(Exception):
    pass


def get_character(character_id: int) -> Character:
    character = storage.load_character(character_id)
    if character is None:
        raise UnknownCharacter(character_id)
    return character
