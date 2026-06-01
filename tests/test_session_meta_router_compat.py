import json
from pathlib import Path
import unittest

from content_system.session_meta_router import (
    build_worker_prompt_payload,
    load_capability_descriptor,
    standalone_readiness,
    validate_worker_prompt_payload,
    validate_write_gate,
)


ROOT = Path(__file__).resolve().parents[1]
DESCRIPTOR = ROOT / "system-fixture" / "session-meta-router" / "capability-descriptor.json"


def route_packet(**overrides):
    packet = {
        "schema_version": "session_route_decision.v1",
        "route_id": "route-test-001",
        "route_context_hash": "sha256:route",
        "prompt_contract_id": "rprompt-test",
        "visible_injection_manifest_hash": "sha256:manifest",
        "caller_role": "observer",
        "allowed_actions": ["dispatch_bounded_lane", "verify_evidence"],
        "blocked_actions": ["direct_file_edit", "close_without_worker_or_subagent_evidence"],
        "required_lanes": [
            {"id": "bounded_implementation_subagent", "role": "implementation_worker"}
        ],
        "required_evidence": [
            "route_context_hash",
            "prompt_contract_id",
            "bounded_implementation_subagent_id",
            "verification_report",
        ],
        "private_decision_body": "must not reach worker prompts",
        "raw_event_text": "must not reach worker prompts",
    }
    packet.update(overrides)
    return packet


def bounded_evidence(**overrides):
    evidence = {
        "worker_id": "worker-001",
        "route_context_hash": "sha256:route",
        "prompt_contract_id": "rprompt-test",
        "owned_files": ["content-system/video-request-workflow.json"],
        "evidence_hash": "sha256:evidence",
    }
    evidence.update(overrides)
    return evidence


class SessionMetaRouterCompatibilityTests(unittest.TestCase):
    def test_descriptor_declares_public_safe_capabilities(self):
        descriptor = load_capability_descriptor()
        self.assertEqual(descriptor["subsystem_id"], "content-sys")
        self.assertEqual(descriptor["plugin_name"], "Content Production System")
        self.assertEqual(descriptor["backlog_project_id"], "content-sys")
        self.assertTrue(descriptor["standalone_entrypoints"])
        self.assertTrue(descriptor["managed_entrypoints"])
        self.assertTrue(descriptor["standalone_readiness"]["passes_without_meta_router"])
        self.assertTrue(descriptor["can_run_without_judgment_brain"])
        self.assertTrue(descriptor["can_run_without_aming_claw"])
        self.assertIn(
            "content-sys.test.route.plan.v1",
            {entrypoint["id"] for entrypoint in descriptor["standalone_entrypoints"]},
        )
        self.assertIn(
            ".aming-claw/test-routes.json",
            descriptor["standalone_readiness"]["required_files"],
        )
        self.assertIn(
            "system-fixture/capabilities/capability-status.json",
            descriptor["standalone_readiness"]["required_files"],
        )

        route_contract = descriptor["route_context_contract"]
        for required in [
            "route_context_hash",
            "prompt_contract_id",
            "visible_injection_manifest_hash_or_manifest",
            "caller_role",
            "allowed_actions",
            "blocked_actions",
            "required_lanes",
            "required_evidence",
        ]:
            with self.subTest(required=required):
                self.assertIn(required, route_contract["required_fields"])

    def test_descriptor_json_is_public_safe(self):
        text = DESCRIPTOR.read_text(encoding="utf-8").lower()
        self.assertNotIn("judgment" + " brain", text)
        self.assertNotIn("judgment" + "-brain", text)
        self.assertNotIn("judge" + " brain", text)
        self.assertNotIn("private" + " brain", text)
        self.assertNotIn("raw_event_text\": \"", text)

    def test_missing_route_context_hash_or_prompt_contract_fails_write_gate(self):
        result = validate_write_gate(
            entrypoint_id="content-sys.video.request.update.v1",
            action="file_modify",
            route_decision_packet=route_packet(route_context_hash="", prompt_contract_id=""),
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "route_identity_missing")
        self.assertIn("route_context_hash", result["missing_fields"])
        self.assertIn("prompt_contract_id", result["missing_fields"])

    def test_matched_route_context_with_bounded_dispatch_evidence_passes(self):
        result = validate_write_gate(
            entrypoint_id="content-sys.video.request.update.v1",
            action="file_modify",
            route_decision_packet=route_packet(),
            bounded_dispatch_evidence=bounded_evidence(),
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["reason"], "bounded_dispatch_evidence")

    def test_generic_waiver_without_route_identity_consumption_fails(self):
        result = validate_write_gate(
            entrypoint_id="content-sys.merge.close.v1",
            action="close",
            route_decision_packet=route_packet(),
            waiver={
                "accepted": True,
                "reason": "operator approved",
            },
        )
        self.assertFalse(result["ok"])
        self.assertEqual(result["reason"], "observer_reviewer_direct_action_blocked")

    def test_route_consuming_waiver_passes(self):
        result = validate_write_gate(
            entrypoint_id="content-sys.merge.close.v1",
            action="close",
            route_decision_packet=route_packet(),
            waiver={
                "accepted": True,
                "consumes_route_identity": True,
                "route_context_hash": "sha256:route",
                "prompt_contract_id": "rprompt-test",
                "reason": "explicit bounded emergency close",
            },
        )
        self.assertTrue(result["ok"])
        self.assertEqual(result["reason"], "route_consuming_waiver")

    def test_standalone_readiness_passes_without_meta_router(self):
        readiness = standalone_readiness(meta_router_available=False, aming_claw_available=False)
        self.assertTrue(readiness["ok"])
        self.assertEqual(readiness["mode"], "standalone")
        self.assertTrue(readiness["checks"]["managed_router_optional"])

    def test_worker_prompt_payload_contains_public_visible_refs_only(self):
        payload = build_worker_prompt_payload(
            route_packet(),
            evidence_hash="sha256:evidence",
            public_summary="Implement the bounded content request update.",
        )
        self.assertEqual(
            set(payload),
            {
                "route_id",
                "route_context_hash",
                "prompt_contract_id",
                "evidence_hash",
                "public_summary",
            },
        )
        validation = validate_worker_prompt_payload(payload)
        self.assertTrue(validation["ok"])
        self.assertNotIn("raw_event_text", payload)
        self.assertNotIn("private_decision_body", payload)

    def test_worker_prompt_rejects_private_fields(self):
        validation = validate_worker_prompt_payload(
            {
                "route_id": "route-test-001",
                "route_context_hash": "sha256:route",
                "prompt_contract_id": "rprompt-test",
                "evidence_hash": "sha256:evidence",
                "public_summary": "safe summary",
                "raw_event_text": "forbidden",
            }
        )
        self.assertFalse(validation["ok"])
        self.assertIn("raw_event_text", validation["extra_fields"])
        self.assertIn("raw_event_text", validation["forbidden_fields"])

    def test_route_token_can_satisfy_write_gate(self):
        result = validate_write_gate(
            entrypoint_id="content-sys.video.request.update.v1",
            action="file_modify",
            route_token=route_packet(),
            bounded_dispatch_evidence=bounded_evidence(),
        )
        self.assertTrue(result["ok"])

    def test_descriptor_file_remains_valid_json(self):
        self.assertEqual(
            json.loads(DESCRIPTOR.read_text(encoding="utf-8"))["schema_version"],
            "content-sys.session_meta_router_capability.v1",
        )


if __name__ == "__main__":
    unittest.main()
