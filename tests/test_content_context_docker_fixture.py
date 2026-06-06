from pathlib import Path
import json
import os
import re
import subprocess
import tempfile
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "docker" / "content-context-fixture"
DOCKERFILE = FIXTURE_DIR / "Dockerfile"
RUN_SH = FIXTURE_DIR / "run.sh"
README = FIXTURE_DIR / "README.md"
DEMO_VISUALIZATION_PATH = "/artifacts/content-sys-demo-visualization.json"
DEMO_VISUALIZATION_SCHEMA = "content_sys.demo_visualization_evidence.v1"
LIVE_PROVIDER_RECEIPT_PATH = "/artifacts/content-sys-live-ai-provider-receipt.json"
LIVE_LANE_EVIDENCE_PATH = "/artifacts/content-sys-live-ai-lane-evidence.json"
LIVE_REDACTION_REPORT_PATH = "/artifacts/content-sys-live-ai-redaction-report.json"
LIVE_PUBLIC_RUN_LOG_PATH = "/artifacts/content-sys-live-ai-public-run-log.json"
LIVE_RECEIPT_SCHEMA = "content_sys.provider_call_receipt.v1"
LIVE_LANE_SCHEMA = "content_sys.live_ai_lane_evidence.v1"
LIVE_REDACTION_SCHEMA = "content_sys.live_ai_redaction_report.v1"
LIVE_LOG_SCHEMA = "content_sys.live_ai_public_run_log.v1"


