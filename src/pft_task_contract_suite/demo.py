"""Demo helpers for lifecycle compatibility."""

from __future__ import annotations

from pathlib import Path

from .compat import CompatReport, check_lifecycle_compatibility
from .validator import load_payload


def fixture_path(*parts: str) -> Path:
    """Resolve a fixture path inside the source tree."""
    return Path(__file__).resolve().parent / "fixtures" / Path(*parts)


def run_demo(mode: str) -> CompatReport:
    """Run either the passing or failing lifecycle demo."""
    if mode == "pass":
        task = load_payload(fixture_path("task_issuance", "valid_task_issuance_v1.json"))
        capability = load_payload(
            fixture_path("node_capability_declaration", "valid_node_capability_declaration_v1.json")
        )
        deliverable = load_payload(
            fixture_path("deliverable_manifest", "valid_deliverable_manifest_v1.json")
        )
        verdict = load_payload(
            fixture_path("verification_verdict", "valid_verification_verdict_v1.json")
        )
        return check_lifecycle_compatibility(task, capability, deliverable, verdict)
    if mode == "fail":
        task = load_payload(fixture_path("task_issuance", "valid_task_issuance_v1.json"))
        capability = load_payload(
            fixture_path("node_capability_declaration", "valid_node_capability_declaration_v1.json")
        )
        deliverable = load_payload(
            fixture_path("deliverable_manifest", "compat_fail_deliverable_manifest_v1.json")
        )
        verdict = load_payload(
            fixture_path("verification_verdict", "valid_verification_verdict_v1.json")
        )
        return check_lifecycle_compatibility(task, capability, deliverable, verdict)
    raise ValueError(f"Unknown demo mode: {mode}")
