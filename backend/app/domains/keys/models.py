from __future__ import annotations

from datetime import datetime

from pydantic import BaseModel, Field


class APIKey(BaseModel):
    id: str = ""
    key_hash: str
    label: str
    created_at: datetime | None = None
    last_used_at: datetime | None = None
    is_active: bool = True


class CreateKeyRequest(BaseModel):
    label: str = Field(..., min_length=1, max_length=100)


class CreateKeyResponse(BaseModel):
    key: str
    label: str
    created_at: datetime
