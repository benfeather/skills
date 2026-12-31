#!/usr/bin/env python3
"""Check comments.py against small git repositories it builds.

Usage: python3 comments_test.py
Exit status: 0 when every check passes, 1 otherwise. Needs what comments.py needs, GDScript's
parser included.
"""

import os
import shutil
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

SCRIPT = Path(__file__).with_name("comments.py")
ENV = {
    **os.environ,
    "GIT_CONFIG_GLOBAL": os.devnull,
    "GIT_CONFIG_NOSYSTEM": "1",
    "GIT_AUTHOR_NAME": "test",
    "GIT_AUTHOR_EMAIL": "test@example.invalid",
    "GIT_COMMITTER_NAME": "test",
    "GIT_COMMITTER_EMAIL": "test@example.invalid",
}

# Each holds the comments ONE and TWO, and a comment marker inside a string
LANGUAGES = {
    "a.sh": '#!/bin/sh\n# ONE\necho "# no" ${#x} # TWO\n',
    "a.c": 'int a; // ONE\nchar *s = "// no"; /* TWO */\n',
    "a.cpp": 'int a; // ONE\nchar *s = "// no"; /* TWO */\n',
    "a.cs": 'class A { // ONE\nstring s = "// no"; /* TWO */ }\n',
    "a.css": "/* ONE */\n#a { background: url(http://x/y); }\n/* TWO */\n",
    "a.ex": '# ONE\nx = "# no"\n# TWO\n',
    "a.gd": '## ONE\n@export var a := "# no" # TWO\n',
    "a.go": 'package a // ONE\nvar s = "// no" /* TWO */\n',
    "a.hs": '-- ONE\nx = "-- no"\n{- TWO -}\ny = 1\n',
    "a.html": '<p>no</p>\n<!-- ONE -->\n<script>let a = "// no" // TWO\n</script>\n',
    "a.java": 'class A { // ONE\nString s = "// no"; /* TWO */ }\n',
    "a.js": '#!/usr/bin/env node\nlet a = "http://no" // ONE\n/* TWO */\n',
    "a.json": '{ // ONE\n"a": "// no" /* TWO */ }\n',
    "a.kt": 'val a = 1 // ONE\nval s = "// no" /* TWO */\n',
    "a.lua": '-- ONE\nlocal a = "-- no"\n--[[ TWO ]]\n',
    "a.nix": '{ # ONE\n  a = "# no"; /* TWO */ }\n',
    "a.php": '<?php\n// ONE\n$a = "// no"; # TWO\n',
    "a.py": '#!/usr/bin/env python3\n# ONE\na = "# no"  # TWO\n',
    "a.rb": '# ONE\na = "# no" # TWO\n',
    "a.rs": 'struct A; // ONE\nconst S: &str = "// no"; /* TWO */\n',
    "a.scala": 'val a = 1 // ONE\nval s = "// no" /* TWO */\n',
    "a.swift": 'let a = 1 // ONE\nlet s = "// no" /* TWO */\n',
    "a.ts": 'const a = "http://no" // ONE\n/* TWO */\n',
    "a.tsx": '// ONE\nconst a = <a href="http://no">{/* TWO */} // no</a>\n',
    "a.yml": '# ONE\na: "# no"\nb: http://x#no # TWO\n',
    "script": '#!/usr/bin/env bash\n# ONE\necho "# no" # TWO\n',
}


