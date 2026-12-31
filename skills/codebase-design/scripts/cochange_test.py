#!/usr/bin/env python3
"""Check cochange.py against small git repositories it builds.

Usage: python3 cochange_test.py
Exit status: 0 when every check passes, 1 otherwise.
"""

import os
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("cochange.py")
GIT_ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid",
}


class Repo:
    def __init__(self, root: Path) -> None:
        self.root = root
        self.edits = 0
        self.git("init", "--quiet")

    def git(self, *arguments: str) -> None:
        _ = subprocess.run(
            ["git", *arguments], cwd=self.root, env=GIT_ENV, check=True, capture_output=True
        )

    def commit(self, *names: str) -> None:
        """Change each named file and commit them together."""
        self.edits += 1
        for name in names:
            path = self.root / name
            path.parent.mkdir(parents=True, exist_ok=True)
            _ = path.write_text(f"{self.edits}\n")
        self.git("add", "--all")
        self.git("commit", "--quiet", "--message", f"edit {self.edits}")

    def remove(self, name: str) -> None:
        self.git("rm", "--quiet", name)
        self.git("commit", "--quiet", "--message", f"remove {name}")

    def cochange(self, *arguments: str, folder: str = ".") -> list[str]:
        result = subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            cwd=self.root / folder,
            env=GIT_ENV,
            check=True,
            capture_output=True,
            text=True,
        )
        return result.stdout.splitlines()


class CochangeTest(unittest.TestCase):
    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.repo = Repo(Path(directory.name))

    def test_counts_a_pair_changed_together(self) -> None:
        self.repo.commit("src/a.py", "src/b.py")
        self.repo.commit("src/a.py", "src/b.py")
        self.assertEqual(self.repo.cochange(), ["2\tsrc/a.py\tsrc/b.py"])

    def test_run_from_a_subdirectory_it_still_pairs_the_files(self) -> None:
        self.repo.commit("src/a.py", "src/b.py")
        self.repo.commit("src/a.py", "src/b.py")
        self.assertEqual(self.repo.cochange(), self.repo.cochange(folder="src"))
        self.assertTrue(self.repo.cochange(folder="src"))

    def test_a_large_commit_is_skipped_when_paths_are_given(self) -> None:
        wide = ("src/a.py", "src/b.py", "docs/one.md", "docs/two.md")
        self.repo.commit(*wide)
        self.repo.commit(*wide)
        self.assertEqual(self.repo.cochange("--max-files", "3", "src"), [])
        self.assertEqual(self.repo.cochange("--max-files", "4", "src"), ["2\tsrc/a.py\tsrc/b.py"])

    def test_a_deleted_file_takes_no_place_among_the_top_pairs(self) -> None:
        for _ in range(3):
            self.repo.commit("a.py", "gone.py")
        for _ in range(2):
            self.repo.commit("a.py", "b.py")
        self.repo.remove("gone.py")
        self.assertEqual(self.repo.cochange("--top", "1"), ["2\ta.py\tb.py"])

    def test_outside_a_repository_it_says_where_to_run(self) -> None:
        with tempfile.TemporaryDirectory() as directory:
            result = subprocess.run(
                [sys.executable, str(SCRIPT)],
                cwd=directory,
                env={**GIT_ENV, "GIT_CEILING_DIRECTORIES": directory},
                check=False,
                capture_output=True,
                text=True,
            )
        self.assertEqual(result.returncode, 2)
        self.assertIn("inside the repository", result.stderr)


if __name__ == "__main__":
    _ = unittest.main()
