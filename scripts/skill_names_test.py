"""Tests which skill text and pending entries the check refuses, on throwaway skill folders."""

import tempfile
import unittest
from pathlib import Path

from skill_names import PENDING, problems


class SkillNames(unittest.TestCase):
    """A repo with one skill, `demo`, and an empty pending list."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name)
        self.write(str(PENDING), "# A comment\n")
        self.write("skills/demo/SKILL.md", "Ask the user.\n")

    def write(self, path: str, text: str) -> None:
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)

    def assert_refused(self, *starts: str) -> None:
        """One problem for each start, in order, and no other."""
        found = problems(self.repo)
        self.assertEqual(len(found), len(starts), found)
        for problem, start in zip(found, starts, strict=True):
            self.assertTrue(problem.startswith(start), problem)

    def test_refuses_a_name_at_its_file_and_line_with_the_fix(self) -> None:
        self.write("skills/demo/references/more.md", "Fine.\nWait on Ben's word.\n")
        self.assert_refused("skills/demo/references/more.md:2: ")
        self.assertIn("the user", problems(self.repo)[0])

    def test_refuses_models_and_tiers(self) -> None:
        for text in (
            "Run it on Opus.",
            "model: haiku",
            "claude-opus-5-6",
            "gpt-5.6-sol",
            "Use Claude 5.",
            "at the fast tier",
            "a deep-tier worker",
        ):
            with self.subTest(text):
                self.write("skills/demo/SKILL.md", text)
                self.assert_refused("skills/demo/SKILL.md:1: ")

    def test_passes_harnesses_packages_and_other_tiers(self) -> None:
        text = "Bend it in Claude Code with @benfeather/blender-cli, at a high importance tier."
        self.write("skills/demo/SKILL.md", text)
        self.write("skills/demo/assets/terrain.md", "The terrain frontier.")
        self.assert_refused()

    def test_reads_past_a_binary_file(self) -> None:
        (self.repo / "skills/demo/icon.png").write_bytes(b"\x89PNG\xff Ben")
        self.assert_refused()

    def test_skips_a_pending_skill(self) -> None:
        self.write("skills/demo/SKILL.md", "Ask Ben.\n")
        self.write(str(PENDING), "demo\n")
        self.assert_refused()

    def test_refuses_a_pending_skill_that_passes(self) -> None:
        self.write(str(PENDING), "# A comment\n\ndemo\n")
        self.assert_refused(f"{PENDING}:3: ")

    def test_refuses_a_pending_entry_without_a_skill(self) -> None:
        self.write(str(PENDING), "renamed\n")
        self.assert_refused(f"{PENDING}:1: ")


if __name__ == "__main__":
    unittest.main()
