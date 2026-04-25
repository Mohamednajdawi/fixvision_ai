from __future__ import annotations

from abc import ABC, abstractmethod

from motor.motor_asyncio import AsyncIOMotorCollection


class VectorStore(ABC):
    """Interface Segregation: only vector insert and search operations."""

    @abstractmethod
    async def insert(self, vector: list[float], payload: dict) -> str: ...

    @abstractmethod
    async def search(
        self,
        vector: list[float],
        top_k: int,
        filter: dict | None = None,
    ) -> list[dict]: ...


class MongoVectorStore(VectorStore):
    """MongoDB Atlas Vector Search implementation. Dependency Inversion: collection injected."""

    def __init__(self, collection: AsyncIOMotorCollection, index_name: str) -> None:
        self._collection = collection
        self._index_name = index_name

    async def insert(self, vector: list[float], payload: dict) -> str:
        doc = {"embedding": vector, **payload}
        result = await self._collection.insert_one(doc)
        return str(result.inserted_id)

    async def search(
        self,
        vector: list[float],
        top_k: int,
        filter: dict | None = None,
    ) -> list[dict]:
        pipeline: list[dict] = [
            {
                "$vectorSearch": {
                    "index": self._index_name,
                    "path": "embedding",
                    "queryVector": vector,
                    "numCandidates": top_k * 10,
                    "limit": top_k,
                    **({"filter": filter} if filter else {}),
                }
            },
            {"$addFields": {"score": {"$meta": "vectorSearchScore"}}},
        ]
        results = []
        async for doc in self._collection.aggregate(pipeline):
            results.append(doc)
        return results
