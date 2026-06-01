import json
from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
TEST_ROUTES = ROOT / ".aming-claw" / "test-routes.json"
DEMO_VISUALIZATION_PATH = "/artifacts/content-sys-demo-visualization.json"
DEMO_VISUALIZATION_SCHEMA = "content_sys.demo_visualization_evidence.v1"
DEMO_ROUTE_ID = "content_sys_docker_context_fixture"
DEMO_ROUTE_CONTEXT_HASH = "sha256:1e768f87eca75260e4b8516550bd66e23b541cfe138d5a28b692d83aa91fd8f3"
DEMO_PROMPT_CONTRACT_ID = "content_sys.docker_context_fixture.v1"
DEMO_INJECTION_MANIFEST_HASH = "sha256:029f833c734ca401668a9ab476972f308fcbded0ad95561d1dd5893dd7969777"


def routes_by_id():
    manifest = json.loads(TEST_ROUTES.read_text(encoding="utf-8"))
    return {route["id"]: route for route in manifest["routes"]}


class AmingClawTestRouteTests(unittest.TestCase):
    def test_public_fixture_route_manifest_exists(self):
        manifest = json.loads(TEST_ROUTES.read_text(encoding="utf-8"))

        self.assertEqual(manifest["schema_version"], 1)
        self.assertEqual(manifest["project_id"], "content-sys")
        self.assertIn("content_sys_public_fixture_tests", routes_by_id())
        self.assertIn("content_sys_docker_context_fixture", routes_by_id())

    def test_public_fixture_route_is_deterministic_and_public_safe(self):
        route = routes_by_id()["content_sys_public_fixture_tests"]

        self.assertEqual(route["id"], "content_sys_public_fixture_tests")
        self.assertEqual(route["lane"], "fixture_only")
        self.assertEqual(route["runner"], "commands")
        self.assertEqual(route["side_effect_class"], "read")
        self.assertEqual(route["execution_policy"]["model_calls"], "forbidden")
        self.assertEqual(route["execution_policy"]["live_ai"], "disabled")
        self.assertEqual(route["execution_policy"]["requires_flags"], [])
        self.assertFalse(route["safety"]["calls_models"])
        self.assertFalse(route["safety"]["live_ai"])
        self.assertFalse(route["safety"]["network"])
        self.assertFalse(route["safety"]["docker"])

    def test_public_fixture_route_runs_project_unittests(self):
        route = routes_by_id()["content_sys_public_fixture_tests"]
        [command] = route["commands"]

        self.assertEqual(command["cwd"], "external_project")
        self.assertEqual(
            command["command"],
            ["python3", "-m", "unittest", "discover", "-s", "tests"],
        )
        self.assertIn("public_safety_scan", route["test_flow_route"]["evidence_ids"])

    def test_docker_context_fixture_is_operator_gated(self):
        route = routes_by_id()["content_sys_docker_context_fixture"]

        self.assertEqual(route["lane"], "docker_fixture")
        self.assertEqual(route["side_effect_class"], "docker_fixture")
        self.assertEqual(route["target_ref"], "main")
        self.assertFalse(route["execution_policy"]["autorun"])
        self.assertEqual(route["execution_policy"]["requires_flags"], ["--allow-docker"])
        self.assertEqual(route["execution_policy"]["model_calls"], "forbidden")
        self.assertEqual(route["execution_policy"]["live_ai"], "disabled")
        self.assertTrue(route["safety"]["docker"])
        self.assertTrue(route["safety"]["fresh_home"])
        self.assertFalse(route["safety"]["calls_models"])
        self.assertFalse(route["safety"]["live_ai"])
        self.assertFalse(route["safety"]["local_memory_dependency"])
        self.assertEqual(route["dependencies"][0]["id"], "docker_fixture")
        self.assertEqual(route["dependencies"][0]["kind"], "capability")

    def test_docker_context_fixture_declares_container_governance_boundary(self):
        route = routes_by_id()["content_sys_docker_context_fixture"]
        evidence_ids = set(route["test_flow_route"]["evidence_ids"])
        artifacts = {artifact["id"]: artifact for artifact in route["artifacts"]}

        self.assertEqual(route["route_context"]["mode"], "docker_fixture")
        self.assertEqual(route["route_context"]["route_id"], DEMO_ROUTE_ID)
        self.assertEqual(
            route["route_context"]["route_context_hash"],
            DEMO_ROUTE_CONTEXT_HASH,
        )
        self.assertEqual(
            route["route_context"]["prompt_contract_id"],
            DEMO_PROMPT_CONTRACT_ID,
        )
        self.assertEqual(
            route["route_context"]["visible_injection_manifest_hash"],
            DEMO_INJECTION_MANIFEST_HASH,
        )
        self.assertIn("container_governance", evidence_ids)
        self.assertIn("governed_project", evidence_ids)
        self.assertIn("self_graph_not_required", evidence_ids)
        self.assertEqual(
            artifacts["content_context_fixture_summary"]["kind"],
            "container_json_summary",
        )
        self.assertIn(
            "container_governance",
            artifacts["content_context_fixture_summary"]["description"],
        )
        self.assertIn(
            "governed_project",
            artifacts["content_context_fixture_summary"]["description"],
        )

    def test_docker_context_fixture_exposes_demo_visualization_evidence(self):
        route = routes_by_id()["content_sys_docker_context_fixture"]
        evidence_ids = set(route["test_flow_route"]["evidence_ids"])
        evidence_requirements = {
            requirement["id"]: requirement
            for requirement in route["evidence_requirements"]
        }
        artifacts = {artifact["id"]: artifact for artifact in route["artifacts"]}

        self.assertIn("demo_visualization_evidence", evidence_ids)
        self.assertEqual(
            evidence_requirements["demo_visualization_evidence"]["kind"],
            "container_json_artifact",
        )
        self.assertEqual(
            evidence_requirements["demo_visualization_evidence"]["expected"],
            DEMO_VISUALIZATION_SCHEMA,
        )
        self.assertEqual(
            artifacts["demo_visualization_evidence"]["path"],
            DEMO_VISUALIZATION_PATH,
        )
        self.assertEqual(
            artifacts["demo_visualization_evidence"]["schema_version"],
            DEMO_VISUALIZATION_SCHEMA,
        )
        self.assertIn(
            "frontend display contract",
            artifacts["demo_visualization_evidence"]["description"],
        )

    def test_docker_context_fixture_uses_main_ref_controls(self):
        route = routes_by_id()["content_sys_docker_context_fixture"]
        [command] = route["commands"]

        self.assertEqual(
            command["command"],
            ["bash", "docker/content-context-fixture/run.sh"],
        )
        self.assertEqual(command["env"]["CONTENT_CONTEXT_SOURCE_MODE"], "mounted")
        self.assertIn("CONTENT_CONTEXT_GOVERNANCE_MODE", command["env"])
        self.assertEqual(
            command["env"]["CONTENT_CONTEXT_GOVERNANCE_MODE"],
            "in_container_fresh_service",
        )
        self.assertEqual(command["env"]["CONTENT_CONTEXT_ROUTE_ID"], DEMO_ROUTE_ID)
        self.assertEqual(
            command["env"]["CONTENT_CONTEXT_ROUTE_CONTEXT_HASH"],
            DEMO_ROUTE_CONTEXT_HASH,
        )
        self.assertEqual(
            command["env"]["CONTENT_CONTEXT_PROMPT_CONTRACT_ID"],
            DEMO_PROMPT_CONTRACT_ID,
        )
        self.assertEqual(
            command["env"]["CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH"],
            DEMO_INJECTION_MANIFEST_HASH,
        )
        self.assertEqual(command["env"]["CONTENT_SYS_REF"], "worktree")
        self.assertEqual(command["env"]["AMING_CLAW_REF"], "main")
        self.assertIn("bootstrap_gate_probe", route["test_flow_route"]["evidence_ids"])


if __name__ == "__main__":
    unittest.main()
