from __future__ import annotations

from datetime import datetime, timezone

from bson import ObjectId

from app.shared.llm import LiteLLMGateway

from .models import FeedbackCorrection, SubmitFeedbackRequest
from .repository import BaseFeedbackRepository


class FeedbackService:
    """Stores structured corrections with vector embeddings for future retrieval."""

    def __init__(self, repository: BaseFeedbackRepository, llm: LiteLLMGateway) -> None:
        self._repo = repository
        self._llm = llm

    async def submit_feedback(
        self, experiment_id: str, request: SubmitFeedbackRequest
    ) -> str:
        embed_text = " | ".join(
            f"{c.section}: {c.annotation}" for c in request.corrections
        )
        vector = await self._llm.embed(embed_text)

        correction = FeedbackCorrection(
            id=str(ObjectId()),
            experiment_id=experiment_id,
            domain=request.domain,
            experiment_type=request.experiment_type,
            corrections=request.corrections,
            embedding_vector=vector,
            created_at=datetime.now(timezone.utc),
        )
        return await self._repo.save_correction(correction)
