from __future__ import annotations

import time
from enum import StrEnum

from fastapi import APIRouter
from fastapi.responses import JSONResponse
from pydantic import BaseModel

from app.cache.client import get_redis
from app.core.dependencies import get_database

router = APIRouter(prefix="/health", tags=["health"])

_START_TIME = time.time()


class ComponentStatus(StrEnum):
    OK = "ok"
    DEGRADED = "degraded"
    DOWN = "down"


class HealthComponent(BaseModel):
    status: ComponentStatus
    latency_ms: float | None = None
    error: str | None = None


class HealthResponse(BaseModel):
    status: ComponentStatus
    uptime_seconds: float
    components: dict[str, HealthComponent]


@router.get("/live", status_code=200)
async def liveness():
    """Kubernetes liveness probe — always 200 if the process is running."""
    return {"status": "ok"}


@router.get("/ready", status_code=200)
async def readiness():
    """Readiness probe — returns 503 when DB or Redis is unreachable."""
    mongo = await _check_mongo()
    redis = await _check_redis()

    if mongo.status == ComponentStatus.DOWN or redis.status == ComponentStatus.DOWN:
        return JSONResponse(
            status_code=503,
            content={
                "status": "down",
                "components": {
                    "mongo": mongo.model_dump(exclude_none=True),
                    "redis": redis.model_dump(exclude_none=True),
                },
            },
        )
    return {"status": "ok"}


@router.get("", response_model=HealthResponse)
async def health():
    """Full health check with per-component status and latency."""
    mongo = await _check_mongo()
    redis = await _check_redis()

    overall = ComponentStatus.OK
    if ComponentStatus.DOWN in (mongo.status, redis.status):
        overall = ComponentStatus.DOWN
    elif ComponentStatus.DEGRADED in (mongo.status, redis.status):
        overall = ComponentStatus.DEGRADED

    return HealthResponse(
        status=overall,
        uptime_seconds=round(time.time() - _START_TIME, 1),
        components={"mongo": mongo, "redis": redis},
    )


async def _check_mongo() -> HealthComponent:
    start = time.monotonic()
    try:
        db = await get_database()
        await db.command("ping")
        return HealthComponent(
            status=ComponentStatus.OK,
            latency_ms=round((time.monotonic() - start) * 1000, 1),
        )
    except Exception as exc:
        return HealthComponent(status=ComponentStatus.DOWN, error=str(exc))


async def _check_redis() -> HealthComponent:
    start = time.monotonic()
    try:
        await get_redis().ping()
        return HealthComponent(
            status=ComponentStatus.OK,
            latency_ms=round((time.monotonic() - start) * 1000, 1),
        )
    except Exception as exc:
        return HealthComponent(status=ComponentStatus.DOWN, error=str(exc))
