"""Remembers which fixtures' self-tests passed, and on what, for every worktree of this clone.

A landing's gate runs on what its worker's gate just passed, and a retried landing on what the last
try did, so the same self-tests would run again on the same files. A pass is kept under a digest of
everything a self-test rests on, and holds only while that digest does.
"""

import hashlib
import os
import shutil
import subprocess
from collections.abc import Iterable
from pathlib import Path

# Whole, as a fixture may read another's folder: gh-short-refund builds its repo from
# gh-report-defect's. `.github/` only holds how CI runs them.
RESTS_ON = (
    "evals/fixtures",
    "evals/scripts",
    "evals/testbed",
    "bun.lock",
    "flake.nix",
    "flake.lock",
)
# In the dev shell each resolves to a store path, which names its exact build. The flake pins the
# rest; these tell that shell from a machine's own programs.
PROGRAMS = ("bash", "bun", "ffmpeg", "gdformat", "git", "godot", "magick", "node", "python3")
# What the dev shell sets for the engine and its sheets.
SETTINGS = ("CONTACT_SHEET_FONT", "GODOT_CLI_VULKAN_SOFTWARE")


def _git(repo: Path, *args: str) -> str:
    return subprocess.run(
        ["git", "-C", repo, *args], check=True, stdout=subprocess.PIPE, text=True
    ).stdout


def digest(repo: Path) -> str:
    """One digest of the files, committed or not, and the programs the self-tests rest on."""
    listed = _git(
        repo, "ls-files", "-z", "--cached", "--others", "--exclude-standard", "--", *RESTS_ON
    )
    whole = hashlib.sha256()
    for name in sorted({name for name in listed.split("\0") if name}):
        path = repo / name
        if path.is_symlink():
            kind, held = "link", os.fsencode(path.readlink())
        elif path.is_file():
            kind = "program" if os.access(path, os.X_OK) else "file"
            held = path.read_bytes()
        else:
            continue  # deleted, and not yet committed
        whole.update(f"{name}\0{kind}\0{hashlib.sha256(held).hexdigest()}\n".encode())
    for program in PROGRAMS:
        found = shutil.which(program)
        whole.update(f"{program}\0{found and os.path.realpath(found)}\n".encode())
    for setting in SETTINGS:
        whole.update(f"{setting}\0{os.environ.get(setting)}\n".encode())
    return whole.hexdigest()


class Passes:
    """The fixtures that passed on what this checkout held when this was made."""

    def __init__(self, repo: Path) -> None:
        self._repo = repo
        self._digest = digest(repo)
        common = _git(repo, "rev-parse", "--path-format=absolute", "--git-common-dir").strip()
        self._folder = Path(common) / "evals-passes" / self._digest

    def holds(self, name: str) -> bool:
        """Whether this fixture passed on exactly this."""
        return (self._folder / name).exists()

    def record(self, names: Iterable[str]) -> None:
        """Keeps these passes, unless a file changed while the self-tests ran."""
        passed = list(names)
        if not passed or digest(self._repo) != self._digest:
            return
        self._folder.mkdir(parents=True, exist_ok=True)
        for name in passed:
            (self._folder / name).touch()
