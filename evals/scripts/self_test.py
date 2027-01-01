#!/usr/bin/env python3
"""Tests fixtures against prepared outcomes, with no agent.

Usage: self_test.py [--ask] [--shard <n>/<of>] [--reuse] <fixture folder>...

For each fixture: `build-repo.sh` must rebuild the commit `fixture.json` pins, which `repo.bundle`
must hold; the tests of its check scripts, `tests/*_test.py`, must pass; then each diff in
`outcomes/` is applied to a clone at that commit, the fixture's checks run there as the harness runs
them, and the ones that fail must be exactly those `outcomes.json` lists for that diff. Every check
must fail for at least one outcome, and one outcome must pass all.

What a run said and ran, which a check reads from `$EVALS_ACCOUNT`, goes beside its diff, in
`<outcome>.account.json`: `{"reply": "…", "commands": [{"command": "…", "outcome": "exit 0"}]}`. An
outcome without one said and ran nothing.

`--shard 2/12` runs the second of twelve shares of the test files and outcomes. Together the shares
run each once, so CI runs them on twelve machines at a time.

They run sealed from the caller's variables and home (sealed.py), and as many at once as the cores
free now bear (cores.py). One of this repo's fixtures that passes whole is remembered (passes.py),
and `--reuse` leaves out each that passed before on the same files and programs, and says so.

A check that asks a grader costs money and needs its credential, so it is left out, and said to be,
unless `--ask` is given. With it, the harness asks as it does for a run, and the cost is printed;
as it needs the caller's credential, nothing is sealed, remembered or reused.
"""

import argparse
import json
import os
import subprocess
import sys
import tempfile
import time
from collections.abc import Callable, Iterable
from concurrent.futures import ThreadPoolExecutor
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from cores import free_cores
from passes import Passes
from sealed import seal, settle

# How many of the slowest cases the summary names.
SLOWEST = 5

ACCOUNT = ".account.json"
SILENT = json.dumps({"reply": None, "commands": []})
# What a decision case's checks get of the machine, as in the harness, beside an empty HOME.
KEPT = {
    *("PATH", "TERM", "TMPDIR", "USER", "LOGNAME", "SHELL"),
    *("LANG", "LC_ALL", "LC_CTYPE", "SSL_CERT_FILE", "NIX_SSL_CERT_FILE"),
}

ROOT = Path(__file__).resolve().parents[2]
HARNESS = ROOT / "node_modules/.bin/skill-evals"

# Asks a fixture's asked checks about a worktree, and gives the results the harness would record.
Asker = Callable[[Path, Path], list[dict[str, Any]]]


def outcomes_at_once(cores: float) -> int:
    """How many outcomes to test side by side, each in a clone of its own.

    A check may start several engines, and the testbed caps each of its game's tests at 5 s, so more
    than the cores bear fails it. Three pass on any machine the gate has run on.
    """
    return max(3, int(cores * 3 / 4))


def files_at_once(cores: float) -> int:
    """How many test files to run side by side, each starting as many engines as 4 cores bear."""
    return max(1, int(cores / 4))


# A fixture, and one of its cases.
Case = tuple["Fixture", Path]


@dataclass(frozen=True)
class Tested:
    """What an outcome's checks found: each that failed, with its output, and what asking cost."""

    failed: dict[str, str]
    cost: float = 0


@dataclass(frozen=True)
class Fixture:
    """A fixture's folder, and what its files say of its checks and outcomes."""

    folder: Path
    spec: dict[str, Any]
    expected: dict[str, list[str]]

    @classmethod
    def read(cls, folder: Path) -> "Fixture":
        """The fixture in a folder."""
        spec = json.loads((folder / "fixture.json").read_text())
        return cls(folder, spec, json.loads((folder / "outcomes.json").read_text()))

    @property
    def asked(self) -> set[str]:
        """The names of the checks that ask a grader."""
        return {check["name"] for check in self.spec["checks"] if is_asked(check)}

    @property
    def tests(self) -> list[Path]:
        """The test files of its check scripts."""
        return sorted((self.folder / "tests").glob("*_test.py"))

    @property
    def outcomes(self) -> list[Path]:
        """The outcomes `outcomes.json` lists that are there."""
        listed = [self.folder / "outcomes" / name for name in sorted(self.expected)]
        return [outcome for outcome in listed if outcome.exists()]


