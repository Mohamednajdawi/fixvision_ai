import pytest
from unittest.mock import AsyncMock

from app.domains.literature_search.providers.base import SearchResult


@pytest.mark.asyncio
async def test_novelty_check_returns_similar_exists():
    from app.domains.literature_search.service import LiteratureSearchService
    from app.domains.literature_search.models import NoveltySignal

    mock_repo = AsyncMock()
    mock_provider = AsyncMock()
    mock_provider.search = AsyncMock(
        return_value=[
            SearchResult(
                title="Probiotic effects on gut barrier",
                authors=["Smith J"],
                abstract="We studied probiotics...",
                url="http://example.com",
                source="semantic_scholar",
                year=2022,
            )
        ]
    )
    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(
        return_value='{"signal": "similar_exists", "relevant_indices": [0]}'
    )

    service = LiteratureSearchService(
        repository=mock_repo, providers=[mock_provider], llm=mock_llm
    )
    await service.run_novelty_check(
        experiment_id="exp123", query="probiotics gut permeability", domain="microbiology"
    )

    mock_repo.save_novelty_result.assert_called_once()
    result = mock_repo.save_novelty_result.call_args.kwargs["result"]
    assert result.signal == NoveltySignal.SIMILAR_EXISTS
    assert len(result.references) == 1


@pytest.mark.asyncio
async def test_novelty_check_not_found_when_empty_results():
    from app.domains.literature_search.service import LiteratureSearchService
    from app.domains.literature_search.models import NoveltySignal

    mock_repo = AsyncMock()
    mock_provider = AsyncMock()
    mock_provider.search = AsyncMock(return_value=[])
    mock_llm = AsyncMock()

    service = LiteratureSearchService(
        repository=mock_repo, providers=[mock_provider], llm=mock_llm
    )
    await service.run_novelty_check(
        experiment_id="exp123", query="novel query", domain="physics"
    )

    result = mock_repo.save_novelty_result.call_args.kwargs["result"]
    assert result.signal == NoveltySignal.NOT_FOUND
    mock_llm.complete.assert_not_called()
