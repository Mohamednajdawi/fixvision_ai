import pytest
from unittest.mock import AsyncMock


@pytest.mark.asyncio
async def test_analyse_extracts_domain_and_keywords(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017/test")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("LITELLM_API_KEY", "sk-test")
    monkeypatch.setenv("ADMIN_API_KEY", "admin-test")

    from app.domains.question_analysis.service import QuestionAnalysisService

    mock_repo = AsyncMock()
    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(
        return_value="""{
            "domain": "microbiology",
            "keywords": ["Lactobacillus rhamnosus", "intestinal permeability"],
            "area_of_work": "gut microbiome and barrier function",
            "hypothesis_components": {
                "subject": "C57BL/6 mice",
                "intervention": "LGG supplementation",
                "outcome": "reduced intestinal permeability",
                "measurement": "FITC-dextran assay",
                "mechanism": "upregulation of claudin-1 and occludin"
            }
        }"""
    )

    service = QuestionAnalysisService(repository=mock_repo, llm=mock_llm)
    await service.analyse(experiment_id="exp123", raw_text="Test hypothesis text")

    mock_repo.update_question_analysis.assert_called_once()
    call_kwargs = mock_repo.update_question_analysis.call_args.kwargs
    analysis = call_kwargs["analysis"]
    assert analysis.domain == "microbiology"
    assert "Lactobacillus rhamnosus" in analysis.keywords
    assert analysis.hypothesis_components.subject == "C57BL/6 mice"


@pytest.mark.asyncio
async def test_analyse_marks_failed_on_bad_json(monkeypatch):
    monkeypatch.setenv("MONGODB_URI", "mongodb://localhost:27017/test")
    monkeypatch.setenv("REDIS_URL", "redis://localhost:6379/0")
    monkeypatch.setenv("LITELLM_API_KEY", "sk-test")
    monkeypatch.setenv("ADMIN_API_KEY", "admin-test")

    from app.domains.question_analysis.service import QuestionAnalysisService
    from app.domains.question_analysis.models import ExperimentStatus

    mock_repo = AsyncMock()
    mock_llm = AsyncMock()
    mock_llm.complete = AsyncMock(return_value="not valid json {{{{")

    service = QuestionAnalysisService(repository=mock_repo, llm=mock_llm)
    with pytest.raises(Exception):
        await service.analyse(experiment_id="exp123", raw_text="test")

    # Second call to update_status should be the FAILED call
    calls = mock_repo.update_status.call_args_list
    statuses = [c.args[1] for c in calls]
    assert ExperimentStatus.FAILED in statuses
