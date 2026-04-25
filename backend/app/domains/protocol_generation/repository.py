from __future__ import annotations

from abc import ABC, abstractmethod
from datetime import datetime, timezone

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from .models import Plan, PlanRevision, PlanSectionEnum


class BasePlanRepository(ABC):
    """Interface Segregation: only plan persistence and revision operations."""

    @abstractmethod
    async def save_plan(self, experiment_id: str, plan: Plan) -> None: ...

    @abstractmethod
    async def get_plan(self, experiment_id: str) -> Plan | None: ...

    @abstractmethod
    async def update_plan_section(
        self,
        experiment_id: str,
        section: PlanSectionEnum,
        data: dict,
        reason: str,
        api_key_id: str,
    ) -> int: ...

    @abstractmethod
    async def get_revisions(self, experiment_id: str) -> list[PlanRevision]: ...


class MongoPlanRepository(BasePlanRepository):
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._experiments = db["experiments"]
        self._revisions = db["plan_revisions"]

    async def save_plan(self, experiment_id: str, plan: Plan) -> None:
        await self._experiments.update_one(
            {"_id": experiment_id},
            {
                "$set": {
                    "plan": plan.model_dump(),
                    "status": "complete",
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )

    async def get_plan(self, experiment_id: str) -> Plan | None:
        doc = await self._experiments.find_one({"_id": experiment_id}, {"plan": 1})
        if not doc or not doc.get("plan"):
            return None
        return Plan.model_validate(doc["plan"])

    async def update_plan_section(
        self,
        experiment_id: str,
        section: PlanSectionEnum,
        data: dict,
        reason: str,
        api_key_id: str,
    ) -> int:
        current = await self.get_plan(experiment_id)
        if not current:
            return 0
        raw_before = getattr(current, section.value)
        before_dict = (
            raw_before
            if isinstance(raw_before, dict)
            else raw_before.model_dump()
            if hasattr(raw_before, "model_dump")
            else [i.model_dump() for i in raw_before]
        )
        new_version = current.version + 1
        revision = PlanRevision(
            id=str(ObjectId()),
            experiment_id=experiment_id,
            version=current.version,
            section=section,
            before={"data": before_dict},
            after={"data": data},
            reason=reason,
            revised_at=datetime.now(timezone.utc),
        )
        await self._revisions.insert_one(revision.model_dump())
        await self._experiments.update_one(
            {"_id": experiment_id},
            {
                "$set": {
                    f"plan.{section.value}": data,
                    "plan.version": new_version,
                    "updated_at": datetime.now(timezone.utc),
                }
            },
        )
        return new_version

    async def get_revisions(self, experiment_id: str) -> list[PlanRevision]:
        cursor = self._revisions.find({"experiment_id": experiment_id}).sort(
            "revised_at", -1
        )
        return [PlanRevision.model_validate(doc) async for doc in cursor]