def fixture_subprocess_env(extra=None):
    env = os.environ.copy()
    fixture_inside = env.get("CONTENT_CONTEXT_FIXTURE_INSIDE")
    for key in list(env):
        if key.startswith("CONTENT_CONTEXT_"):
            env.pop(key)
    if fixture_inside:
        env["CONTENT_CONTEXT_FIXTURE_INSIDE"] = fixture_inside
    if extra:
        env.update(extra)
    return env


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

    def test_live_route_gate_fails_closed_without_explicit_flags(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn("validate_live_route_gate", text)
        self.assertIn("live_route_requested", text)
        self.assertIn("CONTENT_CONTEXT_DOCKER_FLAG_PRESENT", text)
        self.assertIn("CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT", text)
        self.assertIn("CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT", text)
        self.assertIn("--allow-docker", text)
        self.assertIn("--allow-live-ai", text)
        self.assertIn("--provider", text)
        self.assertIn("live route failed closed", text)
        self.assertIn("unsupported provider mode", text)
        self.assertIn("dry_run|fake_provider|receipt_only|live_provider", text)
        self.assertIn("CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND", text)
        self.assertIn("CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS", text)
        self.assertIn("--provider-command", text)
        self.assertIn("--provider-timeout-seconds", text)
        self.assertIn("fake-provider cannot be used with live_provider", text)
        self.assertIn("missing provider command", text)

    def test_live_provider_mode_fails_closed_without_provider_command(self):
        result = subprocess.run(
            [
                "bash",
                str(RUN_SH),
                "--allow-docker",
                "--allow-live-ai",
                "--provider",
                "real-provider",
                "--provider-mode",
                "live_provider",
            ],
            cwd=ROOT,
            env=fixture_subprocess_env(),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("missing provider command", result.stderr)

    def test_live_provider_mode_rejects_legacy_hash_only_proof(self):
        hash_ref = "sha256:" + ("a" * 64)
        env = fixture_subprocess_env(
            {
                "CONTENT_CONTEXT_LIVE_PROVIDER_RECEIPT_HASH": hash_ref,
                "CONTENT_CONTEXT_LIVE_PROVIDER_PROMPT_HASH": hash_ref,
                "CONTENT_CONTEXT_LIVE_PROVIDER_MODEL_OUTPUT_HASH": hash_ref,
                "CONTENT_CONTEXT_LIVE_PROVIDER_CALL_PROOF_HASH": hash_ref,
            }
        )
        result = subprocess.run(
            [
                "bash",
                str(RUN_SH),
                "--allow-docker",
                "--allow-live-ai",
                "--provider",
                "real-provider",
                "--provider-mode",
                "live_provider",
            ],
            cwd=ROOT,
            env=env,
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("missing provider command", result.stderr)

    def test_live_provider_mode_rejects_fake_provider_even_with_command(self):
        result = subprocess.run(
            [
                "bash",
                str(RUN_SH),
                "--allow-docker",
                "--allow-live-ai",
                "--provider",
                "fake-provider",
                "--provider-mode",
                "live_provider",
                "--provider-command",
                "printf ok",
            ],
            cwd=ROOT,
            env=fixture_subprocess_env(),
            text=True,
            stdout=subprocess.PIPE,
            stderr=subprocess.PIPE,
            check=False,
        )

        self.assertEqual(result.returncode, 2)
        self.assertIn("fake-provider cannot be used with live_provider", result.stderr)

    def test_live_route_emits_provider_receipt_redaction_and_lane_evidence(self):
        text = RUN_SH.read_text(encoding="utf-8")

        for path in [
            LIVE_PROVIDER_RECEIPT_PATH,
            LIVE_LANE_EVIDENCE_PATH,
            LIVE_REDACTION_REPORT_PATH,
            LIVE_PUBLIC_RUN_LOG_PATH,
        ]:
            with self.subTest(path=path):
                self.assertIn(path, text)
        for schema in [
            LIVE_RECEIPT_SCHEMA,
            LIVE_LANE_SCHEMA,
            LIVE_REDACTION_SCHEMA,
            LIVE_LOG_SCHEMA,
        ]:
            with self.subTest(schema=schema):
                self.assertIn(schema, text)
        self.assertIn('"evidence_mode": evidence_mode', text)
        self.assertIn('"calls_models": model_call_mode', text)
        self.assertIn('"provider_backed": provider_backed', text)
        self.assertIn('"auth_reuse_mode": auth_reuse_mode', text)
        self.assertIn('"auth_reused_from_host": auth_reused_from_host', text)
        self.assertIn('evidence_mode = "schema_proof"', text)
        self.assertIn('model_call_mode = False', text)
        self.assertIn('provider_backed = False', text)
        self.assertIn('evidence_mode = "actual_provider_command_execution"', text)
        self.assertIn('model_call_mode = True', text)
        self.assertIn('provider_backed = True', text)
        self.assertIn('"proof_source": proof_source', text)
        self.assertIn('"schema_proof_only": not live_provider', text)
        self.assertIn('"provider_receipt_hash"', text)
        self.assertIn('"call_proof_hash"', text)
        self.assertIn('"receipt_hash"', text)
        self.assertIn('"command_hash"', text)
        self.assertIn('"command_value_stored": False', text)
        self.assertIn('"exit_code": provider_exit_code', text)
        self.assertIn('"prompt_byte_count": prompt_byte_count', text)
        self.assertIn('"model_output_byte_count": model_output_byte_count', text)
        self.assertIn('"model_call.prompt_hash"', text)
        self.assertIn('"model_call.model_output_hash"', text)
        self.assertIn('"overlap_windows"', text)
        self.assertIn('"raw_model_output_stored": False', text)
        self.assertIn('"raw_prompt_stored": False', text)
        self.assertIn('"credential_values_stored": False', text)
        self.assertIn("json_live_ai_evidence", text)
        self.assertIn("attach_live_ai_refs", text)

    def test_live_provider_prompt_is_public_codex_session_replay(self):
        text = RUN_SH.read_text(encoding="utf-8")

        for expected in [
            "Public content-sys Docker replay prompt for a local Codex session.",
            "Use this same prompt inside Docker or directly in your own local Codex session.",
            "The Docker CLI/provider command is only a verification harness that forwards this prompt on stdin; it is not the primary user experience.",
            "Return a short public-safe replay acknowledgement and summary; no private context is needed.",
            "Do not use image generation.",
            "Do not include credentials, private host paths, raw route memory, real media URLs, or raw provider output persistence.",
            "Route id:",
            "Provider label:",
            "Provider mode:",
            "Model label:",
        ]:
            with self.subTest(expected=expected):
                self.assertIn(expected, text)

    def test_live_ai_redaction_report_scans_public_artifact_contents(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn("def scan_public_artifacts", text)
        self.assertIn("public_auth_metadata_names", text)
        self.assertIn("CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE", text)
        self.assertIn('path.read_text(encoding="utf-8", errors="replace")', text)
        self.assertIn("scan_paths = [receipt_path, lane_path, log_path]", text)
        self.assertIn("scan_paths.append(summary_path)", text)
        self.assertIn('"scan": scan_result', text)
        self.assertIn('"status": "passed" if scan_result["passed"] else "failed"', text)
        self.assertIn('raise SystemExit(2)', text)
        for rule_id in [
            "raw_prompt.full_prompt",
            "raw_prompt.sentinel_line",
            "raw_model_output.stdout_text",
            "raw_provider_stderr.stderr_text",
            "provider_command.value",
            "credential.auth_env_value",
            "credential.openai_key",
            "credential.github_token",
            "credential.aws_access_key",
            "credential.named_secret",
        ]:
            with self.subTest(rule_id=rule_id):
                self.assertIn(rule_id, text)

    def test_live_provider_evidence_builder_success_probe_redacts_raw_values(self):
        text = RUN_SH.read_text(encoding="utf-8")
        match = re.search(
            r"json_live_ai_evidence\(\).*?<<'PY'\n(.*?)\nPY\n}",
            text,
            re.DOTALL,
        )
        self.assertIsNotNone(match)
        builder_code = match.group(1)
        command = (
            "python3 -c 'import sys; sys.stdin.read(); "
            "print(\"PUBLIC_SAFE_MODEL_OUTPUT_12345\")'"
        )
        raw_output = "PUBLIC_SAFE_MODEL_OUTPUT_12345"

        with tempfile.TemporaryDirectory() as tmp:
            tmp_path = Path(tmp)
            summary_path = tmp_path / "summary.json"
            receipt_path = tmp_path / "receipt.json"
            lane_path = tmp_path / "lane.json"
            redaction_path = tmp_path / "redaction.json"
            log_path = tmp_path / "log.json"
            summary_path.write_text('{"live_ai": {}}\n', encoding="utf-8")
            env = {
                **fixture_subprocess_env(),
                "CONTENT_CONTEXT_LIVE_AI": "1",
                "CONTENT_CONTEXT_PROVIDER": "real-provider",
                "CONTENT_CONTEXT_PROVIDER_MODE": "live_provider",
                "CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE": "AUTH_REUSED_FROM_HOST",
                "CONTENT_CONTEXT_MODEL": "public-demo-model",
                "CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND": command,
                "CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS": "10",
                "CONTENT_CONTEXT_ROUTE_ID": "content_sys_docker_live_ai_fixture",
                "CONTENT_CONTEXT_ROUTE_CONTEXT_HASH": "sha256:7f6f099d340b53a61e7ac534c66e78789a458de922c4804cc63db9c121c2fca7",
                "CONTENT_CONTEXT_PROMPT_CONTRACT_ID": "rprompt-0c7991745571345c",
                "CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH": "sha256:0a743a676f52aa6d2add16f1d589a751953a15cb68114dffd5edc4a2d54f74a0",
            }
            result = subprocess.run(
                [
                    "python3",
                    "-c",
                    builder_code,
                    str(summary_path),
                    str(receipt_path),
                    str(lane_path),
                    str(redaction_path),
                    str(log_path),
                ],
                cwd=ROOT,
                env=env,
                text=True,
                stdout=subprocess.PIPE,
                stderr=subprocess.PIPE,
                check=False,
            )

            self.assertEqual(result.returncode, 0, result.stderr)
            receipt = json.loads(receipt_path.read_text(encoding="utf-8"))
            redaction = json.loads(redaction_path.read_text(encoding="utf-8"))
            emitted_text = "\n".join(
                path.read_text(encoding="utf-8")
                for path in [receipt_path, lane_path, redaction_path, log_path, summary_path]
            )

        self.assertEqual(receipt["evidence_mode"], "actual_provider_command_execution")
        self.assertTrue(receipt["model_call"]["provider_backed"])
        self.assertEqual(receipt["provider"]["auth_reuse_mode"], "AUTH_REUSED_FROM_HOST")
        self.assertTrue(receipt["provider"]["auth_reused_from_host"])
        self.assertEqual(receipt["provider"]["command_value_stored"], False)
        self.assertEqual(redaction["status"], "passed")
        self.assertEqual(redaction["scan"]["violation_count"], 0)
        self.assertNotIn(command, emitted_text)
        self.assertNotIn(raw_output, emitted_text)
        self.assertNotIn("Public content-sys Docker replay prompt for a local Codex session.", emitted_text)
        self.assertNotIn("Do not use image generation.", emitted_text)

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
            "CONTENT_CONTEXT_AMING_CLAW_ROOT",
            "CONTENT_CONTEXT_FIXTURE_INSIDE",
            "CONTENT_CONTEXT_GOVERNANCE_MODE",
            "CONTENT_CONTEXT_GOVERNANCE_RUNTIME",
            "CONTENT_CONTEXT_DOCKER_FLAG_PRESENT",
            "CONTENT_CONTEXT_LIVE_AI",
            "CONTENT_CONTEXT_LIVE_AI_FLAG_PRESENT",
            "CONTENT_CONTEXT_LIVE_PROVIDER_COMMAND",
            "CONTENT_CONTEXT_LIVE_PROVIDER_TIMEOUT_SECONDS",
            "CONTENT_CONTEXT_MODEL",
            "CONTENT_CONTEXT_PROMPT_CONTRACT_ID",
            "CONTENT_CONTEXT_PROVIDER",
            "CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE",
            "CONTENT_CONTEXT_PROVIDER_FLAG_PRESENT",
            "CONTENT_CONTEXT_PROVIDER_MODE",
            "CONTENT_CONTEXT_ROUTE_PLAN_SCENARIO",
            "CONTENT_CONTEXT_ROUTE_MODE",
            "CONTENT_CONTEXT_ROUTE_CONTEXT_HASH",
            "CONTENT_CONTEXT_ROUTE_ID",
            "CONTENT_CONTEXT_SOURCE_MODE",
            "CONTENT_CONTEXT_VISIBLE_INJECTION_MANIFEST_HASH",
            "CONTENT_CONTEXT_WORKSPACE_ROOT",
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

    def test_readme_documents_deterministic_and_live_ai_boundaries(self):
        text = README.read_text(encoding="utf-8")

        self.assertIn("default route is deterministic and no-model", text)
        self.assertIn("Operator-Approved Live AI Route", text)
        self.assertIn("--allow-docker", text)
        self.assertIn("--allow-live-ai", text)
        self.assertIn("--provider fake-provider", text)
        self.assertIn("--provider-mode live_provider", text)
        self.assertIn("--provider-command", text)
        self.assertIn("schema proof only", text)
        self.assertIn("provider_backed=false", text)
        self.assertIn("calls_models=false", text)
        self.assertIn("evidence_mode=schema_proof", text)
        self.assertIn("actual_provider_command_execution", text)
        self.assertIn("Pre-supplied prompt/output/receipt/call-proof hashes are not accepted", text)
        self.assertIn("`fake-provider` is rejected with `live_provider`", text)
        self.assertIn("provider_backed=true", text)
        self.assertIn("calls_models=true", text)
        self.assertIn("only hashes, route refs", text)
        self.assertIn("byte counts", text)
        self.assertIn("auth-bearing values and provider command values are never written", text.lower())
        self.assertIn("provider command values are never written", text.lower())
        self.assertIn("CONTENT_CONTEXT_PROVIDER_AUTH_REUSE_MODE=AUTH_REUSED_FROM_HOST", text)
        self.assertIn("auth-reuse mode", text)
        self.assertIn("public Docker replay prompt for a local Codex session", text)
        self.assertIn("their own local Codex session", text)
        self.assertIn("verification harness for the same prompt, not the primary UX", text)
        self.assertIn("public-safe replay acknowledgement and summary", text)
        self.assertIn("forbids image generation", text)
        self.assertIn("private host paths", text)
        self.assertIn("raw route memory", text)
        self.assertIn("real media URLs", text)
        self.assertIn("raw provider output persistence", text)
        self.assertIn("no raw prompt text", text.lower())
        self.assertIn("no raw model output text", text.lower())
        self.assertIn(LIVE_PROVIDER_RECEIPT_PATH, text)
        self.assertIn(LIVE_LANE_EVIDENCE_PATH, text)
        self.assertIn(LIVE_REDACTION_REPORT_PATH, text)
        self.assertIn(LIVE_PUBLIC_RUN_LOG_PATH, text)


if __name__ == "__main__":
    unittest.main()
