"""List the comments of a change, or every comment under the given paths.

With no PATH, list the comments a change concerns: those on lines it added or edited, and those
attached to code it touched. The change runs from the merge base with the default branch to the
working tree, uncommitted and untracked files included. A comment is attached to the code that
follows it, a trailing comment to the code before it on its line, a docstring to its definition,
and a comment above a file's first code to the whole file.

With PATHs, list every comment in the files under them, leaving out what git ignores.

Usage: comments.py [--base REF] [--hide-labelled]
       comments.py [--hide-labelled] [--] PATH ...
Output: one line per comment, path:line:text, with paths relative to the current directory. A
comment that spans lines, or a run of line comments, is joined on its first line. A Python string
that stands alone as a statement counts as a comment. A shebang does not. A labelled comment is
never joined with an ordinary one. The text starts with
[licence], [generated] or [directive] when the comment is one of those.
A symbolic link to a file or folder in the repository counts as what it points to, listed once
under its real path. With no PATH, a link is left out, as its target has its own changes.
Standard error: "skipped: path: reason" for each file whose comments may be missing from the list:
one with no parser, one that can't be read, one whose real location is outside the repository.
Binary and empty files are left out without a report, and so are files with no parser that hold no
comment marker of their format, such as Markdown with no "<!--" and TOML with no "#".
Exit status: 0 when the list is complete, even if it is empty; 3 when something was skipped, so
the list is incomplete; 2 on bad usage or when git or ast-grep fails, with no list.

It runs no program that the repository configures, such as a filter, a diff driver or a hook.

Needs git and ast-grep. GDScript also needs its tree-sitter parser, a shared library named by
$TREE_SITTER_GDSCRIPT.
"""

import argparse
import ast
import codecs
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import warnings
from bisect import bisect_right
from collections.abc import Iterable, Mapping
from dataclasses import dataclass, field, replace
from functools import cache
from io import TextIOWrapper
from pathlib import Path
from typing import NotRequired, TypedDict, cast

GDSCRIPT_VARIABLE = "TREE_SITTER_GDSCRIPT"
GDSCRIPT_FIX = (
    f'set {GDSCRIPT_VARIABLE}="$(nix build --no-link --print-out-paths '
    'nixpkgs#tree-sitter-grammars.tree-sitter-gdscript)/parser"'
)


@dataclass(frozen=True)
class Language:
    """How ast-grep names a language and the parts of its syntax tree that matter here."""

    name: str
    extensions: str
    comments: tuple[str, ...] = ("comment",)
    # Siblings between a comment and the code it describes, such as a decorator
    attributes: tuple[str, ...] = ()
    # Nodes that hold a body's statements but not the comment above the first of them
    wrappers: tuple[str, ...] = ()


C_LIKE = ("line_comment", "block_comment")
LANGUAGES = (
    Language("Bash", "sh bash bats ksh zsh"),
    Language("C", "c h"),
    Language("Cpp", "cpp cc cxx hpp hh ino"),
    Language("CSharp", "cs"),
    Language("Css", "css", ("comment", "js_comment")),
    Language("Elixir", "ex exs"),
    Language("Go", "go"),
    Language("Haskell", "hs"),
    Language("Hcl", "hcl tf"),
    Language("Html", "html htm"),
    Language("Java", "java", C_LIKE),
    Language("JavaScript", "js cjs mjs jsx", attributes=("decorator",)),
    Language("Json", "json jsonc"),
    Language("Kotlin", "kt kts", ("line_comment", "multiline_comment")),
    Language("Lua", "lua"),
    Language("Nix", "nix", wrappers=("binding_set",)),
    Language("Php", "php"),
    Language("Python", "py pyi", wrappers=("block",)),
    Language("Ruby", "rb gemspec"),
    Language("Rust", "rs", C_LIKE, attributes=("attribute_item",)),
    Language("Scala", "scala sc sbt", ("comment", "block_comment")),
    Language("Swift", "swift", ("comment", "multiline_comment")),
    Language("Tsx", "tsx", attributes=("decorator",)),
    Language("TypeScript", "ts cts mts", attributes=("decorator",)),
    Language("Yaml", "yml yaml"),
    Language("gdscript", "gd", attributes=("annotation", "annotations")),
)
BY_EXTENSION = {extension: one for one in LANGUAGES for extension in one.extensions.split()}
INTERPRETERS = (
    (re.compile(rb"#!.*\b(ba|z|k|da)?sh\b"), BY_EXTENSION["sh"]),
    (re.compile(rb"#!.*\bpython"), BY_EXTENSION["py"]),
    (re.compile(rb"#!.*\b(node|bun|deno)\b"), BY_EXTENSION["ts"]),
)

