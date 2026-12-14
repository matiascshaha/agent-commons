"""What a character looks like."""

from dataclasses import dataclass


@dataclass(frozen=True)
class Character:
    id: int
    name: str
    greeting: str
