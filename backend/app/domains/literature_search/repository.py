from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone

from motor.motor_asyncio import AsyncIOMotorDatabase

from .models import NoveltyResult


class BaseLiteratureRepository(ABC):
    """Interface Segregation: only novelty-check persistence operations."""

    @abstractmethod
    async def save_novelty_result(self, experiment_id: str, result: NoveltyResult) -> None: ...

    @abstractmethod
    async def get_novelty_result(self, experiment_id: str) -> NoveltyResult | None: ...


class MongoLiteratureRepository(BaseLiteratureRepository):
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db["experiments"]

    async def save_novelty_result(self, experiment_id: str, result: NoveltyResult) -> None:
        await self._col.update_one(
            {"_id": experiment_id},
            {
                "$set": {
                    "novelty_check": result.model_dump(),
                    "status": "ready_for_generation",
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

    async def get_novelty_result(self, experiment_id: str) -> NoveltyResult | None:
        doc = await self._col.find_one({"_id": experiment_id}, {"novelty_check": 1})
        if not doc or not doc.get("novelty_check"):
            return None
        return NoveltyResult.model_validate(doc["novelty_check"])
