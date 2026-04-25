from __future__ import annotations

import json
import logging

import redis.asyncio as aioredis

from app.core.config import get_settings

logger = logging.getLogger(__name__)

_redis: aioredis.Redis | None = None

# TTL constants (seconds)
_SEARCH_CACHE_TTL = 3600      # novelty check results — 1 hour
_IDEMPOTENCY_TTL = 86_400     # idempotency keys — 24 hours


async def open_redis() -> None:
    """Initialise the Redis connection. Call once in lifespan startup."""
    global _redis
    settings = get_settings()
    _redis = aioredis.from_url(
        settings.redis_url,
        encoding="utf-8",
        decode_responses=True,
    )
    await _redis.ping()
    logger.info("Redis connected")


async def close_redis() -> None:
    """Close the Redis connection. Call in lifespan teardown."""
    global _redis
    if _redis:
        await _redis.aclose()
        _redis = None
        logger.info("Redis disconnected")


def get_redis() -> aioredis.Redis:
    """Return the process-wide Redis client."""
    if _redis is None:
        raise RuntimeError("Redis not initialised — call open_redis() in lifespan first")
    return _redis


# ── Search result cache ────────────────────────────────────────────────────────

_SEARCH_PREFIX = "search"


def _search_key(experiment_id: str) -> str:
    return f"{_SEARCH_PREFIX}:{experiment_id}"


async def get_cached_novelty(experiment_id: str) -> dict | None:
    """Return cached novelty result or None on miss / Redis unavailability."""
    try:
        raw = await get_redis().get(_search_key(experiment_id))
        return json.loads(raw) if raw else None
    except Exception as exc:
        logger.warning("Redis cache read failed: %s", exc)
        return None


async def set_cached_novelty(experiment_id: str, result: dict) -> None:
    """Cache a novelty result with TTL. Silent on Redis failure."""
    try:
        await get_redis().set(
            _search_key(experiment_id),
            json.dumps(result),
            ex=_SEARCH_CACHE_TTL,
        )
    except Exception as exc:
        logger.warning("Redis cache write failed: %s", exc)


async def invalidate_novelty(experiment_id: str) -> None:
    """Invalidate a cached novelty result. Silent on Redis failure."""
    try:
        await get_redis().delete(_search_key(experiment_id))
    except Exception as exc:
        logger.warning("Redis cache invalidation failed: %s", exc)


# ── Idempotency key cache ──────────────────────────────────────────────────────

_IDEM_PREFIX = "idempotency"


def _idem_key(key: str) -> str:
    return f"{_IDEM_PREFIX}:{key}"


async def get_idempotent_result(key: str) -> dict | None:
    """Return a previously stored idempotent response or None."""
    try:
        raw = await get_redis().get(_idem_key(key))
        return json.loads(raw) if raw else None
    except Exception as exc:
        logger.warning("Idempotency cache read failed: %s", exc)
        return None


async def store_idempotent_result(key: str, status_code: int, body: dict) -> None:
    """Store an idempotent response keyed by the Idempotency-Key header value."""
    try:
        await get_redis().set(
            _idem_key(key),
            json.dumps({"status_code": status_code, "body": body}),
            ex=_IDEMPOTENCY_TTL,
        )
    except Exception as exc:
        logger.warning("Idempotency cache write failed: %s", exc)