@dataclass(frozen=True)
class Verdict:
    """What was wrong with a case, none when it passes, what asking cost and the seconds it took."""

    case: Path
    problems: list[str]
    cost: float
    seconds: float


@dataclass(frozen=True)
class Report:
    """Everything wrong with a fixture, none when it passes, and what is worth saying besides."""

    problems: list[str]
    notes: list[str]
    verdicts: list[Verdict]


@dataclass(frozen=True)
class Shard:
    """One of `of` shares of the cases, counted from 1."""

    number: int = 1
    of: int = 1

    @classmethod
    def parse(cls, text: str) -> "Shard":
        """The shard `<n>/<of>` names; argparse reports the ValueError of any other text."""
        number, of = map(int, text.split("/"))
        if not 1 <= number <= of:
            raise ValueError(text)
        return cls(number, of)

    def share(self, cases: list[Case]) -> list[Case]:
        """Its cases. Neighbours cost about the same, so they are dealt out like cards."""
        return cases[self.number - 1 :: self.of]


def ask_harness(fixture: Path, clone: Path) -> list[dict[str, Any]]:
    """Has the harness ask, with live calls."""
    return json.loads(run(HARNESS, "ask-checks", "--fixture", fixture, "--worktree", clone))


def run(*command: str | Path) -> str:
    """A command's output; a failure raises with its stderr shown."""
    return subprocess.run(command, check=True, stdout=subprocess.PIPE, text=True).stdout.strip()


def bundle_problems(fixture: Path, commit: str) -> list[str]:
    """How the committed bundle, a rebuilt one and the pinned commit disagree."""
    with tempfile.TemporaryDirectory() as scratch:
        rebuilt = run(fixture / "build-repo.sh", Path(scratch) / "repo.bundle")
    heads = run("git", "bundle", "list-heads", fixture / "repo.bundle")
    problems: list[str] = []
    if rebuilt != commit:
        problems.append(f"build-repo.sh gives {rebuilt}, but fixture.json pins {commit}")
    if commit not in heads:
        problems.append(f"repo.bundle does not hold {commit}: run build-repo.sh")
    return problems


def is_asked(check: dict[str, Any]) -> bool:
    return "ask" in check


def noes(result: dict[str, Any]) -> str:
    """The questions an asked check's grader answered with no, or why it was never asked."""
    split = [
        f"{each['question']} ({each['yes']} yes, {each['no']} no)"
        for each in result["answers"]
        if each["no"] >= each["yes"]
    ]
    return "\n".join(split) or "there is no text to ask about"


def account_of(outcome: Path) -> Path:
    """Where what the run said and ran is kept, for an outcome that says."""
    return outcome.with_name(outcome.stem + ACCOUNT)


def check_env(fixture: Fixture, outcome: Path, clone: Path, scratch: Path) -> dict[str, str]:
    """What the checks are told of an outcome; a decision case's get little else, as in a run."""
    account, home = scratch / "account.json", scratch / "home"
    kept = account_of(outcome)
    account.write_text(kept.read_text() if kept.exists() else SILENT)
    home.mkdir()
    machine = dict(os.environ)
    if "by" in fixture.spec.get("keep", {}):
        machine = {name: value for name, value in machine.items() if name in KEPT}
        machine["HOME"] = str(home)
    return {
        **machine,
        "EVALS_WORKTREE": str(clone),
        "EVALS_FIXTURE": str(fixture.folder),
        "EVALS_ACCOUNT": str(account),
    }


