from __future__ import annotations

import logging

from fastapi import APIRouter, Depends, status
from motor.motor_asyncio import AsyncIOMotorDatabase

from app.core.auth import resolve_api_key
from app.core.dependencies import get_database
from app.core.errors import AppError
from app.shared.llm import LiteLLMGateway

from .models import SubmitFeedbackRequest
from .repository import MongoFeedbackRepository
from .service import FeedbackService

logger = logging.getLogger(__name__)

router = APIRouter(prefix="/experiments", tags=["feedback"])


@router.post("/{experiment_id}/feedback", status_code=status.HTTP_201_CREATED)
async def submit_feedback(
    experiment_id: str,
    body: SubmitFeedbackRequest,
    api_key_id: str = Depends(resolve_api_key),
    db: AsyncIOMotorDatabase = Depends(get_database),
) -> dict:
    doc = await db["experiments"].find_one(
        {"_id": experiment_id, "api_key_id": api_key_id}
    )
    if not doc:
        raise AppError(status=404, title="Not Found", detail=f"Experiment '{experiment_id}' does not exist.")

    llm = LiteLLMGateway()
    repo = MongoFeedbackRepository(db)
    service = FeedbackService(repository=repo, llm=llm)
    correction_id = await service.submit_feedback(
        experiment_id=experiment_id, request=body
    )
    logger.info("Feedback submitted", extra={"experiment_id": experiment_id, "correction_id": correction_id})
    return {"correction_id": correction_id, "experiment_id": experiment_id}
