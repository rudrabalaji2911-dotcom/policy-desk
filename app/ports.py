"""Interfaces (ports) that keep business rules independent of model vendors."""

from typing import Protocol

from app.domain import Completion


class ChatModel(Protocol):
    """Text generation port implemented by offline and hosted chat adapters."""

    name: str

    def complete(self, system: str, user: str) -> Completion:
        """Generate a completion given system and user messages."""
        ...


class Embedder(Protocol):
    """Vector embedding port implemented by offline and hosted embedders."""

    name: str
    min_similarity: float

    def embed(self, texts: list[str], kind: str) -> list[list[float]]:
        """Return one normalized vector per input text."""
        ...