def test_outcome(fixture: Fixture, outcome: Path, ask: Asker | None) -> Tested:
    """Runs the checks on an outcome, the asked ones only when there is someone to ask."""
    folder, spec = fixture.folder, fixture.spec
    with tempfile.TemporaryDirectory(prefix="evals-self-test-") as scratch:
        clone = Path(scratch).resolve() / "repo"
        run("git", "clone", "--quiet", "--no-checkout", folder / spec["repo"], clone)
        run("git", "-C", clone, "checkout", "--quiet", "--detach", spec["commit"])
        if outcome.stat().st_size > 0:
            run("git", "-C", clone, "apply", "--binary", outcome)
        env = check_env(fixture, outcome, clone, clone.parent)
        failed: dict[str, str] = {}
        for check in spec["checks"]:
            if is_asked(check):
                continue
            result = subprocess.run(
                ["sh", "-c", check["run"]], cwd=clone, env=env, capture_output=True, text=True
            )
            if result.returncode != 0:
                failed[check["name"]] = result.stdout + result.stderr
        answered = [] if ask is None else ask(folder, clone)
        failed |= {each["name"]: noes(each) for each in answered if not each["passed"]}
        return Tested(failed, sum(each["costUsd"] or 0 for each in answered))


def listing_problems(fixture: Fixture) -> list[str]:
    """How `outcomes/`, `outcomes.json` and the checks disagree, on paper."""
    expected = fixture.expected
    files = list((fixture.folder / "outcomes").iterdir())
    accounts = {path for path in files if path.name.endswith(ACCOUNT)}
    held = {path.name for path in files if path not in accounts}
    caught = {check for failures in expected.values() for check in failures}
    unlisted = sorted(held ^ expected.keys())
    problems = [f"{name} is not in both outcomes/ and outcomes.json" for name in unlisted]
    owned = {account_of(Path(name)).name for name in held}
    problems += [
        f"{path.name} has no outcome beside it" for path in accounts if path.name not in owned
    ]
    problems += [
        f"no outcome fails the check {check['name']!r}"
        for check in fixture.spec["checks"]
        if check["name"] not in caught
    ]
    if all(expected.values()):
        problems.append("no outcome passes every check")
    return problems


def outcome_problems(fixture: Fixture, name: str, tested: Tested, was_asked: bool) -> list[str]:
    """How the checks that failed on an outcome differ from those listed for it."""
    due = set(fixture.expected[name]) - (set() if was_asked else fixture.asked)
    if tested.failed.keys() == due:
        return []
    said = [f"  {check}: {output.strip()}" for check, output in tested.failed.items()]
    return [f"{name} should fail {sorted(due)}, but fails {list(tested.failed)}", *said]


def judge_test(test: Path) -> Verdict:
    """Runs a test file of the check scripts."""
    began = time.monotonic()
    ran = subprocess.run([sys.executable, test], capture_output=True, text=True)
    problems = [f"{test.name} fails", ran.stdout + ran.stderr] if ran.returncode else []
    return Verdict(test, problems, 0, time.monotonic() - began)


def judge_outcome(fixture: Fixture, outcome: Path, ask: Asker | None) -> Verdict:
    """Runs the checks on an outcome, and compares those that fail with those listed."""
    began = time.monotonic()
    asker = ask if fixture.asked else None
    tested = test_outcome(fixture, outcome, asker)
    problems = outcome_problems(fixture, outcome.name, tested, asker is not None)
    return Verdict(outcome, problems, tested.cost, time.monotonic() - began)


def notes(fixture: Fixture, verdicts: list[Verdict], was_asked: bool) -> list[str]:
    """What asking cost, or which checks nobody was there to ask."""
    if not fixture.asked:
        return []
    if not was_asked:
        return [f"not asked, which --ask does: {name!r}" for name in sorted(fixture.asked)]
    outcomes = [each for each in verdicts if each.case.suffix != ".py"]
    cost = sum(each.cost for each in outcomes)
    return [f"asking about {len(outcomes)} outcomes cost ${cost:.3f}"]


