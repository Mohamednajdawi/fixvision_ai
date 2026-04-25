from __future__ import annotations

import logging

from motor.motor_asyncio import AsyncIOMotorDatabase

logger = logging.getLogger(__name__)


async def run_question_analysis(
    db: AsyncIOMotorDatabase,
    experiment_id: str,
    raw_text: str,
) -> None:
    """Background task: analyse a scientific hypothesis and persist results."""
    from app.domains.question_analysis.repository import MongoExperimentRepository
    from app.domains.question_analysis.service import QuestionAnalysisService
    from app.shared.llm import LiteLLMGateway

    repo = MongoExperimentRepository(db)
    llm = LiteLLMGateway()
    service = QuestionAnalysisService(repository=repo, llm=llm)
    await service.analyse(experiment_id=experiment_id, raw_text=raw_text)
