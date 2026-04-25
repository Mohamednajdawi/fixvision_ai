#!/usr/bin/env python3
"""Export the FastAPI OpenAPI spec to openapi.json in the repo root.

Usage:
    python scripts/export_spec.py

Run after any route or Pydantic model change, then commit openapi.json alongside the code.
"""
import json
import sys
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent.parent))

from app.main import app  # noqa: E402

output = Path(__file__).resolve().parents[1] / "openapi.json"
with open(output, "w") as f:
    json.dump(app.openapi(), f, indent=2)

print(f"OpenAPI spec written to {output}")
