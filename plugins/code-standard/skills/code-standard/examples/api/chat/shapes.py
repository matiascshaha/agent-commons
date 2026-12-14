"""What a chat message looks like."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Message:
    character_id: int
    author: str
    text: str
