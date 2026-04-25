from __future__ import annotations

from fastapi import Header, Request

from app.cache.client import get_idempotent_result, store_idempotent_result
from app.core.errors import AppError, _CachedResponse


async def idempotency_key(
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> str | None:
    """Dependency that short-circuits with cached result if the key was seen before."""
    if idempotency_key is None:
        return None

    cached = await get_idempotent_result(idempotency_key)
    if cached:
        raise _CachedResponse(
            status_code=cached["status_code"],
            content=cached["body"],
        )
    return idempotency_key


async def require_idempotency_key(
    request: Request,
    idempotency_key: str | None = Header(default=None, alias="Idempotency-Key"),
) -> str:
    """Dependency that requires an Idempotency-Key header (use on high-risk routes)."""
    if not idempotency_key:
        raise AppError(
            status=400,
            title="Idempotency Key Required",
            detail="This endpoint requires an 'Idempotency-Key' header.",
        )
    cached = await get_idempotent_result(idempotency_key)
    if cached:
        raise _CachedResponse(
            status_code=cached["status_code"],
            content=cached["body"],
        )
    return idempotency_key