LICENCE = re.compile(
    r"\bSPDX-[A-Z][\w-]*:|@licen[cs]e\b|copyright\s+(?:\(c\)|©|\d{4})|licensed under"
    + r"|permission is hereby granted|all rights reserved",
    re.IGNORECASE,
)
GENERATED = re.compile(
    r"@generated\b|\bauto-?(?:matically )?generated\b|\bgenerated (?:by|from|with|code|file)\b",
    re.IGNORECASE,
)
# A tool reads its directive at the start of a comment, or after a second marker on the same line
DIRECTIVE = re.compile(
    r"(?:^|\s)(?:#|//|--|/\*|<!--)[\s/*#!]*(?:"
    + r"@ts-(?:ignore|expect-error|nocheck|check)\b|<(?:reference|amd-module)\b"
    + r"|@?[a-z][\w-]*-(?:ignore|disable|enable)\b|@vite-ignore\b|webpack[A-Z]\w*:"
    + r"|(?:eslint|oxlint|biome|stylelint|tslint|jshint|jslint)(?:-[a-z-]+\b|:|\s+[\w@/-]+:)"
    + r"|(?:istanbul|c8|v8|node:coverage)\s+(?:ignore|disable|enable)\b|[@#]__[A-Z_]+__"
    + r"|@jsx\w*\s|[#@]\s*sourceMappingURL="
    + r"|noqa\b|type:\s*ignore\b|pragma:\s*no\s?(?:cover|branch)|-\*-|nosec\b|nosemgrep\b"
    + r"|(?:based)?pyright:|(?:mypy|ruff|flake8|pylint|isort|yapf):|fmt:\s*(?:on|off|skip)\b"
    + r"|(?:gdlint|gdformat|shellcheck|hadolint|yamllint|luacheck|rubocop|swiftlint|cspell"
    + r"|codespell|yaml-language-server|stylua|deadnix|statix|phpcs|ktlint):?\s*[\w=:$-]"
    + r"|go:[a-z]|nolint\b|\+build\b|NOLINT|clang-format\s+(?:on|off)\b)"
)
# Docker stops looking for these at the first line that is not one
DOCKERFILE = re.compile(
    r"(?:dockerfile|containerfile)(?:\.[^.]+)?|.+\.(?:dockerfile|containerfile)", re.IGNORECASE
)
DOCKERFILE_DIRECTIVE = re.compile(rb"[ \t]*#[ \t]*(?:syntax|escape|check)[ \t]*=", re.IGNORECASE)
# What opens every comment in a format with no parser here, by extension or by whole name
UNPARSED_MARKERS = {
    **dict.fromkeys((".md", ".markdown"), b"<!--"),
    **dict.fromkeys((".toml", ".cmake", ".fish", ".awk", ".mk", ".gd"), b"#"),
    **dict.fromkeys((".gitignore", ".gitattributes", ".dockerignore", "makefile"), b"#"),
}
# It names a path, which tells it from Rust's `#![attribute]` and from a comment that opens `#!`
SHEBANG = re.compile(rb"(?:\xef\xbb\xbf)?#![ \t]*/[^\n]*")
WIDE_MARKS = (codecs.BOM_UTF16_LE, codecs.BOM_UTF16_BE, codecs.BOM_UTF32_LE, codecs.BOM_UTF32_BE)
LINE_MARKER = re.compile(r"//[/!]?|#+|--(?!\[)|;+")
HUNK = re.compile(rb"^@@ -\d+(?:,\d+)? \+(\d+)(?:,(\d+))? @@", re.MULTILINE)

