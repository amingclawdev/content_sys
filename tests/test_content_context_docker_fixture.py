from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "docker" / "content-context-fixture"
DOCKERFILE = FIXTURE_DIR / "Dockerfile"
RUN_SH = FIXTURE_DIR / "run.sh"
README = FIXTURE_DIR / "README.md"
DEMO_VISUALIZATION_PATH = "/artifacts/content-sys-demo-visualization.json"
DEMO_VISUALIZATION_SCHEMA = "content_sys.demo_visualization_evidence.v1"


class ContentContextDockerFixtureTests(unittest.TestCase):
    def test_fixture_files_exist(self):
        self.assertTrue(DOCKERFILE.is_file())
        self.assertTrue(RUN_SH.is_file())
        self.assertTrue(README.is_file())

    def test_dockerfile_builds_public_runtime(self):
        text = DOCKERFILE.read_text(encoding="utf-8")

        self.assertIn("FROM python:3.12-slim", text)
        self.assertIn("git", text)
        self.assertIn("nodejs", text)
        self.assertIn("ENTRYPOINT", text)
        self.assertIn("/fixture/run.sh", text)

    def test_run_script_keeps_container_context_explicit(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn("CONTENT_CONTEXT_FIXTURE_INSIDE", text)
        self.assertIn("CONTENT_CONTEXT_GOVERNANCE_MODE", text)
        self.assertIn("in_container_fresh_service", text)
        self.assertIn("CONTENT_CONTEXT_ROUTE_CONTEXT_HASH", text)
        self.assertIn("CONTENT_CONTEXT_PROMPT_CONTRACT_ID", text)
        self.assertIn("export CONTENT_CONTEXT_ROUTE_CONTEXT_HASH", text)
        self.assertIn("export CONTENT_CONTEXT_PROMPT_CONTRACT_ID", text)
        self.assertIn("CONTENT_CONTEXT_SOURCE_MODE:-mounted", text)
        self.assertIn("CONTENT_SYS_REF:-worktree", text)
        self.assertIn("AMING_CLAW_REF:-main", text)
        self.assertIn("/tmp/content-context-home", text)
        self.assertIn("python3 -m unittest discover -s tests", text)
        self.assertIn("test-scenario-manager.mjs", text)
        self.assertIn("content_sys_public_fixture_tests", text)

    def test_report_schema_declares_container_governance_boundary(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn('"container_governance"', text)
        self.assertIn('"mode": "in_container_fresh_service"', text)
        self.assertIn('"governs": "external_content_sys_only"', text)
        self.assertIn('"governed_project"', text)
        self.assertIn('"project_id": "content-sys"', text)
        self.assertIn('"root": str(content_root)', text)
        self.assertIn('"self_graph_required": False', text)
        self.assertIn('"local_memory_dependency": False', text)
        self.assertIn('/api/graph-governance/{project}/status', text)
        self.assertIn('/api/wf/{project}/preflight-check', text)
        self.assertIn('record_status "$preflight_path" "not_run" "bootstrap failed"', text)

    def test_run_script_emits_normalized_demo_visualization_evidence_artifact(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn(DEMO_VISUALIZATION_PATH, text)
        self.assertIn(DEMO_VISUALIZATION_SCHEMA, text)
        self.assertIn('"schema_version": "content_sys.demo_visualization_evidence.v1"', text)
        self.assertIn('"artifact_id"', text)
        self.assertIn('"scenario_id"', text)
        self.assertIn('"route_identity"', text)
        self.assertIn("CONTENT_CONTEXT_ROUTE_ID", text)
        self.assertIn("CONTENT_CONTEXT_ROUTE_CONTEXT_HASH", text)
        self.assertIn("CONTENT_CONTEXT_PROMPT_CONTRACT_ID", text)
        self.assertIn("CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH", text)
        self.assertIn("hashlib.sha256", text)
        self.assertIn('health.get("ok") is True or health.get("status") == "ok"', text)
        for field in [
            '"status_cards"',
            '"timeline_events"',
            '"artifact_refs"',
            '"privacy_boundary"',
            '"frontend_display_contract"',
        ]:
            with self.subTest(field=field):
                self.assertIn(field, text)

    def test_summary_references_demo_visualization_with_digest_status(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn(DEMO_VISUALIZATION_PATH, text)
        self.assertIn('summary["demo_visualization', text)
        self.assertIn('visualization_ref["path"]', text)
        self.assertIn('visualization_ref["status"]', text)
        self.assertIn('visualization_ref.get("digest"', text)

    def test_no_aming_claw_self_graph_is_required_for_fixture(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn('"self_graph_required": False', text)
        self.assertNotIn("--project-root \"$aming_root\"", text)
        self.assertNotIn("--project-id aming-claw", text)
        self.assertNotIn("--project-id=aming-claw", text)

    def test_run_script_does_not_pass_host_environment_wholesale(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn("docker_args=(", text)
        self.assertIn("-e \"CONTENT_CONTEXT_FIXTURE_INSIDE=1\"", text)
        self.assertNotIn("--env-file", text)
        self.assertNotIn("-e \"HOME=", text)
        self.assertNotIn("-e HOME", text)
        self.assertNotIn("-e \"PATH=", text)
        self.assertNotIn("-e PATH", text)

        allowed_env = {
            "AMING_CLAW_REF",
            "AMING_CLAW_REPO",
            "AMING_CLAW_SOURCE",
            "CONTENT_CONTEXT_FIXTURE_INSIDE",
            "CONTENT_CONTEXT_GOVERNANCE_MODE",
            "CONTENT_CONTEXT_PROMPT_CONTRACT_ID",
            "CONTENT_CONTEXT_ROUTE_CONTEXT_HASH",
            "CONTENT_CONTEXT_ROUTE_ID",
            "CONTENT_CONTEXT_SOURCE_MODE",
            "CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH",
            "CONTENT_SYS_REF",
            "CONTENT_SYS_REPO",
            "CONTENT_SYS_SOURCE",
        }
        passed_env = set(re.findall(r'-e "([A-Z0-9_]+)(?:=|")', text))
        self.assertLessEqual(passed_env, allowed_env)

    def test_readme_documents_main_replay_mode(self):
        text = README.read_text(encoding="utf-8")

        self.assertIn("Public Replay From Main", text)
        self.assertIn("CONTENT_CONTEXT_SOURCE_MODE=clone", text)
        self.assertIn("CONTENT_SYS_REF=main", text)
        self.assertIn("AMING_CLAW_REF=main", text)


if __name__ == "__main__":
    unittest.main()
