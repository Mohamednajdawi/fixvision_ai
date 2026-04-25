from __future__ import annotations

from abc import ABC, abstractmethod

from motor.motor_asyncio import AsyncIOMotorDatabase

from .models import FeedbackCorrection


class BaseFeedbackRepository(ABC):
    """Interface Segregation: only feedback correction storage and retrieval."""

    @abstractmethod
    async def save_correction(self, correction: FeedbackCorrection) -> str: ...

    @abstractmethod
    async def get_relevant_corrections(
        self,
        domain: str,
        experiment_context: str,
        top_k: int = 5,
    ) -> list[dict]: ...


class MongoFeedbackRepository(BaseFeedbackRepository):
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db["feedback_corrections"]

    async def save_correction(self, correction: FeedbackCorrection) -> str:
        doc = correction.model_dump()
        result = await self._col.insert_one(doc)
        return str(result.inserted_id)

    async def get_relevant_corrections(
        self,
        domain: str,
        experiment_context: str,
        top_k: int = 5,
    ) -> list[dict]:
        """Domain-filtered retrieval; vector search is available when Atlas index exists."""
        cursor = self._col.find({"domain": domain}).sort("created_at", -1).limit(top_k)
        results: list[dict] = []
        async for doc in cursor:
            for correction in doc.get("corrections", []):
                results.append(correction)
        return results[:top_k]
