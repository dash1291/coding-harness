import json
import subprocess
import tempfile
import unittest
from pathlib import Path

HOOK = Path(__file__).resolve().parent.parent / "hooks" / "require-decisions-checked.py"


def run_hook(prompt, subagent_type="implementer", tool_name="Agent"):
    payload = {
        "tool_name": tool_name,
        "tool_input": {"subagent_type": subagent_type, "prompt": prompt},
    }
    return subprocess.run(
        ["python3", str(HOOK)], input=json.dumps(payload), capture_output=True, text=True
    )


def git(repo, *args):
    subprocess.run(["git", "-C", str(repo), *args], check=True, capture_output=True)


class DecisionsCheckedHook(unittest.TestCase):
    def setUp(self):
        self.tmp = tempfile.TemporaryDirectory()
        self.addCleanup(self.tmp.cleanup)
        root = Path(self.tmp.name)
        self.repo = root / "repo"
        (self.repo / "src").mkdir(parents=True)
        (self.repo / "docs" / "adr").mkdir(parents=True)
        (self.repo / "src" / "a.ts").write_text("export {}\n")
        (self.repo / "docs" / "adr" / "0001-x.md").write_text("Decision about a.ts\n")
        git(self.repo, "init", "-q")
        git(self.repo, "add", ".")
        git(
            self.repo, "-c", "user.name=t", "-c", "user.email=t@t",
            "commit", "-q", "-m", "feat: add a",
        )
        self.specs = root / "specs"
        self.specs.mkdir()

    def spec(self, text):
        path = self.specs / "spec.md"
        path.write_text(text)
        return path

    def prompt(self, spec):
        return f"Implement the spec at {spec}\nDirectory: {self.repo}"

    def test_other_subagent_type_is_allowed(self):
        result = run_hook("anything", subagent_type="Explore")
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout + result.stderr, "")

    def test_prompt_without_existing_markdown_is_denied(self):
        result = run_hook(f"Implement the spec at {self.specs}/missing.md in {self.repo}")
        self.assertEqual(result.returncode, 2)
        self.assertIn("names its spec file", result.stderr)

    def test_spec_without_section_is_denied_with_findings(self):
        spec = self.spec("# Spec\n\nChange `src/a.ts`.\n")
        result = run_hook(self.prompt(spec))
        self.assertEqual(result.returncode, 2)
        self.assertIn("feat: add a", result.stderr)
        self.assertIn("docs/adr/0001-x.md", result.stderr)

    def test_spec_with_section_is_allowed(self):
        spec = self.spec("# Spec\n\n## Decisions checked\nNone.\n\nChange `src/a.ts`.\n")
        result = run_hook(self.prompt(spec))
        self.assertEqual(result.returncode, 0)
        self.assertEqual(result.stdout + result.stderr, "")

    def test_task_tool_name_is_denied_too(self):
        spec = self.spec("# Spec\n\nChange `src/a.ts`.\n")
        result = run_hook(self.prompt(spec), tool_name="Task")
        self.assertEqual(result.returncode, 2)


if __name__ == "__main__":
    unittest.main()
