"""Tests when a fixture's remembered pass holds, on a real git repo and its worktrees."""

import tempfile
import unittest
from pathlib import Path

from changed_fixtures import git
from passes import Passes

OWN_CONFIG = (
    *("-c", "user.name=evals"),
    *("-c", "user.email=evals@example.invalid"),
    *("-c", "commit.gpgsign=false"),
)


class RememberedPasses(unittest.TestCase):
    """A repo of two fixtures, where `one` has passed."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.repo = Path(scratch.name) / "repo"
        self.repo.mkdir()
        git(self.repo, "init", "--quiet")
        for path in ("fixtures/one/prompt.md", "fixtures/two/prompt.md", "testbed/suites.py"):
            self.write(f"evals/{path}")
        self.write("bun.lock")
        self.write("skills/demo/SKILL.md")
        self.commit()
        Passes(self.repo).record(["one"])

    def write(self, path: str, text: str = "as it passed\n") -> Path:
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
        return file

    def commit(self) -> None:
        git(self.repo, "add", "--all")
        git(self.repo, *OWN_CONFIG, "commit", "--quiet", "--no-verify", "--message", "Change")

    def holds(self, name: str = "one") -> bool:
        return Passes(self.repo).holds(name)

    def test_holds_for_the_fixture_that_passed_alone(self) -> None:
        self.assertTrue(self.holds())
        self.assertFalse(self.holds("two"))

    def test_holds_after_a_commit_that_changes_only_a_skill(self) -> None:
        self.write("skills/demo/SKILL.md", "changed\n")
        self.commit()
        self.assertTrue(self.holds())

    def test_holds_in_another_worktree(self) -> None:
        other = self.repo.parent / "other"
        git(self.repo, "worktree", "add", "--quiet", "--detach", str(other))
        self.assertTrue(Passes(other).holds("one"))

    def test_lapses_when_anything_it_rests_on_changes(self) -> None:
        for path in (
            *("evals/fixtures/one/prompt.md", "evals/fixtures/two/prompt.md"),
            *("evals/testbed/suites.py", "bun.lock", "evals/fixtures/one/untracked.py"),
        ):
            with self.subTest(path):
                file = self.repo / path
                before = file.read_text() if file.exists() else None
                self.write(path, "changed\n")
                self.assertFalse(self.holds())
                file.unlink() if before is None else file.write_text(before)
                self.assertTrue(self.holds())

    def test_lapses_when_a_file_is_deleted_or_made_a_program(self) -> None:
        prompt = self.repo / "evals/fixtures/one/prompt.md"
        prompt.chmod(0o755)
        self.assertFalse(self.holds())
        prompt.unlink()
        self.assertFalse(self.holds())

    def test_keeps_no_pass_of_files_that_changed_during_the_run(self) -> None:
        passes = Passes(self.repo)
        prompt = self.write("evals/fixtures/two/prompt.md", "edited meanwhile\n")
        passes.record(["two"])
        self.assertFalse(self.holds("two"))
        prompt.write_text("as it passed\n")
        self.assertFalse(self.holds("two"))


if __name__ == "__main__":
    unittest.main()
