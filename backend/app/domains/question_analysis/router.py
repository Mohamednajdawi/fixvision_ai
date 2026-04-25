from __future__ import annotations

import logging

from bson import ObjectId
from fastapi import APIRouter, BackgroundTasks, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.cache.client import store_idempotent_result
from app.core.auth import resolve_api_key
from app.core.dependencies import get_database
from app.core.errors import AppError
from app.middleware.idempotency import idempotency_key

from .models import (
    CreateExperimentRequest,
    Experiment,
    ExperimentResponse,
    ExperimentStatus,
    TaskResponse,
)
from .repository import MongoExperimentRepository
from .tasks import run_question_analysis

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/experiments", tags=["experiments"])


@router.post("", response_model=TaskResponse, status_code=status.HTTP_202_ACCEPTED)
async def create_experiment(
    body: CreateExperimentRequest,
    background_tasks: BackgroundTasks,
    api_key_id: str = Depends(resolve_api_key),
    idem_key: str | None = Depends(idempotency_key),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> TaskResponse:
    experiment = Experiment(
        id=str(ObjectId()),
        api_key_id=api_key_id,
        status=ExperimentStatus.PENDING,
    )
    repo = MongoExperimentRepository(db)
    await repo.create(experiment)
    background_tasks.add_task(
        run_question_analysis,
        db=db,
        experiment_id=experiment.id,
        raw_text=body.question_text,
    )
    response = TaskResponse(task_id=experiment.id, experiment_id=experiment.id)
    if idem_key:
        await store_idempotent_result(
            idem_key,
            status_code=status.HTTP_202_ACCEPTED,
            body=response.model_dump(),
        )
    logger.info("Experiment created", extra={"experiment_id": experiment.id})
    return response


@router.get("/{experiment_id}", response_model=ExperimentResponse)
async def get_experiment(
    experiment_id: str,
    api_key_id: str = Depends(resolve_api_key),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> ExperimentResponse:
    repo = MongoExperimentRepository(db)
    experiment = await repo.get_by_id(experiment_id, api_key_id)
    if not experiment:
        raise AppError(
            status=404,
            title="Not Found",
            detail=f"Experiment '{experiment_id}' does not exist.",
        )
    return ExperimentResponse(
        id=experiment.id,
        status=experiment.status,
        created_at=experiment.created_at,
        question=experiment.question,
        error_message=experiment.error_message,
    )
