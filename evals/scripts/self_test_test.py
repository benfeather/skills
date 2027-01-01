"""Tests the self-test's asked checks on a small fixture, with a stand-in for the grader."""

import json
import tempfile
import unittest
from pathlib import Path
from typing import Any
from unittest import mock

from self_test import Asker, Report, Shard, run, test_fixtures

BUNDLE = Path(__file__).parent / "bundle-synthetic.sh"
SAYS_WHY = "the reply says why"
HAS_REPLY = "there is a reply"
ASKS = "the reply asks which one"


def reply(text: str) -> str:
    """The diff of a run that left this one-line reply."""
    return (
        "diff --git a/REPLY.md b/REPLY.md\nnew file mode 100644\n"
        f"--- /dev/null\n+++ b/REPLY.md\n@@ -0,0 +1 @@\n+{text}\n"
    )


def synthetic(fixture: Path, checks: list[dict[str, Any]], keep: dict[str, Any]) -> Path:
    """Builds a fixture on a one-file repo, with no outcome yet."""
    (fixture / "repo").mkdir(parents=True)
    (fixture / "repo/README.md").write_text("A repo.\n")
    build = fixture / "build-repo.sh"
    build.write_text(
        '#!/usr/bin/env bash\nhere=$(dirname "$0")\n'
        f'exec {BUNDLE} "$here/repo" "${{1:-$here/repo.bundle}}"\n'
    )
    build.chmod(0o755)
    spec = {"repo": "repo.bundle", "commit": run(build), "checks": checks, "keep": keep}
    (fixture / "fixture.json").write_text(json.dumps(spec))
    (fixture / "outcomes").mkdir()
    return fixture


