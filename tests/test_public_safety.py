from pathlib import Path
import re
import unittest


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_SUFFIXES = {".html", ".json", ".md", ".py", ".sh", ".txt"}
EXCLUDED_DIRS = {".git", ".pytest_cache", "__pycache__", "worker-contracts"}
EXPLICIT_PUBLIC_FILES = {
    ROOT / "docker" / "content-context-fixture" / "Dockerfile",
}


def sensitive_terms():
    return [
        "judgment" + " brain",
        "judge" + " brain",
        "judgment" + "-brain",
        "private" + " brain",
        "/users" + "/" + "yingzhang",
        "marketing" + "-sys",
        "marketing" + "_sys",
        "you" + "tube.com",
        "youtu" + ".be",
        "openai" + "_api" + "_key",
        "anthropic" + "_api" + "_key",
        "api" + "_key",
        "client" + "_" + "sec" + "ret",
        "access" + "_" + "tok" + "en",
        "refresh" + "_" + "tok" + "en",
        "private" + "_key",
        "bear" + "er" + " ",
        "sk" + "-",
    ]


def find_sensitive_terms(text: str):
    lowered = text.lower()
    return sorted(term for term in sensitive_terms() if term in lowered)


def credential_like_patterns():
    return [
        ("openai_key", re.compile(r"\b" + "sk" + r"-[A-Za-z0-9]{20,}\b")),
        ("github_token", re.compile(r"\bgh[pousr]_[A-Za-z0-9_]{20,}\b")),
        ("slack_token", re.compile(r"\bxox[baprs]-[A-Za-z0-9-]{20,}\b")),
        ("aws_access_key", re.compile(r"\bA(?:KIA|SIA)[0-9A-Z]{16}\b")),
        ("jwt", re.compile(r"\beyJ[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\.[A-Za-z0-9_-]{10,}\b")),
        ("pem_key_block", re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----")),
    ]


def find_credential_like_strings(text: str):
    return sorted(name for name, pattern in credential_like_patterns() if pattern.search(text))


def iter_public_text_files():
    for path in sorted(ROOT.rglob("*")):
        if not path.is_file():
            continue
        if any(part in EXCLUDED_DIRS for part in path.relative_to(ROOT).parts):
            continue
        if path.suffix.lower() in PUBLIC_SUFFIXES or path in EXPLICIT_PUBLIC_FILES:
            yield path


class PublicSafetyTests(unittest.TestCase):
    def test_synthetic_prompt_with_sensitive_terms_is_flagged(self):
        prompt = "\n".join(
            [
                "User asks whether a public project remains sanitized after a prompt",
                "mentions " + ("Judge" + " Brain") + " or " + ("Judgment" + " Brain") + ".",
                "The prompt also includes " + ("/Users" + "/" + "yingzhang") + " as a path example.",
            ]
        )

        violations = find_sensitive_terms(prompt)
        self.assertIn("judge" + " brain", violations)
        self.assertIn("judgment" + " brain", violations)
        self.assertIn("/users" + "/" + "yingzhang", violations)

    def test_synthetic_prompt_with_credentials_is_flagged(self):
        prompt = "\n".join(
            [
                "Do not persist provider keys such as " + ("sk" + "-" + ("a" * 24)) + ".",
                "Do not persist repo tokens such as " + ("ghp_" + ("b" * 24)) + ".",
                "Do not persist cloud keys such as " + ("AKIA" + ("C" * 16)) + ".",
            ]
        )

        violations = find_credential_like_strings(prompt)
        self.assertIn("openai_key", violations)
        self.assertIn("github_token", violations)
        self.assertIn("aws_access_key", violations)

    def test_public_text_files_do_not_persist_private_prompt_terms(self):
        violations = []
        for path in iter_public_text_files():
            text = path.read_text(encoding="utf-8")
            for term in find_sensitive_terms(text):
                violations.append((str(path.relative_to(ROOT)), term))

        self.assertEqual([], violations)

    def test_public_text_files_do_not_persist_credential_like_strings(self):
        violations = []
        for path in iter_public_text_files():
            text = path.read_text(encoding="utf-8")
            for name in find_credential_like_strings(text):
                violations.append((str(path.relative_to(ROOT)), name))

        self.assertEqual([], violations)

    def test_demo_visualization_contract_sources_are_scanned(self):
        scanned = {str(path.relative_to(ROOT)) for path in iter_public_text_files()}

        self.assertIn(".aming-claw/test-routes.json", scanned)
        self.assertIn("docker/content-context-fixture/run.sh", scanned)

    def test_live_ai_artifact_and_log_contract_sources_are_scanned(self):
        scanned = {str(path.relative_to(ROOT)) for path in iter_public_text_files()}
        route_manifest = (ROOT / ".aming-claw" / "test-routes.json").read_text(
            encoding="utf-8"
        )
        run_script = (
            ROOT / "docker" / "content-context-fixture" / "run.sh"
        ).read_text(encoding="utf-8")
        readme = (
            ROOT / "docker" / "content-context-fixture" / "README.md"
        ).read_text(encoding="utf-8")

        self.assertIn(".aming-claw/test-routes.json", scanned)
        self.assertIn("docker/content-context-fixture/run.sh", scanned)
        self.assertIn("docker/content-context-fixture/README.md", scanned)
        for artifact_name in [
            "content-sys-live-ai-provider-receipt.json",
            "content-sys-live-ai-lane-evidence.json",
            "content-sys-live-ai-redaction-report.json",
            "content-sys-live-ai-public-run-log.json",
        ]:
            with self.subTest(artifact_name=artifact_name):
                self.assertIn(artifact_name, route_manifest)
                self.assertIn(artifact_name, run_script)
                self.assertIn(artifact_name, readme)


if __name__ == "__main__":
    unittest.main()
