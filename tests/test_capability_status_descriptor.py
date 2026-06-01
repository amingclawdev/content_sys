import json
from pathlib import Path
import unittest

from content_system import (
    build_capability_status,
    capability_status_digest,
    load_capability_status_source,
    validate_capability_status,
)


ROOT = Path(__file__).resolve().parents[1]
PROTOCOL_REGISTRY = ROOT / "system-fixture" / "protocols" / "protocol-registry.json"


class CapabilityStatusDescriptorTests(unittest.TestCase):
    def test_status_descriptor_contains_public_safe_metadata_only(self):
        status = build_capability_status(last_checked_at="2026-06-01T00:00:00Z")

        self.assertEqual(validate_capability_status(status)["ok"], True)
        self.assertEqual(status["schema_version"], "content-sys.capabilities.status.v1")
        self.assertEqual(status["subsystem_id"], "content-sys")
        self.assertEqual(status["status"], "available")
        self.assertEqual(status["last_checked_at"], "2026-06-01T00:00:00Z")
        self.assertTrue(status["source_digest"].startswith("sha256:"))
        self.assertIn("route_context", status["feature_ids"])
        self.assertIn("route_context", status["feature_versions"])
        self.assertIn("route_context_hash", status["route_context_contract"]["required_fields"])
        self.assertTrue(status["privacy_boundary"]["public_safe_output_only"])
        self.assertEqual(status["privacy_boundary"]["external_poller_access"], "read_only")
        self.assertFalse(status["privacy_boundary"]["external_poller_write_gate_owner"])

    def test_readiness_hashes_are_public_hashes(self):
        status = build_capability_status(last_checked_at="2026-06-01T00:00:00Z")

        self.assertIn("capability_status_source_present", status["readiness_check_names"])
        self.assertEqual(
            set(status["readiness_check_names"]),
            set(status["readiness_hashes"]),
        )
        for name, digest in status["readiness_hashes"].items():
            with self.subTest(name=name):
                self.assertTrue(digest.startswith("sha256:"), digest)
                self.assertEqual(len(digest), len("sha256:") + 64)

    def test_feature_change_changes_source_digest(self):
        source = load_capability_status_source()
        original = capability_status_digest(source)

        changed = json.loads(json.dumps(source))
        changed["features"][0]["version"] = "9.9.9"

        self.assertNotEqual(original, capability_status_digest(changed))

    def test_private_sentinel_fields_do_not_leak(self):
        source = load_capability_status_source()
        source["raw_memory"] = "PRIVATE_SENTINEL_VALUE"
        source["hidden_prompt"] = "PRIVATE_SENTINEL_VALUE"
        source["private_decision_body"] = "PRIVATE_SENTINEL_VALUE"
        source["unregistered_external_context"] = {
            "body": "PRIVATE_SENTINEL_VALUE"
        }
        source["features"][0]["raw_memory"] = "PRIVATE_SENTINEL_VALUE"

        status = build_capability_status(
            source=source,
            last_checked_at="2026-06-01T00:00:00Z",
        )
        rendered = json.dumps(status, sort_keys=True)

        self.assertNotIn("PRIVATE_SENTINEL_VALUE", rendered)
        self.assertEqual(validate_capability_status(status)["ok"], True)

    def test_protocol_registry_exposes_read_only_status_protocol(self):
        registry = json.loads(PROTOCOL_REGISTRY.read_text(encoding="utf-8"))
        protocols = {item["name"]: item for item in registry["protocols"]}
        protocol = protocols["content-sys.capabilities.status.v1"]

        self.assertEqual(protocol["handler"], "capability_status")
        self.assertEqual(protocol["metadata"]["side_effect"], "read")
        self.assertTrue(protocol["metadata"]["public_safe_output"])
        self.assertFalse(protocol["metadata"]["external_poller_write_gate_owner"])


if __name__ == "__main__":
    unittest.main()