Span = tuple[int, int]
DIRECTIVE_LABEL = "[directive] "


class Offsets(TypedDict):
    start: int
    end: int


class Range(TypedDict):
    byteOffset: Offsets


class Node(TypedDict):
    range: Range


class Variables(TypedDict):
    single: dict[str, Node]


class Match(Node):
    """One line of ast-grep's JSON output, as far as it is read here."""

    file: str
    ruleId: str
    metaVariables: NotRequired[Variables]


class CommentsError(Exception):
    """A failure whose message tells the caller what to do."""


@dataclass(frozen=True)
class Change:
    """The lines a file gained or had edited, and the lines after which it lost some."""

    added: tuple[Span, ...] = ()
    removed_after: tuple[int, ...] = ()

    def touches(self, span: Span) -> bool:
        first, last = span
        return any(start <= last and end >= first for start, end in self.added) or any(
            first <= line < last for line in self.removed_after
        )


@dataclass(frozen=True)
class Comment:
    first: int
    last: int
    column: int
    text: str
    own_line: bool
    label: str
    # The lines whose change concerns the comment, its own included
    scope: Span

    def continued_by(self, other: "Comment") -> bool:
        """Whether the two are lines of one run of line comments."""
        mine, theirs = LINE_MARKER.match(self.text), LINE_MARKER.match(other.text)
        return (
            mine is not None
            and theirs is not None
            and mine[0] == theirs[0]
            and other.own_line
            and other.column == self.column
            and other.first == self.last + 1
            and other.label == self.label
            and self.label != DIRECTIVE_LABEL
        )

    def hidden(self) -> bool:
        """Whether it is all the tool's to read. A directive after prose hides no prose."""
        return bool(self.label) and (
            self.label != DIRECTIVE_LABEL or DIRECTIVE.match(self.text) is not None
        )

    def joined(self, other: "Comment") -> "Comment":
        scope = (min(self.scope[0], other.scope[0]), max(self.scope[1], other.scope[1]))
        return replace(self, last=other.last, text=f"{self.text} {other.text}", scope=scope)


def label_of(text: str, header: bool) -> str:
    """The label of a comment, which is a header when it stands above the file's first code."""
    if DIRECTIVE.search(text):
        return DIRECTIVE_LABEL
    if LICENCE.search(text):
        return "[licence] "
    if header and GENERATED.search(text):
        return "[generated] "
    return ""


@dataclass
class Found:
    """A comment's end, and the code around it by rule, all as byte offsets."""

    end: int
    code: dict[str, Span] = field(default_factory=dict)


