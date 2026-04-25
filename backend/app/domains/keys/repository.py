from __future__ import annotations

from bson import ObjectId
from motor.motor_asyncio import AsyncIOMotorDatabase

from .models import APIKey


class APIKeyRepository:
    def __init__(self, db: AsyncIOMotorDatabase) -> None:
        self._col = db["api_keys"]

    async def create(self, key: APIKey) -> APIKey:
        doc = key.model_dump()
        doc["_id"] = str(ObjectId())
        await self._col.insert_one(doc)
        return key

    async def find_by_hash(self, key_hash: str) -> APIKey | None:
        doc = await self._col.find_one({"key_hash": key_hash, "is_active": True})
        if not doc:
            return None
        return APIKey.model_validate(doc)