class CommentsTest(unittest.TestCase):
    root: Path = Path()

    def setUp(self) -> None:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        self.root = Path(directory.name)
        self.git("init", "--quiet", "--initial-branch=main")

    def git(self, *arguments: str) -> None:
        _ = subprocess.run(
            ["git", *arguments], cwd=self.root, env=ENV, check=True, capture_output=True
        )

    def write(self, name: str, text: str | bytes) -> None:
        path = self.root / name
        path.parent.mkdir(parents=True, exist_ok=True)
        _ = path.write_bytes(text if isinstance(text, bytes) else text.encode())

    def commit(self) -> None:
        self.git("add", "--all")
        self.git("commit", "--quiet", "--message", "edit")

    def run_script(
        self, *arguments: str, folder: str = ".", env: dict[str, str] | None = None
    ) -> subprocess.CompletedProcess[str]:
        return subprocess.run(
            [sys.executable, str(SCRIPT), *arguments],
            cwd=self.root / folder,
            env=ENV | (env or {}),
            check=False,
            capture_output=True,
            text=True,
        )

    def comments(self, *arguments: str, folder: str = ".") -> list[str]:
        result = self.run_script(*arguments, folder=folder)
        self.assertEqual((result.returncode, result.stderr), (0, ""))
        return result.stdout.splitlines()

    def test_every_language_lists_its_comments_and_no_marker_in_a_string(self) -> None:
        for name, text in LANGUAGES.items():
            self.write(name, text)
        listed = self.comments(".")
        for name in LANGUAGES:
            with self.subTest(name):
                mine = [line for line in listed if line.startswith(f"{name}:")]
                self.assertEqual(len(mine), 2, mine)
                self.assertIn("ONE", mine[0])
                self.assertIn("TWO", mine[1])

    def test_a_comment_over_several_lines_is_joined_on_its_first(self) -> None:
        self.write("a.ts", "let a\n/**\n * One\n * two.\n */\nlet b\n// three\n// four\nlet c\n")
        self.assertEqual(
            self.comments("a.ts"), ["a.ts:2:/** * One * two. */", "a.ts:7:// three // four"]
        )

    def test_a_python_docstring_is_listed_and_an_assigned_string_is_not(self) -> None:
        self.write("a.py", 'def f():\n    """Doc."""\n    return "no"\n')
        self.assertEqual(self.comments("a.py"), ['a.py:2:"""Doc."""'])

    def test_paths_leave_out_other_folders_and_ignored_files(self) -> None:
        self.write(".gitignore", "out/\n")
        for name in ("src/a b.sh", "src/out/b.sh", "lib/c.sh"):
            self.write(name, "# note\n")
        self.assertEqual(self.comments("src"), ["src/a b.sh:1:# note"])

    def test_labels_what_is_not_the_audits_to_remove(self) -> None:
        self.write("a.ts", "// Copyright (c) 2020 Someone\n// All rights reserved\nlet a\n")
        self.write("b.go", "// Code generated by tool. DO NOT EDIT.\npackage b\n")
        self.write("c.py", "# why\n# ruff: noqa\nx = 1  # type: ignore[assignment]\n")
        self.write(
            "d.ts", "let a\n// ast-grep-ignore\n// eslint-disable-next-line no-x -- why\nf()\n"
        )
        self.write("e.sh", "f\n# shellcheck disable=SC2086\ng # ids generated by the server\n")
        self.assertEqual(
            self.comments("."),
            [
                "a.ts:1:[licence] // Copyright (c) 2020 Someone // All rights reserved",
                "b.go:1:[generated] // Code generated by tool. DO NOT EDIT.",
                "c.py:1:# why",
                "c.py:2:[directive] # ruff: noqa",
                "c.py:3:[directive] # type: ignore[assignment]",
                "d.ts:2:[directive] // ast-grep-ignore // eslint-disable-next-line no-x -- why",
                "e.sh:2:[directive] # shellcheck disable=SC2086",
                "e.sh:3:# ids generated by the server",
            ],
        )
        self.assertEqual(
            self.comments("--hide-labelled", "."),
            ["c.py:1:# why", "e.sh:3:# ids generated by the server"],
        )

    def test_a_file_it_cannot_parse_is_reported_as_skipped(self) -> None:
        self.write("notes.md", "# Title\n")
        self.write("latin.py", b"# caf\xe9\n")
        self.write("image.png", b"\x89PNG\0\0")
        self.write("empty.py", "")
        self.write("a.gd", "# note\n")
        result = self.run_script(".", env={"TREE_SITTER_GDSCRIPT": ""})
        self.assertEqual((result.returncode, result.stdout), (0, ""))
        skipped = sorted(line.split(": ")[1] for line in result.stderr.splitlines())
        self.assertEqual(skipped, ["a.gd", "latin.py", "notes.md"])

    def test_a_change_lists_new_edited_and_attached_comments(self) -> None:
        before = """import a

# above the changed function
def changed():
    # above another line
    x = 1
    # above the changed line
    y = 2


# above an untouched function
def untouched():
    z = 1  # trailing, edited


# above the lost code
lost = 1
kept = 1
"""
        self.write("a.py", before)
        self.write("gone.py", "# gone\n")
        self.commit()
        self.git("checkout", "--quiet", "-b", "work")
        self.write("a.py", before.replace("y = 2", "y = 3"))
        self.commit()
        (self.root / "gone.py").unlink()
        edited = before.replace("y = 2", "y = 3").replace("lost = 1\n", "")
        self.write("a.py", edited.replace("trailing, edited", "trailing, new"))
        self.write("new file.py", "# new\n")
        self.assertEqual(
            self.comments(),
            [
                "a.py:3:# above the changed function",
                "a.py:7:# above the changed line",
                "a.py:11:# above an untouched function",
                "a.py:13:# trailing, new",
                "a.py:16:# above the lost code",
                "new file.py:1:# new",
            ],
        )

    def test_a_change_concerns_the_comment_past_a_decorator_and_a_files_header(self) -> None:
        code = """// header

let a
class A {
  /** doc */
  @dec()
  m() {
    f()
  }
  // other
  n() {}
}
"""
        self.write("a.ts", code)
        self.commit()
        self.write("a.ts", code.replace("f()", "g()"))
        self.assertEqual(self.comments(), ["a.ts:1:// header", "a.ts:5:/** doc */"])

    def test_a_moved_file_lists_only_what_its_change_concerns(self) -> None:
        code = "".join(f"let a{n}\n// about {n}\nlet b{n} = {n}\n" for n in range(9))
        self.write("old.ts", code)
        self.commit()
        self.git("mv", "old.ts", "new.ts")
        self.write("new.ts", code.replace("b4 = 4", "b4 = 5"))
        self.assertEqual(self.comments(), ["new.ts:14:// about 4"])

    def test_base_names_the_commit_to_compare_with(self) -> None:
        self.write("a.sh", "# one\n")
        self.commit()
        self.write("b.sh", "# two\n")
        self.commit()
        self.assertEqual(self.comments(), [])
        self.assertEqual(self.comments("--base", "HEAD~1"), ["b.sh:1:# two"])

    def test_from_a_subdirectory_paths_are_relative_to_it(self) -> None:
        self.write("src/a.sh", "# a\n")
        self.write("lib/b.sh", "# b\n")
        self.git("commit", "--quiet", "--allow-empty", "--message", "base")
        self.assertEqual(self.comments(folder="src"), ["../lib/b.sh:1:# b", "a.sh:1:# a"])
        self.assertEqual(self.comments(".", folder="src"), ["a.sh:1:# a"])

    def test_without_ast_grep_it_names_the_command_that_provides_it(self) -> None:
        self.write("a.sh", "# a\n")
        git = shutil.which("git")
        assert git is not None
        with tempfile.TemporaryDirectory() as programs:
            (Path(programs) / "git").symlink_to(git)
            result = self.run_script(".", env={"PATH": programs})
        self.assertEqual(result.returncode, 2)
        self.assertIn("nix shell nixpkgs#ast-grep -c", result.stderr)


if __name__ == "__main__":
    _ = unittest.main()