class Source:
    """A file's bytes, addressed by line."""

    def __init__(self, data: bytes) -> None:
        self.data: bytes = data
        self.starts: list[int] = [0, *(match.end() for match in re.finditer(rb"\n", data))]

    def line(self, offset: int) -> int:
        return bisect_right(self.starts, offset)

    def lines(self, span: Span) -> Span:
        """The lines a node covers. Some grammars end a node after its newline."""
        start, end = span
        return self.line(start), self.line(start + max(len(self.data[start:end].rstrip()), 1) - 1)

    def comments(self, found: dict[int, Found]) -> list[Comment]:
        comments: list[Comment] = []
        shebang = SHEBANG.match(self.data)
        header, previous_end = True, shebang.end() if shebang else 0
        for start, one in sorted(found.items()):
            if shebang and start < shebang.end():
                continue
            header = header and not self.data[previous_end:start].strip(b"\xef\xbb\xbf \t\r\n")
            # A comment can stand inside a parenthesised docstring
            previous_end = max(previous_end, one.end)
            text = self.data[start : one.end].decode()
            first, last = self.lines((start, one.end))
            line_start = self.starts[first - 1]
            own_line = not self.data[line_start:start].strip()
            comment = Comment(
                first=first,
                last=last,
                column=start - line_start,
                text=" ".join(text.split()),
                own_line=own_line,
                label=label_of(" ".join(text.split()), header),
                scope=(1, len(self.starts)) if header else self.scope((first, last), own_line, one),
            )
            if comments and comments[-1].continued_by(comment):
                comments[-1] = comments[-1].joined(comment)
            else:
                comments.append(comment)
        return comments

    def docstrings(self) -> dict[int, Found]:
        """Each string that stands alone as a Python statement, with the code that holds it.

        Raises SyntaxError or ValueError when this Python can't parse the file.
        """
        if re.search(rb"\r(?!\n)", self.data):
            raise ValueError("a lone carriage return, which only Python counts as a line's end")
        text = self.data.decode("utf-8-sig")
        mark = len(self.data) - len(text.encode())
        with warnings.catch_warnings():
            warnings.simplefilter("ignore")
            tree = ast.parse(text)

        def span(node: ast.stmt | ast.excepthandler) -> Span:
            last, column = node.end_lineno or node.lineno, node.end_col_offset or 0
            start = self.starts[node.lineno - 1] + node.col_offset
            end = self.starts[last - 1] + column
            return (
                start + (mark if node.lineno == 1 else 0),
                end + (mark if last == 1 else 0),
            )

        found: dict[int, Found] = {}
        for owner in ast.walk(tree):
            for node in ast.iter_child_nodes(owner):
                match node:
                    case ast.Expr(value=ast.Constant(value=str())):
                        start, end = span(node)
                        scope = (start, end)
                        if isinstance(owner, ast.Module):
                            scope = (0, len(self.data))
                        elif isinstance(owner, ast.stmt | ast.excepthandler):
                            scope = span(owner)
                        found[start] = Found(end, {"docstring": scope})
                    case _:
                        pass
        return found

    def dockerfile_directives(self) -> tuple[list[Comment], bytes]:
        """A Dockerfile's parser directives, and the rest of the file."""
        directives: list[Comment] = []
        lines = self.data.removeprefix(codecs.BOM_UTF8).splitlines(keepends=True)
        for number, line in enumerate(lines, start=1):
            if not DOCKERFILE_DIRECTIVE.match(line):
                break
            text = " ".join(line.decode(errors="replace").split())
            whole_file = (1, len(self.starts))
            directives.append(Comment(number, number, 0, text, True, DIRECTIVE_LABEL, whole_file))
        return directives, b"".join(lines[len(directives) :])

    def scope(self, own: Span, own_line: bool, found: Found) -> Span:
        first, last = own
        code = {rule: self.lines(span) for rule, span in found.code.items()}
        if "docstring" in code:
            return code["docstring"]
        if not own_line:
            before = code.get("before", own)
            return (before[0] if before[1] == first else first), last
        if "after" in code:
            return first, code["after"][1]
        # The last comment in a block: the code just above it, and what stood below it
        return code.get("before", own)[1], last + 1


class Skips:
    """Reports what the list leaves out, and remembers that it did."""

    def __init__(self) -> None:
        self.any: bool = False

    def add(self, path: Path, reason: str) -> None:
        self.any = True
        print(f"skipped: {shown(path)}: {reason}", file=sys.stderr)


