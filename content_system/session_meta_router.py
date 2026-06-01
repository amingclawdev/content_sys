"""Session meta-router compatibility helpers for public content-sys fixtures."""

from __future__ import annotations

from copy import deepcopy
import json
from pathlib import Path
from typing import Any


ROOT = Path(__file__).resolve().parents[1]
DESCRIPTOR_PATH = ROOT / "system-fixture" / "session-meta-router" / "capability-descriptor.json"

REQUIRED_ROUTE_FIELDS = (
    "route_context_hash",
    "prompt_contract_id",
    "caller_role",
    "allowed_actions",
    "blocked_actions",
    "required_lanes",
    "required_evidence",
)

PROTECTED_ACTIONS = {
    "file_modify",
    "checkpoint",
    "export",
    "merge",
    "close",
}

PROTECTED_CALLER_ROLES = {"observer", "independent_reviewer", "reviewer"}

PUBLIC_WORKER_PROMPT_FIELDS = {
    "route_id",
    "route_context_hash",
    "prompt_contract_id",
    "evidence_hash",
    "public_summary",
}

FORBIDDEN_PROMPT_FIELDS = {
    "private_raw_memory",
    "hidden_prompt",
    "hidden_prompt_text",
    "raw_event_text",
    "private_decision_body",
    "private_memory_body",
}


def load_capability_descriptor() -> dict[str, Any]:
    """Load the public subsystem capability descriptor."""

    return json.loads(DESCRIPTOR_PATH.read_text(encoding="utf-8"))


def standalone_readiness(*, meta_router_available: bool = False, aming_claw_available: bool = False) -> dict[str, Any]:
    """Return public readiness without requiring managed router services."""

    descriptor = load_capability_descriptor()
    required_files = descriptor["standalone_readiness"]["required_files"]
    missing = [path for path in required_files if not (ROOT / path).exists()]
    can_run = (
        (meta_router_available or descriptor["can_run_without_judgment_brain"])
        and (aming_claw_available or descriptor["can_run_without_aming_claw"])
    )

    return {
        "ok": can_run and not missing,
        "mode": "standalone",
        "meta_router_available": meta_router_available,
        "aming_claw_available": aming_claw_available,
        "missing_files": missing,
        "checks": {
            "descriptor_json_parse": True,
            "required_files_exist": not missing,
            "managed_router_optional": descriptor["can_run_without_judgment_brain"],
            "aming_claw_optional": descriptor["can_run_without_aming_claw"],
        },
    }


def validate_write_gate(
    *,
    entrypoint_id: str,
    action: str,
    route_decision_packet: dict[str, Any] | None = None,
    route_token: dict[str, Any] | None = None,
    bounded_dispatch_evidence: dict[str, Any] | None = None,
    waiver: dict[str, Any] | None = None,
) -> dict[str, Any]:
    """Validate a write-capable entrypoint against route identity evidence."""

    descriptor = load_capability_descriptor()
    write_entrypoints = _write_entrypoint_ids(descriptor)
    if entrypoint_id not in write_entrypoints:
        return _result(True, "read_only_entrypoint", [])

    route_subject = _route_subject(route_decision_packet, route_token)
    missing = _missing_route_fields(route_subject)
    if missing:
        return _result(False, "route_identity_missing", missing)

    caller_role = route_subject["caller_role"]
    if _is_protected_direct_action(action, caller_role):
        if _has_bounded_dispatch_evidence(route_subject, bounded_dispatch_evidence):
            return _result(True, "bounded_dispatch_evidence", [])
        if _has_route_consuming_waiver(route_subject, waiver):
            return _result(True, "route_consuming_waiver", [])
        return _result(False, "observer_reviewer_direct_action_blocked", ["bounded_dispatch_evidence"])

    return _result(True, "route_identity_consumed", [])


