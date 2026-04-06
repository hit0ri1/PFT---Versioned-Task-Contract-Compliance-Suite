"""Lifecycle compatibility checks for adjacent contract payloads."""

from __future__ import annotations

from dataclasses import dataclass, field
from typing import Any

from .validator import validate_payload


@dataclass
class CompatReport:
    """Structured compatibility result."""

    ok: bool
    checks: list[str] = field(default_factory=list)
    errors: list[str] = field(default_factory=list)


def check_lifecycle_compatibility(
    task: dict[str, Any],
    capability: dict[str, Any],
    deliverable: dict[str, Any],
    verdict: dict[str, Any],
) -> CompatReport:
    """Check schema validity plus adjacent lifecycle compatibility."""
    report = CompatReport(ok=True)

    family_payloads = [
        ("task_issuance", task),
        ("node_capability_declaration", capability),
        ("deliverable_manifest", deliverable),
        ("verification_verdict", verdict),
    ]
    for family, payload in family_payloads:
        errors = validate_payload(payload, family)
        if errors:
            report.ok = False
            report.errors.extend(f"{family}: {message}" for message in errors)
        else:
            report.checks.append(f"{family} schema valid")

    if report.errors:
        return report

    task_version = task["schema_version"]
    task_id = task["task_id"]
    required_capabilities = set(task["required_capabilities"])
    required_artifact_types = set(task["deliverable_expectations"]["required_artifact_types"])

    capability_versions = set(capability["supported_task_issuance_versions"])
    node_capabilities = set(capability["capabilities"])
    manifest_artifact_types = {artifact["artifact_type"] for artifact in deliverable["artifacts"]}

    if task_version in capability_versions:
        report.checks.append("capability declaration supports task issuance version")
    else:
        report.ok = False
        report.errors.append(
            "node capability declaration does not support the task issuance schema version"
        )

    missing_capabilities = sorted(required_capabilities - node_capabilities)
    if missing_capabilities:
        report.ok = False
        report.errors.append(
            f"node capability declaration is missing required capabilities: {missing_capabilities}"
        )
    else:
        report.checks.append("node capability declaration covers required capabilities")

    if deliverable["task_id"] == task_id:
        report.checks.append("deliverable manifest task_id matches task issuance")
    else:
        report.ok = False
        report.errors.append("deliverable manifest task_id does not match task issuance")

    if deliverable["task_issuance_version"] == task_version:
        report.checks.append("deliverable manifest references the task issuance version")
    else:
        report.ok = False
        report.errors.append("deliverable manifest references a different task issuance version")

    missing_artifact_types = sorted(required_artifact_types - manifest_artifact_types)
    if missing_artifact_types:
        report.ok = False
        report.errors.append(
            f"deliverable manifest is missing required artifact types: {missing_artifact_types}"
        )
    else:
        report.checks.append("deliverable manifest satisfies required artifact types")

    if verdict["task_id"] == task_id:
        report.checks.append("verification verdict task_id matches task issuance")
    else:
        report.ok = False
        report.errors.append("verification verdict task_id does not match task issuance")

    if verdict["task_issuance_version"] == task_version:
        report.checks.append("verification verdict references the task issuance version")
    else:
        report.ok = False
        report.errors.append("verification verdict references a different task issuance version")

    if verdict["deliverable_manifest_version"] == deliverable["schema_version"]:
        report.checks.append("verification verdict references the deliverable manifest version")
    else:
        report.ok = False
        report.errors.append(
            "verification verdict references a different deliverable manifest version"
        )

    minimum_score = float(task["verification_expectations"]["minimum_score"])
    if verdict["status"] == "pass" and float(verdict["score"]) < minimum_score:
        report.ok = False
        report.errors.append("verification verdict passes below the task minimum score")
    else:
        report.checks.append("verification verdict status and score are coherent with task policy")

    return report
