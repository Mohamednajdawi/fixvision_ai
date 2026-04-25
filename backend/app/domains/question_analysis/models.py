from __future__ import annotations

from datetime import datetime, timezone
from enum import Enum

from bson import ObjectId
from pydantic import BaseModel, Field


class ExperimentStatus(str, Enum):
    PENDING = "pending"
    ANALYSING = "analysing"
    READY_FOR_SEARCH = "ready_for_search"
    SEARCHING = "searching"
    READY_FOR_GENERATION = "ready_for_generation"
    GENERATING = "generating"
    COMPLETE = "complete"
    FAILED = "failed"


class HypothesisComponents(BaseModel):
    subject: str = ""
    intervention: str = ""
    outcome: str = ""
    measurement: str = ""
    mechanism: str = ""


class QuestionAnalysis(BaseModel):
    raw_text: str
    domain: str = ""
    keywords: list[str] = Field(default_factory=list)
    area_of_work: str = ""
    hypothesis_components: HypothesisComponents = Field(default_factory=HypothesisComponents)
    analysed_at: datetime | None = None


class Experiment(BaseModel):
    id: str = Field(default_factory=lambda: str(ObjectId()), alias="_id")
    api_key_id: str
    status: ExperimentStatus = ExperimentStatus.PENDING
    created_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    updated_at: datetime = Field(default_factory=lambda: datetime.now(timezone.utc))
    question: QuestionAnalysis | None = None
    error_message: str | None = None

    model_config = {"populate_by_name": True}


class CreateExperimentRequest(BaseModel):
    question_text: str = Field(..., min_length=10, max_length=5000)


class ExperimentResponse(BaseModel):
    id: str
    status: ExperimentStatus
    created_at: datetime
    question: QuestionAnalysis | None = None
    error_message: str | None = None


class TaskResponse(BaseModel):
    task_id: str
    experiment_id: str
    status: str = "queued"