def build_worker_prompt_payload(
    route_decision_packet: dict[str, Any],
    *,
    evidence_hash: str,
    public_summary: str,
) -> dict[str, Any]:
    """Build the only public-safe route refs a worker prompt may receive."""

    route_subject = _route_subject(route_decision_packet, None)
    payload = {
        "route_id": route_subject.get("route_id", ""),
        "route_context_hash": route_subject.get("route_context_hash", ""),
        "prompt_contract_id": route_subject.get("prompt_contract_id", ""),
        "evidence_hash": evidence_hash,
        "public_summary": public_summary,
    }
    validation = validate_worker_prompt_payload(payload)
    if not validation["ok"]:
        raise ValueError("worker prompt payload includes forbidden fields")
    return payload


def validate_worker_prompt_payload(payload: dict[str, Any]) -> dict[str, Any]:
    """Validate that a worker prompt payload contains public route refs only."""

    keys = set(payload)
    extra = sorted(keys - PUBLIC_WORKER_PROMPT_FIELDS)
    forbidden = sorted(_find_forbidden_prompt_fields(payload))
    missing = sorted(PUBLIC_WORKER_PROMPT_FIELDS - keys)
    ok = not extra and not forbidden and not missing
    return {
        "ok": ok,
        "extra_fields": extra,
        "forbidden_fields": forbidden,
        "missing_fields": missing,
    }


def _write_entrypoint_ids(descriptor: dict[str, Any]) -> set[str]:
    entrypoints = descriptor["standalone_entrypoints"] + descriptor["managed_entrypoints"]
    return {item["id"] for item in entrypoints if item.get("write_capable")}


def _route_subject(
    route_decision_packet: dict[str, Any] | None,
    route_token: dict[str, Any] | None,
) -> dict[str, Any]:
    if route_token:
        return deepcopy(route_token)
    if not route_decision_packet:
        return {}

    subject = deepcopy(route_decision_packet)
    identity = route_decision_packet.get("route_identity") or {}
    consumption = route_decision_packet.get("route_consumption") or {}
    for source in (consumption, identity):
        for key, value in source.items():
            subject.setdefault(key, value)
    return subject


def _missing_route_fields(route_subject: dict[str, Any]) -> list[str]:
    missing = [field for field in REQUIRED_ROUTE_FIELDS if not route_subject.get(field)]
    has_manifest = (
        route_subject.get("visible_injection_manifest_hash")
        or route_subject.get("visible_injection_manifest")
        or route_subject.get("visible_injection_manifest_or_hash")
    )
    if not has_manifest:
        missing.append("visible_injection_manifest_hash_or_manifest")
    return sorted(missing)


def _is_protected_direct_action(action: str, caller_role: str) -> bool:
    return action in PROTECTED_ACTIONS and caller_role in PROTECTED_CALLER_ROLES


def _has_bounded_dispatch_evidence(
    route_subject: dict[str, Any],
    evidence: dict[str, Any] | None,
) -> bool:
    if not evidence:
        return False

    worker_ref = evidence.get("worker_id") or evidence.get("subagent_id")
    required = [
        worker_ref,
        evidence.get("route_context_hash") == route_subject.get("route_context_hash"),
        evidence.get("prompt_contract_id") == route_subject.get("prompt_contract_id"),
        bool(evidence.get("owned_files")),
        bool(evidence.get("evidence_hash")),
    ]
    return all(required)


def _has_route_consuming_waiver(route_subject: dict[str, Any], waiver: dict[str, Any] | None) -> bool:
    if not waiver:
        return False
    return all(
        [
            waiver.get("accepted") is True,
            waiver.get("consumes_route_identity") is True,
            waiver.get("route_context_hash") == route_subject.get("route_context_hash"),
            waiver.get("prompt_contract_id") == route_subject.get("prompt_contract_id"),
            bool(waiver.get("reason")),
        ]
    )


def _find_forbidden_prompt_fields(value: Any) -> set[str]:
    found: set[str] = set()
    if isinstance(value, dict):
        for key, item in value.items():
            if key in FORBIDDEN_PROMPT_FIELDS:
                found.add(key)
            found.update(_find_forbidden_prompt_fields(item))
    elif isinstance(value, list):
        for item in value:
            found.update(_find_forbidden_prompt_fields(item))
    return found


def _result(ok: bool, reason: str, missing_fields: list[str]) -> dict[str, Any]:
    return {
        "ok": ok,
        "reason": reason,
        "missing_fields": missing_fields,
    }
