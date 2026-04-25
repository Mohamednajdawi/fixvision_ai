from __future__ import annotations

from datetime import datetime, timezone

from app.shared.llm import LiteLLMGateway

from .agents.orchestrator import ProtocolOrchestrator
from .models import Plan
from .repository import BasePlanRepository


class ProtocolGenerationService:
    """Single Responsibility: coordinate plan generation and persistence."""

    def __init__(
        self,
        repository: BasePlanRepository,
        orchestrator: ProtocolOrchestrator,
        feedback_repository,
        llm: LiteLLMGateway,
    ) -> None:
        self._repo = repository
        self._orchestrator = orchestrator
        self._feedback_repo = feedback_repository
        self._llm = llm

    async def generate(
        self,
        experiment_id: str,
        experiment_context: str,
        domain: str,
    ) -> None:
        few_shot = ""
        try:
            relevant = await self._feedback_repo.get_relevant_corrections(
                domain=domain,
                experiment_context=experiment_context,
            )
            if relevant:
                few_shot = "\n\n".join(
                    f"Correction in {c.get('section', '')}: {c.get('annotation', '')}"
                    for c in relevant[: 5]
                )
        except Exception:
            pass

        raw_plan = await self._orchestrator.generate_plan(
            experiment_context=experiment_context,
            few_shot_examples=few_shot,
        )

        plan = Plan(
            version=1,
            protocol=raw_plan.get("protocol", []),
            materials=raw_plan.get("materials", []),
            budget=raw_plan.get("budget", {}),
            timeline=raw_plan.get("timeline", []),
            validation_approach=raw_plan.get("validation_approach", {}),
            generated_at=datetime.now(timezone.utc),
        )
        await self._repo.save_plan(experiment_id=experiment_id, plan=plan)
