from __future__ import annotations

from motor.motor_asyncio import AsyncIOMotorClient, AsyncIOMotorDatabase
import redis.asyncio as aioredis

from app.core.config import get_settings

_mongo_client: AsyncIOMotorClient | None = None
_redis_client: aioredis.Redis | None = None


async def get_database() -> AsyncIOMotorDatabase:
    global _mongo_client
    settings = get_settings()
    if _mongo_client is None:
        _mongo_client = AsyncIOMotorClient(settings.mongodb_uri)
    db_name = settings.mongodb_uri.rstrip("/").split("/")[-1].split("?")[0] or "fixvision"
    return _mongo_client[db_name]


async def get_redis() -> aioredis.Redis:
    global _redis_client
    settings = get_settings()
    if _redis_client is None:
        _redis_client = aioredis.from_url(settings.redis_url, decode_responses=True)
    return _redis_client


async def close_connections() -> None:
    global _mongo_client, _redis_client
    if _mongo_client:
        _mongo_client.close()
        _mongo_client = None
    if _redis_client:
        await _redis_client.aclose()
        _redis_client = None
