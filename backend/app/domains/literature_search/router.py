from __future__ import annotations

import logging

from fastapi import APIRouter, BackgroundTasks, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.auth import resolve_api_key
from app.core.dependencies import get_database
from app.core.errors import AppError

from .models import NoveltyCheckResponse
from .repository import MongoLiteratureRepository
from .tasks import run_literature_search

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/experiments", tags=["literature-search"])


@router.post("/{experiment_id}/search", status_code=status.HTTP_202_ACCEPTED)
async def trigger_novelty_check(
    experiment_id: str,
    background_tasks: BackgroundTasks,
    api_key_id: str = Depends(resolve_api_key),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> dict:
    doc = await db["experiments"].find_one(
        {"_id": experiment_id, "api_key_id": api_key_id}
    )
    if not doc:
        raise AppError(
            status=404,
            title="Not Found",
            detail=f"Experiment '{experiment_id}' does not exist.",
        )
    if not doc.get("question"):
        raise AppError(
            status=409,
            title="Conflict",
            detail="Question analysis must complete before running novelty check.",
        )
    q = doc["question"]
    background_tasks.add_task(
        run_literature_search,
        db=db,
        experiment_id=experiment_id,
        query=q.get("raw_text", ""),
        domain=q.get("domain", ""),
    )
    logger.info("Novelty check queued", extra={"experiment_id": experiment_id})
    return {"task_id": experiment_id, "experiment_id": experiment_id, "status": "queued"}


@router.get("/{experiment_id}/search", response_model=NoveltyCheckResponse)
async def get_novelty_result(
    experiment_id: str,
    api_key_id: str = Depends(resolve_api_key),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> NoveltyCheckResponse:
    doc = await db["experiments"].find_one(
        {"_id": experiment_id, "api_key_id": api_key_id}
    )
    if not doc:
        raise AppError(
            status=404,
            title="Not Found",
            detail=f"Experiment '{experiment_id}' does not exist.",
        )
    repo = MongoLiteratureRepository(db)
    novelty = await repo.get_novelty_result(experiment_id)
    return NoveltyCheckResponse(
        experiment_id=experiment_id,
        novelty=novelty,
        status=doc.get("status", "unknown"),
    )
