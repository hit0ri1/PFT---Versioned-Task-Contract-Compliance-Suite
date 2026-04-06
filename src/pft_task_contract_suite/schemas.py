"""Schema registry for the Post Fiat contract prototype."""

from __future__ import annotations

import json
from importlib import resources
from typing import Any

SCHEMA_PACKAGE = "pft_task_contract_suite.schema_data"

SCHEMA_FILES = {
    "task_issuance": "task_issuance_v1.json",
    "node_capability_declaration": "node_capability_declaration_v1.json",
    "deliverable_manifest": "deliverable_manifest_v1.json",
    "verification_verdict": "verification_verdict_v1.json",
}


def load_schema(family: str) -> dict[str, Any]:
    """Load a schema document by family name."""
    try:
        file_name = SCHEMA_FILES[family]
    except KeyError as exc:
        raise KeyError(f"Unknown schema family: {family}") from exc
    text = resources.files(SCHEMA_PACKAGE).joinpath(file_name).read_text(encoding="utf-8")
    return json.loads(text)


def known_families() -> list[str]:
    """Return schema families known to the package."""
    return list(SCHEMA_FILES)