def test_fixtures(
    folders: Iterable[Path], ask: Asker | None = None, shard: Shard | None = None
) -> dict[str, Report]:
    """Tests a shard's share of the fixtures' cases, and reports by name on each it has some of."""
    fixtures = [Fixture.read(folder) for folder in folders]
    # Dealt first, the test files, which run alone, are spread over the shards
    cases = [(each, test) for each in fixtures for test in each.tests]
    cases += [(each, outcome) for each in fixtures for outcome in each.outcomes]
    mine = (shard or Shard()).share(cases)
    # One with no outcome at all has no case to deal, so every shard reports it
    owned = [each for each in fixtures if not each.outcomes or any(each is own for own, _ in mine)]
    # No outcome can be tested without the commit it applies to
    broken = {
        fixture.folder.name: problems
        for fixture in owned
        if (problems := bundle_problems(fixture.folder, fixture.spec["commit"]))
    }
    sound = [(owner, case) for owner, case in mine if owner.folder.name not in broken]
    files = [(owner, case) for owner, case in sound if case in owner.tests]
    cores = free_cores()
    with ThreadPoolExecutor(files_at_once(cores)) as pool:
        verdicts = pool.map(judge_test, [case for _, case in files])
        judged = [(owner, each) for (owner, _), each in zip(files, verdicts, strict=True)]
    with ThreadPoolExecutor(outcomes_at_once(cores)) as pool:
        running = [
            (owner, pool.submit(judge_outcome, owner, case, ask))
            for owner, case in sound
            if case not in owner.tests
        ]
        judged += [(owner, run.result()) for owner, run in running]
    reports = {name: Report(problems, [], []) for name, problems in broken.items()}
    for fixture in owned:
        if fixture.folder.name not in broken:
            verdicts = [verdict for owner, verdict in judged if owner is fixture]
            found = [problem for verdict in verdicts for problem in verdict.problems]
            said = notes(fixture, verdicts, ask is not None)
            reports[fixture.folder.name] = Report(listing_problems(fixture) + found, said, verdicts)
    return reports


def test_sealed(
    folders: list[Path], scratch: Path, shard: Shard, is_reusing: bool
) -> dict[str, Report]:
    """Tests fixtures sealed off from the caller, and remembers those that pass whole."""
    passes = Passes(ROOT, seal(scratch))
    reused = [folder for folder in folders if is_reusing and passes.holds(folder)]
    for folder in reused:
        print(f"{folder.name}: passed before on the same files")
    tested = [folder for folder in folders if folder not in reused]
    if tested:
        settle()
    reports = test_fixtures(tested, None, shard)
    if shard.of == 1:
        passes.record(each for each in tested if not reports[each.name].problems)
    return reports


def main() -> int:
    """Tests the fixtures, prints how each and the slowest cases did, and returns the exit code."""
    usage, _, about = (__doc__ or "").partition("\n\n")
    parser = argparse.ArgumentParser(
        description=usage, epilog=about, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    parser.add_argument("--ask", action="store_true")
    parser.add_argument("--shard", type=Shard.parse, default=Shard(), metavar="<n>/<of>")
    parser.add_argument("--reuse", action="store_true")
    parser.add_argument("fixtures", nargs="+", type=Path, metavar="<fixture folder>")
    given = parser.parse_args()
    folders = [folder.resolve() for folder in given.fixtures]
    if given.ask:
        reports = test_fixtures(folders, ask_harness, given.shard)
    else:
        with tempfile.TemporaryDirectory(prefix="evals-") as scratch:
            reports = test_sealed(folders, Path(scratch).resolve(), given.shard, given.reuse)
    for name, report in reports.items():
        print(f"{name}: {'FAILED' if report.problems else 'ok'}")
        for line in report.problems + report.notes:
            print(f"  {line}")
    timed = [
        (each.seconds, name, each) for name, report in reports.items() for each in report.verdicts
    ]
    for seconds, name, verdict in sorted(timed, key=lambda each: each[0], reverse=True)[:SLOWEST]:
        print(f"{seconds:6.1f} s  {name}/{verdict.case.name}")
    return 1 if any(report.problems for report in reports.values()) else 0


if __name__ == "__main__":
    sys.exit(main())