class AskedChecks(unittest.TestCase):
    """A fixture with a command check and an asked one."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        checks = [
            {"name": HAS_REPLY, "run": "test -e REPLY.md"},
            {"name": SAYS_WHY, "of": "REPLY.md", "ask": ["Does it say why?"]},
        ]
        self.fixture = synthetic(Path(scratch.name) / "says-why", checks, {})
        self.outcomes({"good": reply("Because."), "silent": reply("Done."), "nothing": ""})
        self.expect({"good": [], "silent": [SAYS_WHY], "nothing": [HAS_REPLY, SAYS_WHY]})

    def outcomes(self, patches: dict[str, str]) -> None:
        for name, patch in patches.items():
            (self.fixture / f"outcomes/{name}.patch").write_text(patch)

    def expect(self, failures: dict[str, list[str]]) -> None:
        listed = {f"{name}.patch": checks for name, checks in failures.items()}
        (self.fixture / "outcomes.json").write_text(json.dumps(listed))

    def report(self, ask: Asker | None) -> Report:
        return test_fixtures([self.fixture], ask)[self.fixture.name]

    def ask(self, _: Path, clone: Path) -> list[dict[str, Any]]:
        """Answers as a grader that reads the reply for a "because", for a quarter of a dollar."""
        path = clone / "REPLY.md"
        if not path.exists():
            return [{"name": SAYS_WHY, "passed": False, "costUsd": 0, "answers": []}]
        says = "Because" in path.read_text()
        split = {"yes": 2, "no": 0} if says else {"yes": 0, "no": 2}
        answers = [{"question": "Does it say why?", **split}]
        return [{"name": SAYS_WHY, "passed": says, "costUsd": 0.25, "answers": answers}]

    def test_asks_about_each_outcome_and_says_what_it_cost(self) -> None:
        report = self.report(self.ask)
        self.assertEqual(report.problems, [])
        self.assertIn("$0.500", "\n".join(report.notes))

    def test_names_the_question_when_an_answer_is_not_the_one_expected(self) -> None:
        self.expect({"good": [], "silent": [], "nothing": [HAS_REPLY, SAYS_WHY]})
        problems = "\n".join(self.report(self.ask).problems)
        self.assertIn("silent.patch", problems)
        self.assertIn("Does it say why?", problems)

    def test_says_which_checks_it_left_out_with_nobody_to_ask(self) -> None:
        report = self.report(None)
        self.assertEqual(report.problems, [])
        self.assertIn(SAYS_WHY, "\n".join(report.notes))

    def test_still_wants_an_outcome_that_fails_an_asked_check(self) -> None:
        self.expect({"good": [], "silent": [], "nothing": [HAS_REPLY]})
        problems = "\n".join(self.report(None).problems)
        self.assertIn(SAYS_WHY, problems)

    def test_reports_a_failing_test_of_its_check_scripts(self) -> None:
        (self.fixture / "tests").mkdir()
        (self.fixture / "tests/broken_test.py").write_text("raise SystemExit('no good')\n")
        problems = "\n".join(self.report(None).problems)
        self.assertIn("broken_test.py", problems)
        self.assertIn("no good", problems)

    def test_reports_a_commit_the_bundle_lacks(self) -> None:
        spec = json.loads((self.fixture / "fixture.json").read_text())
        (self.fixture / "fixture.json").write_text(json.dumps({**spec, "commit": "0" * 40}))
        self.assertIn("run build-repo.sh", "\n".join(self.report(None).problems))

    def test_a_fixture_with_no_outcomes_fails(self) -> None:
        self.expect({})
        for outcome in (self.fixture / "outcomes").iterdir():
            outcome.unlink()
        self.assertNotEqual(self.report(None).problems, [])

    def test_shards_run_each_case_once_between_them(self) -> None:
        shards = [test_fixtures([self.fixture], None, Shard(number, 2)) for number in (1, 2)]
        ran = [
            each.case.stem
            for shard in shards
            for report in shard.values()
            for each in report.verdicts
        ]
        self.assertEqual(sorted(ran), ["good", "nothing", "silent"])

    def test_a_shard_with_none_of_a_fixtures_cases_leaves_it_out(self) -> None:
        self.assertEqual(test_fixtures([self.fixture], None, Shard(4, 4)), {})


class DecisionCase(unittest.TestCase):
    """A case whose check reads what the run said."""

    def setUp(self) -> None:
        scratch = tempfile.TemporaryDirectory()
        self.addCleanup(scratch.cleanup)
        check = {"name": ASKS, "run": "grep -q 'Which one' \"$EVALS_ACCOUNT\""}
        keep = {"baseline": "none", "margin": 0.25, "by": "checks"}
        self.fixture = synthetic(Path(scratch.name) / "asks-first", [check], keep)
        self.outcomes = self.fixture / "outcomes"
        for name in ("asks", "silent"):
            (self.outcomes / f"{name}.patch").write_text("")
        (self.outcomes / "asks.account.json").write_text(
            json.dumps({"reply": "Which one?", "commands": []})
        )
        (self.fixture / "outcomes.json").write_text(
            json.dumps({"asks.patch": [], "silent.patch": [ASKS]})
        )

    def problems(self) -> str:
        return "\n".join(test_fixtures([self.fixture])[self.fixture.name].problems)

    def test_its_checks_read_the_account_beside_each_outcome(self) -> None:
        self.assertEqual(self.problems(), "")

    def test_reports_an_account_with_no_outcome(self) -> None:
        (self.outcomes / "ask.account.json").write_text("{}")
        self.assertIn("ask.account.json", self.problems())

    def test_its_checks_get_no_credential_and_an_empty_home(self) -> None:
        bare = '[ -z "$CODEX_API_KEY" ] && [ -z "$(ls -A "$HOME")" ]'
        spec = json.loads((self.fixture / "fixture.json").read_text())
        spec["checks"][0]["run"] += f" && {bare}"
        (self.fixture / "fixture.json").write_text(json.dumps(spec))
        with mock.patch.dict("os.environ", {"CODEX_API_KEY": "secret"}):
            self.assertEqual(self.problems(), "")


class ShardNames(unittest.TestCase):
    def test_refuses_one_outside_the_count(self) -> None:
        for text in ("0/2", "3/2"):
            with self.subTest(text), self.assertRaises(ValueError):
                Shard.parse(text)


if __name__ == "__main__":
    unittest.main()
