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
LIVE_ROUTE_ID = "content_sys_docker_live_ai_fixture"
LIVE_ROUTE_CONTEXT_HASH = "sha256:7f6f099d340b53a61e7ac534c66e78789a458de922c4804cc63db9c121c2fca7"
LIVE_PROMPT_CONTRACT_ID = "rprompt-0c7991745571345c"
LIVE_INJECTION_MANIFEST_HASH = "sha256:0a743a676f52aa6d2add16f1d589a751953a15cb68114dffd5edc4a2d54f74a0"
LIVE_RECEIPT_SCHEMA = "content_sys.provider_call_receipt.v1"
LIVE_LANE_SCHEMA = "content_sys.live_ai_lane_evidence.v1"
LIVE_REDACTION_SCHEMA = "content_sys.live_ai_redaction_report.v1"
LIVE_LOG_SCHEMA = "content_sys.live_ai_public_run_log.v1"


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
        self.assertIn(LIVE_ROUTE_ID, routes_by_id())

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

    def test_docker_context_fixture_remains_no_model_by_default(self):
        route = routes_by_id()["content_sys_docker_context_fixture"]
        [command] = route["commands"]
        [fixture] = route["fixtures"]

        self.assertEqual(route["execution_policy"]["live_ai"], "disabled")
        self.assertEqual(route["execution_policy"]["model_calls"], "forbidden")
        self.assertFalse(route["safety"]["live_ai"])
        self.assertFalse(route["safety"]["calls_models"])
        self.assertFalse(fixture["calls_models"])
        self.assertNotIn("--allow-live-ai", command["command"])
        self.assertNotIn("CONTENT_CONTEXT_LIVE_AI", command["env"])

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

    def test_live_docker_ai_route_requires_explicit_docker_live_ai_and_provider_flags(self):
        route = routes_by_id()[LIVE_ROUTE_ID]
        [command] = route["commands"]

        self.assertEqual(route["lane"], "docker_live_ai_observer_route")
        self.assertEqual(route["side_effect_class"], "docker_live_ai")
        self.assertFalse(route["execution_policy"]["autorun"])
        self.assertTrue(route["execution_policy"]["fail_closed"])
        self.assertEqual(
            route["execution_policy"]["requires_flags"],
            ["--allow-docker", "--allow-live-ai", "--provider"],
        )
        self.assertEqual(route["execution_policy"]["live_ai"], "operator_approved")
        self.assertEqual(
            route["execution_policy"]["model_calls"],
            "schema_proof_or_operator_provider_command_execution",
        )
        self.assertFalse(route["execution_policy"]["normal_tests_call_providers"])
        self.assertTrue(route["execution_policy"]["no_mock_fallback_success_path"])
        self.assertTrue(route["execution_policy"]["provider_required"])
        self.assertTrue(route["safety"]["docker"])
        self.assertTrue(route["safety"]["fresh_home"])
        self.assertTrue(route["safety"]["fresh_docker_runtime"])
        self.assertTrue(route["safety"]["live_ai"])
        self.assertTrue(route["safety"]["calls_models"])
        self.assertEqual(route["safety"]["raw_model_output_storage"], "forbidden")
        self.assertEqual(route["safety"]["raw_prompt_storage"], "forbidden")
        self.assertIn("--allow-docker", command["command"])
        self.assertIn("--allow-live-ai", command["command"])
        self.assertIn("--provider", command["command"])
        self.assertIn("fake-provider", command["command"])
        self.assertIn("--provider-mode", command["command"])
        self.assertIn("dry_run", command["command"])
        self.assertEqual(command["env"]["CONTENT_CONTEXT_LIVE_AI"], "1")
        self.assertEqual(command["env"]["CONTENT_CONTEXT_ROUTE_MODE"], "live_ai")

    def test_live_docker_ai_route_declares_route_refs_and_provider_receipt_schema(self):
        route = routes_by_id()[LIVE_ROUTE_ID]
        provider_execution = route["provider_execution"]
        artifacts = {artifact["id"]: artifact for artifact in route["artifacts"]}

        self.assertEqual(route["route_context"]["route_id"], LIVE_ROUTE_ID)
        self.assertEqual(
            route["route_context"]["route_context_hash"],
            LIVE_ROUTE_CONTEXT_HASH,
        )
        self.assertEqual(
            route["route_context"]["prompt_contract_id"],
            LIVE_PROMPT_CONTRACT_ID,
        )
        self.assertEqual(
            route["route_context"]["visible_injection_manifest_hash"],
            LIVE_INJECTION_MANIFEST_HASH,
        )
        self.assertEqual(
            route["route_refs"]["dispatch_route_id"],
            "route-20260601-6d44a3a771",
        )
        self.assertEqual(route["route_refs"]["manifest_route_id"], LIVE_ROUTE_ID)
        self.assertEqual(provider_execution["provider_backed"], "live_provider_only")
        self.assertTrue(provider_execution["provider_required"])
        self.assertIn("dry_run", provider_execution["provider_modes"])
        self.assertIn("fake_provider", provider_execution["provider_modes"])
        self.assertIn("receipt_only", provider_execution["provider_modes"])
        self.assertIn("live_provider", provider_execution["provider_modes"])
        self.assertEqual(
            provider_execution["schema_proof_modes"],
            ["dry_run", "fake_provider", "receipt_only"],
        )
        self.assertEqual(
            provider_execution["schema_proof_receipt_policy"],
            {
                "calls_models": False,
                "evidence_mode": "schema_proof",
                "provider_backed": False,
            },
        )
        self.assertEqual(provider_execution["normal_tests_provider_mode"], "dry_run")
        self.assertEqual(
            provider_execution["operator_e2e_provider_mode"],
            "live_provider",
        )
        self.assertEqual(
            provider_execution["live_provider_requires_flags"],
            ["--allow-docker", "--allow-live-ai", "--provider", "--provider-command"],
        )
        self.assertTrue(provider_execution["live_provider_requires_command"])
        self.assertTrue(provider_execution["live_provider_rejects_env_hash_only_proof"])
        self.assertIn(
            "fake-provider",
            provider_execution["live_provider_rejects_provider_labels"],
        )
        self.assertEqual(
            provider_execution["live_provider_receipt_policy"],
            {
                "calls_models": True,
                "command_value_stored": False,
                "credential_values_stored": False,
                "evidence_mode": "actual_provider_command_execution",
                "provider_backed": True,
                "raw_model_output_stored": False,
                "raw_prompt_stored": False,
            },
        )
        self.assertEqual(
            provider_execution["live_provider_storage_policy"],
            "hashes_and_receipts_only",
        )
        self.assertEqual(provider_execution["receipt_schema"], LIVE_RECEIPT_SCHEMA)
        self.assertIn("provider.command_hash", provider_execution["receipt_hash_fields"])
        self.assertIn("model_call.command_hash", provider_execution["receipt_hash_fields"])
        self.assertIn("model_call.exit_code", provider_execution["receipt_hash_fields"])
        self.assertIn("model_call.prompt_byte_count", provider_execution["receipt_hash_fields"])
        self.assertIn(
            "model_call.model_output_byte_count",
            provider_execution["receipt_hash_fields"],
        )
        self.assertIn("model_call.prompt_hash", provider_execution["receipt_hash_fields"])
        self.assertIn(
            "model_call.model_output_hash",
            provider_execution["receipt_hash_fields"],
        )
        self.assertIn(
            "model_call.provider_receipt_hash",
            provider_execution["receipt_hash_fields"],
        )
        self.assertIn(
            "model_call.call_proof_hash",
            provider_execution["receipt_hash_fields"],
        )
        self.assertEqual(
            provider_execution["raw_storage_policy"]["model_output_text"],
            "forbidden",
        )
        self.assertEqual(
            provider_execution["raw_storage_policy"]["prompt_text"],
            "forbidden",
        )
        self.assertEqual(
            provider_execution["raw_storage_policy"]["provider_command_value"],
            "forbidden",
        )
        self.assertEqual(
            provider_execution["provider_command_input"]["flag"],
            "--provider-command",
        )
        self.assertTrue(
            provider_execution["provider_command_input"]["command_hash_required"]
        )
        self.assertEqual(
            provider_execution["provider_command_input"]["command_value_storage"],
            "forbidden",
        )
        self.assertFalse(
            provider_execution["auth_boundary"]["credential_values_stored"]
        )
        self.assertFalse(provider_execution["auth_boundary"]["command_value_stored"])
        self.assertFalse(provider_execution["auth_boundary"]["auth_env_values_stored"])
        self.assertIn(
            "CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND",
            provider_execution["auth_boundary"]["allowed_env_names"],
        )
        self.assertIn(
            "CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS",
            provider_execution["auth_boundary"]["allowed_env_names"],
        )
        self.assertEqual(
            artifacts["live_ai_provider_receipt"]["schema_version"],
            LIVE_RECEIPT_SCHEMA,
        )

    def test_live_docker_ai_route_declares_privacy_and_concurrency_artifacts(self):
        route = routes_by_id()[LIVE_ROUTE_ID]
        evidence_ids = set(route["test_flow_route"]["evidence_ids"])
        evidence_requirements = {
            requirement["id"]: requirement
            for requirement in route["evidence_requirements"]
        }
        artifacts = {artifact["id"]: artifact for artifact in route["artifacts"]}
        concurrency = route["concurrency_evidence"]

        self.assertIn("provider_model_call_receipt", evidence_ids)
        self.assertIn("live_provider_call_proof_gate", evidence_ids)
        self.assertIn("live_ai_redaction_report", evidence_ids)
        self.assertIn("live_ai_lane_evidence", evidence_ids)
        self.assertIn("live_ai_public_run_log", evidence_ids)
        self.assertEqual(
            evidence_requirements["provider_model_call_receipt"]["expected"],
            LIVE_RECEIPT_SCHEMA,
        )
        self.assertIn(
            "operator-supplied provider command",
            evidence_requirements["live_provider_call_proof_gate"]["expected"],
        )
        self.assertEqual(
            evidence_requirements["live_ai_redaction_report"]["expected"],
            LIVE_REDACTION_SCHEMA,
        )
        self.assertEqual(
            evidence_requirements["live_ai_lane_evidence"]["expected"],
            LIVE_LANE_SCHEMA,
        )
        self.assertEqual(
            evidence_requirements["live_ai_public_run_log"]["expected"],
            LIVE_LOG_SCHEMA,
        )
        self.assertEqual(concurrency["schema_version"], LIVE_LANE_SCHEMA)
        self.assertTrue(concurrency["requires_lane_start_end"])
        self.assertTrue(concurrency["requires_overlap_windows"])
        self.assertFalse(concurrency["stores_raw_provider_payload"])
        self.assertIn("provider_receipt", concurrency["expected_lanes"])
        self.assertIn(
            "docker_runtime_provider_receipt_window",
            concurrency["expected_overlap_windows"],
        )
        self.assertEqual(
            artifacts["live_ai_lane_evidence"]["schema_version"],
            LIVE_LANE_SCHEMA,
        )
        self.assertEqual(
            artifacts["live_ai_redaction_report"]["schema_version"],
            LIVE_REDACTION_SCHEMA,
        )
        self.assertEqual(
            artifacts["live_ai_public_run_log"]["schema_version"],
            LIVE_LOG_SCHEMA,
        )


if __name__ == "__main__":
    unittest.main()