def run_git(
    arguments: tuple[str, ...], cwd: Path | None, env: dict[str, str]
) -> subprocess.CompletedProcess[bytes]:
    command = ["git", "--literal-pathspecs", "--no-optional-locks", "--no-lazy-fetch", *arguments]
    result = subprocess.run(command, cwd=cwd, env=env, capture_output=True, check=False)
    if result.returncode != 0:
        detail = result.stderr.decode(errors="replace").strip()
        raise CommentsError(detail or f"git {arguments[0]} failed")
    return result


@cache
def safe_environment() -> dict[str, str]:
    """An environment in which git runs no filter, hook or file system monitor.

    The repository may be hostile, and no option turns its filters off, so each configured one is
    overridden by name. The environment holds names that `-c` can't, such as one with an "=".
    """
    config = [("core.fsmonitor", "false"), ("core.hooksPath", os.devnull)]
    listing = run_git(("config", "--null", "--name-only", "--list"), None, dict(os.environ))
    for key in names(listing.stdout):
        driver = key.rpartition(".")[0]
        if key.startswith("filter."):
            config += [(f"{driver}.{command}", "") for command in ("clean", "smudge", "process")]
            config.append((f"{driver}.required", "false"))
        elif key.startswith("hook.") and driver != "hook":
            config.append((f"{driver}.enabled", "false"))
    environment = dict(os.environ)
    first = int(environment.get("GIT_CONFIG_COUNT") or 0)
    for index, (key, value) in enumerate(dict(config).items(), start=first):
        environment[f"GIT_CONFIG_KEY_{index}"] = key
        environment[f"GIT_CONFIG_VALUE_{index}"] = value
        environment["GIT_CONFIG_COUNT"] = str(index + 1)
    return environment


def git(*arguments: str, cwd: Path | None = None) -> bytes:
    return run_git(arguments, cwd, safe_environment()).stdout


def list_files(root: Path, skips: Skips, *arguments: str) -> list[str]:
    """What `git ls-files` lists. It succeeds past a folder it can't open, with only a warning."""
    command = ("ls-files", "--exclude-standard", "-z", *arguments)
    result = run_git(command, root, safe_environment())
    if result.stderr:
        skips.add(root, result.stderr.decode(errors="replace").strip())
    return names(result.stdout)


def repository_root() -> Path:
    """The folder that holds the nearest `.git`, a file in a linked worktree or a submodule.

    Git's own answer follows `core.worktree`, by which a hostile repository could have the files
    outside it listed.
    """
    told = Path(os.fsdecode(git("rev-parse", "--show-toplevel").rstrip(b"\n"))).resolve()
    here = Path.cwd()
    root = next((one for one in (here, *here.parents) if os.path.lexists(one / ".git")), None)
    if root != told:
        raise CommentsError(
            f"git takes {told} as the working tree, but the nearest .git is in {root}: "
            + "check core.worktree in the repository's configuration, and GIT_WORK_TREE"
        )
    return told


def names(output: bytes) -> list[str]:
    return [os.fsdecode(name) for name in output.split(b"\0") if name]


def merge_base(base: str | None) -> str:
    """The commit where HEAD left the base, by default the remote's or the local default branch."""
    candidates = (
        [base] if base else ["origin/HEAD", "origin/main", "origin/master", "main", "master"]
    )
    for candidate in candidates:
        try:
            commit = git("rev-parse", "--verify", "--end-of-options", f"{candidate}^{{commit}}")
        except CommentsError:
            continue
        try:
            return git("merge-base", commit.decode().strip(), "HEAD").decode().strip()
        except CommentsError as error:
            raise CommentsError(
                f"{candidate} and HEAD share no commit: name another --base"
            ) from error
    raise CommentsError(
        f"no commit named {base}" if base else "no default branch found: name a --base"
    )


