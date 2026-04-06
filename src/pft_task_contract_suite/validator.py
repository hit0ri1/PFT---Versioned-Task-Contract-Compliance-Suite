"""Validation helpers for contract payloads."""

from __future__ import annotations

import json
from datetime import datetime
from pathlib import Path
from typing import Any


def load_payload(path: str | Path) -> dict[str, Any]:
    """Load a JSON payload from disk."""
    with Path(path).open("r", encoding="utf-8") as handle:
        return json.load(handle)


def _is_iso_datetime(value: Any) -> bool:
    if not isinstance(value, str):
        return False
    try:
        datetime.fromisoformat(value.replace("Z", "+00:00"))
    except ValueError:
        return False
    return True


def _require_string(payload: dict[str, Any], field: str, errors: list[str]) -> None:
    value = payload.get(field)
    if not isinstance(value, str) or not value:
        errors.append(f"'{field}' is a required non-empty string")


def _require_metadata(payload: dict[str, Any], errors: list[str]) -> None:
    _require_string(payload, "schema_family", errors)
    _require_string(payload, "schema_version", errors)
    _require_string(payload, "contract_id", errors)
    _require_string(payload, "producer", errors)
    if not _is_iso_datetime(payload.get("created_at")):
        errors.append("'created_at' must be an ISO 8601 date-time string")


def _validate_task_issuance(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _require_metadata(payload, errors)
    if payload.get("schema_family") != "task_issuance":
        errors.append("'schema_family' must be 'task_issuance'")
    if payload.get("schema_version") != "1.0":
        errors.append("'schema_version' must be '1.0'")
    _require_string(payload, "task_id", errors)
    _require_string(payload, "title", errors)

    capabilities = payload.get("required_capabilities")
    if not isinstance(capabilities, list) or not capabilities or not all(
        isinstance(item, str) and item for item in capabilities
    ):
        errors.append("'required_capabilities' must be a non-empty list of strings")

    deliverable = payload.get("deliverable_expectations")
    if not isinstance(deliverable, dict):
        errors.append("'deliverable_expectations' must be an object")
    else:
        if deliverable.get("manifest_schema_version") != "1.0":
            errors.append("'deliverable_expectations.manifest_schema_version' must be '1.0'")
        artifact_types = deliverable.get("required_artifact_types")
        if not isinstance(artifact_types, list) or not artifact_types or not all(
            isinstance(item, str) and item for item in artifact_types
        ):
            errors.append(
                "'deliverable_expectations.required_artifact_types' must be a non-empty list of strings"
            )

    verification = payload.get("verification_expectations")
    if not isinstance(verification, dict):
        errors.append("'verification_expectations' must be an object")
    else:
        if verification.get("verdict_schema_version") != "1.0":
            errors.append("'verification_expectations.verdict_schema_version' must be '1.0'")
        minimum_score = verification.get("minimum_score")
        if not isinstance(minimum_score, (int, float)) or not 0 <= float(minimum_score) <= 1:
            errors.append("'verification_expectations.minimum_score' must be between 0 and 1")

    return errors


def _validate_node_capability_declaration(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _require_metadata(payload, errors)
    if payload.get("schema_family") != "node_capability_declaration":
        errors.append("'schema_family' must be 'node_capability_declaration'")
    if payload.get("schema_version") != "1.0":
        errors.append("'schema_version' must be '1.0'")
    _require_string(payload, "node_id", errors)

    versions = payload.get("supported_task_issuance_versions")
    if not isinstance(versions, list) or not versions or not all(item == "1.0" for item in versions):
        errors.append("'supported_task_issuance_versions' must be a non-empty list containing only '1.0'")

    capabilities = payload.get("capabilities")
    if not isinstance(capabilities, list) or not capabilities or not all(
        isinstance(item, str) and item for item in capabilities
    ):
        errors.append("'capabilities' must be a non-empty list of strings")

    max_tasks = payload.get("max_concurrent_tasks")
    if not isinstance(max_tasks, int) or max_tasks < 1:
        errors.append("'max_concurrent_tasks' must be an integer >= 1")

    return errors


def _validate_deliverable_manifest(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _require_metadata(payload, errors)
    if payload.get("schema_family") != "deliverable_manifest":
        errors.append("'schema_family' must be 'deliverable_manifest'")
    if payload.get("schema_version") != "1.0":
        errors.append("'schema_version' must be '1.0'")
    _require_string(payload, "task_id", errors)
    _require_string(payload, "task_issuance_version", errors)
    _require_string(payload, "submitted_by_node_id", errors)

    artifacts = payload.get("artifacts")
    if not isinstance(artifacts, list) or not artifacts:
        errors.append("'artifacts' must be a non-empty list")
    else:
        for index, artifact in enumerate(artifacts):
            if not isinstance(artifact, dict):
                errors.append(f"'artifacts[{index}]' must be an object")
                continue
            for field in ("artifact_id", "artifact_type", "uri"):
                if not isinstance(artifact.get(field), str) or not artifact.get(field):
                    errors.append(f"'artifacts[{index}].{field}' must be a non-empty string")
            sha = artifact.get("sha256")
            if not isinstance(sha, str) or len(sha) != 64 or any(ch not in "0123456789abcdef" for ch in sha):
                errors.append(f"'artifacts[{index}].sha256' must be a 64-character lowercase hex string")

    return errors


def _validate_verification_verdict(payload: dict[str, Any]) -> list[str]:
    errors: list[str] = []
    _require_metadata(payload, errors)
    if payload.get("schema_family") != "verification_verdict":
        errors.append("'schema_family' must be 'verification_verdict'")
    if payload.get("schema_version") != "1.0":
        errors.append("'schema_version' must be '1.0'")
    _require_string(payload, "task_id", errors)
    _require_string(payload, "task_issuance_version", errors)
    _require_string(payload, "deliverable_manifest_version", errors)

    if payload.get("status") not in {"pass", "fail"}:
        errors.append("'status' must be 'pass' or 'fail'")

    score = payload.get("score")
    if not isinstance(score, (int, float)) or not 0 <= float(score) <= 1:
        errors.append("'score' must be between 0 and 1")

    notes = payload.get("notes")
    if notes is not None and not isinstance(notes, str):
        errors.append("'notes' must be a string when present")

    return errors


def validate_payload(payload: dict[str, Any], family: str) -> list[str]:
    """Return validation errors for a payload and schema family."""
    validators = {
        "task_issuance": _validate_task_issuance,
        "node_capability_declaration": _validate_node_capability_declaration,
        "deliverable_manifest": _validate_deliverable_manifest,
        "verification_verdict": _validate_verification_verdict,
    }
    try:
        validator = validators[family]
    except KeyError as exc:
        raise KeyError(f"Unknown schema family: {family}") from exc
    return validator(payload)


def validate_payload_file(path: str | Path, family: str) -> tuple[bool, list[str]]:
    """Validate a payload file against a schema family."""
    payload = load_payload(path)
    errors = validate_payload(payload, family)
    return (not errors, errors)
