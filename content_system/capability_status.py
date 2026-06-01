"""Public-safe capability status descriptor helpers."""

from __future__ import annotations

from copy import deepcopy
from datetime import datetime, timezone
import hashlib
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
CAPABILITY_STATUS_PATH = ROOT / "system-fixture" / "capabilities" / "capability-status.json"
STATUS_SCHEMA_VERSION = "content-sys.capabilities.status.v1"
SOURCE_STATUS_VALUES = {"available", "degraded", "unavailable", "stale"}
PUBLIC_STATUS_FIELDS = {
    "subsystem_id",
    "schema_version",
    "status",
    "feature_ids",
    "feature_versions",
    "last_checked_at",
    "source_digest",
    "readiness_hashes",
    "readiness_check_names",
    "route_context_contract",
    "privacy_boundary",
}


def load_capability_status_source(path: Path = CAPABILITY_STATUS_PATH) -> dict[str, Any]:
    """Load the public capability status source fixture."""

    return json.loads(path.read_text(encoding="utf-8"))


def build_capability_status(
    *,
    source: dict[str, Any] | None = None,
    last_checked_at: str | None = None,
) -> dict[str, Any]:
    """Build the public-safe status descriptor from registered source fields only."""

    status_source = deepcopy(source) if source is not None else load_capability_status_source()
    readiness_checks = _readiness_checks(status_source)
    readiness_hashes = _readiness_hashes(readiness_checks)
    missing_required = [
        item["name"]
        for item in readiness_checks
        if item.get("required", True) and readiness_hashes.get(item["name"]) == "missing"
    ]

    return {
        "subsystem_id": str(status_source.get("subsystem_id", "")),
        "schema_version": STATUS_SCHEMA_VERSION,
        "status": _effective_status(status_source, missing_required),
        "feature_ids": [item["id"] for item in _features(status_source)],
        "feature_versions": {item["id"]: item["version"] for item in _features(status_source)},
        "last_checked_at": last_checked_at or _now_utc(),
        "source_digest": capability_status_digest(status_source),
        "readiness_hashes": readiness_hashes,
        "readiness_check_names": [item["name"] for item in readiness_checks],
        "route_context_contract": deepcopy(status_source.get("route_context_contract", {})),
        "privacy_boundary": deepcopy(status_source.get("privacy_boundary", {})),
    }


def capability_status_digest(source: dict[str, Any]) -> str:
    """Return a digest over the public source projection."""

    projection = {
        "subsystem_id": str(source.get("subsystem_id", "")),
        "status": _source_status(source),
        "features": _features(source),
        "readiness_check_names": [item["name"] for item in _readiness_checks(source)],
        "route_context_contract": deepcopy(source.get("route_context_contract", {})),
        "privacy_boundary": deepcopy(source.get("privacy_boundary", {})),
    }
    return _sha256_text(_canonical_json(projection))


def validate_capability_status(status: dict[str, Any]) -> dict[str, Any]:
    """Validate the descriptor shape without inspecting private context."""

    keys = set(status)
    extra = sorted(keys - PUBLIC_STATUS_FIELDS)
    missing = sorted(PUBLIC_STATUS_FIELDS - keys)
    valid_status = status.get("status") in SOURCE_STATUS_VALUES
    return {
        "ok": not extra and not missing and valid_status,
        "extra_fields": extra,
        "missing_fields": missing,
        "valid_status": valid_status,
    }


def _features(source: dict[str, Any]) -> list[dict[str, str]]:
    features = []
    for item in source.get("features", []):
        feature_id = str(item.get("id", ""))
        version = str(item.get("version", ""))
        if feature_id and version:
            features.append({"id": feature_id, "version": version})
    return sorted(features, key=lambda item: item["id"])


def _readiness_checks(source: dict[str, Any]) -> list[dict[str, Any]]:
    checks = []
    for item in source.get("readiness_checks", []):
        name = str(item.get("name", ""))
        source_path = str(item.get("source", ""))
        if not name or not source_path:
            continue
        checks.append(
            {
                "name": name,
                "source": source_path,
                "required": item.get("required", True) is True,
            }
        )
    return sorted(checks, key=lambda item: item["name"])


def _readiness_hashes(checks: list[dict[str, Any]]) -> dict[str, str]:
    hashes: dict[str, str] = {}
    for item in checks:
        path = ROOT / item["source"]
        hashes[item["name"]] = _sha256_bytes(path.read_bytes()) if path.exists() else "missing"
    return hashes


def _effective_status(source: dict[str, Any], missing_required: list[str]) -> str:
    if missing_required:
        return "unavailable"
    return _source_status(source)


def _source_status(source: dict[str, Any]) -> str:
    status = str(source.get("status", "unavailable"))
    return status if status in SOURCE_STATUS_VALUES else "unavailable"


def _canonical_json(value: Any) -> str:
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=True)


def _sha256_text(value: str) -> str:
    return _sha256_bytes(value.encode("utf-8"))


def _sha256_bytes(value: bytes) -> str:
    return "sha256:" + hashlib.sha256(value).hexdigest()


def _now_utc() -> str:
    return datetime.now(timezone.utc).replace(microsecond=0).isoformat().replace("+00:00", "Z")