def changed_files(root: Path, base: str | None, skips: Skips) -> dict[Path, Change | None]:
    """Each file the change left in place. None stands for a change that added the whole file."""
    commit = merge_base(base)
    # Git would start a process inside a submodule to look for its uncommitted changes, and give no
    # hunks for a file whose attributes call it binary
    options = (
        *("--no-ext-diff", "--no-textconv", "--ignore-submodules=dirty", "--submodule=short"),
        *("--text", "--no-color", "--find-renames"),
    )
    exact = ("--unified=0", "--inter-hunk-context=0")
    status = names(
        git("diff", *options, "--name-status", "-z", "--diff-filter=d", commit, "--", cwd=root)
    )
    files: dict[Path, Change | None] = {}
    fields = iter(status)
    for kind in fields:
        paths = [next(fields)]
        if kind[0] in "RC":
            paths.append(next(fields))
        if kind[0] == "A":
            files[root / paths[-1]] = None
            continue
        # Both of a rename's paths, or git reports the new file as wholly added
        patch = git("diff", *options, *exact, commit, "--", *paths, cwd=root)
        added: list[Span] = []
        removed_after: list[int] = []
        for hunk in HUNK.finditer(patch):
            start, count = int(hunk[1]), int(hunk[2] or 1)
            if count:
                added.append((start, start + count - 1))
            else:
                removed_after.append(start)
        files[root / paths[-1]] = Change(tuple(added), tuple(removed_after))
    untracked = list_files(root, skips, "--others")
    files |= {root / name: None for name in untracked}
    for entry in list_files(root, skips, "--cached", "-v"):
        tag, name = entry[0], entry[2:]
        # Lower case is assume-unchanged and S is skip-worktree
        if (tag.islower() or tag == "S") and os.path.lexists(root / name):
            skips.add(root / name, "git is set to ignore its changes")
    inside: dict[Path, Change | None] = {}
    for path, change in files.items():
        real = real_path(path, root, skips)
        if real == path:
            inside[path] = change
    return inside


def real_path(path: Path, root: Path, skips: Skips) -> Path | None:
    """The path with its links followed, or None after reporting one that leaves the repository."""
    real = Path(os.path.realpath(path))
    if not real.is_relative_to(root) or real.is_relative_to(root / ".git"):
        skips.add(path, "its real location is outside the repository's files")
    elif not os.path.lexists(real):
        skips.add(path, "a broken link")
    else:
        return real
    return None


def files_under(root: Path, paths: list[str], skips: Skips) -> dict[Path, None]:
    """Every file under the paths that git tracks or would add, by its real path."""
    for path in paths:
        if not os.path.lexists(path):
            raise CommentsError(f"no such file or directory: {path}")
    files: dict[Path, None] = {}
    pending = [Path.cwd() / path for path in paths]
    followed: set[Path] = set()
    while pending:
        path = pending.pop()
        real = real_path(path, root, skips)
        if real is None or real in followed:
            continue
        followed.add(real)
        listing = ("--cached", "--others", "--deduplicate", "--", os.path.relpath(real, root))
        under = list_files(root, skips, *listing)
        if not under:
            skips.add(path, "git ignores it, or it holds no files")
        for name in under:
            file = root / name
            if os.path.realpath(file) != str(file):
                pending.append(file)
            # A file deleted from the working tree stays listed until the deletion is staged
            elif os.path.lexists(file):
                files[file] = None
    return files


def shown(path: Path) -> str:
    """The path as one line, whatever its name holds."""
    return os.path.relpath(path, Path.cwd()).replace("\n", "\\n").replace("\r", "\\r")


def language_of(path: Path, data: bytes) -> Language | None:
    if path.suffix:
        return BY_EXTENSION.get(path.suffix[1:].lower())
    shebang = data.split(b"\n", 1)[0]
    return next((language for pattern, language in INTERPRETERS if pattern.match(shebang)), None)


