from pathlib import Path
import unittest


ROOT = Path(__file__).resolve().parents[1]
PUBLIC_SUFFIXES = {".html", ".json", ".md", ".py", ".sh", ".txt"}
EXCLUDED_DIRS = {".git", ".pytest_cache", "__pycache__"}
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

    def test_public_text_files_do_not_persist_private_prompt_terms(self):
        violations = []
        for path in iter_public_text_files():
            text = path.read_text(encoding="utf-8")
            for term in find_sensitive_terms(text):
                violations.append((str(path.relative_to(ROOT)), term))

        self.assertEqual([], violations)


if __name__ == "__main__":
    unittest.main()
