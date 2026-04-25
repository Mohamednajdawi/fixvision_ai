from __future__ import annotations

import logging

from fastapi import APIRouter, Depends
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.auth import resolve_api_key
from app.core.dependencies import get_database

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/tasks", tags=["tasks"])

# Status mapping kept for frontend backwards-compatibility
# (task_id == experiment_id since Celery was removed)
_STATUS_MAP = {
    "pending": "PENDING",
    "analysing": "STARTED",
    "ready_for_search": "SUCCESS",
    "searching": "STARTED",
    "ready_for_generation": "SUCCESS",
    "generating": "STARTED",
    "complete": "SUCCESS",
    "failed": "FAILURE",
}


@router.get("/{task_id}")
async def get_task_status(
    task_id: str,
    api_key_id: str = Depends(resolve_api_key),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> dict:
    """Return task status by experiment_id (task_id == experiment_id post-Celery)."""
    doc = await db["experiments"].find_one(
        {"_id": task_id, "api_key_id": api_key_id},
        {"status": 1, "error_message": 1},
    )
    if not doc:
        return {"task_id": task_id, "status": "UNKNOWN", "result": None, "error": None}
    exp_status = doc.get("status", "unknown")
    return {
        "task_id": task_id,
        "status": _STATUS_MAP.get(exp_status, "UNKNOWN"),
        "result": {"experiment_status": exp_status} if exp_status not in ("pending", "failed") else None,
        "error": doc.get("error_message") if exp_status == "failed" else None,
    }