def readable(
    paths: Iterable[Path], skips: Skips
) -> tuple[list[tuple[Path, Language, Source]], list[tuple[Path, list[Comment]]]]:
    """The files that have a parser, and the directives of each Dockerfile, which has none.

    Reports each other text file that may hold a comment.
    """
    dockerfiles: list[tuple[Path, list[Comment]]] = []
    sources: list[tuple[Path, Language, Source]] = []
    parser = os.environ.get(GDSCRIPT_VARIABLE, "")
    for path in sorted(paths):
        if path.is_dir():
            skips.add(path, "a repository of its own")
            continue
        try:
            data = path.read_bytes()
        except OSError as error:
            skips.add(path, error.strerror or "unreadable")
            continue
        if data.startswith(WIDE_MARKS):
            skips.add(path, "unsupported encoding: UTF-16 or UTF-32")
            continue
        if b"\0" in data or not data.strip():
            continue
        language = language_of(path, data)
        if language is not None and (language.name != "gdscript" or Path(parser).is_file()):
            sources.append((path, language, Source(data)))
            continue
        marker = UNPARSED_MARKERS.get((path.suffix or path.name).lower())
        if marker is None and DOCKERFILE.fullmatch(path.name):
            directives, data = Source(data).dockerfile_directives()
            dockerfiles.append((path, directives))
            marker = b"#"
        if marker is not None and marker not in data:
            continue
        if language is None:
            skips.add(path, f"no parser for {path.suffix or 'a file with no extension'}")
        else:
            skips.add(path, f"no GDScript parser: {GDSCRIPT_FIX}")
    return sources, dockerfiles


def rules(language: Language) -> list[dict[str, object]]:
    """The ast-grep rules that find a language's comments and capture the code around each."""

    def kinds(names: tuple[str, ...]) -> list[dict[str, object]]:
        return [{"kind": name} for name in names]

    code = "$CODE"
    comment = {"any": kinds(language.comments)}
    not_code = {"any": kinds(language.comments + language.attributes + language.wrappers)}
    after = [
        {"pattern": code, "not": not_code},
        *(
            {"kind": wrapper, "has": {"pattern": code, "nthChild": 1}}
            for wrapper in language.wrappers
        ),
    ]
    found: dict[str, Mapping[str, object]] = {
        "comment": comment,
        "after": {**comment, "precedes": {"any": after, "stopBy": "end"}},
        "before": {**comment, "follows": {"pattern": code, "not": comment, "stopBy": "end"}},
    }
    return [
        {
            "id": f"{language.name}.{name}",
            "language": language.name,
            "severity": "info",
            "rule": rule,
        }
        for name, rule in found.items()
    ]


def offsets(node: Node) -> Span:
    span = node["range"]["byteOffset"]
    return span["start"], span["end"]


