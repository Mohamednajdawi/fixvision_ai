from __future__ import annotations

from abc import ABC, abstractmethod

from pydantic import BaseModel


class SearchResult(BaseModel):
    title: str
    authors: list[str]
    abstract: str
    url: str
    source: str
    year: int | None = None
    relevance_score: float = 0.0


class SearchProvider(ABC):
    """Open/Closed: extend by adding new subclasses; never modify existing implementations."""

    @abstractmethod
    async def search(self, query: str, limit: int) -> list[SearchResult]: ...
