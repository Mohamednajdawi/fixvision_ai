from __future__ import annotations

import json
import logging
from datetime import datetime, timezone

from app.shared.llm import LiteLLMGateway

from .models import ExperimentStatus, HypothesisComponents, QuestionAnalysis
from .repository import BaseExperimentRepository

logger = logging.getLogger(__name__)

_config = LiteLLMGateway.load_prompt_config("question_analysis.yaml")


class QuestionAnalysisService:
    """Single Responsibility: extract structured metadata from a scientific hypothesis."""

    def __init__(self, repository: BaseExperimentRepository, llm: LiteLLMGateway) -> None:
        self._repo = repository
        self._llm = llm

    async def analyse(self, experiment_id: str, raw_text: str) -> None:
        """Analyse a hypothesis and persist structured metadata to the repository."""
        await self._repo.update_status(experiment_id, ExperimentStatus.ANALYSING)
        try:
            raw_json = await self._llm.call(_config, hypothesis=raw_text)
            data = json.loads(str(raw_json).strip())
            analysis = QuestionAnalysis(
                raw_text=raw_text,
                domain=data.get("domain", ""),
                keywords=data.get("keywords", []),
                area_of_work=data.get("area_of_work", ""),
                hypothesis_components=HypothesisComponents(
                    **data.get("hypothesis_components", {})
                ),
                analysed_at=datetime.now(timezone.utc),
            )
            await self._repo.update_question_analysis(
                experiment_id=experiment_id,
                analysis=analysis,
            )
            logger.info("Question analysed", extra={"experiment_id": experiment_id, "domain": analysis.domain})
        except Exception as exc:
            logger.exception("Question analysis failed", extra={"experiment_id": experiment_id})
            await self._repo.update_status(
                experiment_id,
                ExperimentStatus.FAILED,
                error=str(exc),
            )
            raise
