"""Remembers which fixtures' self-tests passed, and on what, for every worktree of this clone.

A landing's gate runs on what its worker's gate just passed, and a retried landing on what the last
try did, so the same self-tests would run again on the same files. A pass may only ever skip a
self-test that would pass again: it is kept under a digest of everything a sealed self-test
(sealed.py) rests on, and where something can't be told by a digest, nothing is remembered.
"""

import hashlib
import os
import stat
import subprocess
from collections.abc import Iterable, Iterator
from pathlib import Path

FIXTURES = "evals/fixtures"
# Whole, as a fixture may read another's folder: gh-short-refund builds its repo from
# gh-report-defect's. Outside them a self-test reads only commits, by their ids.
FOLDERS = (FIXTURES, "evals/scripts", "evals/testbed")
FILES = ("bun.lock", "flake.nix", "flake.lock")
# Settings of the clone that change with every branch, and that no self-test's git command reads
BRANCHES = ("branch.", "remote.")


class Untold(Exception):
    """Something the self-tests rest on that a digest can't stand for."""


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE, text=True
    ).stdout


def _is_bytecode(folder: Path) -> bool:
    """Whether a folder holds only what Python made of the scripts beside it, which goes unread."""
    return folder.name == "__pycache__" and all(
        file.suffix == ".pyc" and (folder.parent / f"{file.name.split('.')[0]}.py").exists()
        for file in folder.iterdir()
    )


def _held(path: Path, roots: tuple[Path, ...]) -> Iterator[tuple[Path, str, bytes]]:
    """Every path from this one down, ignored by git or not, with its kind and content."""
    if path.is_symlink():
        # A script found through a link reads its neighbours, so the link must end among these
        if not any(path.resolve().is_relative_to(root) for root in roots):
            raise Untold(f"{path} links outside the evals")
        yield path, "link", os.fsencode(path.readlink())
        return
    mode = path.lstat().st_mode
    if stat.S_ISDIR(mode):
        yield path, "folder", b""
        for each in sorted(path.iterdir()):
            if not _is_bytecode(each):
                yield from _held(each, roots)
    elif stat.S_ISREG(mode):
        kind = "program" if mode & stat.S_IXUSR else "file"
        yield path, kind, path.read_bytes()
    else:
        raise Untold(f"{path} is no file or folder")


def digest(repo: Path, surroundings: str) -> str:
    """One digest of the files and surroundings the self-tests rest on."""
    whole = hashlib.sha256(surroundings.encode())
    roots = tuple(repo / folder for folder in FOLDERS)
    for start in (*roots, *(repo / name for name in FILES)):
        if not start.exists():
            continue
        for path, kind, content in _held(start, roots):
            told = hashlib.sha256(content).hexdigest()
            whole.update(f"{path.relative_to(repo)}\0{kind}\0{told}\n".encode())
    # scene-bench-spec takes an old commit's files out of this clone, whose settings can alter them
    settings = _git(repo, "config", "--list", "--includes", "-z").split("\0")
    whole.update("\0".join(each for each in settings if not each.startswith(BRANCHES)).encode())
    attributes = _common(repo) / "info/attributes"
    whole.update(attributes.read_bytes() if attributes.exists() else b"")
    return whole.hexdigest()


def _common(repo: Path) -> Path:
    return Path(_git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip())


class Passes:
    """The fixtures that passed on what this checkout held when this was made.

    `surroundings` is what `sealed.seal` gave; with None, nothing holds and nothing is kept.
    """

    def __init__(self, repo: Path, surroundings: str | None) -> None:
        self._repo, self._surroundings = repo, surroundings
        self._digest = self._now()

    def _now(self) -> str | None:
        if self._surroundings is None:
            return None
        try:
            return digest(self._repo, self._surroundings)
        except (Untold, OSError):
            return None

    def _file(self, fixture: Path) -> Path | None:
        """Where a fixture's pass is kept, if it is one of this checkout's own."""
        if self._digest is None or fixture.resolve().parent != self._repo / FIXTURES:
            return None
        return _common(self._repo) / "evals-passes" / self._digest / fixture.resolve().name

    def holds(self, fixture: Path) -> bool:
        """Whether this fixture passed on exactly this."""
        file = self._file(fixture)
        return file is not None and file.exists()

    def record(self, fixtures: Iterable[Path]) -> None:
        """Keeps these passes, unless something changed while the self-tests ran."""
        if self._digest is None or self._now() != self._digest:
            return
        for fixture in fixtures:
            if file := self._file(fixture):
                file.parent.mkdir(parents=True, exist_ok=True)
                file.touch()
