from __future__ import annotations

import asyncio
import json
from pathlib import Path

import yaml

from app.shared.llm import LiteLLMGateway

from .specialist import SpecialistNode

_AGENTS_CONFIG_PATH = Path(__file__).resolve().parents[5] / "config" / "agents.yaml"

_MERGE_PROMPT = """\
You are a scientific protocol orchestrator. Merge the following specialist outputs
into a single, coherent experiment plan.

Experiment context:
{context}

Specialist outputs:
{outputs}

Return a complete JSON plan with ALL of these keys — no markdown, no extra text:
{{
  "protocol": [
    {{
      "step_number": 1,
      "title": "...",
      "description": "...",
      "duration_minutes": 30,
      "notes": "..."
    }}
  ],
  "materials": [
    {{
      "name": "...",
      "catalog_number": "...",
      "supplier": "...",
      "quantity": "...",
      "unit": "...",
      "estimated_cost_usd": 0.0
    }}
  ],
  "budget": {{
    "line_items": [
      {{"category": "...", "description": "...", "cost_usd": 0.0}}
    ],
    "total_usd": 0.0
  }},
  "timeline": [
    {{
      "phase": "...",
      "description": "...",
      "duration_days": 0,
      "dependencies": [],
      "start_day": 0
    }}
  ],
  "validation_approach": {{
    "success_criteria": [],
    "failure_criteria": [],
    "measurement_methods": []
  }}
}}"""


class ProtocolOrchestrator:
    """
    Builds a multi-specialist pipeline from agents.yaml.
    Open/Closed: add a specialist in YAML — no code changes needed.
    """

    def __init__(self, llm: LiteLLMGateway) -> None:
        self._llm = llm
        self.specialists = self._load_specialists()

    def _load_specialists(self) -> list[SpecialistNode]:
        with open(_AGENTS_CONFIG_PATH) as f:
            config = yaml.safe_load(f)
        return [
            SpecialistNode(
                specialist_id=s["id"],
                display_name=s["display_name"],
                system_prompt=s["system_prompt"],
                tool_names=s.get("tools", []),
                llm=self._llm,
            )
            for s in config.get("specialists", [])
        ]

    async def generate_plan(
        self,
        experiment_context: str,
        few_shot_examples: str = "",
    ) -> dict:
        tasks = [
            s.run(context=experiment_context, few_shot_examples=few_shot_examples)
            for s in self.specialists
        ]
        outputs = await asyncio.gather(*tasks, return_exceptions=True)
        valid_outputs = [o for o in outputs if isinstance(o, dict)]

        outputs_text = "\n\n".join(
            f"=== {o['specialist_id']} ===\n{o['output']}" for o in valid_outputs
        )
        raw = await self._llm.complete(
            messages=[
                {
                    "role": "user",
                    "content": _MERGE_PROMPT.format(
                        context=experiment_context,
                        outputs=outputs_text,
                    ),
                }
            ],
            temperature=0.1,
        )
        return json.loads(raw.strip())
