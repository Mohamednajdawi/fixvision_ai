import pytest
from unittest.mock import AsyncMock


@pytest.mark.asyncio
async def test_submit_feedback_embeds_and_stores():
    from app.domains.feedback.service import FeedbackService
    from app.domains.feedback.models import CorrectionItem, SubmitFeedbackRequest

    mock_repo = AsyncMock()
    mock_repo.save_correction = AsyncMock(return_value="abc123")
    mock_llm = AsyncMock()
    mock_llm.embed = AsyncMock(return_value=[0.1] * 1536)

    service = FeedbackService(repository=mock_repo, llm=mock_llm)
    request = SubmitFeedbackRequest(
        domain="microbiology",
        experiment_type="probiotic_gut",
        corrections=[
            CorrectionItem(
                section="protocol",
                original={"step_number": 1, "description": "old step"},
                corrected={"step_number": 1, "description": "improved step"},
                annotation="Needs more specific timing",
            )
        ],
    )
    correction_id = await service.submit_feedback(
        experiment_id="exp123", request=request
    )

    assert correction_id == "abc123"
    mock_llm.embed.assert_called_once()
    mock_repo.save_correction.assert_called_once()
    saved = mock_repo.save_correction.call_args.args[0]
    assert len(saved.embedding_vector) == 1536
    assert saved.domain == "microbiology"
