"""Tests that a remembered pass only ever skips a self-test that would pass.

Each runs self_test.py as the gate does, in a throwaway repo that holds these scripts and a fixture.
"""

import json
import os
import shutil
import subprocess
import tempfile
import unittest
from pathlib import Path

from changed_fixtures import git

SCRIPTS = Path(__file__).resolve().parent
ONE = "evals/fixtures/one"
REUSED = "passed before"
OWN_CONFIG = (
    *("-c", "user.name=evals"),
    *("-c", "user.email=evals@example.invalid"),
    *("-c", "commit.gpgsign=false"),
)
PATCH = """diff --git a/REPLY.md b/REPLY.md
new file mode 100644
--- /dev/null
+++ b/REPLY.md
@@ -0,0 +1 @@
+Done.
"""
BUILD = """#!/usr/bin/env bash
here=$(cd "$(dirname "$0")" && pwd)
exec "$here/../../scripts/bundle-synthetic.sh" "$here/repo" "${1:-$here/repo.bundle}"
"""
SAYS_WHY = "the reply says why"
# Less gdformat, which no fixture here runs and each self-test would take a second to settle
SHELL_PATH = ":".join(
    each for each in os.environ["PATH"].split(":") if not Path(each, "gdformat").exists()
)


class RememberedPasses(unittest.TestCase):
    """A repo whose fixture `one` has passed."""

    passed: Path
    commit_id: str

    @classmethod
    def setUpClass(cls) -> None:
        scratch = tempfile.TemporaryDirectory()
        cls.addClassCleanup(scratch.cleanup)
        cls.passed = Path(scratch.name) / "checkout"
        maker = cls()
        maker.repo = cls.passed
        maker.make()

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        self.scratch = Path(scratch.name).resolve()
        self.repo = self.scratch / "checkout"
        shutil.copytree(self.passed, self.repo, symlinks=True)

    def make(self) -> None:
        """Builds the repo, and has its fixture pass."""
        ignored = shutil.ignore_patterns("__pycache__")
        shutil.copytree(SCRIPTS, self.repo / "evals/scripts", ignore=ignored)
        self.write(".gitignore", "*.log\n__pycache__/\nnode_modules/\n")
        self.write("skills/demo/SKILL.md", "Ask the user.\n")
        self.write(f"{ONE}/repo/README.md", "A repo.\n")
        self.write(
            f"{ONE}/checks/replied.py", "import pathlib\npathlib.Path('REPLY.md').read_text()\n"
        )
        self.write(f"{ONE}/build-repo.sh", BUILD).chmod(0o755)
        self.write(f"{ONE}/outcomes/good.patch", PATCH)
        self.write(f"{ONE}/outcomes/nothing.patch", "")
        self.write(
            f"{ONE}/outcomes.json", json.dumps({"good.patch": [], "nothing.patch": ["replied"]})
        )
        built = subprocess.run(
            [self.repo / ONE / "build-repo.sh"], check=True, capture_output=True, text=True
        )
        type(self).commit_id = built.stdout.strip()
        self.spec([{"name": "replied", "run": 'python3 "$EVALS_FIXTURE/checks/replied.py"'}])
        git(self.repo, "init", "--quiet")
        self.commit()
        self.assert_passes()

    def spec(self, checks: list[dict[str, object]]) -> None:
        spec = {"repo": "repo.bundle", "commit": self.commit_id, "checks": checks}
        self.write(f"{ONE}/fixture.json", json.dumps(spec))

    def write(self, path: str, text: str) -> Path:
        file = self.repo / path
        file.parent.mkdir(parents=True, exist_ok=True)
        file.write_text(text)
        return file

    def commit(self) -> None:
        git(self.repo, "add", "--all")
        git(self.repo, *OWN_CONFIG, "commit", "--quiet", "--no-verify", "--message", "Change")

    def self_test(
        self,
        *flags: str,
        fixture: Path | None = None,
        repo: Path | None = None,
        env: dict[str, str] | None = None,
    ) -> subprocess.CompletedProcess[str]:
        """Self-tests a fixture, by default `one` in the checkout, with these variables set too."""
        repo = repo or self.repo
        command = ["python3", repo / "evals/scripts/self_test.py", *flags, fixture or repo / ONE]
        return subprocess.run(
            command,
            env={**os.environ, "PATH": SHELL_PATH, **(env or {})},
            capture_output=True,
            text=True,
        )

    def assert_passes(self, env: dict[str, str] | None = None) -> None:
        done = self.self_test(env=env)
        self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def assert_reused(self, repo: Path | None = None) -> None:
        done = self.self_test("--reuse", repo=repo)
        self.assertIn(REUSED, done.stdout, done.stderr)
        self.assertEqual(done.returncode, 0)

    def assert_fails(self) -> None:
        """Both that it would fail afresh, and that no remembered pass hides it."""
        self.assertNotEqual(self.self_test().returncode, 0, "it passes afresh")
        done = self.self_test("--reuse")
        self.assertNotIn(REUSED, done.stdout)
        self.assertNotEqual(done.returncode, 0)

    def test_stands_after_a_commit_that_changes_only_a_skill(self) -> None:
        self.write("skills/demo/SKILL.md", "changed\n")
        self.commit()
        self.assert_reused()

    def test_stands_in_another_worktree_under_another_environment(self) -> None:
        other = self.scratch / "other"
        git(self.repo, "worktree", "add", "--quiet", "-b", "other", str(other))
        done = self.self_test(
            "--reuse", repo=other, env={"T3_THREAD": "2", "HOME": str(self.scratch)}
        )
        self.assertIn(REUSED, done.stdout, done.stderr)

    def test_falls_with_an_ignored_file_the_build_reads(self) -> None:
        self.write(f"{ONE}/repo/debug.log", "")
        self.assert_fails()

    def test_falls_with_an_ignored_file_among_the_outcomes(self) -> None:
        self.write(f"{ONE}/outcomes/junk.log", "")
        self.assert_fails()

    def test_falls_with_a_check_that_stops_checking(self) -> None:
        self.write(f"{ONE}/checks/replied.py", "")
        self.assert_fails()

    def test_falls_with_a_check_that_is_a_program_no_more(self) -> None:
        (self.repo / ONE / "build-repo.sh").chmod(0o644)
        self.assertNotIn(REUSED, self.self_test("--reuse").stdout)

    def test_the_callers_git_variables_decide_nothing(self) -> None:
        settings = self.write(
            "settings",
            "[core]\n\texcludesFile = /dev/null\n[init]\n\tdefaultObjectFormat = sha256\n",
        )
        for env in (
            {"GIT_DEFAULT_HASH": "sha256"},
            {"GIT_CONFIG_GLOBAL": str(settings)},
            {"GIT_DIR": str(self.scratch / "nowhere")},
        ):
            with self.subTest(env):
                self.assert_passes(env)

    def test_a_same_named_fixture_elsewhere_vouches_for_nothing(self) -> None:
        elsewhere = self.scratch / "copy/evals"
        shutil.copytree(self.repo / "evals", elsewhere)
        self.write(f"{ONE}/checks/replied.py", "")
        outside = self.self_test(fixture=elsewhere / "fixtures/one")
        self.assertEqual(outside.returncode, 0, outside.stderr)
        self.assert_fails()

    def test_a_pass_here_says_nothing_of_a_fixture_elsewhere(self) -> None:
        elsewhere = self.scratch / "copy/evals"
        shutil.copytree(self.repo / "evals", elsewhere)
        (elsewhere / "fixtures/one/checks/replied.py").write_text("")
        done = self.self_test("--reuse", fixture=elsewhere / "fixtures/one")
        self.assertNotEqual(done.returncode, 0)

    def test_a_pass_that_asked_nobody_does_not_answer_an_ask(self) -> None:
        self.spec(
            [
                {"name": "replied", "run": 'python3 "$EVALS_FIXTURE/checks/replied.py"'},
                {"name": SAYS_WHY, "of": "REPLY.md", "ask": ["Does it say why?"]},
            ]
        )
        both = {"good.patch": [], "nothing.patch": ["replied", SAYS_WHY]}
        self.write(f"{ONE}/outcomes.json", json.dumps(both))
        self.assert_passes()
        no = [{"name": SAYS_WHY, "passed": False, "costUsd": 0, "answers": []}]
        grader = self.write(
            "node_modules/.bin/skill-evals", f"#!/bin/sh\necho '{json.dumps(no)}'\n"
        )
        grader.chmod(0o755)
        done = self.self_test("--ask", "--reuse")
        self.assertNotIn(REUSED, done.stdout)
        self.assertNotEqual(done.returncode, 0)

    def test_nothing_linked_from_outside_is_remembered(self) -> None:
        target = self.scratch / "replied.py"
        check = self.repo / ONE / "checks/replied.py"
        target.write_text(check.read_text())
        check.unlink()
        check.symlink_to(target)
        self.assert_passes()
        target.write_text("")
        self.assert_fails()

    def test_a_python_put_before_the_shells_decides_nothing_it_hides(self) -> None:
        own = self.scratch / "bin/python3"
        own.parent.mkdir()
        real = shutil.which("python3")
        path = f"{own.parent}:{SHELL_PATH}"
        # Starts the self-test itself as the real one does, and breaks each check
        for body in ("", 'case "$1" in */checks/replied.py) exit 0 ;; esac\n'):
            own.write_text(f'#!/bin/sh\n{body}exec {real} "$@"\n')
            own.chmod(0o755)
            reused, fresh = (
                self.self_test("--reuse", env={"PATH": path}),
                self.self_test(env={"PATH": path}),
            )
            self.assertEqual(reused.returncode, fresh.returncode, fresh.stdout)

    def test_programs_from_outside_the_store_are_remembered_by_nobody(self) -> None:
        bin_folder = self.scratch / "bin"
        bin_folder.mkdir()
        for folder in reversed(SHELL_PATH.split(":")):
            for program in Path(folder).glob("*") if Path(folder).is_dir() else ():
                link = bin_folder / program.name
                link.unlink(missing_ok=True)
                link.symlink_to(program)
        self.write(f"{ONE}/prompt.md", "Another task.\n")
        for _ in range(2):
            done = self.self_test("--reuse", env={"PATH": str(bin_folder)})
            self.assertNotIn(REUSED, done.stdout)
            self.assertEqual(done.returncode, 0, done.stdout + done.stderr)

    def test_keeps_no_pass_of_files_that_changed_during_the_run(self) -> None:
        prompt = self.repo / ONE / "prompt.md"
        self.write(f"{ONE}/tests/edits_test.py", f"open({str(prompt)!r}, 'a').write('x')\n")
        self.assert_passes()
        self.assertNotIn(REUSED, self.self_test("--reuse").stdout)


if __name__ == "__main__":
    unittest.main()
