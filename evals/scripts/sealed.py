"""Seals the self-tests off from whoever started them, so what decides them can be listed.

A self-test starts git, Python, Bun and an engine, each of which reads variables and files of its
user's. Sealed, they get a home and a temp folder that are empty, the few variables set here, and in
the dev shell its programs alone.
"""

import hashlib
import os
import platform
import shutil
import subprocess
import sys
import tempfile
from pathlib import Path

STORE = "/nix/store/"
# What every fixture needs. Any other program comes from the same PATH, or is missing.
NEEDED = ("bash", "git", "python3", "sh")
# The dev shell's own, for the engine and its sheets
SETTINGS = ("CONTACT_SHEET_FONT", "GODOT_CLI_VULKAN_SOFTWARE")
# How this machine reaches the network, for the packages a fixture's lockfile pins
NETWORK = (
    *("SSL_CERT_FILE", "NIX_SSL_CERT_FILE"),
    *("http_proxy", "https_proxy", "no_proxy", "HTTP_PROXY", "HTTPS_PROXY", "NO_PROXY"),
)
# What scripts name by path, and on NixOS the whole system: its settings, fonts and drivers
SYSTEM = ("/bin/sh", "/usr/bin/env", "/run/current-system", "/run/opengl-driver")


def _in_store(path: str) -> bool:
    return os.path.realpath(path).startswith(STORE)


def _named(path: str) -> str:
    """A system path's place in the store, or its content where the system isn't NixOS."""
    real = os.path.realpath(path)
    return real if _in_store(path) else hashlib.sha256(Path(real).read_bytes()).hexdigest()


def _bun_cache(machine: dict[str, str]) -> str:
    """Bun's own cache, as it finds it, so a sealed install still needn't fetch."""
    if given := machine.get("BUN_INSTALL_CACHE_DIR"):
        return given
    if given := machine.get("BUN_INSTALL"):
        return f"{given}/install/cache"
    if given := machine.get("XDG_CACHE_HOME"):
        return f"{given}/.bun/install/cache"
    return str(Path.home() / ".bun/install/cache")


def seal(scratch: Path) -> str | None:
    """Seals this process and all it starts, and gives what names the surroundings they then have.

    It gives None where nothing names them: a program, or a file a setting names, isn't from the Nix
    store, where a path stands for one content for good.
    """
    machine = dict(os.environ)
    home = scratch / "home"
    home.mkdir()
    (home / ".gitconfig").write_text("[advice]\n\tdefaultBranchName = false\n")
    programs = [each for each in machine.get("PATH", "").split(":") if each.startswith(STORE)]
    path = ":".join(programs)
    is_named = (
        all(any(os.access(f"{each}/{name}", os.X_OK) for each in programs) for name in NEEDED)
        and _in_store(sys.executable)
        # A virtualenv's Python is the store's by its real path, but its packages aren't
        and _in_store(sys.prefix)
        and all(_in_store(machine[name]) for name in SETTINGS if name in machine)
    )
    kept = {name: machine[name] for name in (*SETTINGS, *NETWORK) if name in machine}
    kept |= {"LANG": "C.UTF-8", "PATH": path if is_named else machine.get("PATH", os.defpath)}
    os.environ.clear()
    os.environ.update(
        kept,
        HOME=str(home),
        TMPDIR=str(scratch),
        # Bytecode beside a script is then never read, so the key may leave it out
        PYTHONPYCACHEPREFIX=str(scratch / "bytecode"),
        BUN_INSTALL_CACHE_DIR=_bun_cache(machine),
        GIT_CONFIG_NOSYSTEM="1",
        GIT_ATTR_NOSYSTEM="1",
        GIT_NO_REPLACE_OBJECTS="1",
    )
    tempfile.tempdir = None  # found again, from TMPDIR
    if not is_named:
        return None
    system = [f"{each}\0{_named(each)}" for each in SYSTEM if os.path.exists(each)]
    settings = [f"{name}\0{value}" for name, value in sorted(kept.items())]
    python = [os.path.realpath(sys.executable), os.path.realpath(sys.prefix)]
    return "\n".join([platform.platform(), *python, *system, *settings])


def settle() -> None:
    """Has the programs that fill a cache in the home do so once, before several start at a time.

    The first runs of gdformat race to make its cache's folder, and those that lose fail (gdtoolkit
    4.5.0, `Parser._get_parser`).
    """
    if shutil.which("gdformat") is None:
        return
    script = Path.home() / "first.gd"
    script.write_text("extends Node\n")
    subprocess.run(["gdformat", "--check", script], check=True, capture_output=True)
