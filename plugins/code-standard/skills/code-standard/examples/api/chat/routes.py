"""The addresses chat answers."""

from fastapi import APIRouter

from chat import logic
from chat.shapes import Message

router = APIRouter(prefix="/chat")


@router.post("/{character_id}")
def send(character_id: int, text: str) -> list[Message]:
    return logic.send_message(character_id, text)
