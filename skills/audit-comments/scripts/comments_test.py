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
        self.root = Path(directory.name).resolve()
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

    def test_only_a_constant_string_that_stands_alone_counts_in_python(self) -> None:
        self.write("a.py", b'\xef\xbb\xbf"""M\xc3\xa9"""; x = 1\ndef f():\n    ("a"\n     "b")\n')
        self.write(
            "b.py", 'def f():\n    f"hello {f()}"\n    b"no"\n    "%s" % 1\n    return "no"\n'
        )
        self.assertEqual(self.comments("."), ['a.py:1:"""Mé"""', 'a.py:3:("a" "b")'])

    def test_python_it_cannot_parse_is_reported_and_its_comments_listed(self) -> None:
        self.write("a.py", '# note\nprint "old"\n')
        self.assertEqual(self.skipped("a.py"), (3, ["a.py:1:# note"], ["a.py"]))

    def test_a_labelled_comment_hides_no_ordinary_one_beside_it(self) -> None:
        self.write("a.py", "# SPDX-License-Identifier: MIT\n# preserve order\nx = 1\n")
        self.write(
            "b.go", "// Code generated by tool. DO NOT EDIT.\n// preserve order\npackage b\n"
        )
        self.write("c.sh", "# these are generated\n# by the server\ntrue\n")
        self.assertEqual(
            self.comments("--hide-labelled", "."),
            [
                "a.py:2:# preserve order",
                "b.go:2:// preserve order",
                "c.sh:1:# these are generated # by the server",
            ],
        )

    def test_a_generated_marker_after_a_shebang_is_labelled(self) -> None:
        for name, marker in (("a.js", "//"), ("a.py", "#"), ("a.ts", "//"), ("a.sh", "#")):
            self.write(name, f"#!/usr/bin/env x\n{marker} @generated\nx\n")
        listed = [line.split(":", 2)[2] for line in self.comments(".")]
        self.assertEqual(listed, [f"[generated] {m} @generated" for m in ("//", "#", "#", "//")])

    def test_a_directive_after_prose_stays_listed(self) -> None:
        self.write("a.py", "x = 1  # why  # noqa\ny = 2  # noqa: E501\n")
        self.assertEqual(
            self.comments("--hide-labelled", "a.py"), ["a.py:1:[directive] # why # noqa"]
        )

    def test_a_first_line_that_names_no_program_is_a_comment(self) -> None:
        self.write("a.yml", "#! keep this sorted\nitems: []\n")
        self.assertEqual(self.comments("a.yml"), ["a.yml:1:#! keep this sorted"])

    def test_a_name_that_only_mentions_a_dockerfile_is_not_one(self) -> None:
        self.write("Dockerfile.md", "<!-- note -->\n")
        self.write("a.Dockerfile.txt", "// note\n")
        self.write("line\nbreak.py", "# ok\n")
        result = self.run_script(".")
        self.assertEqual((result.returncode, result.stdout), (3, "line\\nbreak.py:1:# ok\n"))
        self.assertIn("Dockerfile.md", result.stderr)
        self.assertIn("a.Dockerfile.txt", result.stderr)

    def test_a_dockerfile_lists_its_directives_and_reports_other_comments(self) -> None:
        directive = "# syntax=docker/dockerfile:1\n"
        self.write("a.sh", directive)
        self.write("b/Dockerfile", f"{directive}FROM x\n")
        self.write("c.dockerfile", f"{directive}FROM x\n{directive}")
        listed = [
            "a.sh:1:# syntax=docker/dockerfile:1",
            "b/Dockerfile:1:[directive] # syntax=docker/dockerfile:1",
            "c.dockerfile:1:[directive] # syntax=docker/dockerfile:1",
        ]
        self.assertEqual(self.skipped("."), (3, listed, ["c.dockerfile"]))

    def test_a_format_with_no_parser_is_reported_only_when_it_may_hold_a_comment(self) -> None:
        cases = (
            ("a.md", "# Title\n", 0),
            ("a.md", "text <!-- note -->\n", 3),
            ("a.toml", "a = 1\n", 0),
            ("a.toml", "a = 1 # note\n", 3),
            ("a.unknown", "text\n", 3),
        )
        for name, text, status in cases:
            with self.subTest(text):
                self.write(name, text)
                self.assertEqual(self.skipped(name), (status, [], [name] if status else []))

    def test_a_linked_worktree_and_a_submodule_are_roots_of_their_own(self) -> None:
        self.write("a.sh", "# a\n")
        self.commit()
        top = self.root
        self.git("worktree", "add", "--quiet", str(top / "linked"))
        (top / ".git/modules").mkdir()
        self.git("init", "--quiet", "--separate-git-dir", str(top / ".git/modules/sub"), "sub")
        self.git("-C", "sub", "config", "core.worktree", str(top / "sub"))
        self.write("sub/a.sh", "# a\n")
        for folder in ("linked", "sub"):
            with self.subTest(folder):
                self.assertEqual(self.comments(".", folder=folder), ["a.sh:1:# a"])

    def test_paths_leave_out_other_folders_and_ignored_files(self) -> None:
        self.write(".gitignore", "out/\n")
        for name in ("src/a b.sh", "src/out/b.sh", "lib/c.sh"):
            self.write(name, "# note\n")
        self.assertEqual(self.comments("src"), ["src/a b.sh:1:# note"])

    def test_labels_what_is_not_the_audits_to_remove(self) -> None:
        self.write("a.ts", "// SPDX-FileCopyrightText: Someone\n// All rights reserved\nlet a\n")
        self.write("b.go", "// Code generated by tool. DO NOT EDIT.\npackage b\n")
        self.write("c.py", "# why\n# ruff: noqa\nx = 1  # type: ignore[assignment]\n")
        self.write(
            "d.ts", "let a\n// ast-grep-ignore\n// eslint-disable-next-line no-x -- why\nf()\n"
        )
        self.write("e.sh", "f\n# shellcheck disable=SC2086\ng # ids generated by the server\n")
        self.assertEqual(
            self.comments("."),
            [
                "a.ts:1:[licence] // SPDX-FileCopyrightText: Someone // All rights reserved",
                "b.go:1:[generated] // Code generated by tool. DO NOT EDIT.",
                "c.py:1:# why",
                "c.py:2:[directive] # ruff: noqa",
                "c.py:3:[directive] # type: ignore[assignment]",
                "d.ts:2:[directive] // ast-grep-ignore",
                "d.ts:3:[directive] // eslint-disable-next-line no-x -- why",
                "e.sh:2:[directive] # shellcheck disable=SC2086",
                "e.sh:3:# ids generated by the server",
            ],
        )
        self.assertEqual(
            self.comments("--hide-labelled", "."),
            ["c.py:1:# why", "e.sh:3:# ids generated by the server"],
        )

    def test_a_file_it_cannot_parse_is_reported_as_skipped(self) -> None:
        self.write("notes.md", "<!-- note -->\n")
        self.write("wide.py", "# a\n".encode("utf-16"))
        self.write("wider.py", "# a\n".encode("utf-32"))
        self.write("latin.py", b"# caf\xe9\n")
        self.write("image.png", b"\x89PNG\0\0")
        self.write("empty.py", "")
        self.write("a.gd", "# note\n")
        result = self.run_script(".", env={"TREE_SITTER_GDSCRIPT": ""})
        self.assertEqual((result.returncode, result.stdout), (3, ""))
        skipped = sorted(line.split(": ")[1] for line in result.stderr.splitlines())
        self.assertEqual(skipped, ["a.gd", "latin.py", "notes.md", "wide.py", "wider.py"])

    def skipped(self, *arguments: str) -> tuple[int, list[str], list[str]]:
        """The exit status, the comments, and the paths reported as skipped."""
        result = self.run_script(*arguments)
        paths = sorted(line.split(": ")[1] for line in result.stderr.splitlines())
        return result.returncode, result.stdout.splitlines(), paths

    def outside(self) -> Path:
        directory = tempfile.TemporaryDirectory()
        self.addCleanup(directory.cleanup)
        folder = Path(directory.name).resolve()
        _ = (folder / "secret.sh").write_text("# secret\n")
        return folder

    def test_paths_through_a_link_out_of_the_repository_are_skipped(self) -> None:
        outside = self.outside()
        self.write("src/a.sh", "# a\n")
        self.write("was/secret.sh", "# tracked\n")
        self.commit()
        shutil.rmtree(self.root / "was")
        (self.root / "was").symlink_to(outside)
        (self.root / "file.sh").symlink_to(outside / "secret.sh")
        self.assertEqual(self.skipped("was/secret.sh"), (3, [], ["was/secret.sh"]))
        self.assertEqual(self.skipped(str(outside)), (3, [], [os.path.relpath(outside, self.root)]))
        status, listed, skipped = self.skipped(".")
        self.assertEqual((status, listed), (3, ["src/a.sh:1:# a"]))
        self.assertLessEqual({"file.sh", "was"}, set(skipped))
        status, listed, _ = self.skipped("--base", "HEAD")
        self.assertEqual((status, listed), (3, []))

    def test_paths_list_a_linked_file_once_under_its_real_path(self) -> None:
        self.write("src/a.sh", "# a\n")
        (self.root / "link.sh").symlink_to("src/a.sh")
        (self.root / "folder").symlink_to("src")
        (self.root / "src/loop").symlink_to("..")
        for paths in ((".",), ("link.sh",), ("folder",), ("folder/a.sh", "link.sh", "src")):
            with self.subTest(paths):
                self.assertEqual(self.comments(*paths), ["src/a.sh:1:# a"])

    def test_no_program_the_repository_configures_runs(self) -> None:
        marker = self.outside() / "marker"
        traps = (
            (".", "filter.a=b.clean"),
            (".", "filter.a=b.process"),
            (".", "diff.external"),
            (".", "diff.evil.command"),
            (".", "diff.evil.textconv"),
            (".", "core.fsmonitor"),
            (".", "core.hooksPath"),
            (".", "hook.evil.command"),
            ("sub", "filter.sub.clean"),
        )
        hooks = self.outside()
        hook = hooks / "post-index-change"
        _ = hook.write_text(f"#!/bin/sh\necho ran >> '{marker}'\n")
        hook.chmod(0o755)
        top = self.root
        for index, (folder, key) in enumerate(traps):
            with self.subTest(folder=folder, key=key):
                marker.unlink(missing_ok=True)
                self.root = top / str(index)
                self.root.mkdir()
                self.git("init", "--quiet", "--initial-branch=main")
                self.write(".gitattributes", "a.sh filter=a=b diff=evil\n")
                self.write("a.sh", "# a\n")
                self.write("same.sh", "true\n")
                self.git("init", "--quiet", "sub")
                self.write("sub/.gitattributes", "b.sh filter=sub\n")
                self.write("sub/b.sh", "# b\n")
                self.git("-C", "sub", "add", "--all")
                self.git("-C", "sub", "commit", "--quiet", "--message", "sub")
                self.commit()
                value = str(hooks) if key == "core.hooksPath" else f"echo ran >> '{marker}'; cat"
                self.git("-C", folder, "config", key, value)
                if key.startswith("filter."):
                    self.git("config", "filter.a=b.required", "true")
                if key.startswith("hook."):
                    self.git("config", "hook.evil.event", "post-index-change")
                self.write("a.sh", "# a\n# more\n")
                self.write("sub/b.sh", "# c\n")
                # Git rewrites its index, which runs a hook, on finding only a file's time changed
                os.utime(self.root / "same.sh", (1, 1))
                for arguments in (("--base", "HEAD"), (".",)):
                    listed = self.run_script(*arguments).stdout.splitlines()
                    self.assertEqual(listed, ["a.sh:1:# a # more"])
                    self.assertFalse(marker.exists(), arguments)
                # Without the script's precautions, the trap springs
                os.utime(self.root / "same.sh", (2, 2))
                for command in ("diff", "status"):
                    _ = subprocess.run(
                        ["git", command], cwd=self.root, env=ENV, check=False, capture_output=True
                    )
                self.assertTrue(marker.exists(), "the trap itself does not work")
        # A working tree wider than the repository would have the files outside it listed
        self.git("config", "core.worktree", str(top))
        for arguments in (("--base", "HEAD"), (".",)):
            result = self.run_script(*arguments)
            self.assertEqual((result.returncode, result.stdout), (2, ""))
            self.assertIn("core.worktree", result.stderr)

    def test_the_exit_status_tells_an_incomplete_list_from_an_empty_one(self) -> None:
        self.write("a.sh", "true\n")
        self.write("locked.sh", "# locked\n")
        self.commit()
        self.assertEqual(self.skipped("a.sh"), (0, [], []))
        self.assertEqual(self.skipped("--base", "HEAD"), (0, [], []))
        self.write("notes.md", "<!-- note -->\n")
        self.assertEqual(self.skipped("--base", "HEAD"), (3, [], ["notes.md"]))
        self.assertEqual(self.skipped("missing.sh")[0], 2)
        if os.geteuid() != 0:
            (self.root / "locked.sh").chmod(0)
            self.assertEqual(self.skipped("locked.sh"), (3, [], ["locked.sh"]))

    def test_a_change_git_is_told_to_hide_is_listed_or_reported(self) -> None:
        self.write(".gitattributes", "a.sh -diff\n")
        self.write("a.sh", "# a\n")
        self.write("b.sh", "# b\n")
        self.commit()
        self.git("update-index", "--assume-unchanged", "b.sh")
        self.write("a.sh", "# a, edited\n")
        self.write("b.sh", "# b, edited\n")
        self.assertEqual(self.skipped("--base", "HEAD"), (3, ["a.sh:1:# a, edited"], ["b.sh"]))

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
        self.write("-a b.sh", "# a\n")
        self.assertEqual(self.comments("--", "-a b.sh"), ["-a b.sh:1:# a"])
        git = shutil.which("git")
        assert git is not None
        with tempfile.TemporaryDirectory() as programs:
            (Path(programs) / "git").symlink_to(git)
            result = self.run_script("--hide-labelled", "--", "-a b.sh", env={"PATH": programs})
        self.assertEqual(result.returncode, 2)
        self.assertIn("nix shell 'nixpkgs#ast-grep' -c", result.stderr)
        self.assertIn(f"{SCRIPT} --hide-labelled -- '-a b.sh'", result.stderr)


if __name__ == "__main__":
    _ = unittest.main()
