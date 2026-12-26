import contextlib
import io
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT / "skills/lint-skills/scripts"))

import lint_skills  # noqa: E402

GOOD = "---\nname: demo\ndescription: Formats reports. Use when formatting a report.\n---\n\n# Demo\n\nRun it.\n"


class LintSkillsTest(unittest.TestCase):
    def lint(self, skill=GOOD, files=None, folder="demo"):
        with tempfile.TemporaryDirectory() as temp:
            root = Path(temp) / folder
            root.mkdir()
            (root / "SKILL.md").write_text(skill, encoding="utf-8")
            for name, content in (files or {}).items():
                target = root / name
                target.parent.mkdir(parents=True, exist_ok=True)
                target.write_text(content, encoding="utf-8")
            return [f"{f.level}: {f.message}" for f in lint_skills.lint_skill(root)]

    def assert_finding(self, text, findings):
        self.assertTrue(any(text in finding for finding in findings), findings)

    def test_good_skill_is_clean(self):
        self.assertEqual(self.lint(), [])

    def test_repo_skills_are_clean(self):
        with contextlib.redirect_stdout(io.StringIO()):
            self.assertEqual(lint_skills.main([str(ROOT / "skills"), "--strict"]), 0)

    def test_empty_folder_is_not_a_pass(self):
        with tempfile.TemporaryDirectory() as temp, contextlib.redirect_stderr(io.StringIO()):
            self.assertEqual(lint_skills.main([temp]), 2)

    def test_bad_skills_are_reported(self):
        cases = {
            "first line": GOOD.lstrip("-\n"),
            "closing ---": "---\nname: demo\n",
            "does not match its folder": GOOD.replace("name: demo", "name: other"),
            "name needs": GOOD.replace("name: demo", "name: Demo_Skill"),
            "reserved word": GOOD.replace("name: demo", "name: claude-demo"),
            "description is missing": "---\nname: demo\n---\nBody\n",
            "put it in quotes": GOOD.replace("Formats reports.", "Formats: reports."),
            "angle bracket": GOOD.replace("reports", "<reports>"),
            "limit 1024": GOOD.replace("Formats", "Formats " + "x" * 1100),
            "when to use": GOOD.replace("Use when", "Good at"),
            "third person": GOOD.replace("Formats", "I format"),
            "Claude Code only": GOOD.replace("---\n\n", "model: opus\n---\n\n"),
            "broken link": GOOD + "[x](missing.md)\n",
            "leaves the skill folder": GOOD + "[x](../other.md)\n",
            "forward slashes": GOOD + "See scripts\\run.py\n",
            "plain wording": GOOD + "You MUST do it.\n",
            "keep it under": GOOD + "line\n" * 500,
            "looks like a secret": GOOD + "ghp_" + "a" * 36 + "\n",
            "body is empty": GOOD.split("# Demo")[0],
        }
        for expected, skill in cases.items():
            with self.subTest(expected):
                self.assert_finding(expected, self.lint(skill))

    def test_unmentioned_reference_is_reported(self):
        self.assert_finding("does not mention", self.lint(files={"references/a.md": "# A\n"}))

    def test_linked_reference_is_clean(self):
        self.assertEqual(self.lint(GOOD + "[a](references/a.md)\n", {"references/a.md": "# A\n"}), [])

    def test_long_reference_needs_contents(self):
        findings = self.lint(GOOD + "[a](a.md)\n", {"a.md": "text\n" * 101})
        self.assert_finding("## Contents", findings)

    def test_explanatory_comment_is_reported(self):
        self.assert_finding("explanatory comment", self.lint(files={"run.py": "x = 1  # set x\n"}))

    def test_tool_comments_and_hash_strings_are_clean(self):
        script = "#!/usr/bin/env python3\nimport os  # noqa: F401\nx = '# text'\n"
        self.assertEqual(self.lint(files={"run.py": script}), [])

    def test_code_samples_are_not_linted_as_prose(self):
        self.assertEqual(self.lint(GOOD + "```\nMUST [x](missing.md)\n```\n`NEVER`\n"), [])

    def test_folded_description_is_read(self):
        folded = "---\nname: demo\ndescription: >-\n  Formats reports.\n  Use when formatting.\n---\nBody\n"
        self.assertEqual(self.lint(folded), [])


if __name__ == "__main__":
    unittest.main()
