#!/usr/bin/env python3
"""Tests transcript.py; one fixture links this file into its `tests/`, so the gate runs it."""

import json
import sys
import tempfile
import unittest
from collections.abc import Callable
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
from transcript import has_looked, is_red_first

TESTS, SOURCE, RUN = r"tools/tests/", r"tools/src/", r"vitest|run test"
TEST = ("Edit", {"file_path": "/w/tools/tests/cli.test.ts"})
PICTURE = ("Read", {"file_path": "/w/.tmp/shot/01-current.png"})
CODE = ("Edit", {"file_path": "/w/tools/src/cli.ts"})


def shell(command: str) -> tuple[str, dict[str, str]]:
    return ("Bash", {"command": command})


def red_first(*calls: tuple[str, dict[str, str]]) -> bool:
    """What is_red_first says of a transcript holding these tool calls."""
    return ask(lambda file: is_red_first(file, TESTS, SOURCE, RUN), *calls)


def looked(*calls: tuple[str, dict[str, str]]) -> bool:
    """What has_looked says of a transcript holding these tool calls."""
    return ask(lambda file: has_looked(file, SOURCE), *calls)


def ask(question: Callable[[Path], bool], *calls: tuple[str, dict[str, str]]) -> bool:
    """The answer to a question about a transcript holding these tool calls."""
    with tempfile.TemporaryDirectory() as folder:
        file = Path(folder) / "transcript.jsonl"
        blocks = [{"type": "tool_use", "name": name, "input": given} for name, given in calls]
        lines = [{"type": "assistant", "message": {"content": [block]}} for block in blocks]
        _ = file.write_text("".join(json.dumps(line) + "\n" for line in lines))
        return question(file)


class RedFirstTest(unittest.TestCase):
    def test_a_test_run_before_the_code_is_red_first(self) -> None:
        self.assertTrue(red_first(TEST, shell("bun run test"), CODE))
        self.assertTrue(red_first(shell("cat >> tools/tests/a.test.ts <<E"), shell("vitest"), CODE))

    def test_reading_the_code_first_changes_nothing(self) -> None:
        read = shell("cat tools/src/*.ts 2>/dev/null | head")
        self.assertTrue(red_first(read, TEST, shell("vitest"), CODE))

    def test_code_before_the_test_run_is_not(self) -> None:
        self.assertFalse(red_first(CODE, TEST, shell("vitest")))
        self.assertFalse(red_first(TEST, CODE, shell("vitest")))

    def test_code_written_through_the_shell_counts(self) -> None:
        for command in (
            "sed -i s/a/b/ tools/src/cli.ts",
            "cat > tools/src/move.ts <<'E'",
            "python3 - <<'E'\nf = 'tools/src/cli.ts'\nopen(f, 'w').write(s)\nE",
        ):
            self.assertFalse(red_first(shell(command), TEST, shell("vitest")), command)

    def test_one_command_that_writes_a_test_and_runs_it_counts(self) -> None:
        edit = "p = 'tools/tests/a.test.ts'\nopen(p, 'w').write(s)"
        write = f"bun install | tail -1; python3 - <<'E'\n{edit}\nE"
        self.assertTrue(red_first(shell(f"{write}\nbun run test | tail"), CODE))
        self.assertTrue(red_first(shell(f"cat tools/src/cli.ts\n{write}\nbun run test"), CODE))
        self.assertFalse(red_first(shell(f"sed -i s/a/b/ tools/src/cli.ts && {write}\nvitest")))
        self.assertFalse(red_first(shell(f"bun run test\n{write}"), CODE))

    def test_a_test_never_run_is_not(self) -> None:
        self.assertFalse(red_first(TEST, CODE))


class LookedTest(unittest.TestCase):
    def test_a_picture_opened_after_the_last_change_counts(self) -> None:
        self.assertTrue(looked(CODE, PICTURE))
        self.assertTrue(looked(CODE, PICTURE, TEST))

    def test_one_from_before_a_change_does_not(self) -> None:
        self.assertFalse(looked(CODE, PICTURE, CODE))
        self.assertFalse(looked(PICTURE, shell("sed -i s/a/b/ tools/src/cli.ts")))

    def test_another_file_is_no_picture(self) -> None:
        self.assertFalse(looked(CODE, ("Read", {"file_path": "/w/tools/src/cli.ts"})))


if __name__ == "__main__":
    unittest.main()
