import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURE = ROOT / "system-fixture"


class ContentSystemFixtureTests(unittest.TestCase):
    def test_all_json_files_parse(self):
        json_files = sorted(FIXTURE.rglob("*.json"))
        self.assertTrue(json_files)
        for path in json_files:
            with self.subTest(path=path.relative_to(ROOT)):
                json.loads(path.read_text(encoding="utf-8"))

    def test_manifest_declares_required_systems_and_paths_exist(self):
        manifest = json.loads((FIXTURE / "manifest.json").read_text(encoding="utf-8"))
        required_systems = {
            "system_map",
            "hot_update",
            "route_context",
            "protocol_registry",
            "expert_routing",
            "memory_dogfood",
            "governance_boundary",
            "evidence_qc",
        }
        systems = {item["id"]: item for item in manifest["systems"]}
        self.assertTrue(required_systems.issubset(systems))
        self.assertEqual(manifest["bootstrap_order"], list(systems))

        for system_id, item in systems.items():
            with self.subTest(system=system_id):
                self.assertTrue(item["required"])
                self.assertTrue((FIXTURE / item["path"]).exists(), item["path"])

    def test_placeholders_are_instantiated(self):
        text = "\n".join(path.read_text(encoding="utf-8") for path in FIXTURE.rglob("*") if path.is_file())
        self.assertNotIn("{{SYSTEM_ID}}", text)
        self.assertNotIn("{{SYSTEM_NAME}}", text)
        self.assertNotIn("{{OWNER}}", text)
        self.assertNotIn("{{PROJECT_ROOT}}", text)
        self.assertNotIn("{{CREATED_AT}}", text)

        governance = json.loads((FIXTURE / "governance" / "aming-claw-project.json").read_text(encoding="utf-8"))
        self.assertEqual(governance["project_id"], "content-sys")
        self.assertEqual(governance["project_root"], "<repo-root>")

        manifest = json.loads((FIXTURE / "manifest.json").read_text(encoding="utf-8"))
        self.assertEqual(manifest["instantiation"]["system_id"], "content-sys")
        self.assertEqual(manifest["instantiation"]["system_name"], "Content Production System")
        self.assertEqual(manifest["instantiation"]["project_root"], "<repo-root>")

        system_map = json.loads((FIXTURE / "map" / "system-map.json").read_text(encoding="utf-8"))
        self.assertEqual(system_map["system_id"], "content-sys")
        self.assertEqual(system_map["system_name"], "Content Production System")
        self.assertEqual(system_map["owner"], "project-maintainer")

    def test_hot_update_watches_core_file_backed_systems(self):
        runtime_watch = json.loads((FIXTURE / "hot-update" / "runtime-watch.json").read_text(encoding="utf-8"))
        watch_ids = {item["id"] for item in runtime_watch["watch_sets"]}
        self.assertTrue(
            {
                "system_map",
                "route_context",
                "protocol_registry",
                "expert_routing",
                "memory_dogfood",
                "evidence_qc",
            }.issubset(watch_ids)
        )
        hot_model = runtime_watch["hot_update_model"]
        self.assertTrue(hot_model["file_backed_config_hot_loads"])
        self.assertTrue(hot_model["route_docs_hot_load"])
        self.assertFalse(hot_model["native_mcp_tool_shape_hot_loads"])
        self.assertFalse(hot_model["python_runtime_code_hot_loads"])

    def test_route_context_exposes_visible_alerts_and_role_policy(self):
        route_profiles = json.loads((FIXTURE / "route-context" / "route-profiles.json").read_text(encoding="utf-8"))
        alert_codes = {item["code"] for item in route_profiles["visible_alerts"]}
        self.assertIn("route_context_required", alert_codes)
        self.assertIn("observer_no_direct_implementation", alert_codes)
        self.assertIn("visible_injection_manifest_required", alert_codes)
        self.assertIn("runtime_freshness_required", alert_codes)
        self.assertIn("demo_repro_evaluation_required", alert_codes)

        observer_policy = route_profiles["action_policy_by_role"]["observer"]
        self.assertIn("dispatch_bounded_worker", observer_policy["allowed_actions"])
        self.assertIn("direct_file_edit", observer_policy["blocked_actions"])

        doc_paths = [FIXTURE / item["path"] for item in route_profiles["docs"]]
        for path in doc_paths:
            with self.subTest(path=path.relative_to(ROOT)):
                self.assertTrue(path.exists())

    def test_protocol_expert_memory_governance_and_evidence_layers_are_present(self):
        protocol_registry = json.loads((FIXTURE / "protocols" / "protocol-registry.json").read_text(encoding="utf-8"))
        expert_routing = json.loads((FIXTURE / "experts" / "expert-routing.json").read_text(encoding="utf-8"))
        memory_policy = json.loads((FIXTURE / "memory" / "memory-policy.json").read_text(encoding="utf-8"))
        governance = json.loads((FIXTURE / "governance" / "aming-claw-project.json").read_text(encoding="utf-8"))
        evidence = json.loads((FIXTURE / "evidence" / "evidence-policy.json").read_text(encoding="utf-8"))

        protocol_names = {item["name"] for item in protocol_registry["protocols"]}
        self.assertIn("content-sys.route.context.resolve.v1", protocol_names)
        self.assertIn("content-sys.expert.route.v1", protocol_names)
        self.assertIn("content-sys.demo.repro.evaluate.v1", protocol_names)

        lane_ids = {item["id"] for item in expert_routing["default_expert_lanes"]}
        self.assertTrue({"architecture", "governance", "qa_evidence"}.issubset(lane_ids))
        self.assertTrue(expert_routing["reason_outcome_packet"]["template_feedback_loop"]["store_reason_summary_and_hashes"])

        self.assertTrue(memory_policy["dogfood_feedback"]["capture_during_development"])
        self.assertTrue(memory_policy["boundaries"]["do_not_store_full_large_prompt_context"])

        self.assertTrue(governance["backlog"]["required_before_mutation"])
        self.assertTrue(governance["close_gate"]["surface_possible_doc_drift"])
        self.assertEqual(governance["observer_policy"]["observer_direct_implementation"], "blocked_by_default")

        gate_ids = {item["id"] for item in evidence["gates"]}
        self.assertTrue({"dispatch_gate", "merge_gate", "close_gate", "main_demo_candidate_gate"}.issubset(gate_ids))


if __name__ == "__main__":
    unittest.main()
