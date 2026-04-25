import pytest
from unittest.mock import AsyncMock


@pytest.mark.asyncio
async def test_generate_plan_calls_orchestrator_and_saves():
    from app.domains.protocol_generation.service import ProtocolGenerationService

    mock_repo = AsyncMock()
    mock_orchestrator = AsyncMock()
    mock_orchestrator.generate_plan = AsyncMock(
        return_value={
            "protocol": [
                {
                    "step_number": 1,
                    "title": "Setup",
                    "description": "Prepare cages",
                    "duration_minutes": 30,
                    "notes": "",
                }
            ],
            "materials": [],
            "budget": {"line_items": [], "total_usd": 0.0},
            "timeline": [],
            "validation_approach": {
                "success_criteria": [],
                "failure_criteria": [],
                "measurement_methods": [],
            },
        }
    )
    mock_feedback_repo = AsyncMock()
    mock_feedback_repo.get_relevant_corrections = AsyncMock(return_value=[])
    mock_llm = AsyncMock()

    service = ProtocolGenerationService(
        repository=mock_repo,
        orchestrator=mock_orchestrator,
        feedback_repository=mock_feedback_repo,
        llm=mock_llm,
    )
    await service.generate(
        experiment_id="exp123",
        experiment_context="mouse gut permeability study",
        domain="microbiology",
    )

    mock_orchestrator.generate_plan.assert_called_once()
    mock_repo.save_plan.assert_called_once()
    plan = mock_repo.save_plan.call_args.kwargs["plan"]
    assert len(plan.protocol) == 1
    assert plan.protocol[0].title == "Setup"


@pytest.mark.asyncio
async def test_generate_injects_feedback_corrections():
    from app.domains.protocol_generation.service import ProtocolGenerationService

    mock_repo = AsyncMock()
    mock_orchestrator = AsyncMock()
    mock_orchestrator.generate_plan = AsyncMock(
        return_value={
            "protocol": [],
            "materials": [],
            "budget": {"line_items": [], "total_usd": 0.0},
            "timeline": [],
            "validation_approach": {
                "success_criteria": [],
                "failure_criteria": [],
                "measurement_methods": [],
            },
        }
    )
    mock_feedback_repo = AsyncMock()
    mock_feedback_repo.get_relevant_corrections = AsyncMock(
        return_value=[{"section": "protocol", "annotation": "Use HEPA filter cages"}]
    )
    mock_llm = AsyncMock()

    service = ProtocolGenerationService(
        repository=mock_repo,
        orchestrator=mock_orchestrator,
        feedback_repository=mock_feedback_repo,
        llm=mock_llm,
    )
    await service.generate(
        experiment_id="exp123",
        experiment_context="mouse study",
        domain="microbiology",
    )

    call_kwargs = mock_orchestrator.generate_plan.call_args.kwargs
    assert "Use HEPA filter cages" in call_kwargs["few_shot_examples"]
