from __future__ import annotations

from datetime import datetime, timezone

import logging
from fastapi import APIRouter, Depends, Security, status
from fastapi.security import APIKeyHeader
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.config import get_settings
from app.core.dependencies import get_database
from app.core.errors import AppError
from app.core.security import generate_api_key, hash_api_key, verify_api_key

from .models import APIKey, CreateKeyRequest, CreateKeyResponse
from .repository import APIKeyRepository

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/keys", tags=["api-keys"])
_api_key_header = APIKeyHeader(name="X-API-Key", auto_error=True)


async def _require_admin(api_key: str = Security(_api_key_header)) -> None:
    """Allow only the bootstrap ADMIN_API_KEY to create new keys."""
    settings = get_settings()
    if not verify_api_key(api_key, hash_api_key(settings.admin_api_key.get_secret_value())):
        raise AppError(
            status=403,
            title="Forbidden",
            detail="Admin key required to create API keys.",
        )


@router.post("", response_model=CreateKeyResponse, status_code=status.HTTP_201_CREATED)
async def create_api_key(
    body: CreateKeyRequest,
    _: None = Depends(_require_admin),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> CreateKeyResponse:
    raw_key = generate_api_key()
    key_hash = hash_api_key(raw_key)
    now = datetime.now(timezone.utc)
    api_key = APIKey(key_hash=key_hash, label=body.label, created_at=now)
    repo = APIKeyRepository(db)
    await repo.create(api_key)
    logger.info("API key created", extra={"label": body.label})
    return CreateKeyResponse(key=raw_key, label=body.label, created_at=now)