def scan(
    sources: list[tuple[Path, Language, Source]], skips: Skips
) -> list[tuple[Path, list[Comment]]]:
    """Parse the files with ast-grep, reporting each it refuses.

    It reads copies under names of our own, so that no file name, ignore file or ast-grep
    configuration in the repository changes what it finds.
    """
    if not sources:
        return []
    program = shutil.which("ast-grep")
    if program is None:
        command = ["nix", "shell", "nixpkgs#ast-grep", "-c", "python3", *sys.argv]
        raise CommentsError(f"ast-grep is not installed: run {shlex.join(command)}")
    languages = {language.name: language for _, language, _ in sources}
    if "Html" in languages:
        # ast-grep parses a page's scripts and styles as these
        languages |= {
            BY_EXTENSION[embedded].name: BY_EXTENSION[embedded] for embedded in ("js", "css")
        }
    config: dict[str, object] = {"ruleDirs": []}
    command = [program, "scan", "--config", "sgconfig.yml", "--json=stream", "--inspect=entity"]
    command += [f"--no-ignore={kind}" for kind in ("dot", "exclude", "global", "parent", "vcs")]
    if "gdscript" in languages:
        library = str(Path(os.environ[GDSCRIPT_VARIABLE]).resolve())
        config["customLanguages"] = {"gdscript": {"libraryPath": library, "extensions": ["gd"]}}
        command.append("--custom-languages=allow")
    documents = [json.dumps(rule) for one in languages.values() for rule in rules(one)]
    command += ["--inline-rules", "\n---\n".join(documents), "source"]
    with tempfile.TemporaryDirectory(prefix="comments-") as directory:
        folder = Path(directory)
        _ = (folder / "sgconfig.yml").write_text(json.dumps(config))
        (folder / "source").mkdir()
        for index, (_, language, source) in enumerate(sources):
            copy = folder / "source" / f"{index}.{language.extensions.split()[0]}"
            # This text in a comment would hide the next line's matches. The lengths are equal.
            _ = copy.write_bytes(source.data.replace(b"ast-grep-ignore", b"ast-grep_ignore"))
        result = subprocess.run(command, cwd=folder, capture_output=True, check=False)
    log = result.stderr.decode(errors="replace")
    if result.returncode != 0:
        raise CommentsError(f"ast-grep failed: {log.strip()}")
    unread: set[int] = set()
    for refused in re.finditer(r"entity\|file\|source/(\d+)\.\w+: skipped=(\w+)", log):
        unread.add(int(refused[1]))
        skips.add(sources[int(refused[1])][0], f"ast-grep refused it: {refused[2]}")
    found: list[dict[int, Found]] = [{} for _ in sources]
    for line in result.stdout.splitlines():
        match = cast("Match", json.loads(line))
        start, end = offsets(match)
        comment = found[int(Path(match["file"]).stem)].setdefault(start, Found(end))
        captured = (
            match["metaVariables"]["single"].get("CODE") if "metaVariables" in match else None
        )
        if captured:
            comment.code[match["ruleId"].split(".")[1]] = offsets(captured)
    for index, (path, language, source) in enumerate(sources):
        if language.name == "Python" and index not in unread:
            try:
                found[index] |= source.docstrings()
            except (SyntaxError, ValueError, RecursionError, MemoryError) as error:
                reason = error.msg if isinstance(error, SyntaxError) else str(error)
                skips.add(
                    path, f"its docstrings are not listed, as Python can't parse it: {reason}"
                )
    return [
        (path, source.comments(matches))
        for (path, _, source), matches in zip(sources, found, strict=True)
    ]


def main() -> int:
    parser = argparse.ArgumentParser(
        description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter
    )
    _ = parser.add_argument("paths", nargs="*", metavar="PATH", help="list every comment under it")
    _ = parser.add_argument("--base", metavar="REF", help="compare with this branch or commit")
    _ = parser.add_argument(
        "--hide-labelled",
        action="store_true",
        help="leave out licence headers, generated-file markers and tool directives",
    )
    args = parser.parse_args()
    paths, base = cast("list[str]", args.paths), cast("str | None", args.base)
    hide_labelled = cast("bool", args.hide_labelled)
    if paths and base:
        parser.error("--base compares a change: give it or PATHs, not both")
    skips = Skips()
    try:
        root = repository_root()
        files = files_under(root, paths, skips) if paths else changed_files(root, base, skips)
        sources, dockerfiles = readable(files, skips)
        listed = sorted([*dockerfiles, *scan(sources, skips)], key=lambda one: one[0])
    except CommentsError as error:
        print(f"comments.py: {error}", file=sys.stderr)
        return 2
    for path, comments in listed:
        change = files[path]
        for comment in comments:
            if change is not None and not change.touches(comment.scope):
                continue
            if not (hide_labelled and comment.hidden()):
                print(f"{shown(path)}:{comment.first}:{comment.label}{comment.text}")
    return 3 if skips.any else 0


if __name__ == "__main__":
    # Let `| head` end the script quietly, and print a file name git stores in any encoding
    _ = signal.signal(signal.SIGPIPE, signal.SIG_DFL)
    for stream in (sys.stdout, sys.stderr):
        cast("TextIOWrapper", stream).reconfigure(encoding="utf-8", errors="surrogateescape")
    sys.exit(main())
