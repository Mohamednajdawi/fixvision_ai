from __future__ import annotations

from datetime import datetime
from enum import Enum

from pydantic import BaseModel, Field

from .providers.base import SearchResult


class NoveltySignal(str, Enum):
    NOT_FOUND = "not_found"
    SIMILAR_EXISTS = "similar_exists"
    EXACT_MATCH = "exact_match"


class NoveltyResult(BaseModel):
    signal: NoveltySignal
    references: list[SearchResult] = Field(default_factory=list)
    checked_at: datetime | None = None


class NoveltyCheckResponse(BaseModel):
    experiment_id: str
    novelty: NoveltyResult | None = None
    status: str
