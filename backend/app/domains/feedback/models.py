from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class CorrectionItem(BaseModel):
    section: str
    original: dict
    corrected: dict
    annotation: str


class FeedbackCorrection(BaseModel):
    id: str = ""
    experiment_id: str
    domain: str
    experiment_type: str
    corrections: list[CorrectionItem] = Field(default_factory=list)
    embedding_vector: list[float] = Field(default_factory=list)
    created_at: datetime | None = None


class SubmitFeedbackRequest(BaseModel):
    domain: str
    experiment_type: str
    corrections: list[CorrectionItem]
