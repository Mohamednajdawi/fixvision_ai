from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

from .models import Experiment, ExperimentStatus, QuestionAnalysis


class BaseExperimentRepository(ABC):
    """Interface Segregation: only experiment-level persistence operations."""

    @abstractmethod
    async def create(self, experiment: Experiment) -> Experiment: ...

    @abstractmethod
    async def get_by_id(self, experiment_id: str, api_key_id: str) -> Experiment | None: ...

    @abstractmethod
    async def update_status(
        self,
        experiment_id: str,
        status: ExperimentStatus,
        error: str | None = None,
    ) -> None: ...

    @abstractmethod
    async def update_question_analysis(
        self,
        experiment_id: str,
        analysis: QuestionAnalysis,
    ) -> None: ...


class MongoExperimentRepository(BaseExperimentRepository):
    """Dependency Inversion: database injected, never created internally."""

    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db["experiments"]

    async def create(self, experiment: Experiment) -> Experiment:
        doc = experiment.model_dump(by_alias=True)
        await self._col.insert_one(doc)
        return experiment

    async def get_by_id(self, experiment_id: str, api_key_id: str) -> Experiment | None:
        doc = await self._col.find_one({"_id": experiment_id, "api_key_id": api_key_id})
        if not doc:
            return None
        return Experiment.model_validate(doc)

    async def update_status(
        self,
        experiment_id: str,
        status: ExperimentStatus,
        error: str | None = None,
    ) -> None:
        update: dict = {
            "$set": {
                "status": status.value,
                "updated_at": datetime.now(timezone.utc),
            }
        }
        if error:
            update["$set"]["error_message"] = error
        await self._col.update_one({"_id": experiment_id}, update)

    async def update_question_analysis(
        self,
        experiment_id: str,
        analysis: QuestionAnalysis,
    ) -> None:
        await self._col.update_one(
            {"_id": experiment_id},
            {
                "$set": {
                    "question": analysis.model_dump(),
                    "status": ExperimentStatus.READY_FOR_SEARCH.value,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )
