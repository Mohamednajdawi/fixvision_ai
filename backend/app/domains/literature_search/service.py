from __future__ import annotations

import asyncio
import json
import logging
from datetime import datetime, timezone

from app.cache.client import get_cached_novelty, set_cached_novelty
from app.shared.llm import LiteLLMGateway

from .models import NoveltyResult, NoveltySignal
from .providers.base import SearchProvider, SearchResult
from .repository import BaseLiteratureRepository

logger = logging.getLogger(__name__)

_config = LiteLLMGateway.load_prompt_config("novelty_relevance_filter.yaml")


class LiteratureSearchService:
    """Runs novelty check: parallel provider search → LLM relevance filter → signal."""

    def __init__(
        self,
        repository: BaseLiteratureRepository,
        providers: list[SearchProvider],
        llm: LiteLLMGateway,
    ) -> None:
        self._repo = repository
        self._providers = providers
        self._llm = llm

    async def run_novelty_check(
        self, experiment_id: str, query: str, domain: str
    ) -> None:
        """Check novelty with Redis cache — skip re-running if result already cached."""
        cached = await get_cached_novelty(experiment_id)
        if cached:
            logger.info("Novelty cache hit", extra={"experiment_id": experiment_id})
            return

        all_results: list[SearchResult] = []
        outcomes = await asyncio.gather(
            *[p.search(query, limit=10) for p in self._providers],
            return_exceptions=True,
        )
        for outcome in outcomes:
            if isinstance(outcome, list):
                all_results.extend(outcome)

        if not all_results:
            result = NoveltyResult(
                signal=NoveltySignal.NOT_FOUND,
                checked_at=datetime.now(timezone.utc),
            )
            await self._repo.save_novelty_result(experiment_id=experiment_id, result=result)
            logger.info("Novelty: not found (no results)", extra={"experiment_id": experiment_id})
            return

        results_text = "\n".join(
            f"[{i}] {r.title} ({r.year}) — {r.abstract[:200]}"
            for i, r in enumerate(all_results)
        )
        raw = await self._llm.call(
            _config,
            query=query,
            domain=domain,
            results=results_text,
        )
        data = json.loads(str(raw).strip())
        signal = NoveltySignal(data.get("signal", "not_found"))
        indices: list[int] = data.get("relevant_indices", [])
        references = [all_results[i] for i in indices if i < len(all_results)]

        result = NoveltyResult(
            signal=signal,
            references=references[:3],
            checked_at=datetime.now(timezone.utc),
        )
        await self._repo.save_novelty_result(experiment_id=experiment_id, result=result)
        await set_cached_novelty(experiment_id, result.model_dump(mode="json"))
        logger.info(
            "Novelty check complete",
            extra={"experiment_id": experiment_id, "signal": signal.value},
        )
