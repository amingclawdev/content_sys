from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
FIXTURE_DIR = ROOT / "docker" / "content-context-fixture"
DOCKERFILE = FIXTURE_DIR / "Dockerfile"
RUN_SH = FIXTURE_DIR / "run.sh"
README = FIXTURE_DIR / "README.md"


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
        self.assertIn("CONTENT_CONTEXT_SOURCE_MODE:-mounted", text)
        self.assertIn("CONTENT_SYS_REF:-worktree", text)
        self.assertIn("AMING_CLAW_REF:-main", text)
        self.assertIn("/tmp/content-context-home", text)
        self.assertIn("python3 -m unittest discover -s tests", text)
        self.assertIn("test-scenario-manager.mjs", text)
        self.assertIn("content_sys_public_fixture_tests", text)

    def test_run_script_does_not_pass_host_environment_wholesale(self):
        text = RUN_SH.read_text(encoding="utf-8")

        self.assertIn("docker_args=(", text)
        self.assertIn("-e \"CONTENT_CONTEXT_FIXTURE_INSIDE=1\"", text)
        self.assertNotIn("--env-file", text)

    def test_readme_documents_main_replay_mode(self):
        text = README.read_text(encoding="utf-8")

        self.assertIn("Public Replay From Main", text)
        self.assertIn("CONTENT_CONTEXT_SOURCE_MODE=clone", text)
        self.assertIn("CONTENT_SYS_REF=main", text)
        self.assertIn("AMING_CLAW_REF=main", text)


if __name__ == "__main__":
    unittest.main()
