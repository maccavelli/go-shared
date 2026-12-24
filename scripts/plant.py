#!/usr/bin/env python3
"""Run a record's plants: each one change on a scratch clone of a repository, never its working tree.

Decided by docs/decisions/0004-MADR-house-the-plant-tool.md (D1 to D12, Amendments A to N), built in phases by
docs/decisions/0004-PLAN-house-the-plant-tool.md. Derived from three copies, read 2026-11-29: gobble-cli's
record-0076 P1 draft scripts/plant.py (its judgement and self-test), go-llmprovider-sdk tools/plant.py and
tools/_common.py (the scratch clone, the command runner, old_file and new_file), and acp-go-sdk2 tools/plants.py
(want, nested modules, hosts).

Usage:
  python3 <go-shared>/scripts/plant.py [--repo DIR] PLANTS.json [--only NAME] [--keep] [--setup-timeout SECONDS]
                                      [--run-on-host PATH]
  python3 <go-shared>/scripts/plant.py --self-test [--full [--shard I/N]] [--budget SECONDS]

The plants file is a JSON object (0004-MADR D3, A3):

  {"require_tags": false,
   "setup": ["go", "generate", "./..."],                       optional, run once in the base
   "plants": [{"name": "subtracts", "row": "R12", "file": "calc/calc.go", "old": "a + b", "new": "a - b",
               "packages": ["./calc"], "test": "TestAdd_0012"}]}

The base is a `git clone --shared` of --repo with its working tree laid over it (tracked changes, untracked files
git does not ignore, deletions) and committed there with `git commit-tree`, so no hook runs and --repo's index is
never touched; it stages with core.autocrlf=input, and a tracked file that matches .gitignore is force-added.
`setup` runs in the base, killed with its process group past --setup-timeout (default 600 s), and what it writes
is committed there with `git add -A --force`. Each plant gets its own `git -c core.autocrlf=false clone --shared`
of the base; an edit or a dir that resolves outside the clone is refused, and a dir that is not a directory stops
the run. Before any plant, each distinct `go test` or command the file names runs once, in its own clone of the
base; a red
baseline stops the run, and so does a want or forbid text already in its unplanted output.

A plant is caught when at least one test failed, every failure is the row's (tagged [<row>], or, untagged and
without require_tags, in the plant's own test), the own test is among the failures, and want, when given, is in
the own test's failure lines (0004-MADR D7, A7); a tag may list several rows, [S1,S1s,W8] (S66). A command plant
is caught when it exits non-zero with want in its output; a forbid text fails either kind. Built so far (0004-PLAN
P1a, P1b, P2a): the plants file, --repo, the base, setup, the baselines, per-plant clones, removal, the revision
line, the judgement, command plants, dir and forbid. Race and host plants arrive in P2b.

Output: the first line is `plant.py: go-shared <rev>` (`git describe --always --dirty` of this script's
checkout, or `unversioned`), then one line per plant, then `plants: N run, C caught, F not caught`.

Exit status: 0 when every plant is caught; 1 when any is not, or setup timed out; 2 on bad usage (--full or --budget
without --self-test, and --self-test with any other flag or a plants file, included), a refused plants file, a --repo that is not the top of a git work tree, git that
cannot be run or fails while building the base, a failing setup, a dir that is not a directory, a red baseline
(a command whose executable is not found included), a want or forbid text already in a baseline's output, a
base that cannot be removed, or a Python older than 3.12. --self-test exits 0 when every check holds and 1 when one does not. It runs each self-plant
against its own case and its declared neighbours; --full runs it against every case, and --full --shard I/N runs
every case clean, then only the self-plants with index k % N == I - 1.
"""

from __future__ import annotations

import argparse
import contextlib
import errno
import hashlib
import importlib.util
import io
import json
import os
import re
import shutil
import signal
import stat
import subprocess
import sys
import tempfile
import threading
import time
import traceback
from dataclasses import dataclass, field
from pathlib import Path, PurePosixPath
from types import ModuleType
from typing import Callable

# --- production -------------------------------------------------------------------------------------------------

MIN_PYTHON = (3, 12)
TOP_KEYS = {"require_tags", "setup", "plants"}
PLANT_KEYS = {"name", "row", "file", "old", "old_file", "new", "new_file", "edits", "packages", "command", "test",
              "want", "forbid", "dir", "timeout", "race", "host"}
EDIT_KEYS = {"file", "old", "old_file", "new", "new_file"}
HOSTS = ("linux", "darwin", "windows")
ROW_RE = re.compile(r"^[A-Za-z][A-Za-z0-9-]*$")
GO_DURATION_RE = re.compile(r"^\d+(\.\d+)?(ns|us|ms|s|m|h)$")
FAILURE_RE = re.compile(r"^\s+[^\s:]+\.go:\d+: (?P<msg>.*)$")
# A row tag: one row id, or several, [S1,S1s,W8] (0004-MADR S66, N4)
TAG_RE = re.compile(r"^\[(?P<rows>[A-Za-z][A-Za-z0-9-]*(?:,[A-Za-z][A-Za-z0-9-]*)*)\]")
# A panic's stack header, with GOTRACEBACK=system's fields and a locked thread (0004-MADR M1, N2)
GOROUTINE_RE = re.compile(r"^goroutine \d+ (?:gp=\S+ m=\S+(?: mp=\S+)? )?\[running[\],]")
GOEXIT_LINE = "panic: test executed panic(nil) or runtime.Goexit"  # testing's own message (N2)
RUNNING_RE = re.compile(r"^\s+(?P<name>\S+) \(")
TIMEOUT_RE = re.compile(r"panic: test timed out after \S+")
FAIL_LINE_RE = re.compile(r"^\s*--- FAIL: (?P<name>\S+) \(")  # a test's own result line
TEST_VARIANT_RE = re.compile(r" \[[^\]]*\]$")
DEFAULT_GO_TIMEOUT = "300s"
TEMP_PREFIX = "pl-"
REMOVE_TRIES = 25  # with REMOVE_WAIT, about five seconds for a held file to be released
REMOVE_WAIT = 0.2
KILL_WAIT = 5.0  # seconds to wait for setup to die after a kill (0004-MADR E1)
TASKKILL = ["taskkill"]  # Windows: the program that kills a process tree; a seam for case S48
BASE_BRANCH = "plant-base"
IDENT = {"GIT_AUTHOR_NAME": "plant", "GIT_AUTHOR_EMAIL": "plant@invalid",
         "GIT_COMMITTER_NAME": "plant", "GIT_COMMITTER_EMAIL": "plant@invalid"}

# Test seams, set only by --self-test: GO_RUNNER runs `go test` (the self-test caches it), LAST_REPORT keeps the
# last run's baselines.
GO_RUNNER: Callable[[list[str], Path, dict[str, str]], tuple[int, str, str]] | None = None
LAST_REPORT: Report | None = None


class ToolError(Exception):
    """A failure that stops the run with exit 2."""


class SetupTimeout(Exception):
    """setup ran past --setup-timeout: a FAIL line and exit 1 (0004-MADR D2, S44). args: the limit, and the
    process id when it could not be killed (E1, S48), else None."""


@dataclass
class Edit:
    file: str
    old: str
    new: str


@dataclass
class Plant:
    name: str
    row: str
    edits: list[Edit]
    packages: list[str] | None
    command: list[str] | None
    test: list[str] | None
    want: str | None = None
    forbid: list[str] = field(default_factory=list)
    dir: str = "."
    timeout: str | float = DEFAULT_GO_TIMEOUT
    race: bool = False
    host: str | None = None


@dataclass
class Spec:
    require_tags: bool
    setup: list[str] | None
    plants: list[Plant]


@dataclass
class Report:
    baselines: list[tuple] = field(default_factory=list)
    lines: list[str] = field(default_factory=list)


def check_python(version: tuple) -> str | None:
    """The refusal for an interpreter older than the floor, or None."""
    if tuple(version[:2]) < MIN_PYTHON:
        return f"plant.py needs Python 3.12 or later; this is {version[0]}.{version[1]}"
    return None


def first_line(text: str | bytes | None) -> str:
    if isinstance(text, bytes):
        text = text.decode("utf-8", errors="replace")
    for line in (text or "").splitlines():
        if line.strip():
            return line.strip()[:240]
    return ""


def git(args: list[str], cwd: Path, env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """Run git with an argument list; a non-zero exit raises CalledProcessError."""
    proc = subprocess.run(["git", *args], cwd=cwd, capture_output=True, check=False,
                          env=None if env is None else {**os.environ, **env})
    if proc.returncode != 0:
        raise subprocess.CalledProcessError(proc.returncode, ["git", *args], proc.stdout, proc.stderr)
    return proc


def decode_git_path(raw: bytes) -> str:
    """A path git printed, decoded as the file system encodes names, never by the locale (0004-MADR E1, S46)."""
    return os.fsdecode(raw).rstrip("\r\n")


def revision() -> str:
    """This script's go-shared revision, or "unversioned" when it is not in a checkout of its own."""
    here = Path(__file__).resolve()
    try:
        top = subprocess.run(["git", "-C", str(here.parent), "rev-parse", "--show-toplevel"], capture_output=True,
                             check=False)
        mine = Path(decode_git_path(top.stdout)) / "scripts" / "plant.py"
        if top.returncode != 0 or not mine.is_file() or not mine.samefile(here):
            return "unversioned"
        rev = subprocess.run(["git", "-C", str(here.parent), "describe", "--always", "--dirty"], capture_output=True,
                             text=True, check=False)
    except OSError:
        return "unversioned"
    return rev.stdout.strip() if rev.returncode == 0 and rev.stdout.strip() else "unversioned"


def _onexc(func: Callable, path: str, exc: BaseException, root: str) -> None:
    """rmtree's handler (0004-MADR C3, D2): only a failed unlink or rmdir is retried, after making the entry
    writable, and its directory too unless the entry is the tree's root. On Windows the retry waits between tries
    for a file another process still holds open; on POSIX it is tried once more. Anything else is re-raised."""
    if func not in (os.unlink, os.rmdir):
        raise exc
    try:
        if os.path.normcase(os.path.abspath(path)) != root:
            parent = os.path.dirname(path)
            os.chmod(parent, stat.S_IRWXU)
        os.chmod(path, stat.S_IRWXU)
    except OSError:
        raise exc
    tries = REMOVE_TRIES if os.name == "nt" else 1
    for attempt in range(1, tries + 1):
        try:
            func(path)
            return
        except OSError:
            if attempt == tries:
                raise
            time.sleep(REMOVE_WAIT)


def remove_tree(path: Path) -> None:
    if os.path.lexists(path):
        root = os.path.normcase(os.path.abspath(path))
        shutil.rmtree(path, onexc=lambda func, entry, exc: _onexc(func, entry, exc, root))


def remove_quietly(path: Path) -> str | None:
    """Remove path; the reason it could not be removed, or None (0004-MADR D2, S37)."""
    try:
        remove_tree(path)
    except OSError as exc:  # removal
        return first_line(str(exc)) or exc.__class__.__name__
    return None


def inside(root: Path, rel: str) -> bool:
    """Whether root/rel, with every symlink resolved, is root or inside it (0004-MADR D2, S40). A symlink loop,
    in the last component or one before it, is refused the same way on every Python (E1, S47). A component that
    is not a directory, or a denied permission, is left to apply, which reports "cannot read" (F1, S52, S53)."""
    candidate = root / rel
    try:
        try:
            os.lstat(candidate)  # a loop before the last component raises ELOOP here
            if candidate.is_symlink():
                os.stat(candidate)  # a loop in the last component raises ELOOP here
        except FileNotFoundError:
            pass  # missing, or a dangling link: judged below by where it points
        root_resolved = root.resolve()
        target = candidate.resolve()
    except RuntimeError:  # a symlink loop: Path.resolve on Python 3.12
        return False
    except OSError as exc:
        if exc.errno == errno.ENOTDIR:  # a file where a directory should be: apply reports "cannot read" (S52)
            return True
        if exc.errno in (errno.EACCES, errno.EPERM):  # no permission: apply reports "cannot read" (S53)
            return True
        return False  # a symlink loop (ELOOP), or any other failure to resolve
    return target == root_resolved or root_resolved in target.parents


def bad_path(value: object) -> bool:
    if not isinstance(value, str) or not value:
        return True
    return (PurePosixPath(value).is_absolute() or bool(re.match(r"^[A-Za-z]:", value)) or "\\" in value
            or ".." in PurePosixPath(value).parts)


def text_field(entry: dict, key: str, base: Path, where: str, allow_empty: bool) -> str:
    """entry's key, inline or read from key_file relative to base."""
    inline, named = key in entry, f"{key}_file" in entry
    if inline == named:
        raise ToolError(f"{where}: give one of {key!r} and {key + '_file'!r}")
    if inline:
        value = entry[key]
        if not isinstance(value, str):
            raise ToolError(f"{where}: {key} must be a string")
    else:
        name = entry[f"{key}_file"]
        if not isinstance(name, str) or not name:
            raise ToolError(f"{where}: {key}_file must be a path")
        path = Path(name) if Path(name).is_absolute() else base / name
        try:
            with open(path, encoding="utf-8", newline="") as fh:
                value = fh.read()
        except OSError as exc:
            raise ToolError(f"{where}: cannot read {key}_file {name}: {exc.strerror or exc}") from exc
    if not value and not allow_empty:
        raise ToolError(f"{where}: {key} must not be empty")
    return value


def string_list(value: object) -> bool:
    return isinstance(value, list) and bool(value) and all(isinstance(v, str) and v for v in value)


def load_edit(entry: object, base: Path, where: str) -> Edit:
    if not isinstance(entry, dict):
        raise ToolError(f"{where}: an edit is an object")
    extra = set(entry) - EDIT_KEYS
    if extra:
        raise ToolError(f"{where}: unknown key(s) {', '.join(sorted(extra))}")
    if "file" not in entry or bad_path(entry["file"]):
        raise ToolError(f"{where}: file must be a relative path inside the repository, not {entry.get('file')!r}")
    return Edit(entry["file"], text_field(entry, "old", base, where, False), text_field(entry, "new", base, where, True))


def load_plant(item: object, i: int, base: Path, require_tags: bool) -> Plant:
    where = f"plant {i}"
    if not isinstance(item, dict):
        raise ToolError(f"{where} is not an object")
    unknown = set(item) - PLANT_KEYS
    if unknown:
        raise ToolError(f"{where}: unknown key(s) {', '.join(sorted(unknown))}")
    for key in ("name", "row"):
        if not isinstance(item.get(key), str) or not item[key]:
            raise ToolError(f"{where}: {key} must be a non-empty string")
    where = f"plant {i} ({item['name']})"
    if not ROW_RE.match(item["row"]):
        raise ToolError(f"{where}: row {item['row']!r} is not a row id such as R57")
    if "edits" in item:
        if set(item) & (EDIT_KEYS - {"edits"}):
            raise ToolError(f"{where}: give either file, old and new, or edits")
        if not isinstance(item["edits"], list) or not item["edits"]:
            raise ToolError(f"{where}: edits must be a non-empty list")
        edits = [load_edit(e, base, f"{where} edit {n}") for n, e in enumerate(item["edits"], 1)]
    else:
        edits = [load_edit({k: item[k] for k in EDIT_KEYS if k in item}, base, where)]
    has_packages, has_command = "packages" in item, "command" in item
    if has_packages == has_command:
        raise ToolError(f"{where}: give one of packages and command")
    packages = command = test = None
    if has_packages:
        pkgs = item["packages"]
        if not string_list(pkgs):
            raise ToolError(f"{where}: packages must be a non-empty list of strings")
        if any(p.startswith("-") for p in pkgs):
            raise ToolError(f"{where}: packages must not hold a flag: {', '.join(p for p in pkgs if p.startswith('-'))}")
        packages = list(pkgs)
        if "test" not in item:
            raise ToolError(f"{where}: test must be given (a name, a list of names, or null)")
        raw = item["test"]
        if raw is None:
            if not require_tags:
                raise ToolError(f"{where}: test may be null only when require_tags is true")
        elif isinstance(raw, str) and raw:
            test = [raw]
        elif string_list(raw):
            test = list(raw)
        else:
            raise ToolError(f"{where}: test must be a name, a list of names, or null")
        timeout = item.get("timeout", DEFAULT_GO_TIMEOUT)
        if not isinstance(timeout, str) or not GO_DURATION_RE.match(timeout):
            raise ToolError(f"{where}: timeout must be a go test duration such as 300s")
    else:
        if not string_list(item["command"]):
            raise ToolError(f"{where}: command must be a non-empty list of strings")
        command = list(item["command"])
        for key in ("race", "host", "test"):
            if key in item:
                raise ToolError(f"{where}: a command plant takes no {key}")
        if "want" not in item:
            raise ToolError(f"{where}: a command plant needs want")
        timeout = item.get("timeout", 300)
        if isinstance(timeout, bool) or not isinstance(timeout, (int, float)) or timeout <= 0:
            raise ToolError(f"{where}: a command plant's timeout is a number of seconds")
    want = item.get("want")
    if want is not None and (not isinstance(want, str) or not want):
        raise ToolError(f"{where}: want must be a non-empty string")
    forbid = item.get("forbid", [])
    if forbid != [] and not string_list(forbid):
        raise ToolError(f"{where}: forbid must be a list of non-empty strings")
    plant_dir = item.get("dir", ".")
    if plant_dir != "." and bad_path(plant_dir):
        raise ToolError(f"{where}: dir must be a relative path inside the repository, not {plant_dir!r}")
    race = item.get("race", False)
    if not isinstance(race, bool):
        raise ToolError(f"{where}: race must be true or false")
    host = item.get("host")
    if host is not None and host not in HOSTS:
        raise ToolError(f"{where}: host must be one of {', '.join(HOSTS)}")
    return Plant(item["name"], item["row"], edits, packages, command, test, want, list(forbid), plant_dir, timeout,
                 race, host)


def load_spec(path: Path) -> Spec:
    try:
        raw = path.read_text(encoding="utf-8")
    except OSError as exc:
        raise ToolError(f"cannot read {path}: {exc.strerror or exc}") from exc
    try:
        data = json.loads(raw)
    except ValueError as exc:
        raise ToolError(f"{path}: not JSON: {exc}") from exc
    if not isinstance(data, dict):
        raise ToolError(f"{path}: a plants file is a JSON object holding \"plants\"")
    unknown_top = set(data) - TOP_KEYS
    if unknown_top:
        raise ToolError(f"{path}: unknown key(s) {', '.join(sorted(unknown_top))}")
    plants = data.get("plants")
    if not isinstance(plants, list) or not plants:
        raise ToolError(f"{path}: \"plants\" must be a non-empty list")
    require_tags = data.get("require_tags", False)
    if not isinstance(require_tags, bool):
        raise ToolError(f"{path}: require_tags must be true or false")
    setup = data.get("setup")
    if setup is not None and not string_list(setup):
        raise ToolError(f"{path}: setup must be a non-empty list of strings")
    base = path.resolve().parent
    loaded = [load_plant(item, i, base, require_tags) for i, item in enumerate(plants, 1)]
    names = [p.name for p in loaded]
    for name in names:
        if names.count(name) > 1:
            raise ToolError(f"{path}: the plant name {name!r} is used twice")
    return Spec(require_tags, setup, loaded)


def select(plants: list[Plant], only: str | None) -> list[Plant]:
    if only is None:
        return plants
    chosen = [p for p in plants if p.name == only]
    if not chosen:
        raise ToolError(f"no plant named {only!r}")
    return chosen


def resolve_repo(value: str) -> Path:
    try:
        repo = Path(value).resolve()
        os.stat(repo)  # a symlink loop raises ELOOP here on every Python
    except FileNotFoundError:
        raise ToolError(f"--repo is not a directory: {Path(value).absolute()}") from None
    except (OSError, RuntimeError) as exc:  # a loop: ELOOP, or RuntimeError from Path.resolve on 3.12 (S51)
        raise ToolError(f"--repo cannot be resolved (a symlink loop?): {value}: {exc}") from None
    if not repo.is_dir():
        raise ToolError(f"--repo is not a directory: {repo}")
    try:
        proc = subprocess.run(["git", "-C", str(repo), "rev-parse", "--show-toplevel"], capture_output=True,
                              check=False)
    except OSError as exc:
        raise ToolError(f"cannot run git to read --repo: {exc.strerror or exc}") from exc
    if proc.returncode != 0:
        raise ToolError(f"--repo is not a git working tree: {repo}")
    top = Path(decode_git_path(proc.stdout)).resolve()
    if top != repo:
        raise ToolError(f"--repo is not the top of its work tree: {top}")
    return repo


def run_process(argv: list[str], cwd: Path, env_add: dict[str, str]) -> tuple[int, str, str]:
    """Run argv, never through a shell; a missing executable is exit 127."""
    try:
        proc = subprocess.run(argv, cwd=cwd, env={**os.environ, **env_add}, capture_output=True, text=True,
                              encoding="utf-8", errors="replace", check=False)
    except OSError as exc:
        return 127, "", f"cannot run {argv[0]}: {exc.strerror or exc}"
    return proc.returncode, proc.stdout, proc.stderr


def run_go(argv: list[str], cwd: Path, env_add: dict[str, str]) -> tuple[int, str, str]:
    return (GO_RUNNER or run_process)(argv, cwd, env_add)


def commit_tree(base: Path, message: str) -> None:
    """Commit base's index on top of its HEAD, without hooks, as the base branch."""
    tree = git(["write-tree"], cwd=base).stdout.decode().strip()
    parent = git(["rev-parse", "HEAD"], cwd=base).stdout.decode().strip()
    commit = git(["commit-tree", tree, "-p", parent, "-m", message], cwd=base, env=IDENT).stdout.decode().strip()
    git(["update-ref", f"refs/heads/{BASE_BRANCH}", commit], cwd=base)
    git(["symbolic-ref", "HEAD", f"refs/heads/{BASE_BRANCH}"], cwd=base)


def build_base(repo: Path, work: Path, spec: Spec, setup_timeout: float) -> Path:
    """The base: a shared clone of repo with its working tree committed, then setup's outputs committed."""
    base = work / "base"
    try:
        git(["clone", "--quiet", "--shared", "--no-checkout", str(repo), str(base)], cwd=work)
        git(["read-tree", "HEAD"], cwd=base)
        listed = git(["ls-files", "-z", "--cached", "--others", "--exclude-standard"], cwd=repo).stdout
        for rel in sorted({r for r in os.fsdecode(listed).split("\0") if r}):
            src = repo / rel
            if not (src.is_symlink() or src.is_file()):
                continue  # deleted in the working tree, or a submodule's directory
            dest = base / rel
            dest.parent.mkdir(parents=True, exist_ok=True)
            shutil.copy2(src, dest, follow_symlinks=False)
        git(["-c", "core.autocrlf=input", "add", "-A"], cwd=base)
        ignored = git(["ls-files", "-z", "--cached", "--ignored", "--exclude-standard"], cwd=repo).stdout
        forced = [r for r in os.fsdecode(ignored).split("\0") if r and os.path.lexists(base / r)]
        if forced:
            git(["-c", "core.autocrlf=input", "add", "-f", "--", *forced], cwd=base)
        commit_tree(base, "plant: the working tree")
    except subprocess.CalledProcessError as exc:
        raise ToolError(f"cannot build the base from {repo}: {first_line(exc.stderr) or exc}") from exc
    except OSError as exc:
        raise ToolError(f"cannot run git while building the base: {exc.strerror or exc}") from exc
    if spec.setup:
        rc, out = run_setup(spec.setup, base, setup_timeout)
        if rc is None:
            raise SetupTimeout(setup_timeout)
        if rc != 0:
            raise ToolError(f"setup failed: {first_line(out) or f'exit {rc}'}")
        try:
            git(["-c", "core.autocrlf=input", "add", "-A", "--force"], cwd=base)
            commit_tree(base, "plant: setup's outputs")
        except subprocess.CalledProcessError as exc:
            raise ToolError(f"cannot commit setup's outputs: {first_line(exc.stderr) or exc}") from exc
        except OSError as exc:
            raise ToolError(f"cannot run git while committing setup's outputs: {exc.strerror or exc}") from exc
    return base


def kill_tree(proc: subprocess.Popen) -> bool:
    """Kill proc and every process it started (0004-MADR D2, S44); whether it died within KILL_WAIT. When the
    group kill fails, proc itself is killed (E1, S48)."""
    try:
        if os.name == "nt":
            done = subprocess.run([*TASKKILL, "/T", "/F", "/PID", str(proc.pid)], capture_output=True,
                                  check=False, timeout=KILL_WAIT)
            grouped = done.returncode == 0
        else:
            os.killpg(proc.pid, signal.SIGKILL)
            grouped = True
    except (OSError, subprocess.TimeoutExpired):  # group kill
        grouped = False
    if not grouped:
        with contextlib.suppress(OSError):
            proc.kill()
    try:
        proc.wait(timeout=KILL_WAIT)
    except subprocess.TimeoutExpired:
        return False
    return True


def run_setup(argv: list[str], cwd: Path, timeout: float) -> tuple[int | None, str]:
    """Run setup in its own process group, its output to a file; (exit, output), or (None, "") past timeout."""
    group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
             else {"start_new_session": True})
    with open(cwd.parent / "setup.log", "w+b") as log:
        try:
            proc = subprocess.Popen(argv, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, **group)
        except OSError as exc:
            return 127, f"cannot run {argv[0]}: {exc.strerror or exc}"
        try:
            rc = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            raise SetupTimeout(timeout, None if kill_tree(proc) else proc.pid) from None
        log.seek(0)
        return rc, log.read().decode("utf-8", errors="replace")


def go_command(plant: Plant) -> tuple[list[str], dict[str, str]]:
    argv = ["go", "test", "-json", "-count=1", "-timeout", str(plant.timeout), *(plant.packages or [])]
    return argv, {"GOWORK": "off"}


def resolve_executable(name: str, cwd: Path) -> str | None:
    """The command's executable as shutil.which finds it (PATHEXT on Windows): a name with a directory part taken
    relative to cwd; a bare name looked up in cwd, the plant's dir, first, then in each PATH directory, never in this
    tool's own working directory; None when it is not found (0004-MADR A6, N3 S67, M2 S26b)."""
    if os.path.dirname(name):
        return shutil.which(str(cwd / name))
    on_path = [f for f in os.environ.get("PATH", os.defpath).split(os.pathsep) if os.path.isabs(f)]
    for folder in [str(cwd), *on_path]:  # a relative PATH entry would name this tool's own directory (N6)
        found = shutil.which(str(Path(folder) / name))
        if found:
            return found
    return None


def run_command(argv: list[str], cwd: Path, timeout: float) -> tuple[int | None, str, str | None]:
    """Run a command plant's argument list in cwd, never through a shell, in a process group of its own, stdout and
    stderr merged and decoded as UTF-8 with \r\n made \n: (exit, output, why). why is "cannot run <name>: not found"
    or "timed out after <N> s" (the process tree killed, exit None), else None (0004-MADR A3, A6, S26b, S27d)."""
    exe = resolve_executable(argv[0], cwd)
    if exe is None:
        return None, "", f"cannot run {argv[0]}: not found"
    group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
             else {"start_new_session": True})
    with tempfile.TemporaryFile() as log:
        try:
            proc = subprocess.Popen([exe, *argv[1:]], cwd=cwd, stdout=log, stderr=subprocess.STDOUT,
                                    stdin=subprocess.DEVNULL, **group)
        except OSError as exc:
            return None, "", f"cannot run {argv[0]}: {exc.strerror or exc}"
        why = None
        try:
            rc: int | None = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_tree(proc)
            rc, why = None, f"timed out after {timeout:g} s"
        log.seek(0)
        text = log.read().decode("utf-8", errors="replace").replace("\r\n", "\n")
    return rc, text, why


def command_text(plant: Plant) -> str:
    return " ".join(plant.command or [])


def judge_command(plant: Plant, rc: int | None, out: str, why: str | None) -> tuple[bool, str]:
    """A command plant's verdict (0004-MADR D7, A7): a forbid text, then the run's own failure, then the exit
    status, then want; CAUGHT with the first line holding want."""
    hit = next((text for text in plant.forbid if text in out), None)
    if hit is not None:
        return False, f"forbidden text {hit!r} in the output"
    if why:
        return False, why
    if rc == 0:
        return False, "nothing failed"
    if plant.want not in out:
        return False, f"want {plant.want!r} not in the output"
    return True, next((ln.strip() for ln in out.splitlines() if plant.want in ln), first_line(out))[:240]


def go_text(out: str, err: str) -> str:
    """A go test -json run's text: every output event's Output, then stderr, for want and forbid."""
    texts = [str(ev.get("Output", "")) for ev in read_events(out) if ev.get("Action") in ("output", "build-output")]
    return "".join(texts) + err


def no_go_mod(base: Path, plant: Plant) -> bool:
    """A packages plant whose dir holds no go.mod (0004-MADR S28)."""
    return plant.packages is not None and not (base / plant.dir / "go.mod").is_file()


def check_dirs(base: Path, plants: list[Plant]) -> None:
    """Every plant's dir is inside the repository and a directory, once the base and setup are ready (0004-MADR M2,
    S28): else exit 2, before any baseline or plant runs."""
    for plant in plants:
        if not inside(base, plant.dir):
            raise ToolError(f"plant {plant.name}: dir {plant.dir} resolves outside the repository")
        if not (base / plant.dir).is_dir():
            raise ToolError(f"dir {plant.dir} is not a directory (plant {plant.name})")


def unplanted_checks(plant: Plant, text: str, command: str) -> None:
    """A want (a command plant's) or a forbid text already in the unplanted output stops the run (0004-MADR A5, M2,
    S27b): such a plant could never be judged."""
    if plant.command is not None and plant.want in text:
        raise ToolError(f"want {plant.want!r} already in the unplanted output of {command}")
    hit = next((t for t in plant.forbid if t in text), None)
    if hit is not None:
        raise ToolError(f"forbid {hit!r} already in the unplanted output of {command}")


def baseline_key(plant: Plant) -> tuple:
    if plant.command is not None:
        return ("command", tuple(plant.command), plant.dir, plant.timeout)
    return ("go", tuple(plant.packages or ()), plant.dir, plant.race, plant.host, plant.timeout)


def first_failure(out: str, err: str, rc: int) -> str:
    """The first failure line a go test -json run printed, else its first FAIL line, else stderr, else the exit."""
    texts = []
    for line in out.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            texts.append(line)
            continue
        if isinstance(event, dict) and event.get("Action") == "output":
            texts.append(event.get("Output", "").rstrip("\n"))
    for line in texts:
        if FAILURE_RE.match(line):
            return line.strip()[:240]
    for line in texts:
        if "FAIL" in line:
            return line.strip()[:240]
    return first_line(err) or f"exit {rc}"


def unbuilt(plant: Plant) -> str | None:
    if plant.race or plant.host:
        return "race and host plants are built in 0004-PLAN P2b"
    return None


def run_baselines(base: Path, plants: list[Plant], report: Report) -> None:
    """Each distinct command once on the base (0004-MADR D5, A5): a red one stops the run, and so does a plant's want
    or forbid text already in its key's unplanted output (M2, S27b)."""
    texts: dict[tuple, tuple[str, str]] = {}
    for plant in plants:
        if unbuilt(plant) or no_go_mod(base, plant):
            continue
        key = baseline_key(plant)
        if key not in texts:
            report.baselines.append(key)
            texts[key] = baseline_in_clone(base, plant)
        unplanted_checks(plant, *texts[key])


def run_baseline(root: Path, plant: Plant) -> tuple[str, str]:
    """Run plant's command, unplanted, in root / dir: (its output, its command line), or exit 2 when it fails."""
    if plant.command is not None:
        command = command_text(plant)
        base_rc, text, why = run_command(plant.command, root / plant.dir, float(plant.timeout))
        if why or base_rc != 0:
            raise ToolError(f"baseline fails: {command}: {why or first_line(text) or f'exit {base_rc}'}")
        return text, command
    argv, env = go_command(plant)
    command = " ".join(argv)
    base_rc, base_out, base_err = run_go(argv, root / plant.dir, env)
    if base_rc != 0:
        raise ToolError(f"baseline fails: {command} in {plant.dir}: {first_failure(base_out, base_err, base_rc)}")
    return go_text(base_out, base_err), command


def baseline_in_clone(base: Path, plant: Plant) -> tuple[str, str]:
    """A baseline run in a clone of its own, as a plant is, so what one baseline writes reaches no other
    (0004-MADR N3, S68)."""
    dest = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX))
    try:
        try:
            make_clone(base, dest / "c")
        except (subprocess.CalledProcessError, OSError) as exc:  # baseline clone
            detail = first_line(getattr(exc, "stderr", None)) or str(exc)
            raise ToolError(f"cannot make a baseline's clone: {detail}") from None
        return run_baseline(dest / "c", plant)
    finally:
        removal = remove_quietly(dest)
        if removal:
            print(f"plant.py: cannot remove a baseline's clone {dest}: {removal}", file=sys.stderr)


def make_clone(base: Path, dest: Path) -> None:
    git(["-c", "core.autocrlf=false", "clone", "--quiet", "--shared", "--branch", BASE_BRANCH, str(base),
         str(dest)], cwd=base.parent)


def make_plant_clone(base: Path, dest: Path) -> None:
    make_clone(base, dest)


def apply(clone: Path, plant: Plant) -> str | None:
    """Apply the plant's edits to clone; the reason it cannot be applied, or None."""
    for n, edit in enumerate(plant.edits, 1):
        label = f"edit {n}: " if len(plant.edits) > 1 else ""
        target = clone / edit.file
        if not inside(clone, edit.file):
            return f"{label}{edit.file} resolves outside the clone (or through a symlink loop)"
        try:
            with open(target, encoding="utf-8", newline="") as fh:
                text = fh.read()
        except (OSError, UnicodeDecodeError) as exc:
            return f"{label}cannot read {edit.file}: {exc.__class__.__name__}"
        count = text.count(edit.old)
        if count != 1:
            return f"{label}anchor found {count} times in {edit.file}, want exactly 1"
        with open(target, "w", encoding="utf-8", newline="") as fh:
            fh.write(text.replace(edit.old, edit.new, 1))
    return None


@dataclass
class Failure:
    test: str  # "<package> <test>", or "<package>" for a failure outside any test
    name: str  # the test's name, "" outside any test
    line: str
    tag: str | None  # the tag's row list as written, "S1" or "S1,S1s,W8"
    package_level: bool = False
    printed: bool = False  # from a file.go:N: line


def read_events(stdout: str) -> list[dict]:
    """go test -json's events; a line that is not JSON becomes an output event of no package."""
    events = []
    for line in stdout.splitlines():
        try:
            event = json.loads(line)
        except ValueError:
            event = None
        events.append(event if isinstance(event, dict) else {"Action": "output", "Package": "", "Output": line})
    return events


def timed_out_tests(lines: list[str]) -> list[str]:
    """The tests go test names under "running tests:" after a timeout (0004-MADR A2, A7)."""
    names: list[str] = []
    listing = False
    for line in lines:
        if "running tests:" in line:
            listing = True
            continue
        if listing:
            m = RUNNING_RE.match(line)
            if not m:
                break
            names.append(m.group("name"))
    return names


def printed_failures(pkg: str, test: str, lines: list[str]) -> list[Failure]:
    """A test's file.go:N: lines, each a failure carrying its row tag, if any."""
    msgs = [(ln.strip(), m.group("msg")) for ln in lines if (m := FAILURE_RE.match(ln))]
    found: list[Failure] = []
    for shown, msg in msgs:
        tag = TAG_RE.match(msg)
        found.append(Failure(f"{pkg} {test}", test, shown, tag.group("rows") if tag else None, printed=True))
    return found


def failures_of(events: list[dict]) -> list[Failure]:
    """Every failure a go test -json run reports (0004-MADR A7, I2, I7, J2, K2). Each failed test's file.go:N: lines, or its
    panic; then, per failed package: each test the timeout names under running tests:, with its printed lines,
    whether or not another test failed; each test that was running and did not finish (os.Exit), with its printed
    lines, unless a failed test panicked; each panic or fatal error outside any test; and, only when none of these
    and no failed test exist, the package's failure itself."""
    output: dict[tuple[str, str], list[str]] = {}
    pkg_output: dict[str, list[str]] = {}
    failed_tests: list[tuple[str, str]] = []
    started: list[tuple[str, str]] = []
    seen: set[tuple[str, str]] = set()
    last: dict[tuple[str, str], str] = {}  # each test's last run, pause or cont event
    panic_at: dict[tuple[str, str], int] = {}  # each test's last panic: line, by event position
    moved: dict[str, int] = {}  # each package's last run or cont event, by position
    fail_at: dict[tuple[str, str], int] = {}  # each test's last --- FAIL: line, by position
    marked: dict[tuple[str, str], bool] = {}  # whether each test's last panic: line carries testing's marks
    continuing: set[tuple[str, str]] = set()  # tests whose panic: line may still have continuation lines
    stack_at: dict[tuple[str, str], int] = {}  # each test's last goroutine N [running]: line, by position
    ended: set[tuple[str, str]] = set()
    failed_pkgs: list[str] = []
    for n, ev in enumerate(events):
        pkg, test, action = ev.get("Package") or ev.get("ImportPath") or "", ev.get("Test") or "", ev.get("Action")
        pkg = TEST_VARIANT_RE.sub("", pkg)  # "p [p.test]", a test build's ImportPath, is package p
        if action in ("output", "build-output"):
            line = str(ev.get("Output", "")).rstrip("\n")
            output.setdefault((pkg, test), []).append(line)
            pkg_output.setdefault(pkg, []).append(line)
            if test and line.startswith("panic:"):
                panic_at[(pkg, test)] = n
                marked[(pkg, test)] = "[recovered" in line or line == GOEXIT_LINE
                continuing.add((pkg, test))
            elif (pkg, test) in continuing and line.startswith("\t"):  # a panic message's later lines
                if "[recovered" in line:
                    marked[(pkg, test)] = True
            else:
                continuing.discard((pkg, test))
            if test and GOROUTINE_RE.match(line):
                stack_at[(pkg, test)] = n
            if (result := FAIL_LINE_RE.match(line)):
                fail_at[(pkg, result.group("name"))] = n  # the last: a printed copy may come earlier
        elif action in ("run", "pause", "cont") and test:
            if action == "run" and (pkg, test) not in seen:
                seen.add((pkg, test))
                started.append((pkg, test))
            last[(pkg, test)] = action
            if action in ("run", "cont"):
                moved[pkg] = n
        elif action in ("pass", "skip") and test:
            ended.add((pkg, test))
        elif action == "fail" and test:
            ended.add((pkg, test))
            if (pkg, test) not in failed_tests:
                failed_tests.append((pkg, test))
        elif action in ("fail", "build-fail") and pkg not in failed_pkgs:
            failed_pkgs.append(pkg)
    def real_panic(p: str, t: str) -> bool:
        """Whether test t's panic: line ended the binary: it follows t's last --- FAIL: line, which testing prints
        before it panics again; no test started or continued after it; and it carries testing's [recovered marker
        with a goroutine stack after it (0004-MADR J2, K2, K5, M1)."""
        at = panic_at.get((p, t), -1)
        testing_marks = marked.get((p, t), False) and stack_at.get((p, t), -1) > at
        return at > fail_at.get((p, t), at) and at > moved.get(p, -1) and testing_marks

    found: list[Failure] = []
    for pkg, test in failed_tests:
        printed = printed_failures(pkg, test, output.get((pkg, test), []))
        found.extend(printed)
        has_failed_child = any(p == pkg and t.startswith(test + "/") for p, t in failed_tests)
        if not printed and not has_failed_child:
            panic = next((ln.strip() for ln in output.get((pkg, test), []) if ln.startswith("panic:")), "")
            found.append(Failure(f"{pkg} {test}", test, panic or f"{test} failed and printed no failure line", None))
    for pkg in failed_pkgs:
        pkg_lines = pkg_output.get(pkg, [])
        testful = any(p == pkg for p, _ in failed_tests)
        hung = timed_out_tests(pkg_lines)
        limit = next((m.group(0) for ln in pkg_lines if (m := TIMEOUT_RE.search(ln))), "panic: test timed out")
        for name in hung:
            if (pkg, name) not in failed_tests:
                found.extend(printed_failures(pkg, name, output.get((pkg, name), [])))
            found.append(Failure(f"{pkg} {name}", name, limit, None))
        panicked = any(real_panic(p, t) for p, t in failed_tests if p == pkg)
        unfinished = [] if panicked else [t for p, t in started if p == pkg and (p, t) not in ended and t not in hung
                                          and last.get((p, t)) in ("run", "cont")]
        for name in unfinished:
            found.extend(printed_failures(pkg, name, output.get((pkg, name), [])))
            found.append(Failure(f"{pkg} {name}", name, f"{name} did not finish", None))
        panics = [ln.strip() for ln in output.get((pkg, ""), [])
                  if ln.startswith(("panic:", "fatal error:")) and not TIMEOUT_RE.search(ln)]
        found.extend(Failure(pkg, "", f"package {pkg} failed outside any test: {ln}", None, True) for ln in panics)
        if not (testful or hung or unfinished or panics):
            found.append(Failure(pkg, "", f"package {pkg} failed outside any test", None, True))
    return found

def judge(plant: Plant, failures: list[Failure], require_tags: bool) -> tuple[bool, str]:
    """Whether the plant is caught, and the line that says so or why not (0004-MADR D7, A7)."""
    if not failures:
        return False, "nothing failed"
    own = plant.test

    def is_own(name: str) -> bool:
        return own is not None and any(name == t or name.startswith(t + "/") for t in own)

    for f in failures:
        if f.package_level:
            return False, f.line
        if f.tag is not None:
            if plant.row not in f.tag.split(","):
                return False, f"a failure names another row, [{f.tag}]: {f.test}: {f.line}"
            continue
        if require_tags:
            return False, f"a failure names no row: {f.test}: {f.line}"
        mine = is_own(f.name)
        if not mine:
            return False, f"a failure is not the row's: {f.test}: {f.line}"
    if own is not None and not any(is_own(f.name) for f in failures):
        names = ", ".join(sorted({f.name for f in failures}))
        return False, f"its own test {', '.join(own)} is not among the failures ({names})"
    pool = failures if own is None else [f for f in failures if is_own(f.name)]
    if plant.want is not None and not any(plant.want in f.line for f in pool):
        return False, f"want {plant.want!r} not in the failures"
    return True, (pool or failures)[0].line


def run_in_clone(base: Path, plant: Plant, clone: Path, tag: str, require_tags: bool) -> str:
    """Make the plant's clone, apply it and run its test; its report line."""
    try:
        make_plant_clone(base, clone)
    except (subprocess.CalledProcessError, OSError) as exc:  # plant clone
        detail = first_line(getattr(exc, "stderr", None)) or str(exc)
        return f"FAIL {tag}: cannot make the plant's clone: {detail}"
    problem = apply(clone, plant)
    if problem:
        return f"FAIL {tag}: {problem}"
    if not inside(clone, plant.dir):
        return f"FAIL {tag}: {plant.dir} resolves outside the clone"
    if plant.command is not None:
        rc, text, why = run_command(plant.command, clone / plant.dir, float(plant.timeout))
        caught, detail = judge_command(plant, rc, text, why)
        return f"{'CAUGHT' if caught else 'FAIL'} {tag}: {detail}"
    argv, env = go_command(plant)
    rc, out, err = run_go(argv, clone / plant.dir, env)
    hit = next((t for t in plant.forbid if t in go_text(out, err)), None)
    if hit is not None:  # forbid, over the whole output, before anything else (0004-MADR A7, S27c)
        return f"FAIL {tag}: forbidden text {hit!r} in the output"
    failures = failures_of(read_events(out))
    if rc != 0 and not failures:
        detail = first_line(err) or first_line(out) or f"exit {rc}"
        failures = [Failure("go test", "", f"go test exited {rc}: {detail}", None, True)]
    caught, detail = judge(plant, failures, require_tags)
    return f"{'CAUGHT' if caught else 'FAIL'} {tag}: {detail}"


def run_plant(base: Path, plant: Plant, keep: bool, require_tags: bool = False) -> str:
    """Run one plant on its own clone of base; its report line."""
    tag = f"{plant.name} [{plant.row}]"
    why = unbuilt(plant)
    if why:
        return f"FAIL {tag}: {why}"
    if no_go_mod(base, plant):
        return f"FAIL {tag}: no go.mod in {plant.dir}"
    dest = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX))
    clone = dest / "c"
    removal = None
    try:
        line = run_in_clone(base, plant, clone, tag, require_tags)
    finally:
        if keep:
            print(f"kept {plant.name}: {clone}")
        else:
            removal = remove_quietly(dest)
    return f"FAIL {tag}: cannot remove {dest}: {removal}" if removal else line

def execute(repo: Path, spec: Spec, plants: list[Plant], keep: bool, setup_timeout: float) -> int:
    global LAST_REPORT
    report = Report()
    LAST_REPORT = report
    work = Path(tempfile.mkdtemp(prefix=TEMP_PREFIX))
    base_removal = None
    try:
        base = build_base(repo, work, spec, setup_timeout)
        check_dirs(base, plants)
        run_baselines(base, plants, report)
        for plant in plants:
            line = run_plant(base, plant, keep, spec.require_tags)
            report.lines.append(line)
            print(line, flush=True)
    finally:
        if keep:
            print(f"kept base: {work / 'base'}")
        else:
            base_removal = remove_quietly(work)
            if base_removal:
                print(f"plant.py: cannot remove the base {work}: {base_removal}", file=sys.stderr)
    caught = sum(line.startswith("CAUGHT ") for line in report.lines)
    print(f"plants: {len(plants)} run, {caught} caught, {len(plants) - caught} not caught")
    if base_removal:
        return 2
    return 0 if caught == len(plants) else 1


def main(argv: list[str] | None = None) -> int:
    for stream in (sys.stdout, sys.stderr):  # a report line may hold text the code page cannot encode (0005-MADR P1a)
        reconfigure = getattr(stream, "reconfigure", None)
        if reconfigure is not None:
            reconfigure(encoding="utf-8", errors="replace")
    refusal = check_python(sys.version_info)
    if refusal:
        print(refusal, file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("plants", nargs="?", help="the plants file (JSON)")
    ap.add_argument("--repo", help="the top of the work tree to clone (default .)")
    ap.add_argument("--only", help="run only the plant of this name")
    ap.add_argument("--keep", action="store_true", help="keep each scratch clone and print its path")
    ap.add_argument("--setup-timeout", type=float, metavar="SECONDS",
                    help="kill setup and its children past this many seconds (default 600)")
    ap.add_argument("--run-on-host", help="the fleet's run-on-host script, for race and host plants (P2b)")
    ap.add_argument("--self-test", action="store_true", help="test this script on fixture repositories")
    ap.add_argument("--full", action="store_true",
                    help="with --self-test: run every case under every self-plant (CI), not own case and neighbours")
    ap.add_argument("--budget", type=float, help="with --self-test: fail when it takes longer, in seconds")
    ap.add_argument("--shard", metavar="I/N", help="with --self-test --full: run the clean cases, then the "
                    "self-plants k with k %% N == I - 1 (0004-MADR J4)")
    args = ap.parse_args(argv)
    shard = None
    if args.shard is not None:
        print(f"self-test: shard {args.shard}", flush=True)  # every shard run, refused or not
        shard = parse_shard(args.shard)
        if not (args.self_test and args.full) or shard is None:
            print("plant.py: --shard I/N goes with --self-test --full, with 1 <= I <= N", file=sys.stderr)
            return 2
    if not args.self_test and (args.full or args.budget is not None):
        print("plant.py: --full and --budget go with --self-test", file=sys.stderr)
        return 2
    if args.self_test and (args.plants or args.repo is not None or args.only is not None or args.keep
                           or args.setup_timeout is not None or args.run_on_host is not None):
        print("plant.py: --self-test takes only --full and --budget", file=sys.stderr)
        return 2
    if args.self_test:
        return self_test(args.budget, args.full, shard)
    print(f"plant.py: go-shared {revision()}")
    if not args.plants:
        ap.print_usage(sys.stderr)
        return 2
    try:
        spec = load_spec(Path(args.plants))
        plants = select(spec.plants, args.only)
        repo = resolve_repo(args.repo or ".")
        limit = 600.0 if args.setup_timeout is None else args.setup_timeout
        return execute(repo, spec, plants, args.keep, limit)
    except SetupTimeout as exc:
        stuck = exc.args[1] if len(exc.args) > 1 else None
        tail = f" and could not be killed (process {stuck})" if stuck else ""
        print(f"FAIL setup: timed out after {exc.args[0]:g} s{tail}", flush=True)
        return 1
    except ToolError as exc:
        print(f"plant.py: {exc}", file=sys.stderr)
        return 2


# --- self-test --------------------------------------------------------------------------------------------------

FIXTURE_FILES = {
    "go.mod": "module example.com/plantfixture\n\ngo 1.22\n",
    ".gitignore": "secret.local\ngen/data.txt\n",
    "deleted.txt": "a tracked file the working tree deletes\n",
    "calc/calc.go": ("// Package calc is plant.py's self-test fixture.\npackage calc\n\n"
                     "// Add returns a plus b.\nfunc Add(a, b int) int { return a + b }\n\n"
                     "// Sub returns a minus b.\nfunc Sub(a, b int) int { return a - b }\n"),
    "calc/calc_test.go": ("package calc\n\nimport \"testing\"\n\n"
                          "func TestAdd_0004(t *testing.T) {\n\tif got := Add(2, 3); got != 5 {\n"
                          "\t\tt.Errorf(\"[S9] Add(2, 3) = %d, want 5\", got)\n\t}\n}\n\n"
                          "func TestSub_0004(t *testing.T) {\n\tif got := Sub(5, 3); got != 2 {\n"
                          "\t\tt.Errorf(\"[S10] Sub(5, 3) = %d, want 2\", got)\n\t}\n}\n"),
    "red/red.go": "// Package red fails at base.\npackage red\n",
    "red/red_test.go": ("package red\n\nimport \"testing\"\n\n"
                        "func TestRed_0004(t *testing.T) { t.Errorf(\"[S6] red before any plant\") }\n"),
    "gen/gen.go": "// Package gen reads what setup writes.\npackage gen\n",
    "gen/gen_test.go": ("package gen\n\nimport (\n\t\"os\"\n\t\"testing\"\n)\n\n"
                        "func TestData_0004(t *testing.T) {\n\tif _, err := os.ReadFile(\"data.txt\"); err != nil {\n"
                        "\t\tt.Errorf(\"[S19b] data.txt: %v\", err)\n\t}\n}\n"),
}
# P1b's fixture packages (0004-PLAN P1b step 2): untagged tests (plain), tagged tests with a wire check (tagged), a
# second package for build failures (other), a hanging test (slow) and two hanging parallel tests (slowpair).
FIXTURE_FILES.update({
    "plain/plain.go": ("// Package plain holds plant.py's untagged judgement fixtures.\npackage plain\n\n"
                       "// Add returns a plus b.\nfunc Add(a, b int) int { return a + b }\n\n"
                       "// Sub returns a minus b.\nfunc Sub(a, b int) int { return a - b }\n\n"
                       "// Div returns a divided by b.\nfunc Div(a, b int) int { return a / b }\n"),
    "plain/plain_test.go": ("package plain\n\nimport \"testing\"\n\n"
                            "func TestAdd_0004(t *testing.T) {\n\tif got := Add(2, 3); got != 5 {\n"
                            "\t\tt.Errorf(\"Add(2, 3) = %d, want 5\", got)\n\t}\n}\n\n"
                            "func TestSub_0004(t *testing.T) {\n\tif got := Sub(5, 3); got != 2 {\n"
                            "\t\tt.Errorf(\"Sub(5, 3) = %d, want 2\", got)\n\t}\n}\n\n"
                            "func TestDiv_0004(t *testing.T) {\n\tif got := Div(4, 2); got != 2 {\n"
                            "\t\tt.Errorf(\"Div(4, 2) = %d, want 2\", got)\n\t}\n}\n"),
    "other/other.go": "// Package other is a second package, for build failures.\npackage other\n\n"
                      "// Two returns 2.\nfunc Two() int { return 2 }\n",
    "other/other_test.go": ("package other\n\nimport \"testing\"\n\n"
                            "func TestTwo_0004(t *testing.T) {\n\tif Two() != 2 {\n\t\tt.Errorf(\"Two() != 2\")\n\t}\n}\n"),
    "tagged/tagged.go": ("// Package tagged holds plant.py's tagged judgement fixtures.\npackage tagged\n\n"
                         "// Add returns a plus b.\nfunc Add(a, b int) int { return a + b }\n\n"
                         "// Frames returns the frames a session sends, its announcement first.\n"
                         "func Frames() []string { return []string{\"announce\", \"update\"} }\n\n"
                         "// Mode names the fixture's mode.\nfunc Mode() string { return \"calm\" }\n\n"
                         "// Level is the fixture's level.\nfunc Level() int { return 1 }\n"),
    "tagged/tagged_test.go": ("package tagged\n\nimport \"testing\"\n\n"
                              "// checkWire is the fixture's wire check: tests run it, and its failure names R57.\n"
                              "func checkWire(t *testing.T, frames []string) {\n\tt.Helper()\n"
                              "\tif len(frames) == 0 || frames[0] != \"announce\" {\n"
                              "\t\tt.Errorf(\"[R57] the first frame is not the announcement: %q\", frames)\n\t}\n}\n\n"
                              "func TestAdd_0004(t *testing.T) {\n\tif got := Add(2, 3); got != 5 {\n"
                              "\t\tt.Errorf(\"[R1] Add(2, 3) = %d, want 5\", got)\n\t}\n\tcheckWire(t, Frames())\n}\n\n"
                              "func TestFrames_0004(t *testing.T) {\n\tt.Run(\"count\", func(t *testing.T) {\n"
                              "\t\tif got := len(Frames()); got != 2 {\n\t\t\tt.Errorf(\"[R3] %d frames, want 2\", got)\n\t\t}\n"
                              "\t\tcheckWire(t, Frames())\n\t})\n}\n\n"
                              "func TestMode_0004(t *testing.T) {\n\tt.Logf(\"mode is %s\", Mode())\n"
                              "\tif Mode() != \"calm\" {\n\t\tt.Errorf(\"[R4] mode %q, want calm\", Mode())\n\t}\n}\n\n"
                              "func TestMulti_0004(t *testing.T) {\n\tif Level() != 1 {\n"
                              "\t\tt.Errorf(\"[R5,R6] level %d, want 1\", Level())\n\t}\n}\n"),
    "slow/slow.go": "// Package slow holds a test that hangs when planted.\npackage slow\n\n"
                    "// Wait is how long a test hangs, in seconds.\nfunc Wait() int { return 0 }\n",
    "slow/slow_test.go": ("package slow\n\nimport (\n\t\"testing\"\n\t\"time\"\n)\n\n"
                          "func TestHang_0004(t *testing.T) {\n\ttime.Sleep(time.Duration(Wait()) * time.Second)\n}\n"),
    "slowpair/slowpair.go": "// Package slowpair holds two parallel tests that hang when planted.\npackage slowpair\n\n"
                            "// Wait is how long a test hangs, in seconds.\nfunc Wait() int { return 0 }\n",
    "slowpair/slowpair_test.go": ("package slowpair\n\nimport (\n\t\"testing\"\n\t\"time\"\n)\n\n"
                                  "func TestPairA_0004(t *testing.T) {\n\tt.Parallel()\n"
                                  "\ttime.Sleep(time.Duration(Wait()) * time.Second)\n}\n\n"
                                  "func TestPairB_0004(t *testing.T) {\n\tt.Parallel()\n"
                                  "\ttime.Sleep(time.Duration(Wait()) * time.Second)\n}\n"),
})

# P1b pass 2's fixture packages (0004-MADR I3, I6): a test that fails and a test that prints, then hangs (hang); a
# TestMain that panics after m.Run (mainpanic); a test that calls os.Exit (exittest). Each package's Mode() selects
# what its tests do, so one edit plants a whole shape.
FIXTURE_FILES.update({
    "hang/hang.go": ("// Package hang holds a test that fails and a test that hangs when planted.\npackage hang\n\n"
                     "// Mode selects what the tests do: \"\" passes, \"fail-hang\" fails TestFirst and hangs\n"
                     "// TestSecond, and \"mark-hang\" makes TestSecond print a line, then hang.\n"
                     "func Mode() string { return \"\" }\n"),
    "hang/hang_test.go": ("package hang\n\nimport (\n\t\"testing\"\n\t\"time\"\n)\n\n"
                          "func TestFirst_0004(t *testing.T) {\n\tif Mode() == \"fail-hang\" {\n"
                          "\t\tt.Errorf(\"[S56] the first test failed\")\n\t}\n}\n\n"
                          "func TestSecond_0004(t *testing.T) {\n\tif Mode() == \"mark-hang\" {\n"
                          "\t\tt.Errorf(\"[S57] marked before the wait\")\n\t}\n"
                          "\tif Mode() != \"\" {\n\t\ttime.Sleep(30 * time.Second)\n\t}\n}\n"),
    "mainpanic/mainpanic.go": ("// Package mainpanic holds a TestMain that panics after m.Run when planted.\n"
                               "package mainpanic\n\n"
                               "// Mode selects what the tests do: \"\" passes; \"fail-panic\" fails TestOne, then\n"
                               "// TestMain panics after m.Run; \"fail-stack\" fails TestOne, then TestMain\n"
                               "// overflows its stack.\nfunc Mode() string { return \"\" }\n"),
    "mainpanic/mainpanic_test.go": ("package mainpanic\n\nimport (\n\t\"os\"\n\t\"runtime/debug\"\n\t\"testing\"\n)\n\n"
                                    "func deep(n int) int { return deep(n+1) + 1 }\n\n"
                                    "func TestMain(m *testing.M) {\n\tcode := m.Run()\n"
                                    "\tif Mode() == \"fail-panic\" {\n\t\tpanic(\"after m.Run\")\n\t}\n"
                                    "\tif Mode() == \"fail-stack\" {\n\t\tdebug.SetMaxStack(1 << 16)\n"
                                    "\t\tdeep(0)\n\t}\n"
                                    "\tos.Exit(code)\n}\n\n"
                                    "func TestOne_0004(t *testing.T) {\n\tif Mode() != \"\" {\n"
                                    "\t\tt.Errorf(\"[S58] the first test failed\")\n\t}\n}\n"),
    "exittest/exittest.go": ("// Package exittest holds a test that calls os.Exit when planted.\npackage exittest\n\n"
                             "// Mode selects what the tests do: \"\" passes, and \"fail-exit\" fails TestOne, then\n"
                             "// TestTwo calls os.Exit(1).\nfunc Mode() string { return \"\" }\n"),
    "exittest/exittest_test.go": ("package exittest\n\nimport (\n\t\"os\"\n\t\"testing\"\n)\n\n"
                                  "func TestOne_0004(t *testing.T) {\n\tif Mode() == \"fail-exit\" {\n"
                                  "\t\tt.Errorf(\"[S59] the first test failed\")\n\t}\n}\n\n"
                                  "func TestTwo_0004(t *testing.T) {\n\tif Mode() == \"fail-exit\" {\n"
                                  "\t\tos.Exit(1)\n\t}\n}\n"),
    "parallel/parallel.go": ("// Package parallel holds parallel tests, paused or running when another test ends\n"
                             "// the binary.\npackage parallel\n\n"
                             "// Mode selects what the tests do: \"\" passes; \"exit\" makes TestOwn call os.Exit(1)\n"
                             "// and \"panic\" makes it panic, while TestA waits paused; \"run-panic\" makes\n"
                             "// TestOwnPar panic while TestA is running.\nfunc Mode() string { return \"\" }\n"),
    "parallel/parallel_test.go": ("package parallel\n\nimport (\n\t\"os\"\n\t\"testing\"\n\t\"time\"\n)\n\n"
                                  "func TestA_0004(t *testing.T) {\n\tt.Parallel()\n"
                                  "\tif Mode() == \"run-panic\" {\n\t\ttime.Sleep(30 * time.Second)\n\t}\n}\n\n"
                                  "func TestOwn_0004(t *testing.T) {\n\tswitch Mode() {\n\tcase \"exit\":\n"
                                  "\t\tos.Exit(1)\n\tcase \"panic\":\n"
                                  "\t\tt.Errorf(\"[S60] the own test failed, then panicked\")\n\t\tvar m map[string]int\n"
                                  "\t\tm[\"x\"] = 1\n\t}\n}\n\n"
                                  "func TestOwnPar_0004(t *testing.T) {\n\tt.Parallel()\n"
                                  "\tif Mode() == \"run-panic\" {\n\t\ttime.Sleep(500 * time.Millisecond)\n"
                                  "\t\tt.Errorf(\"[S61] the own test failed, then panicked\")\n"
                                  "\t\tvar m map[string]int\n\t\tm[\"x\"] = 1\n\t}\n}\n"),
    "fakepanic/fakepanic.go": ("// Package fakepanic holds tests that print a panic: line without panicking.\n"
                               "package fakepanic\n\n"
                               "// Mode selects what the tests do: \"\" passes; \"fake-exit\" makes TestOne print a line\n"
                               "// starting panic: and fail, then TestTwo call os.Exit(1); \"fake-par\" does the same\n"
                               "// with TestOnePar and TestTwoPar running in parallel; \"fake-sub\" makes TestP's\n"
                               "// subtest print the line and fail, then TestP call os.Exit(1); \"fake-fail-par\"\n"
                               "// is fake-par with TestOnePar printing its own --- FAIL: text first.\n"
                               "func Mode() string { return \"\" }\n"),
    "fakepanic/fakepanic_test.go": ("package fakepanic\n\nimport (\n\t\"fmt\"\n\t\"os\"\n\t\"testing\"\n\t\"time\"\n)\n\n"
                                    "const line = \"panic: a re-executed child's panic [recovered, repanicked]\\n\\n"
                                    "goroutine 1 [running]:\"\n\n"
                                    "func TestOne_0004(t *testing.T) {\n\tif Mode() == \"fake-exit\" {\n"
                                    "\t\tfmt.Println(line)\n\t\tt.Errorf(\"[S64] the first test failed\")\n\t}\n}\n\n"
                                    "func TestTwo_0004(t *testing.T) {\n\tif Mode() == \"fake-exit\" {\n"
                                    "\t\tos.Exit(1)\n\t}\n}\n\n"
                                    "func TestP_0004(t *testing.T) {\n\tt.Run(\"a\", func(t *testing.T) {\n"
                                    "\t\tif Mode() == \"fake-sub\" {\n\t\t\tfmt.Println(line)\n"
                                    "\t\t\tt.Errorf(\"[S64] the subtest failed\")\n\t\t}\n\t})\n"
                                    "\tif Mode() == \"fake-sub\" {\n\t\tos.Exit(1)\n\t}\n}\n\n"
                                    "func parallelMode() bool { return Mode() == \"fake-par\" || Mode() == \"fake-fail-par\" }\n\n"
                                    "func TestOnePar_0004(t *testing.T) {\n\tt.Parallel()\n\tif parallelMode() {\n"
                                    "\t\ttime.Sleep(200 * time.Millisecond)\n\t\tt.Log(\"[S64] about to print\")\n"
                                    "\t\tif Mode() == \"fake-fail-par\" {\n"
                                    "\t\t\tfmt.Println(\"--- FAIL: TestOnePar_0004 (0.00s)\")\n\t\t}\n"
                                    "\t\tfmt.Println(line)\n\t\tt.Errorf(\"[S64] the parallel test failed\")\n\t}\n}\n\n"
                                    "func TestTwoPar_0004(t *testing.T) {\n\tt.Parallel()\n\tif parallelMode() {\n"
                                    "\t\ttime.Sleep(2 * time.Second)\n\t\tos.Exit(1)\n\t}\n}\n"),
})
# P2a's fixture packages (0004-MADR M): a Python unittest project for command plants (pyproj), a nested Go
# module (nested), and S65's reproducer (sibpanic).
FIXTURE_FILES.update({
    "pyproj/calc.py": ("\"\"\"The command plants' fixture: what the tests call.\"\"\"\n\n\n"
                       "def add(a, b):\n    return a + b\n\n\n"
                       "def wait():\n    return 0\n"),
    "pyproj/test_calc.py": ("import os\nimport subprocess\nimport sys\nimport time\nimport unittest\n\n"
                            "import calc\n\n\n"
                            "class CalcTest(unittest.TestCase):\n"
                            "    def test_add(self):\n"
                            "        self.assertEqual(calc.add(2, 3), 5, \"[S26] add(2, 3) is wrong\")\n\n"
                            "    def test_wait(self):\n        seconds = calc.wait()\n        if seconds:\n"
                            "            child = subprocess.Popen([sys.executable, \"-c\", \"import time; time.sleep(60)\"])\n"
                            "            pids = os.environ.get(\"PLANT_S27D_PIDS\")\n            if pids:\n"
                            "                with open(pids, \"w\") as fh:\n"
                            "                    fh.write(f\"{os.getpid()} {child.pid}\")\n"
                            "        time.sleep(seconds)\n\n"
                            "    def test_cold(self):\n"
                            "        self.assertFalse(os.path.exists(\"warm.txt\"), "
                            "\"[S68] a baseline's file reached another baseline\")\n"),
    "nested/go.mod": "module example.com/nested\n\ngo 1.22\n",
    "nested/n.go": "// Package nested is a module inside the fixture's module.\npackage nested\n\n"
                   "// Twice returns 2n.\nfunc Twice(n int) int { return 2 * n }\n",
    "nested/n_test.go": ("package nested\n\nimport \"testing\"\n\n"
                         "func TestTwice_0004(t *testing.T) {\n\tif got := Twice(2); got != 4 {\n"
                         "\t\tt.Errorf(\"[S29] Twice(2) = %d, want 4\", got)\n\t}\n}\n"),
    "sibpanic/sibpanic.go": ("// Package sibpanic holds S65's reproducer: a running sibling writes a panic: line, then\n"
                             "// exits.\npackage sibpanic\n\n"
                             "// Mode selects what the tests do: \"\" passes, and \"sibling\" fails TestMisA, then has\n"
                             "// TestMisB write a panic: line to stderr and call os.Exit(1).\n"
                             "func Mode() string { return \"\" }\n"),
    "sibpanic/sibpanic_test.go": ("package sibpanic\n\nimport (\n\t\"fmt\"\n\t\"os\"\n\t\"testing\"\n\t\"time\"\n)\n\n"
                                  "func TestMisA_0004(t *testing.T) {\n\tt.Parallel()\n\tif Mode() == \"sibling\" {\n"
                                  "\t\ttime.Sleep(200 * time.Millisecond)\n"
                                  "\t\tt.Errorf(\"[S65] the own test failed\")\n\t}\n}\n\n"
                                  "func TestMisB_0004(t *testing.T) {\n\tt.Parallel()\n\tif Mode() == \"sibling\" {\n"
                                  "\t\ttime.Sleep(2 * time.Second)\n"
                                  "\t\tfmt.Fprintln(os.Stderr, \"panic: a child process crashed\")\n"
                                  "\t\tos.Exit(1)\n\t}\n}\n"),
    "realpanic/realpanic.go": ("// Package realpanic holds real panics of other shapes, in S61's form (0004-MADR N).\n"
                               "package realpanic\n\n"
                               "// Mode selects the own test's panic: \"\" passes; \"newline\", \"goexit\", \"system\" and\n"
                               "// \"locked\" fail it, then end it as named, while TestA runs.\n"
                               "func Mode() string { return \"\" }\n"),
    "realpanic/realpanic_test.go": ("package realpanic\n\nimport (\n\t\"runtime\"\n\t\"runtime/debug\"\n\t\"testing\"\n"
                                    "\t\"time\"\n)\n\n"
                                    "func TestA_0004(t *testing.T) {\n\tt.Parallel()\n\tif Mode() != \"\" {\n"
                                    "\t\ttime.Sleep(30 * time.Second)\n\t}\n}\n\n"
                                    "func TestOwn_0004(t *testing.T) {\n\tt.Parallel()\n\tif Mode() == \"\" {\n\t\treturn\n\t}\n"
                                    "\ttime.Sleep(500 * time.Millisecond)\n"
                                    "\tt.Errorf(\"[S61] the own test failed, then panicked\")\n"
                                    "\tswitch Mode() {\n\tcase \"newline\":\n\t\tpanic(\"first line\\nsecond line\")\n"
                                    "\tcase \"goexit\":\n\t\truntime.Goexit()\n"
                                    "\tcase \"system\":\n\t\tdebug.SetTraceback(\"system\")\n\t\tpanic(\"boom\")\n"
                                    "\tcase \"locked\":\n\t\truntime.LockOSThread()\n\t\tpanic(\"boom\")\n\t}\n}\n"),
})

UNCOMMITTED = "// uncommitted marker\n"
FIXTURE_IDENT = ["-c", "user.name=fixture", "-c", "user.email=fixture@invalid"]
SELFTEST_ENV = {"GOFLAGS": "-mod=mod", "GOPROXY": "off", "GOTOOLCHAIN": "local", "GOWORK": "off"}


def write_text(path: Path, text: str) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as fh:
        fh.write(text)


def fixture_git(root: Path, *args: str) -> None:
    subprocess.run(["git", *FIXTURE_IDENT, *args], cwd=root, check=True, capture_output=True)


def make_fixture(root: Path) -> None:
    """A repository with two commits and a tag, then an uncommitted edit, an untracked file, an ignored file and a
    deleted tracked file in its working tree."""
    root.mkdir(parents=True)
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", str(root)], check=True, capture_output=True)
    for rel, text in FIXTURE_FILES.items():
        write_text(root / rel, text)
    # S67: a bare command name found in the plant's dir (0004-MADR N3), with this interpreter's absolute path
    write_text(root / "pyproj" / "run_tests", f"#!/bin/sh\nexec '{sys.executable}' -B -m unittest -q test_calc\n")
    os.chmod(root / "pyproj" / "run_tests", 0o755)
    write_text(root / "pyproj" / "run_tests.cmd", f"@\"{sys.executable}\" -B -m unittest -q test_calc\r\n")
    fixture_git(root, "add", "-A")
    fixture_git(root, "commit", "-q", "-m", "fixture: first")
    write_text(root / "README.txt", "the second commit\n")
    fixture_git(root, "add", "-A")
    fixture_git(root, "commit", "-q", "-m", "fixture: second")
    fixture_git(root, "tag", "v0.1.0")
    with open(root / "calc" / "calc.go", "a", encoding="utf-8", newline="") as fh:
        fh.write(UNCOMMITTED)
    write_text(root / "notes" / "untracked.txt", "untracked, not ignored\n")
    write_text(root / "secret.local", "ignored\n")
    (root / "deleted.txt").unlink()


def tree_digest(root: Path) -> str:
    digest = hashlib.sha256()
    for path in sorted(root.rglob("*")):
        rel = path.relative_to(root)
        if ".git" in rel.parts or not path.is_file():
            continue
        digest.update(rel.as_posix().encode() + b"\0" + path.read_bytes() + b"\0")
    return digest.hexdigest()


class Context:
    """What the cases share: a fixture to copy, a scratch root, the go-run cache and an observer."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.template = root / "template"
        make_fixture(self.template)
        self.cache: dict[tuple, tuple[int, str, str]] = {}
        self.observer: Callable[[Path], None] | None = None
        self.count = 0
        self.notes: set[str] = set()  # skip notes, printed once (0004-MADR F3)

    def runner(self, argv: list[str], cwd: Path, env_add: dict[str, str]) -> tuple[int, str, str]:
        if self.observer:
            self.observer(cwd)
        key = (tree_digest(cwd), tuple(argv), tuple(sorted(env_add.items())))
        if key not in self.cache:
            self.cache[key] = run_process(argv, cwd, env_add)
        return self.cache[key]

    def scratch(self, name: str) -> Path:
        self.count += 1
        path = self.root / f"{self.count:04d}-{name}"
        path.mkdir()
        return path

    def repo(self) -> Path:
        dest = self.scratch("repo") / "r"
        shutil.copytree(self.template, dest, symlinks=True)
        return dest

    def plants_file(self, data: object, name: str = "plants.json") -> Path:
        path = self.scratch("spec") / name
        write_text(path, data if isinstance(data, str) else json.dumps(data))
        return path


class Skip(str):
    """A case's result when its condition does not exist on this host: printed as `skip case`, never counted
    (0004-MADR G, S54)."""


def run_main(mod: ModuleType, argv: list[str]) -> tuple[int | None, str, str]:
    """Run mod.main in this process, capturing its output; an exception is rc None with its traceback."""
    out, err = io.StringIO(), io.StringIO()
    rc: int | None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = mod.main(argv)
        except SystemExit as exc:
            rc = exc.code if isinstance(exc.code, int) else 2
        except Exception:  # a planted script that crashes is reported by its case
            rc = None
            err.write(traceback.format_exc())
    return rc, out.getvalue(), err.getvalue()


def plant(name: str, row: str, old: str, new: str, **extra: object) -> dict:
    return {"name": name, "row": row, "file": extra.pop("file", "calc/calc.go"), "old": old, "new": new,
            "packages": extra.pop("packages", ["./calc"]), "test": extra.pop("test", "TestAdd_0004"), **extra}


def expect(cond: bool, what: str, out: str = "", err: str = "") -> str | None:
    if cond:
        return None
    return f"{what}; stdout {first_line(out)!r}; stderr {first_line(err)!r}"


def case_s1(mod: ModuleType, ctx: Context) -> str | None:
    old = mod.check_python((3, 11, 0))
    new = mod.check_python((3, 12, 0))
    return expect(bool(old) and "3.12" in old and new is None, f"check_python gave {old!r} and {new!r}")


def case_s2(mod: ModuleType, ctx: Context) -> str | None:
    repo = ctx.repo()
    inputs = {"missing": ctx.scratch("spec") / "missing.json", "not-json": ctx.plants_file("{not json"),
              "not-object": ctx.plants_file([]), "no-plants": ctx.plants_file({}),
              "empty": ctx.plants_file({"plants": []})}
    for label, path in inputs.items():
        rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
        if rc != 2 or path.name not in err:
            return f"{label}: exit {rc}, want 2 naming {path.name}; stderr {first_line(err)!r}"
    return None


S3_INPUTS = {
    "missing key": lambda: {k: v for k, v in plant("p", "S3", "a + b", "a - b").items() if k != "row"},
    "unknown key": lambda: plant("p", "S3", "a + b", "a - b", colour="blue"),
    "mistyped key": lambda: plant("p", "S3", "a + b", "a - b", packages="./calc"),
    "absolute path": lambda: plant("p", "S3", "a + b", "a - b", file="/calc/calc.go"),
    "dotdot path": lambda: plant("p", "S3", "a + b", "a - b", file="../calc.go"),
    "backslash path": lambda: plant("p", "S3", "a + b", "a - b", file="calc\\calc.go"),
    "old and old_file": lambda: plant("p", "S3", "a + b", "a - b", old_file="old.txt"),
    "null test": lambda: plant("p", "S3", "a + b", "a - b", test=None),
    "command and packages": lambda: plant("p", "S3", "a + b", "a - b", command=["true"], want="x"),
    "command without want": lambda: {**{k: v for k, v in plant("p", "S3", "a + b", "a - b").items()
                                        if k not in ("packages", "test")}, "command": ["true"]},
    "command with race": lambda: {**{k: v for k, v in plant("p", "S3", "a + b", "a - b").items()
                                     if k not in ("packages", "test")}, "command": ["true"], "want": "x",
                                  "race": True},
    "command with host": lambda: {**{k: v for k, v in plant("p", "S3", "a + b", "a - b").items()
                                     if k not in ("packages", "test")}, "command": ["true"], "want": "x",
                                  "host": "linux"},
    "command with test": lambda: {**{k: v for k, v in plant("p", "S3", "a + b", "a - b").items()
                                     if k != "packages"}, "command": ["true"], "want": "x"},
}


def case_s3(mod: ModuleType, ctx: Context) -> str | None:
    repo = ctx.repo()
    for label, make in S3_INPUTS.items():
        path = ctx.plants_file({"plants": [make()]})
        rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
        if rc != 2 or "plant 1" not in err:
            return f"{label}: exit {rc}, want 2 naming plant 1; stderr {first_line(err)!r}"
    path = ctx.plants_file({"plants": [plant("p", "S3", "a + b", "a - b"), plant("p", "S3", "a + b", "a - b")]})
    rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
    return expect(rc == 2 and "used twice" in err, f"duplicate name: exit {rc}, want 2 'used twice'", out, err)


def case_s3b(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p", "S3b", "a + b", "a - b", packages=["-run=X", "./calc"])]})
    rc, out, err = run_main(mod, ["--repo", str(ctx.repo()), str(path)])
    return expect(rc == 2 and "-run=X" in err, f"exit {rc}, want 2 naming -run=X", out, err)


def case_s4(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p", "S4", "a + b", "a - b")]})
    rc, out, err = run_main(mod, ["--repo", str(ctx.repo()), "--only", "nope", str(path)])
    return expect(rc == 2 and "no plant named 'nope'" in err, f"exit {rc}, want 2 'no plant named'", out, err)


def case_s5(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p", "S5", "a + b", "a - b")]})
    plain = ctx.scratch("plain")
    empty = ctx.scratch("empty")
    subprocess.run(["git", "init", "-q", str(empty)], check=True, capture_output=True)
    for label, repo in (("missing", plain / "absent"), ("plain directory", plain), ("no commit", empty)):
        rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
        if rc != 2 or "Traceback" in err or not err.strip():
            return f"{label}: exit {rc}, want 2 with a message and no traceback; stderr {first_line(err)!r}"
    return None


def case_s5b(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p", "S5b", "a + b", "a - b")]})
    rc, out, err = run_main(mod, ["--repo", str(ctx.repo() / "calc"), str(path)])
    return expect(rc == 2 and "not the top of its work tree" in err, f"exit {rc}, want 2 'not the top'", out, err)


def case_s6(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p", "S6", "package red", "package red // x", file="red/red.go",
                                             packages=["./red"], test="TestRed_0004")]})
    rc, out, err = run_main(mod, ["--repo", str(ctx.repo()), str(path)])
    return expect(rc == 2 and "baseline fails:" in err and "[S6] red before any plant" in err
                  and "FAIL p [S6]" not in out, f"exit {rc}, want 2 'baseline fails' and no plant run", out, err)


def case_s6c(mod: ModuleType, ctx: Context) -> str | None:
    repo = ctx.repo()
    path = ctx.plants_file({"plants": [plant("a", "S6c", "a + b", "a - b"),
                                       plant("b", "S6c", "a - b }", "a + b }"),
                                       plant("c", "S6c", "Add returns", "Add gives", timeout="200s")]})
    run_main(mod, ["--repo", str(repo), str(path)])
    every = [k[-1] for k in mod.LAST_REPORT.baselines] if mod.LAST_REPORT else None
    run_main(mod, ["--repo", str(repo), "--only", "c", str(path)])
    only = [k[-1] for k in mod.LAST_REPORT.baselines] if mod.LAST_REPORT else None
    return expect(every == ["300s", "200s"] and only == ["200s"],
                  f"baselines {every} and, with --only c, {only}; want ['300s', '200s'] and ['200s']")


def case_s18(mod: ModuleType, ctx: Context) -> str | None:
    repo = ctx.repo()
    before = (subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True).stdout,
              (repo / "calc" / "calc.go").read_bytes())
    path = ctx.plants_file({"plants": [plant("p", "S18", "a + b", "a - b")]})
    rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
    after = (subprocess.run(["git", "status", "--porcelain"], cwd=repo, capture_output=True).stdout,
             (repo / "calc" / "calc.go").read_bytes())
    return expect(rc in (0, 1) and before == after, f"exit {rc}; status or calc.go changed: {before != after}", out,
                  err)


def snapshot(cwd: Path) -> dict[str, object]:
    calc = cwd / "calc" / "calc.go"
    return {"untracked": (cwd / "notes" / "untracked.txt").is_file(), "ignored": (cwd / "secret.local").exists(),
            "deleted": (cwd / "deleted.txt").exists(), "data": (cwd / "gen" / "data.txt").is_file(),
            "calc": calc.read_text(encoding="utf-8") if calc.is_file() else ""}


def observed(mod: ModuleType, ctx: Context, argv: list[str]) -> tuple[int | None, str, str, list[dict]]:
    seen: list[dict] = []
    ctx.observer = lambda cwd: seen.append(snapshot(cwd))
    try:
        rc, out, err = run_main(mod, argv)
    finally:
        ctx.observer = None
    return rc, out, err, seen


def case_s19(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p", "S19", UNCOMMITTED, "// uncommitted marker, planted\n")]})
    rc, out, err, seen = observed(mod, ctx, ["--repo", str(ctx.repo()), str(path)])
    good = [s for s in seen if s["untracked"] and not s["ignored"] and not s["deleted"]
            and "uncommitted marker" in str(s["calc"])]
    return expect(rc == 1 and "anchor found" not in out and len(seen) == 2 and len(good) == 2,
                  f"exit {rc}; {len(good)} of {len(seen)} runs saw the working tree as decided", out, err)


def case_s19b(mod: ModuleType, ctx: Context) -> str | None:
    repo = ctx.repo()
    write = "import pathlib; pathlib.Path('gen/data.txt').write_text('x')"
    good = ctx.plants_file({"setup": [sys.executable, "-c", write],
                            "plants": [plant("p", "S19b", "package gen", "package gen // x", file="gen/gen.go",
                                             packages=["./gen"], test="TestData_0004")]})
    rc, out, err, seen = observed(mod, ctx, ["--repo", str(repo), str(good)])
    if rc != 1 or "FAIL p [S19b]" not in out or not seen or not all(s["data"] for s in seen):
        return f"with setup: exit {rc}, want 1 with the plant run and data.txt in every run; stderr {first_line(err)!r}"
    broken = ctx.plants_file({"setup": [sys.executable, "-c", "import sys; print('setup broke'); sys.exit(3)"],
                              "plants": [plant("p", "S19b", "a + b", "a - b")]})
    rc, out, err = run_main(mod, ["--repo", str(repo), str(broken)])
    return expect(rc == 2 and "setup failed: setup broke" in err, f"failing setup: exit {rc}, want 2", out, err)


def case_s20(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p1", "S20", "a + b", "a - b"), plant("p2", "S20", "a + b", "a - b")]})
    rc, out, err, seen = observed(mod, ctx, ["--repo", str(ctx.repo()), str(path)])
    planted = [s for s in seen if "return a - b }\n\n// Sub" in str(s["calc"])]
    return expect(rc in (0, 1) and "anchor found" not in out and len(planted) == 2,
                  f"exit {rc}; {len(planted)} runs saw the plant in their own clone, want 2", out, err)


def case_s21(mod: ModuleType, ctx: Context) -> str | None:
    repo = ctx.repo()
    path = ctx.plants_file({"plants": [plant("p", "S21", "a + b", "a - b")]})
    old = tempfile.tempdir
    try:
        tempfile.tempdir = str(ctx.scratch("tmp-keep"))
        rc, out, err = run_main(mod, ["--repo", str(repo), "--keep", str(path)])
        kept = re.search(r"^kept p: (.+)$", out, re.M)
        if rc not in (0, 1) or not kept or not Path(kept.group(1)).is_dir():
            return f"--keep: exit {rc}, the kept clone {'missing' if kept else 'not printed'}"
        tempfile.tempdir = str(ctx.scratch("tmp-drop"))
        rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
        left = list(Path(tempfile.tempdir).iterdir())
        return expect(rc in (0, 1) and not left, f"without --keep: exit {rc}, {len(left)} entries left", out, err)
    finally:
        tempfile.tempdir = old


def case_s24(mod: ModuleType, ctx: Context) -> str | None:
    loose = ctx.scratch("loose") / "plant.py"
    shutil.copy2(mod.__file__, loose)
    repo = ctx.scratch("versioned") / "gs"
    (repo / "scripts").mkdir(parents=True)
    shutil.copy2(mod.__file__, repo / "scripts" / "plant.py")
    subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", str(repo)], check=True, capture_output=True)
    fixture_git(repo, "add", "-A")
    fixture_git(repo, "commit", "-q", "-m", "versioned")
    head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True,
                          text=True).stdout.strip()
    lines = []
    for script in (loose, repo / "scripts" / "plant.py"):
        proc = subprocess.run([sys.executable, str(script), "absent.json"], cwd=ctx.scratch("cwd"),
                              capture_output=True, text=True)
        lines.append((proc.returncode, first_line(proc.stdout)))
    want = [(2, "plant.py: go-shared unversioned"), (2, f"plant.py: go-shared {head}")]
    return expect(len(head) >= 4 and [(rc, ln[:len(w)]) for (rc, ln), (_, w) in zip(lines, want)] == want,
                  f"first lines {lines}, want {want}")


def case_s35(mod: ModuleType, ctx: Context) -> str | None:
    path = ctx.plants_file({"plants": [plant("p1", "S35", "a + b", "a - b"), plant("p2", "S35", "a + b", "a - b")]})
    real = mod.make_plant_clone
    calls = []

    def failing(base: Path, dest: Path) -> None:
        calls.append(dest)
        if len(calls) == 1:
            raise subprocess.CalledProcessError(128, ["git", "clone"], b"", b"fatal: planted clone failure\n")
        real(base, dest)

    mod.make_plant_clone = failing
    try:
        rc, out, err = run_main(mod, ["--repo", str(ctx.repo()), str(path)])
    finally:
        mod.make_plant_clone = real
    return expect(rc == 1 and "FAIL p1 [S35]: cannot make the plant's clone: fatal: planted clone failure" in out
                  and judged(out, "p2 [S35]"), f"exit {rc}", out, err)


def case_s36(mod: ModuleType, ctx: Context) -> str | None:
    root = ctx.scratch("readonly") / "t"
    (root / "ro").mkdir(parents=True)
    write_text(root / "ro" / "f.txt", "x")
    os.chmod(root / "ro" / "f.txt", stat.S_IRUSR)
    os.chmod(root / "ro", stat.S_IRUSR | stat.S_IXUSR)
    try:
        mod.remove_tree(root)
    except OSError as exc:
        os.chmod(root / "ro", stat.S_IRWXU)
        return f"remove_tree raised {exc.__class__.__name__}"
    return expect(not root.exists(), "the tree is still there")


def case_s36b(mod: ModuleType, ctx: Context) -> str | None:
    """Windows only: a file held open blocks its deletion until it is closed (0004-MADR C3)."""
    root = ctx.scratch("held") / "t"
    root.mkdir(parents=True)
    write_text(root / "held.txt", "x")
    handle = open(root / "held.txt", encoding="utf-8")
    timer = threading.Timer(0.6, handle.close)
    timer.start()
    try:
        mod.remove_tree(root)
    except OSError as exc:
        return f"remove_tree raised {exc.__class__.__name__} while a file was held for 0.6 s"
    finally:
        timer.join()
        handle.close()
    return expect(not root.exists(), "the tree is still there")



def case_s37(mod: ModuleType, ctx: Context) -> str | None:
    """A clone that cannot be removed is a FAIL line, the base a stderr line and exit 2; never a traceback."""
    path = ctx.plants_file({"plants": [plant("p1", "S37", "a + b", "a - b"), plant("p2", "S37", "a + b", "a - b")]})
    repo = ctx.repo()
    real, old_tmp = mod.remove_tree, tempfile.tempdir

    def failing(target: Path) -> None:
        raise OSError(f"planted removal failure for {Path(target).name}")

    mod.remove_tree = failing
    tempfile.tempdir = str(ctx.scratch("tmp-s37"))
    try:
        rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
    finally:
        mod.remove_tree = real
        tempfile.tempdir = old_tmp
    return expect(rc == 2 and "FAIL p1 [S37]: cannot remove " in out and "FAIL p2 [S37]: cannot remove " in out
                  and "cannot remove the base " in err and "Traceback" not in err, f"exit {rc}", out, err)


def case_s38(mod: ModuleType, ctx: Context) -> str | None:
    """POSIX: a mode-000 directory is re-raised as OSError, not retried into a TypeError."""
    root = ctx.scratch("mode000") / "t"
    (root / "locked").mkdir(parents=True)
    write_text(root / "locked" / "f.txt", "x")
    os.chmod(root / "locked", 0)
    try:
        mod.remove_tree(root)
        outcome = "remove_tree returned without an error"
    except OSError:
        outcome = None
    except Exception as exc:
        outcome = f"remove_tree raised {exc.__class__.__name__}: {first_line(str(exc))}"
    finally:
        if (root / "locked").exists():
            os.chmod(root / "locked", stat.S_IRWXU)
    return outcome


def case_s39(mod: ModuleType, ctx: Context) -> str | None:
    """git missing from PATH is exit 2 with a message, not a traceback."""
    repo = ctx.repo()
    path = ctx.plants_file({"plants": [plant("p", "S39", "a + b", "a - b")]})
    empty = ctx.scratch("nopath")
    saved = os.environ.get("PATH")
    os.environ["PATH"] = str(empty)
    try:
        rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
    finally:
        if saved is None:
            os.environ.pop("PATH", None)
        else:
            os.environ["PATH"] = saved
    return expect(rc == 2 and "cannot run git" in err and "Traceback" not in err, f"exit {rc}", out, err)


def case_s40(mod: ModuleType, ctx: Context) -> str | None:
    """POSIX: an edit target or a dir that resolves outside the clone is refused; nothing outside is written."""
    repo = ctx.repo()
    outside = ctx.scratch("outside")
    target = outside / "target.txt"
    write_text(target, "outside, untouched\n")
    os.symlink(target, repo / "escape.txt")
    os.symlink(outside, repo / "linkdir")
    fixture_git(repo, "add", "escape.txt", "linkdir")  # staged, so S19's plant (untracked files dropped) leaves them
    edit = ctx.plants_file({"plants": [plant("p", "S40", "outside", "inside", file="escape.txt")]})
    rc, out, err = run_main(mod, ["--repo", str(repo), str(edit)])
    if rc != 1 or "FAIL p [S40]: escape.txt resolves outside the clone" not in out:
        return f"edit through a symlink: exit {rc}; stdout {first_line(out)!r}; stderr {first_line(err)!r}"
    if target.read_text(encoding="utf-8") != "outside, untouched\n":
        return "the file outside the repository was written"
    moved = ctx.plants_file({"plants": [plant("q", "S40", "a + b", "a - b", dir="linkdir")]})
    rc, out, err = run_main(mod, ["--repo", str(repo), str(moved)])
    return expect(rc == 2 and "linkdir resolves outside" in err, f"dir through a symlink: exit {rc}", out, err)


AUTOCRLF_TRUE = "[core]\n\tautocrlf = true\n"


def case_s41(mod: ModuleType, ctx: Context) -> str | None:
    """git forced to core.autocrlf=true: an anchor holding a newline is still found once.

    The setting comes from a temporary file named by GIT_CONFIG_GLOBAL, which also keeps the host's own global
    configuration out of the run; git 2.56.0.windows.1 ignores GIT_CONFIG_COUNT for a clone's checkout
    (0004-MADR D4)."""
    repo = ctx.repo()
    path = ctx.plants_file({"plants": [plant("p", "S41", UNCOMMITTED, "// uncommitted marker, planted\n")]})
    config = ctx.scratch("autocrlf") / "global.gitconfig"
    write_text(config, AUTOCRLF_TRUE)
    saved = os.environ.get("GIT_CONFIG_GLOBAL")
    os.environ["GIT_CONFIG_GLOBAL"] = str(config)
    try:
        rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
    finally:
        if saved is None:
            os.environ.pop("GIT_CONFIG_GLOBAL", None)
        else:
            os.environ["GIT_CONFIG_GLOBAL"] = saved
        config.unlink(missing_ok=True)
    return expect(rc == 1 and "anchor found" not in out and judged(out, "p [S41]"), f"exit {rc}", out, err)


def case_s42(mod: ModuleType, ctx: Context) -> str | None:
    """POSIX: when the root cannot be removed, its parent's mode is left alone and the error is raised."""
    parent = ctx.scratch("ro-parent")
    root = parent / "t"
    root.mkdir()
    write_text(root / "f.txt", "x")
    os.chmod(parent, stat.S_IRUSR | stat.S_IXUSR)
    raised = None
    try:
        try:
            mod.remove_tree(root)
        except OSError as exc:
            raised = exc
        mode = stat.S_IMODE(os.stat(parent).st_mode)
    finally:
        os.chmod(str(parent), stat.S_IRWXU)
    return expect(mode == stat.S_IRUSR | stat.S_IXUSR and raised is not None,
                  f"the parent's mode became {oct(mode)}; raised {raised!r}")


def case_s43(mod: ModuleType, ctx: Context) -> str | None:
    """A force-added file that matches .gitignore reaches the base and every clone."""
    repo = ctx.repo()
    write_text(repo / "gen" / "data.txt", "x")
    fixture_git(repo, "add", "-f", "gen/data.txt")
    path = ctx.plants_file({"plants": [plant("p", "S43", "package gen", "package gen // x", file="gen/gen.go",
                                             packages=["./gen"], test="TestData_0004")]})
    rc, out, err, seen = observed(mod, ctx, ["--repo", str(repo), str(path)])
    return expect(rc == 1 and judged(out, "p [S43]") and len(seen) == 2 and all(s["data"] for s in seen),
                  f"exit {rc}; data.txt in {sum(bool(s['data']) for s in seen)} of {len(seen)} runs", out, err)


def alive(pid: int) -> bool:
    if os.name == "nt":
        proc = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True,
                              encoding="utf-8", errors="replace")
        return str(pid) in proc.stdout
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def case_s44(mod: ModuleType, ctx: Context) -> str | None:
    """setup past --setup-timeout: its process tree is killed, a FAIL line, exit 1, no plant run."""
    repo = ctx.repo()
    pidfile = ctx.scratch("setup-pid") / "pid.txt"
    code = ("import subprocess, sys, time; "
            "child = subprocess.Popen([sys.executable, '-c', 'import time; time.sleep(30)']); "
            f"open({str(pidfile)!r}, 'w').write(str(child.pid)); time.sleep(30)")
    path = ctx.plants_file({"setup": [sys.executable, "-c", code], "plants": [plant("p", "S44", "a + b", "a - b")]})
    started = time.monotonic()
    rc, out, err = run_main(mod, ["--repo", str(repo), "--setup-timeout", "1", str(path)])
    took = time.monotonic() - started
    if rc != 1 or "FAIL setup: timed out after 1 s" not in out or "FAIL p [S44]" in out or took > 20:
        return f"exit {rc} after {took:.1f} s; stdout {first_line(out)!r}; stderr {first_line(err)!r}"
    if not pidfile.is_file():
        return "setup was killed before it recorded its child"
    pid = int(pidfile.read_text(encoding="utf-8"))
    deadline = time.monotonic() + 3
    while alive(pid) and time.monotonic() < deadline:
        time.sleep(0.1)
    if alive(pid):
        if os.name == "nt":
            subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
        else:
            os.kill(pid, 9)
        return f"setup's child {pid} survived the timeout"
    return None


def case_s45(mod: ModuleType, ctx: Context) -> str | None:
    """--full or --budget without --self-test is a usage error."""
    repo = ctx.repo()
    path = ctx.plants_file({"plants": [plant("p", "S45", "a + b", "a - b")]})
    for flags in (["--full"], ["--budget", "5"]):
        rc, out, err = run_main(mod, [*flags, "--repo", str(repo), str(path)])
        if rc != 2 or "go with --self-test" not in err:
            return f"{flags[0]}: exit {rc}, want 2 'go with --self-test'; stderr {first_line(err)!r}"
    return None


def case_s46(mod: ModuleType, ctx: Context) -> str | None:
    """Paths git prints are decoded with os.fsdecode: no traceback, and no false 'not the top' refusal."""
    decode = getattr(mod, "decode_git_path", None)
    if decode is None:
        return "no decode_git_path: paths git prints are decoded with the locale's encoding"
    got = decode(b"/x/caf\xc3\xa9\n")
    if got != "/x/café":
        return f"decode_git_path(b'/x/caf\\xc3\\xa9\\n') = {got!r}, want '/x/café'"
    if os.name != "nt" and decode(b"/x/r\xff\n") != os.fsdecode(b"/x/r\xff"):
        return "decode_git_path does not round-trip a non-UTF-8 name"
    accented = ctx.scratch("accent") / "café"
    shutil.copytree(ctx.template, accented, symlinks=True)
    path = ctx.plants_file({"plants": [plant("p", "S46", "a + b", "a - b")]})
    rc, out, err = run_main(mod, ["--repo", str(accented), str(path)])
    if rc not in (0, 1) or "not the top" in err or "Traceback" in err:
        return f"a --repo named café: exit {rc}; stderr {first_line(err)!r}"
    if os.name != "nt":
        raw = os.fsencode(ctx.scratch("bytes")) + b"/r\xff"
        try:
            os.mkdir(raw)
        except OSError:
            return None  # this file system refuses a name that is not UTF-8 (APFS does)
        os.rmdir(raw)
        # The fixture with its commits, so the base builds and the run reaches the plant (0004-MADR E3).
        shutil.copytree(ctx.template, os.fsdecode(raw), symlinks=True)
        rc, out, err = run_main(mod, ["--repo", os.fsdecode(raw), str(path)])
        if rc not in (0, 1) or not judged(out, "p [S46]") or "Traceback" in err:
            return f"a non-UTF-8 --repo: exit {rc}; stdout {first_line(out)!r}; stderr {first_line(err)!r}"
    return None


def case_s47(mod: ModuleType, ctx: Context) -> str | None:
    """POSIX: a symlink loop, final or intermediate, is refused with one line on every supported Python."""
    repo = ctx.repo()
    os.symlink("loop", repo / "loop")
    os.symlink("loopdir", repo / "loopdir")
    fixture_git(repo, "add", "loop", "loopdir")
    path = ctx.plants_file({"plants": [plant("p", "S47", "x", "y", file="loop"),
                                       plant("q", "S47", "x", "y", file="loopdir/x.go")]})
    rc, out, err = run_main(mod, ["--repo", str(repo), str(path)])
    tail = "resolves outside the clone (or through a symlink loop)"
    return expect(rc == 1 and f"FAIL p [S47]: loop {tail}" in out and f"FAIL q [S47]: loopdir/x.go {tail}" in out
                  and "Traceback" not in err, f"exit {rc}", out, err)


class Stubborn:
    """A stand-in process that will not die: kill does nothing, and wait always times out."""

    pid = 2147483647

    def kill(self) -> None:
        pass

    def wait(self, timeout: float | None = None) -> int:
        raise subprocess.TimeoutExpired("stubborn", timeout or 0)


def case_s48(mod: ModuleType, ctx: Context) -> str | None:
    """setup's group kill fails: the fallback ends it; a process that will not die is reported, not waited on."""
    repo = ctx.repo()
    pidfile = ctx.scratch("s48-pid") / "pid.txt"
    code = f"import os, time; open({str(pidfile)!r}, 'w').write(str(os.getpid())); time.sleep(30)"
    path = ctx.plants_file({"setup": [sys.executable, "-c", code], "plants": [plant("p", "S48", "a + b", "a - b")]})
    if os.name == "nt":
        if not hasattr(mod, "TASKKILL"):
            return "no TASKKILL: the group kill cannot be made to fail"
        saved_kill = mod.TASKKILL
        mod.TASKKILL = ["taskkill-missing-0004"]
    else:
        saved_kill = os.killpg

        def refuse(*_: object) -> None:
            raise PermissionError("planted: killpg refused")

        os.killpg = refuse
    started = time.monotonic()
    try:
        rc, out, err = run_main(mod, ["--repo", str(repo), "--setup-timeout", "1", str(path)])
    finally:
        if os.name == "nt":
            mod.TASKKILL = saved_kill
        else:
            os.killpg = saved_kill
    took = time.monotonic() - started
    if (rc != 1 or "FAIL setup: timed out after 1 s" not in out or "could not be killed" in out or "Traceback" in err
            or took > 15):
        recorded_process_gone(pidfile)
        return f"the group kill failing: exit {rc} after {took:.1f} s; stdout {first_line(out)!r}; stderr {first_line(err)!r}"
    survivor = recorded_process_gone(pidfile)
    if survivor:
        return f"the group kill failing: {survivor}"
    if not hasattr(mod, "KILL_WAIT"):
        return "no KILL_WAIT: the wait after a kill has no bound"
    saved_wait = mod.KILL_WAIT
    mod.KILL_WAIT = 0.1
    try:
        result = mod.kill_tree(Stubborn())
    finally:
        mod.KILL_WAIT = saved_wait
    if result is not False:
        return f"kill_tree on a process that will not die returned {result!r}, want False"
    pidfile.unlink(missing_ok=True)
    real = mod.kill_tree

    def ends_but_reports_failure(proc: subprocess.Popen) -> bool:
        # The process is ended here, so no live process holds the base open while it is removed: on Windows that
        # makes removal fail, and S37's plant would then reach this case. The tool is told it survived.
        proc.kill()
        proc.wait()
        return False

    mod.kill_tree = ends_but_reports_failure
    try:
        rc, out, err = run_main(mod, ["--repo", str(repo), "--setup-timeout", "1", str(path)])
    finally:
        mod.kill_tree = real
        if pidfile.is_file():
            pid = int(pidfile.read_text(encoding="utf-8"))
            if os.name == "nt":
                subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
            else:
                with contextlib.suppress(ProcessLookupError):
                    os.kill(pid, 9)
    return expect(rc == 1 and "could not be killed (process " in out, f"a process that will not die: exit {rc}",
                  out, err)


S49_CHILD = "PLANT_SELFTEST_S49_CHILD"


def case_s49(mod: ModuleType, ctx: Context) -> str | None:
    """--self-test takes only --full and --budget; every other flag is a usage error and no self-test starts."""
    if os.environ.get(S49_CHILD):
        return None  # inside a child S49 started: spawning again would nest self-tests outside its group
    cwd = ctx.scratch("s49")
    tmp = ctx.scratch("s49-tmp")  # a child's scratch stays under the self-test's root (0004-MADR F1)
    env = {**os.environ, "TMPDIR": str(tmp), "TEMP": str(tmp), "TMP": str(tmp), S49_CHILD: "1"}
    group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
             else {"start_new_session": True})
    for flags in (["absent.json"], ["--repo", "."], ["--only", "S45"], ["--keep"], ["--setup-timeout", "5"],
                  ["--run-on-host", "x"]):
        child = subprocess.Popen([sys.executable, str(mod.__file__), "--self-test", *flags], cwd=cwd, env=env,
                                 stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                                 encoding="utf-8", errors="replace", **group)
        try:
            _, err = child.communicate(timeout=20)
        except subprocess.TimeoutExpired:
            if os.name == "nt":
                subprocess.run(["taskkill", "/T", "/F", "/PID", str(child.pid)], capture_output=True)
            else:
                with contextlib.suppress(ProcessLookupError):
                    os.killpg(child.pid, signal.SIGKILL)
            child.communicate()
            return f"--self-test {' '.join(flags)}: a self-test started"
        if child.returncode != 2 or "takes only --full and --budget" not in err:
            return f"--self-test {' '.join(flags)}: exit {child.returncode}; stderr {first_line(err)!r}"
    return None


def recorded_process_gone(pidfile: Path) -> str | None:
    """None when the process setup recorded is gone within 3 s; else why, after killing the survivor."""
    if not pidfile.is_file():
        return "setup did not record its process"
    pid = int(pidfile.read_text(encoding="utf-8"))
    deadline = time.monotonic() + 3
    while alive(pid) and time.monotonic() < deadline:
        time.sleep(0.1)
    if not alive(pid):
        return None
    if os.name == "nt":
        subprocess.run(["taskkill", "/F", "/PID", str(pid)], capture_output=True)
    else:
        with contextlib.suppress(ProcessLookupError):
            os.kill(pid, 9)
    return f"setup's process {pid} survived the timeout"


LATIN1_NAMES = ("en_US.ISO8859-1", "en_US.iso88591", "en_US.ISO-8859-1", "C.ISO8859-1")
S50_PROBE = """import importlib.util, os, sys
repo = os.fsdecode(open(sys.argv[1], "rb").read())
spec = importlib.util.spec_from_file_location("plant_s50", os.path.join(repo, "scripts", "plant.py"))
mod = importlib.util.module_from_spec(spec)
sys.modules["plant_s50"] = mod
spec.loader.exec_module(mod)
mod.decode_git_path = lambda raw: os.fsdecode(raw).rstrip("\\r\\n")
print(mod.revision())
"""


def latin1_locale() -> str | None:
    """A Latin-1 locale this host lists in `locale -a`, or None (0004-MADR F3)."""
    try:
        listed = subprocess.run(["locale", "-a"], capture_output=True, text=True, encoding="utf-8",
                                errors="replace", check=False).stdout.split()
    except OSError:
        return None
    return next((name for name in LATIN1_NAMES if name in listed), None)


S50_NONE = "no live sub-check on this host"


def s50_probes(ctx: Context) -> dict[str, object]:
    """What S50's sub-checks need from this host: the family, a Latin-1 locale, a non-UTF-8 name, the code page."""
    if os.name == "nt":
        legacy = {**os.environ, "PYTHONUTF8": "0"}
        code_page = subprocess.run([sys.executable, "-c", "import locale; print(locale.getpreferredencoding(False))"],
                                   capture_output=True, text=True, env=legacy).stdout.strip().lower()
        return {"family": "windows", "latin1": None, "non_utf8": False, "code_page": code_page}
    raw = os.fsencode(ctx.scratch("rev-probe")) + b"/gs-r\xff"
    try:
        os.mkdir(raw)
        os.rmdir(raw)
        non_utf8 = True
    except OSError:
        non_utf8 = False  # this file system refuses a name that is not UTF-8 (APFS does)
    return {"family": "posix", "latin1": latin1_locale(), "non_utf8": non_utf8, "code_page": None}


def case_s50(mod: ModuleType, ctx: Context, probes: dict[str, object] | None = None,
             notes: set[str] | None = None) -> str | None:
    """revision() decodes the top-level git prints as the file system does, never by the locale (0004-MADR F3).

    A probe at an ASCII path reads the repository's path as bytes from a file, gives the script copy a correct
    decode_git_path (S46 tests the helper) and prints revision() (S24 tests the printed line)."""
    probes = s50_probes(ctx) if probes is None else probes
    notes = ctx.notes if notes is None else notes
    runs: list[tuple[bytes, dict[str, str]]] = []
    accented = os.fsencode(ctx.scratch("rev-accent")) + "/gs-caf\u00e9".encode("utf-8")
    if probes["family"] == "windows":
        code_page = str(probes["code_page"] or "")
        if code_page and code_page.replace("-", "") not in ("utf8", "cp65001"):
            runs.append((accented, {**os.environ, "PYTHONUTF8": "0"}))  # the code page, not UTF-8 mode
        else:
            notes.add(f"skip case S50 (code page): the system code page is {code_page or 'unknown'}")
    else:
        if probes["latin1"]:
            latin1 = str(probes["latin1"])
            runs.append((accented, {**os.environ, "LC_ALL": latin1, "LANG": latin1, "PYTHONUTF8": "0"}))
        else:
            notes.add("skip case S50 (Latin-1 locale): `locale -a` lists none on this host")
        if probes["non_utf8"]:
            runs.append((os.fsencode(ctx.scratch("rev-bytes")) + b"/gs-r\xff", dict(os.environ)))
        else:
            notes.add("skip case S50 (non-UTF-8 name): this file system refuses one")
    if not runs:
        return Skip(S50_NONE)
    probe = ctx.scratch("s50-probe") / "probe.py"
    write_text(probe, S50_PROBE)
    for raw, env in runs:
        repo = os.fsdecode(raw)
        os.makedirs(os.path.join(repo, "scripts"))
        shutil.copy2(mod.__file__, os.path.join(repo, "scripts", "plant.py"))
        subprocess.run(["git", "-c", "init.defaultBranch=main", "init", "-q", repo], check=True, capture_output=True)
        fixture_git(Path(repo), "add", "-A")
        fixture_git(Path(repo), "commit", "-q", "-m", "versioned")
        head = subprocess.run(["git", "rev-parse", "--short", "HEAD"], cwd=repo, capture_output=True,
                              text=True).stdout.strip()
        pathfile = probe.parent / f"path-{len(os.listdir(probe.parent))}.bin"
        pathfile.write_bytes(raw)
        proc = subprocess.run([sys.executable, str(probe), str(pathfile)], cwd=probe.parent, capture_output=True,
                              env=env)
        line = first_line(proc.stdout)
        if not head or line != head:
            return f"{repo!r}: revision() gave {line!r}, want {head!r}; stderr {first_line(proc.stderr)!r}"
    return None

def case_s51(mod: ModuleType, ctx: Context) -> str | None:
    """POSIX: a --repo that is a symlink loop is one ToolError line on every supported Python."""
    loop = ctx.scratch("s51") / "loop"
    os.symlink("loop", loop)
    path = ctx.plants_file({"plants": [plant("p", "S51", "a + b", "a - b")]})
    rc, out, err = run_main(mod, ["--repo", str(loop), str(path)])
    return expect(rc == 2 and "--repo cannot be resolved (a symlink loop?)" in err and "Traceback" not in err,
                  f"exit {rc}", out, err)


def case_s52(mod: ModuleType, ctx: Context) -> str | None:
    """A component that is a file, not a directory: 'cannot read', as S7 decides, not 'resolves outside'."""
    clone = ctx.scratch("s52") / "c"
    write_text(clone / "calc" / "calc.go", "package calc\n")
    p = mod.Plant("p", "S52", [mod.Edit("calc/calc.go/x.go", "a", "b")], ["./calc"], None, ["TestAdd_0004"])
    got = mod.apply(clone, p)
    return expect(bool(got) and got.startswith("cannot read calc/calc.go/x.go"), f"apply gave {got!r}")


def case_s53(mod: ModuleType, ctx: Context) -> str | None:
    """POSIX: a file under a directory without permission: 'cannot read', not 'resolves outside'."""
    clone = ctx.scratch("s53") / "c"
    write_text(clone / "locked" / "f.go", "package locked\n")
    os.chmod(clone / "locked", 0)
    try:
        p = mod.Plant("p", "S53", [mod.Edit("locked/f.go", "package", "pkg")], ["./locked"], None, ["TestX"])
        got = mod.apply(clone, p)
    finally:
        os.chmod(clone / "locked", stat.S_IRWXU)
    return expect(bool(got) and got.startswith("cannot read locked/f.go") and "PermissionError" in got,
                  f"apply gave {got!r}")

def judged(out: str, tag: str) -> bool:
    """Whether the plant tagged tag ran and was judged: a CAUGHT or FAIL line for it that is not an anchor, clone or
    read failure (P1a's interim "not judged" line no longer counts; 0004-PLAN, "P1b before its cases")."""
    refusals = ("anchor found", "cannot make the plant's clone", "cannot read", "not judged", "resolves outside",
                "cannot remove")
    return any(line.startswith((f"CAUGHT {tag}: ", f"FAIL {tag}: ")) and not any(r in line for r in refusals)
               for line in out.splitlines())


PLAIN = {"file": "plain/plain.go", "packages": ["./plain"]}
TAGGED = {"file": "tagged/tagged.go", "packages": ["./tagged"]}
REORDER = ("{\"announce\", \"update\"}", "{\"update\", \"announce\"}")


def run_spec(mod: ModuleType, ctx: Context, spec: dict, *flags: str) -> tuple[int | None, str, str]:
    """Run main on a fresh copy of the fixture with spec as its plants file."""
    return run_main(mod, ["--repo", str(ctx.repo()), *flags, str(ctx.plants_file(spec))])


def has(out: str, *parts: str) -> bool:
    """Whether one line of out holds every part."""
    return any(all(p in line for p in parts) for line in out.splitlines())


def case_s7(mod: ModuleType, ctx: Context) -> str | None:
    """An anchor found 0 or 2+ times, or a file that is absent: one FAIL line each, and the next plant runs."""
    spec = {"plants": [plant("p0", "S7", "no such text", "x", test="TestAdd_0004", **PLAIN),
                       plant("p1", "S7", "return a ", "return b ", test="TestAdd_0004", **PLAIN),
                       {**plant("p2", "S7", "a", "b", test="TestAdd_0004", **PLAIN), "file": "plain/none.go"}]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p0 [S7]: anchor found 0 times in plain/plain.go, want exactly 1")
                  and has(out, "FAIL p1 [S7]: anchor found 3 times in plain/plain.go")
                  and has(out, "FAIL p2 [S7]: cannot read plain/none.go"), f"exit {rc}", out, err)


def case_s8(mod: ModuleType, ctx: Context) -> str | None:
    """A plant no test sees: FAIL nothing failed."""
    spec = {"plants": [plant("p", "S8", "// Add returns a plus b.", "// Add returns the sum.", test="TestAdd_0004",
                             **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S8]: nothing failed"), f"exit {rc}", out, err)


def case_s9(mod: ModuleType, ctx: Context) -> str | None:
    """The own test fails, untagged, require_tags false: CAUGHT with the failure line."""
    spec = {"plants": [plant("p", "S9", "return a + b", "return a * b", test="TestAdd_0004", **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [S9]: plain_test.go:", "Add(2, 3) = 6, want 5"), f"exit {rc}", out,
                  err)


def case_s10(mod: ModuleType, ctx: Context) -> str | None:
    """An untagged failure in another test: not the row's."""
    spec = {"plants": [plant("p", "S10", "return a - b", "return a + b", test="TestAdd_0004", **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S10]: a failure is not the row's:", "TestSub_0004"), f"exit {rc}",
                  out, err)


def case_s11(mod: ModuleType, ctx: Context) -> str | None:
    """A failure tagged with another row: FAIL names another row."""
    spec = {"plants": [plant("p", "R1", *REORDER, test="TestAdd_0004", **TAGGED)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [R1]: a failure names another row, [R57]"), f"exit {rc}", out, err)


def case_s12(mod: ModuleType, ctx: Context) -> str | None:
    """require_tags and an untagged failure, even in the own test: FAIL names no row."""
    spec = {"require_tags": True,
            "plants": [plant("p", "S12", "return a + b", "return a * b", test="TestAdd_0004", **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S12]: a failure names no row:", "Add(2, 3) = 6"), f"exit {rc}", out,
                  err)


def case_s13(mod: ModuleType, ctx: Context) -> str | None:
    """test null, require_tags, every failure tagged with the row: CAUGHT."""
    spec = {"require_tags": True, "plants": [plant("p", "R57", *REORDER, test=None, **TAGGED)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [R57]:", "[R57] the first frame"), f"exit {rc}", out, err)


def case_s14(mod: ModuleType, ctx: Context) -> str | None:
    """Every failure tagged with the row, but the own test not among them: FAIL."""
    spec = {"require_tags": True, "plants": [plant("p", "R57", *REORDER, test="TestMode_0004", **TAGGED)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [R57]: its own test TestMode_0004 is not among the failures"),
                  f"exit {rc}", out, err)


def case_s15(mod: ModuleType, ctx: Context) -> str | None:
    """A build error: a package failure outside any test, never the row's."""
    spec = {"plants": [plant("p", "S15", "return a + b", "return a +", test="TestAdd_0004", **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S15]: package", "plantfixture/plain", "failed outside any test"),
                  f"exit {rc}", out, err)


def case_s15b(mod: ModuleType, ctx: Context) -> str | None:
    """The own test fails while another package's build breaks: the package failure decides, FAIL."""
    spec = {"plants": [{"name": "p", "row": "S9", "packages": ["./calc", "./other"], "test": "TestAdd_0004",
                        "edits": [{"file": "calc/calc.go", "old": "a + b", "new": "a * b"},
                                  {"file": "other/other.go", "old": "return 2", "new": "return"}]}]}
    rc, out, err = run_spec(mod, ctx, spec)
    want = "FAIL p [S9]: package example.com/plantfixture/other failed outside any test"
    return expect(rc == 1 and want in out.splitlines(), f"exit {rc}", out, err)


def case_s16(mod: ModuleType, ctx: Context) -> str | None:
    """The own test panics, printing no file.go:N: line: its failure, CAUGHT."""
    spec = {"plants": [plant("p", "S16", "return a / b", "return a / (b - b)", test="TestDiv_0004", **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [S16]: panic: runtime error: integer divide by zero"),
                  f"exit {rc}", out, err)


def case_s16b(mod: ModuleType, ctx: Context) -> str | None:
    """require_tags: an untagged t.Logf line in a tagged test is a failure that names no row."""
    spec = {"require_tags": True,
            "plants": [plant("p", "R4", "return \"calm\"", "return \"wild\"", test="TestMode_0004", **TAGGED)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [R4]: a failure names no row:", "mode is wild"), f"exit {rc}", out,
                  err)


def case_s16c(mod: ModuleType, ctx: Context) -> str | None:
    """The own test outlives its timeout: the test named under running tests: fails; CAUGHT."""
    spec = {"plants": [plant("p", "S16c", "return 0", "return 30", file="slow/slow.go", packages=["./slow"],
                             test="TestHang_0004", timeout="2s")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [S16c]: panic: test timed out after 2s"), f"exit {rc}", out,
                  err)


def case_s16d(mod: ModuleType, ctx: Context) -> str | None:
    """Two tests time out together, one not the own test: FAIL, a failure is not the row's."""
    spec = {"plants": [plant("p", "S16d", "return 0", "return 30", file="slowpair/slowpair.go",
                             packages=["./slowpair"], test="TestPairA_0004", timeout="2s")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S16d]: a failure is not the row's:",
                                  "TestPairB_0004: panic: test timed out"), f"exit {rc}", out, err)


def case_s17(mod: ModuleType, ctx: Context) -> str | None:
    """want absent from the own test's failures: FAIL."""
    spec = {"plants": [plant("p", "S9", "a + b", "a * b", want="no such text")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S9]: want 'no such text' not in the failures"), f"exit {rc}", out,
                  err)


def case_s17b(mod: ModuleType, ctx: Context) -> str | None:
    """want with test null is searched in the row's failures; with a list, in any listed test's failures."""
    null = {"require_tags": True, "plants": [plant("p", "R57", *REORDER, test=None,
                                                   want="the first frame is not the announcement", **TAGGED)]}
    rc, out, err = run_spec(mod, ctx, null)
    if rc not in (0, 1) or not has(out, "CAUGHT p [R57]:"):
        return f"test null: exit {rc}; stdout {first_line(out)!r}"
    listed = {"plants": [plant("q", "S10", "a - b", "a + b", test=["TestAdd_0004", "TestSub_0004"],
                               want="Sub(5, 3) = 8")]}
    rc, out, err = run_spec(mod, ctx, listed)
    return expect(rc in (0, 1) and has(out, "CAUGHT q [S10]:", "Sub(5, 3) = 8"), f"a list: exit {rc}", out, err)


def case_s22(mod: ModuleType, ctx: Context) -> str | None:
    """A caught and an uncaught plant: both lines, in order, the summary, exit 1."""
    spec = {"plants": [plant("p1", "S9", "a + b", "a * b"),
                       plant("p2", "S22", "no such text", "x", test="TestAdd_0004", **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, spec)
    lines = [ln for ln in out.splitlines() if ln.startswith(("CAUGHT ", "FAIL "))]
    return expect(rc == 1 and len(lines) == 2 and lines[0].startswith("CAUGHT p1 [S9]:")
                  and lines[1].startswith("FAIL p2 [S22]: anchor found 0 times")
                  and has(out, "plants: 2 run, 1 caught, 1 not caught"),
                  f"exit {rc}; lines {lines}", out, err)


def case_s23(mod: ModuleType, ctx: Context) -> str | None:
    """Every plant caught: exit 0."""
    spec = {"plants": [plant("p", "S9", "a + b", "a * b")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 0 and has(out, "plants: 1 run, 1 caught, 0 not caught"), f"exit {rc}", out, err)


def case_s25(mod: ModuleType, ctx: Context) -> str | None:
    """--self-test with go and git missing from PATH: exit 2, one FAIL line, no traceback."""
    env = {**os.environ, "PATH": str(ctx.scratch("nopath25"))}
    env.pop(S49_CHILD, None)
    try:
        proc = subprocess.run([sys.executable, str(mod.__file__), "--self-test"], cwd=ctx.scratch("s25"), env=env,
                              capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "--self-test without go and git did not stop within 60 s"
    return expect(proc.returncode == 2 and "FAIL self-test: go and git must be on PATH" in proc.stdout
                  and "Traceback" not in proc.stderr, f"exit {proc.returncode}", proc.stdout, proc.stderr)


def case_s34(mod: ModuleType, ctx: Context) -> str | None:
    """edits: two anchors in one file applied and judged once; a missing second anchor; edits beside file refused."""
    first = {"file": "calc/calc_test.go", "old": "got != 5", "new": "got != 6"}
    both = {"plants": [{"name": "p", "row": "S9", "packages": ["./calc"], "test": "TestAdd_0004", "want": "want six",
                        "edits": [first, {"file": "calc/calc_test.go", "old": "want 5\"", "new": "want six\""}]}]}
    rc, out, err = run_spec(mod, ctx, both)
    if rc not in (0, 1) or not has(out, "CAUGHT p [S9]:", "Add(2, 3) = 5, want six"):
        return f"two edits: exit {rc}; stdout {[ln for ln in out.splitlines() if 'p [S9]' in ln]}"
    missing = {"plants": [{"name": "p", "row": "S34", "packages": ["./calc"], "test": "TestAdd_0004",
                           "edits": [first, {"file": "calc/calc_test.go", "old": "no such text", "new": "x"}]}]}
    rc, out, err = run_spec(mod, ctx, missing)
    if rc != 1 or not has(out, "FAIL p [S34]: edit 2: anchor found 0 times in calc/calc_test.go, want exactly 1"):
        return f"a missing second anchor: exit {rc}; stdout {[ln for ln in out.splitlines() if 'S34' in ln]}"
    beside = {"plants": [{**plant("p", "S34", "return a + b", "return a * b", test="TestAdd_0004", **PLAIN),
                          "edits": [{"file": "plain/plain.go", "old": "a", "new": "b"}]}]}
    rc, out, err = run_spec(mod, ctx, beside)
    return expect(rc == 2 and "give either file, old and new, or edits" in err, f"edits beside file: exit {rc}", out,
                  err)


def case_s54(mod: ModuleType, ctx: Context) -> str | None:
    """S50 on a host where every sub-check is skipped: a skip with its reason, not a pass or a failure."""
    stubs = ({"family": "posix", "latin1": None, "non_utf8": False, "code_page": None},
             {"family": "windows", "latin1": None, "non_utf8": False, "code_page": "utf-8"})
    for probes in stubs:
        got = mod.case_s50(mod, ctx, probes=probes, notes=set())
        if not isinstance(got, mod.Skip) or str(got) != "no live sub-check on this host":
            return f"S50 with {probes['family']}'s probes all absent gave {got!r}, want a skip"
    results: dict[str, str | None] = {"S1": None, "S50": mod.Skip(S50_NONE)}
    skipped = mod.split_skips(results)
    if skipped != {"S50": S50_NONE} or "S50" in results:
        return f"the driver kept a skipped S50 among the results: {results!r}, skipped {skipped!r}"
    return None


def case_s55(mod: ModuleType, ctx: Context) -> str | None:
    """POSIX: inside a child S49 started, --self-test does not run: exit 2 at once, so nothing can outlive it."""
    env = {**os.environ, S49_CHILD: "1", "TMPDIR": str(ctx.scratch("s55-tmp"))}
    child = subprocess.Popen([sys.executable, str(mod.__file__), "--self-test"], cwd=ctx.scratch("s55"), env=env,
                             stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True,
                             encoding="utf-8", errors="replace", start_new_session=True)
    try:
        _, err = child.communicate(timeout=10)
    except subprocess.TimeoutExpired:
        with contextlib.suppress(ProcessLookupError):
            os.killpg(child.pid, signal.SIGKILL)
        child.communicate()
        return "the child ran its cases"
    return expect(child.returncode == 2 and "does not run inside S49's child" in err, f"exit {child.returncode}",
                  "", err)


def mode_plant(row: str, pkg: str, mode: str, test: str, **extra: object) -> dict:
    """A plant that selects one of a pass-2 fixture's modes: one edit (0004-MADR I6)."""
    return plant("p", row, "return \"\"", f"return \"{mode}\"", file=f"{pkg}/{pkg}.go", packages=[f"./{pkg}"],
                 test=test, **extra)


def case_s56(mod: ModuleType, ctx: Context) -> str | None:
    """One test fails, another is named under running tests: the other's timeout is a failure, not the row's."""
    spec = {"plants": [mode_plant("S56", "hang", "fail-hang", "TestFirst_0004", timeout="2s")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S56]: a failure is not the row's:",
                                  "TestSecond_0004: panic: test timed out"), f"exit {rc}", out, err)


def case_s57(mod: ModuleType, ctx: Context) -> str | None:
    """A test named under running tests: printed a line first: the line is its failure, and want is found in it."""
    spec = {"plants": [mode_plant("S57", "hang", "mark-hang", "TestSecond_0004", timeout="2s",
                                  want="marked before the wait")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [S57]: hang_test.go:", "[S57] marked before the wait"),
                  f"exit {rc}", out, err)


def case_s58(mod: ModuleType, ctx: Context) -> str | None:
    """TestMain panics after m.Run, a test having failed: a failure outside any test."""
    line = "FAIL p [S58]: package example.com/plantfixture/mainpanic failed outside any test: "
    for mode, shown in (("fail-panic", "panic: after m.Run"), ("fail-stack", "fatal error: stack overflow")):
        rc, out, err = run_spec(mod, ctx, {"plants": [mode_plant("S58", "mainpanic", mode, "TestOne_0004")]})
        if rc != 1 or not has(out, line + shown):
            return f"{mode}: exit {rc}; stdout {[ln for ln in out.splitlines() if 'S58' in ln]}"
    return None


def case_s59(mod: ModuleType, ctx: Context) -> str | None:
    """A test fails, then another calls os.Exit: the other did not finish, a failure that is not the row's."""
    spec = {"plants": [mode_plant("S59", "exittest", "fail-exit", "TestOne_0004")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S59]: a failure is not the row's:",
                                  "TestTwo_0004: TestTwo_0004 did not finish"), f"exit {rc}", out, err)


def case_s60(mod: ModuleType, ctx: Context) -> str | None:
    """A test t.Parallel() paused, never resumed while the own test exits or panics: not a failure, CAUGHT."""
    for mode, shown in (("exit", "TestOwn_0004 did not finish"),
                        ("panic", "[S60] the own test failed, then panicked")):
        rc, out, err = run_spec(mod, ctx, {"plants": [mode_plant("S60", "parallel", mode, "TestOwn_0004")]})
        if rc not in (0, 1) or not has(out, "CAUGHT p [S60]: ", shown):
            return f"{mode}: exit {rc}; stdout {[ln for ln in out.splitlines() if 'S60' in ln]}"
    return None


def case_s61(mod: ModuleType, ctx: Context) -> str | None:
    """A test still running when the own test panics: not a failure, CAUGHT with the panic line."""
    inputs = [("parallel", "run-panic", "TestOwnPar_0004")]
    inputs += [("realpanic", mode, "TestOwn_0004") for mode in ("newline", "goexit", "system", "locked")]
    for pkg, mode, own in inputs:  # 0004-MADR N3: one input per shape of a real panic
        rc, out, err = run_spec(mod, ctx, {"plants": [mode_plant("S61", pkg, mode, own)]})
        if rc not in (0, 1) or not has(out, "CAUGHT p [S61]:", "[S61] the own test failed, then panicked"):
            return f"{pkg} {mode}: exit {rc}; stdout {[ln for ln in out.splitlines() if 'S61' in ln]}"
    return None


def case_s64(mod: ModuleType, ctx: Context) -> str | None:
    """A failed test prints a panic: line without panicking, then another test, later, running in parallel or the
    test's parent, exits: the line did not end the binary, so that test did not finish, not the row's (0004-MADR K3)."""
    inputs = (("fake-exit", "TestOne_0004", "TestTwo_0004"), ("fake-par", "TestOnePar_0004", "TestTwoPar_0004"),
              ("fake-sub", "TestP_0004/a", "TestP_0004"), ("fake-fail-par", "TestOnePar_0004", "TestTwoPar_0004"))
    for mode, own, other in inputs:
        rc, out, err = run_spec(mod, ctx, {"plants": [mode_plant("S64", "fakepanic", mode, own)]})
        if rc != 1 or not has(out, "FAIL p [S64]: a failure is not the row's:", f"{other}: {other} did not finish"):
            return f"{mode}: exit {rc}; stdout {[ln for ln in out.splitlines() if 'S64' in ln]}"
    return None


def py_plant(name: str, row: str, old: str, new: str, **extra: object) -> dict:
    """A command plant on the pyproj fixture, run with this interpreter's absolute path (0004-MADR M)."""
    return {"name": name, "row": row, "file": "pyproj/calc.py", "old": old, "new": new, "dir": "pyproj",
            "command": [sys.executable, "-B", "-m", "unittest", "-q", "test_calc"], **extra}


ADD_BROKEN = ("return a + b", "return a * b")


def case_s26(mod: ModuleType, ctx: Context) -> str | None:
    """A command plant exits non-zero with want in its output: CAUGHT with the line that holds want."""
    spec = {"plants": [py_plant("p", "S26", *ADD_BROKEN, want="add(2, 3) is wrong")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [S26]:", "add(2, 3) is wrong"), f"exit {rc}", out, err)


def case_s26b(mod: ModuleType, ctx: Context) -> str | None:
    """A command plant's executable not found: the baseline stops the run, exit 2, no traceback."""
    spec = {"plants": [{**py_plant("p", "S26b", *ADD_BROKEN, want="x"), "command": ["no-such-program-0004"]}]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 2 and "baseline fails: no-such-program-0004: cannot run no-such-program-0004: not found" in err
                  and "Traceback" not in err, f"exit {rc}", out, err)


def case_s27(mod: ModuleType, ctx: Context) -> str | None:
    """A command plant exiting 0, or non-zero without want: nothing failed; want not in the output."""
    quiet = {"plants": [py_plant("p", "S27", "def add(a, b):", "def add(a, b):  # planted", want="is wrong")]}
    rc, out, err = run_spec(mod, ctx, quiet)
    if rc != 1 or not has(out, "FAIL p [S27]: nothing failed"):
        return f"exit 0: exit {rc}; stdout {[ln for ln in out.splitlines() if 'S27' in ln]}"
    other = {"plants": [py_plant("p", "S27", *ADD_BROKEN, want="no such text")]}
    rc, out, err = run_spec(mod, ctx, other)
    return expect(rc == 1 and has(out, "FAIL p [S27]: want 'no such text' not in the output"),
                  f"without want: exit {rc}", out, err)


def case_s27b(mod: ModuleType, ctx: Context) -> str | None:
    """want, or a forbid text, already in the unplanted output, for either runner: exit 2."""
    want = {"plants": [py_plant("p", "S27b", *ADD_BROKEN, want="OK")]}
    rc, out, err = run_spec(mod, ctx, want)
    if rc != 2 or "want 'OK' already in the unplanted output of" not in err:
        return f"want: exit {rc}; stderr {first_line(err)!r}"
    forbid = {"plants": [py_plant("p", "S27b", *ADD_BROKEN, want="is wrong", forbid=["Ran 3 tests"])]}
    rc, out, err = run_spec(mod, ctx, forbid)
    if rc != 2 or "forbid 'Ran 3 tests' already in the unplanted output of" not in err:
        return f"forbid, command: exit {rc}; stderr {first_line(err)!r}"
    gone = {"plants": [plant("p", "S27b", "return a + b", "return a * b", test="TestAdd_0004",
                             forbid=["TestSub_0004"], **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, gone)
    return expect(rc == 2 and "forbid 'TestSub_0004' already in the unplanted output of go test" in err,
                  f"forbid, packages: exit {rc}", out, err)


def case_s27c(mod: ModuleType, ctx: Context) -> str | None:
    """A forbid text in the output of a plant otherwise caught, for either runner: FAIL."""
    command = {"plants": [py_plant("p", "S27c", *ADD_BROKEN, want="is wrong", forbid=["AssertionError"])]}
    rc, out, err = run_spec(mod, ctx, command)
    if rc != 1 or not has(out, "FAIL p [S27c]: forbidden text 'AssertionError' in the output"):
        return f"command: exit {rc}; stdout {[ln for ln in out.splitlines() if 'S27c' in ln]}"
    packages = {"plants": [plant("p", "S27c", "return a + b", "return a * b", test="TestAdd_0004",
                                 forbid=["Add(2, 3) = 6"], **PLAIN)]}
    rc, out, err = run_spec(mod, ctx, packages)
    return expect(rc == 1 and has(out, "FAIL p [S27c]: forbidden text 'Add(2, 3) = 6' in the output"),
                  f"packages: exit {rc}", out, err)


def case_s27d(mod: ModuleType, ctx: Context) -> str | None:
    """A command plant outlives its timeout: FAIL timed out, the process tree killed."""
    spec = {"plants": [py_plant("p", "S27d", "return 0", "return 30", want="is wrong", timeout=2)]}
    pids_file = ctx.scratch("s27d") / "pids"
    saved = os.environ.get("PLANT_S27D_PIDS")
    os.environ["PLANT_S27D_PIDS"] = str(pids_file)
    start = time.monotonic()
    try:
        rc, out, err = run_spec(mod, ctx, spec)
    finally:
        if saved is None:
            os.environ.pop("PLANT_S27D_PIDS", None)
        else:
            os.environ["PLANT_S27D_PIDS"] = saved
    took = time.monotonic() - start
    pids = [int(p) for p in pids_file.read_text(encoding="utf-8").split()] if pids_file.is_file() else []
    left = [pid for pid in pids if alive(pid)]
    return expect(rc == 1 and has(out, "FAIL p [S27d]: timed out after 2 s") and took < 25 and len(pids) == 2
                  and not left, f"exit {rc}, took {took:.1f} s, pids {pids}, still alive {left}", out, err)


def case_s28(mod: ModuleType, ctx: Context) -> str | None:
    """A packages plant's dir without go.mod: FAIL no go.mod; a dir that is not a directory: exit 2."""
    no_mod = {"plants": [plant("p", "S28", "return a + b", "return a * b", file="plain/plain.go", packages=["."],
                               test="TestAdd_0004", dir="pyproj")]}
    rc, out, err = run_spec(mod, ctx, no_mod)
    if rc != 1 or not has(out, "FAIL p [S28]: no go.mod in pyproj"):
        lines = [ln for ln in out.splitlines() if "S28" in ln]
        return f"no go.mod: exit {rc}; stdout {lines}; stderr {first_line(err)!r}"
    missing = {"plants": [{**py_plant("p", "S28", *ADD_BROKEN, want="is wrong"), "dir": "nosuchdir"}]}
    rc, out, err = run_spec(mod, ctx, missing)
    return expect(rc == 2 and "dir nosuchdir is not a directory" in err and "Traceback" not in err,
                  f"not a directory: exit {rc}", out, err)


def case_s29(mod: ModuleType, ctx: Context) -> str | None:
    """dir names a nested module: the test runs there; CAUGHT."""
    spec = {"plants": [plant("p", "S29", "return 2 * n", "return 3 * n", file="nested/n.go", packages=["./..."],
                             test="TestTwice_0004", dir="nested")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [S29]:", "[S29] Twice(2) = 6"), f"exit {rc}", out, err)


def case_s65(mod: ModuleType, ctx: Context) -> str | None:
    """A running sibling writes a panic: line that lands after the failed test's FAIL line, then exits: no real
    panic, so the sibling did not finish, a failure that is not the row's (0004-MADR L, M1)."""
    spec = {"plants": [mode_plant("S65", "sibpanic", "sibling", "TestMisA_0004")]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc == 1 and has(out, "FAIL p [S65]: a failure is not the row's:",
                                  "TestMisB_0004: TestMisB_0004 did not finish"), f"exit {rc}", out, err)


def case_s66(mod: ModuleType, ctx: Context) -> str | None:
    """A tag listing several rows holds the plant's row (the second): the row's, CAUGHT under require_tags."""
    spec = {"require_tags": True,
            "plants": [plant("p", "R6", "return 1", "return 2", test="TestMulti_0004", **TAGGED)]}
    rc, out, err = run_spec(mod, ctx, spec)
    return expect(rc in (0, 1) and has(out, "CAUGHT p [R6]:", "[R5,R6] level 2, want 1"), f"exit {rc}", out, err)


def case_s67(mod: ModuleType, ctx: Context) -> str | None:
    """A bare command name found in the plant's dir, not on PATH: the plant runs; CAUGHT (0004-MADR N3)."""
    spec = {"plants": [{**py_plant("p", "S67", *ADD_BROKEN, want="add(2, 3) is wrong"), "command": ["run_tests"]}]}
    rc, out, err = run_spec(mod, ctx, spec)
    if rc not in (0, 1) or not has(out, "CAUGHT p [S67]:"):
        return f"in dir: exit {rc}; stdout {first_line(out)!r}; stderr {first_line(err)!r}"
    # never the tool's own working directory, even with "." on PATH (0004-MADR N6)
    here = ctx.scratch("s67-cwd")
    write_text(here / "run_here", f"#!/bin/sh\nexec '{sys.executable}' -B -m unittest -q test_calc\n")
    os.chmod(here / "run_here", 0o755)
    write_text(here / "run_here.cmd", f"@\"{sys.executable}\" -B -m unittest -q test_calc\r\n")
    elsewhere = {"plants": [{**py_plant("p", "S67", *ADD_BROKEN, want="add(2, 3) is wrong"), "command": ["run_here"]}]}
    saved_cwd, saved_path = os.getcwd(), os.environ.get("PATH", "")
    os.chdir(here)
    os.environ["PATH"] = saved_path + os.pathsep + "."
    try:
        rc, out, err = run_spec(mod, ctx, elsewhere)
    finally:
        os.chdir(saved_cwd)
        os.environ["PATH"] = saved_path
    return expect(rc == 2 and "baseline fails: run_here: cannot run run_here" in err,
                  f"from the tool's working directory: exit {rc}", out, err)


def case_s68(mod: ModuleType, ctx: Context) -> str | None:
    """Two baseline keys, the first one's command writing a file: each baseline runs in its own clone, so the second
    does not see it (0004-MADR N3)."""
    writer = {**py_plant("a", "S68", "def wait():", "def wait():  # planted", want="no such text"),
              "command": [sys.executable, "-B", "-c", "open('warm.txt', 'w').write('x')"]}
    reader = py_plant("b", "S68", *ADD_BROKEN, want="add(2, 3) is wrong")
    rc, out, err = run_spec(mod, ctx, {"plants": [writer, reader]})
    return expect(rc == 1 and "baseline fails" not in err and has(out, "FAIL a [S68]: nothing failed")
                  and has(out, "CAUGHT b [S68]:"), f"exit {rc}; stderr {first_line(err)!r}", out, err)


def case_s63(mod: ModuleType, ctx: Context) -> str | None:
    """--self-test --full --shard i/n: shard i runs the self-plants k with k % n == i - 1; together the shards run
    every plant once; bad usage exits 2, after the shard line (0004-MADR J4, O1)."""
    one, two = mod.shard_plants(5, (1, 2)), mod.shard_plants(5, (2, 2))
    if one != [0, 2, 4] or two != [1, 3]:
        return f"five plants in two shards gave {one} and {two}"
    count = len(mod.SELF_PLANTS)
    for n in range(1, 10):
        ran = [k for i in range(1, n + 1) for k in mod.shard_plants(count, (i, n))]
        if sorted(ran) != list(range(count)):
            return f"{n} shards over {count} plants ran {len(ran)} plants, {len(set(ran))} of them distinct"
    saved = os.environ.get(S49_CHILD)
    os.environ[S49_CHILD] = "1"  # a refusal skipped stops at S49's marker, never running a whole self-test
    try:
        for argv in (["--self-test", "--full", "--shard", "0/2"], ["--self-test", "--full", "--shard", "3/2"],
                     ["--self-test", "--shard", "1/2"], ["--self-test", "--full", "--shard", "x"]):
            rc, out, err = run_main(mod, argv)
            if rc != 2 or "--shard" not in err or not out.startswith(f"self-test: shard {argv[-1]}"):
                return f"{' '.join(argv)}: exit {rc}; stdout {first_line(out)!r}; stderr {first_line(err)!r}"
    finally:
        if saved is None:
            os.environ.pop(S49_CHILD, None)
        else:
            os.environ[S49_CHILD] = saved
    return None


def case_s69(mod: ModuleType, ctx: Context) -> str | None:
    """A report line holding text the stdout code page cannot encode (a cp1252 pipe, UTF-8 mode off): the run still
    prints it, as UTF-8, and CAUGHT; no UnicodeEncodeError (0005-MADR P1a)."""
    code = ("import sys, calc\n"
            "if calc.add(2, 3) != 5:\n"
            "    sys.stdout.buffer.write('add(2, 3) is wrong \\u20ac \\u65e5\\n'.encode('utf-8'))\n"
            "    sys.exit(1)\n")
    spec = {"plants": [{**py_plant("p", "S69", *ADD_BROKEN, want="add(2, 3) is wrong"),
                        "command": [sys.executable, "-B", "-c", code]}]}
    env = {**os.environ, "PYTHONUTF8": "0", "PYTHONIOENCODING": "cp1252"}
    env.pop(S49_CHILD, None)
    proc = subprocess.run([sys.executable, str(mod.__file__), "--repo", str(ctx.repo()),
                           str(ctx.plants_file(spec))], env=env, capture_output=True, timeout=120)
    out, err = proc.stdout.decode("utf-8", "replace"), proc.stderr.decode("utf-8", "replace")
    return expect(proc.returncode in (0, 1) and "UnicodeEncodeError" not in err and "Traceback" not in err
                  and has(out, "CAUGHT p [S69]:", "\u20ac \u65e5"), f"exit {proc.returncode}", out, err)


CASES: dict[str, Callable[[ModuleType, Context], str | None]] = {
    "S1": case_s1, "S2": case_s2, "S3": case_s3, "S3b": case_s3b, "S4": case_s4, "S5": case_s5, "S5b": case_s5b,
    "S6": case_s6, "S6c": case_s6c, "S18": case_s18, "S19": case_s19, "S19b": case_s19b, "S20": case_s20,
    "S21": case_s21, "S24": case_s24, "S35": case_s35, "S36": case_s36, "S36b": case_s36b,
    "S37": case_s37, "S38": case_s38, "S39": case_s39, "S40": case_s40, "S41": case_s41, "S42": case_s42,
    "S43": case_s43, "S44": case_s44, "S45": case_s45, "S46": case_s46, "S47": case_s47, "S48": case_s48,
    "S49": case_s49, "S50": case_s50, "S51": case_s51, "S52": case_s52, "S53": case_s53,
    "S7": case_s7, "S8": case_s8, "S9": case_s9, "S10": case_s10, "S11": case_s11, "S12": case_s12,
    "S13": case_s13, "S14": case_s14, "S15": case_s15, "S15b": case_s15b, "S16": case_s16, "S16b": case_s16b,
    "S16c": case_s16c, "S16d": case_s16d, "S17": case_s17, "S17b": case_s17b, "S22": case_s22, "S23": case_s23,
    "S25": case_s25, "S34": case_s34, "S54": case_s54, "S55": case_s55, "S56": case_s56, "S57": case_s57,
    "S58": case_s58, "S59": case_s59, "S60": case_s60, "S61": case_s61, "S64": case_s64,
    "S65": case_s65, "S66": case_s66, "S69": case_s69,
    "S26": case_s26, "S26b": case_s26b, "S27": case_s27, "S27b": case_s27b,
    "S27c": case_s27c, "S27d": case_s27d, "S28": case_s28, "S29": case_s29, "S67": case_s67, "S68": case_s68,
    "S63": case_s63,
}

# Rows whose condition exists on one family of systems only (0004-MADR C3): the case, or the self-plant, is run
# there and reported as skipped elsewhere. "posix" is os.name "posix"; "windows" is os.name "nt".
CASE_ONLY_ON = {"S36b": "windows", "S38": "posix", "S40": "posix", "S42": "posix", "S47": "posix",
                "S51": "posix", "S53": "posix", "S55": "posix"}
PLANT_ONLY_ON = {"S44": "posix", "S36": "posix", "S36b": "windows", "S38": "posix", "S40": "posix", "S42": "posix",
                 "S47": "posix", "S51": "posix", "S52": "posix", "S53": "posix", "S55": "posix"}


def here_family() -> str:
    return "windows" if os.name == "nt" else "posix"


# Each row's plant: one change to a copy of this script, after which that row's case, and no other, must report a
# problem (0004-MADR A10). Each anchor is split so that this table does not hold it too. The last field is the
# plant's declared neighbours (0004-MADR C2): the cases that run the code it changes. `--self-test` runs each plant
# against its own case and its neighbours; `--self-test --full` (CI) runs it against every case, and a plant that
# fails a case it did not declare is reported as an undeclared neighbour.
# S51's plant replaces resolve_repo's whole try block; its anchor is assembled so this file holds it once.
RESOLVE_BLOCK_ANCHOR = ("    try:\n        repo = Path(value).resolve()\n        os.stat(repo)  # a symlink loop "
                        + "raises ELOOP here on every Python\n    except FileNotFoundError:\n"
                        + "        raise ToolError(f\"--repo is not a directory: {Path(value).absolute()}\") from None\n"
                        + "    except (OSError, RuntimeError) as exc:  # a loop: ELOOP, or RuntimeError from "
                        + "Path.resolve on 3.12 (S51)\n"
                        + "        raise ToolError(f\"--repo cannot be resolved (a symlink loop?): {value}: {exc}\") "
                        + "from None\n")
SELF_PLANTS = [
    ("S1", "MIN_PYTHON = (3, " + "12)", "MIN_PYTHON = (3, 1)", ["S24"]),
    ("S2", "if not isinstance(plants, list) " + "or not plants:", "if not isinstance(plants, list):", ["S3", "S4"]),
    ("S3", "    if unknown" + ":\n", "    if False:\n", ["S2", "S3b"]),
    ("S3b", "if any(p.startswith(\"-\") " + "for p in pkgs):", "if False:", ["S3"]),
    ("S4", "    if not " + "chosen:\n", "    if False:\n", ["S6c"]),
    ("S5", "    except subprocess.CalledProcessError as exc:\n        raise ToolError(f\"cannot build " + "the base",
     "    except ZeroDivisionError as exc:\n        raise ToolError(f\"cannot build the base", ["S5b", "S19b"]),
    ("S5b", "    if top " + "!= repo:\n", "    if False:\n", ["S5"]),
    ("S6", "    if base_rc " + "!= 0:\n", "    if False:\n", ["S6c", "S19b"]),
    ("S6c", "        if key " + "not in texts:\n", "        if True:\n", ["S6", "S20"]),
    ("S18", "        git([\"-c\", \"core.autocrlf=input\", \"add\", \"-A\"], cwd=" + "base)\n",
     "        git([\"-c\", \"core.autocrlf=input\", \"add\", \"-A\"], cwd=base)\n        git([\"add\", \"-A\"], cwd=repo)\n", ["S19"]),
    ("S19", "\"--cached\", \"--others\", " + "\"--exclude-standard\"", "\"--cached\", \"--exclude-standard\"",
     ["S18", "S19b", "S40"]),
    ("S19b", "            git([\"-c\", \"core.autocrlf=input\", \"add\", \"-A\", " + "\"--force\"], cwd=base)\n",
     "            pass\n", ["S6", "S19", "S44"]),
    ("S20", "    \"\"\"Apply the plant's edits to clone; the reason it " + "cannot be applied, or None.\"\"\"\n",
     "    \"\"\"Apply the plant's edits to clone; the reason it cannot be applied, or None.\"\"\"\n"
     "    alternates = clone / \".git\" / \"objects\" / \"info\" / \"alternates\"\n"
     "    key = alternates.read_text(encoding=\"utf-8\") if alternates.is_file() else str(clone)\n"
     "    carried = globals().setdefault(\"PLANT_CARRIED\", {}).setdefault(key, [])\n"
     "    for prev in carried:  # one clone reused: the earlier plants' edits are still in it\n"
     "        with contextlib.suppress(OSError):\n"
     "            path = clone / prev.file\n"
     "            path.write_bytes(path.read_bytes().replace(prev.old.encode(), prev.new.encode(), 1))\n"
     "    carried.extend(plant.edits)\n", ["S19", "S35", "S37"]),
    ("S21", "        if keep:\n            print(f\"kept " + "{plant.name}",
     "        if keep:\n            remove_tree(dest)\n            print(f\"kept {plant.name}", ["S20", "S35"]),
    ("S24", "    print(f\"plant.py: go-shared " + "{revision()}\")\n", "    pass\n", ["S1", "S50"]),
    ("S35", "except (subprocess.CalledProcessError, OSError) as exc:  # plant " + "clone",
     "except ZeroDivisionError as exc:  # plant clone", ["S20", "S21"]),
    ("S36", "        os.chmod(parent, " + "stat.S_IRWXU)\n", "        pass\n", ["S21", "S36b"]),
    ("S36b", "REMOVE_TRIES = " + "25  #", "REMOVE_TRIES = 1  #", ["S21", "S36"]),
    ("S37", "    except OSError as exc:  # " + "removal\n", "    except ZeroDivisionError as exc:  # removal\n",
     ["S21", "S35"]),
    ("S38", "    if func not in (os.unlink, " + "os.rmdir):\n", "    if False:\n", ["S36", "S42"]),
    ("S39", "    except OSError as exc:\n        raise ToolError(f\"cannot run git " + "to read --repo",
     "    except ZeroDivisionError as exc:\n        raise ToolError(f\"cannot run git to read --repo", ["S5", "S5b"]),
    ("S40", "    return target == root_resolved " + "or root_resolved in target.parents\n",
     "    return True\n", ["S19", "S20"]),
    ("S41", "[\"-c\", \"core.autocrlf=false\", " + "\"clone\",", "[\"clone\",", ["S19", "S20"]),
    ("S42", "        if os.path.normcase(os.path.abspath(path)) " + "!= root:\n", "        if True:\n", ["S36", "S38"]),
    ("S43", "        if " + "forced:\n", "        if False:\n", ["S19", "S19b"]),
    ("S44", "            proc = subprocess.Popen(argv, cwd=cwd, stdout=log, stderr=subprocess.STDOUT, " + "**group)\n",
     "            proc = subprocess.Popen(argv, cwd=cwd, stdout=log, stderr=subprocess.STDOUT)\n", ["S19b", "S48"]),
    ("S45", "    if not args.self_test " + "and (args.full", "    if False and (args.full", ["S4"]),
    ("S46", "    return os.fsdecode(" + "raw).rstrip(\"\\r\\n\")\n",
     "    return raw.decode(\"cp1252\").rstrip(\"\\r\\n\")\n", ["S5", "S5b", "S24", "S50"]),
    ("S47", "        return False  # a symlink " + "loop (ELOOP)", "        raise  # a symlink loop (ELOOP)",
     ["S40", "S52", "S53"]),
    ("S48", "        with contextlib.suppress(OSError):\n            proc." + "kill()\n",
     "        with contextlib.suppress(OSError):\n            pass\n", ["S44"]),
    ("S49", "    if args.self_test " + "and (args.plants", "    if False and (args.plants", ["S45"]),
    ("S50", "                             check=False)\n        mine = Path(decode_git_path(" + "top.stdout))",
     "                             text=True, check=False)\n        mine = Path(top.stdout.strip())", ["S24", "S46"]),
    ("S51", RESOLVE_BLOCK_ANCHOR, "    repo = Path(value).resolve()\n", ["S5", "S5b"]),
    ("S52", "(S52)\n            return " + "True\n", "(S52)\n            return False\n", ["S47", "S53"]),
    ("S53", "(S53)\n            return " + "True\n", "(S53)\n            return False\n", ["S47", "S52"]),
    ("S7", "        if count " + "!= 1:\n", "        if count == 0:\n", ["S34"]),
    ("S8", "    if not " + "failures:\n        return False, \"nothing failed\"",
     "    if False:\n        return False, \"nothing failed\"", ["S22"]),
    ("S9", "        mine = " + "is_own(f.name)\n", "        mine = is_own(f.name) and not f.printed\n",
     ["S10", "S12", "S16"]),
    ("S10", "        if not " + "mine:\n", "        if not mine and not f.printed:\n", ["S9"]),
    ("S11", "            if plant.row not in " + "f.tag.split(\",\"):\n", "            if False:\n",
     ["S13", "S14", "S66"]),
    ("S12", "        if " + "require_tags:\n", "        if require_tags and any(g.tag for g in failures):\n",
     ["S9", "S16b"]),
    ("S13", "    own = " + "plant.test\n", "    own = plant.test or ([plant.name] if plant.want is None else None)\n",
     ["S11", "S14", "S17b"]),
    ("S14", "    if own is not None " + "and not any(is_own(f.name) for f in failures):\n", "    if False:\n",
     ["S13"]),
    ("S15", "        if f." + "package_level:\n",
     "        if f.package_level and len(failures) == 1:\n            return True, f.line\n        if f.package_level:\n",
     ["S15b", "S58"]),
    ("S15b", "        testful = any(p == pkg for p, _ in " + "failed_tests)\n", "        testful = bool(failed_tests)\n",
     ["S15", "S58"]),
    ("S16", "        if not printed " + "and not has_failed_child:\n", "        if False:\n", ["S9", "S16c"]),
    ("S16b", "    for shown, msg " + "in msgs:\n", "    for shown, msg in msgs[-1:]:\n", ["S12", "S57"]),
    ("S16c", "        limit = next((m.group(0) " + "for ln in pkg_lines",
     "        limit = \"panic: test timed out\" or next((m.group(0) for ln in pkg_lines", ["S16", "S16d", "S56"]),
    ("S16d", "            names.append(" + "m.group(\"name\"))\n", "            return [m.group(\"name\")]\n",
     ["S16c"]),
    ("S17", "    if plant.want is not None " + "and not any(", "    if False and not any(", ["S17b"]),
    ("S17b", "    pool = failures if own is None " + "else [f for f in failures if is_own(f.name)]\n",
     "    pool = [f for f in failures if own is not None and f.name == own[0]]\n", ["S17"]),
    ("S22", "            report.lines.append(line)\n" + "            print(line, flush=True)\n",
     "            report.lines.append(line)\n            print(line, flush=True)\n"
     "            if line.startswith(\"CAUGHT \"):\n                break\n", ["S23"]),
    ("S23", "    return 0 if caught == " + "len(plants) else 1\n", "    return 1\n", ["S22"]),
    ("S25", "    if shutil.which(\"go\") is None " + "or shutil.which(\"git\") is None:\n", "    if False:\n",
     []),
    ("S34", "                text = " + "fh.read()\n",
     "                text = globals().setdefault(\"PLANT_ORIG\", {}).setdefault(str(target), fh.read())\n", ["S7"]),
    ("S54", "        return Skip(" + "S50_NONE)\n", "        return None\n", ["S50"]),
    ("S55", "    if os.environ.get(" + "S49_CHILD):\n        print(", "    if False:\n        print(", ["S49"]),
    ("S56", "        hung = " + "timed_out_tests(pkg_lines)\n", "        hung = [] if testful else timed_out_tests(pkg_lines)\n",
     ["S16c", "S16d", "S57"]),
    ("S57", "            if (pkg, name) not in " + "failed_tests:\n", "            if False:\n", ["S16c", "S16d", "S56"]),
    ("S58", "if ln.startswith((\"panic:\", \"fatal error:\")) and not " + "TIMEOUT_RE.search(ln)]", "if False]",
     ["S15", "S15b"]),
    ("S59", "        unfinished = [] if panicked " + "else [t for p, t in started",
     "        unfinished = [] if panicked or (testful and not panic_at) else [t for p, t in started",
     ["S16d", "S56", "S60", "S64"]),
    ("S60", "and last.get((p, t)) in " + "(\"run\", \"cont\")]", "and last.get((p, t)) in (\"run\", \"cont\", \"pause\")]",
     ["S59", "S16d"]),
    ("S61", "                if \"[recovered\" in " + "line:\n                    marked[",
     "                if False:\n                    marked[", ["S60", "S64"]),
    ("S61", "or line == " + "GOEXIT_LINE", "or False", ["S60", "S64"]),
    ("S61", "(?:gp=\\S+ m=\\S+(?: mp=\\S+)? " + ")?", "", ["S60", "S64"]),
    ("S61", "\\[running" + "[\\],]\")", "\\[running\\]\")", ["S60", "S64"]),
    ("S61", "        panicked = any(" + "real_panic(p, t)", "        panicked = False and any(real_panic(p, t)",
     ["S16", "S60", "S64"]),
    ("S64", "        return at > fail_at.get((p, t), at) " + "and at > moved.get(p, -1) and testing_marks\n",
     "        return at >= 0 and testing_marks\n", ["S59", "S61", "S65"]),
    ("S65", "        testing_marks = " + "marked.get((p, t), False)", "        testing_marks = True or marked.get((p, t), False)",
     ["S61", "S64"]),
    ("S66", "            if plant.row not in " + "f.tag.split(\",\"):\n",
     "            if plant.row not in f.tag.split(\",\")[:1]:\n", ["S11", "S13"]),
    ("S69", "    for stream in (sys.stdout, " + "sys.stderr):  # a report", "    for stream in ():  # a report", ["S66"]),
    ("S26", "    return True, next((ln.strip() for ln in out.splitlines() " + "if plant.want in ln), first_line(out))",
     "    return True, (first_line(out))", ["S27"]),
    ("S26b", "    exe = " + "resolve_executable(argv[0], cwd)\n", "    exe = resolve_executable(argv[0], cwd) or argv[0]\n",
     ["S27d", "S67"]),
    ("S27", "    if plant.want " + "not in out:\n", "    if False:\n", ["S26"]),
    ("S27b", "    if plant.command is not None and " + "plant.want in text:\n",
     "    if False and plant.want in text:\n", ["S26", "S27"]),
    ("S27c", "    hit = next((text for text " + "in plant.forbid if text in out), None)\n", "    hit = None\n",
     ["S26"]),
    ("S27d", "            rc: int | None = " + "proc.wait(timeout=timeout)\n", "            rc: int | None = proc.wait()\n",
     ["S26"]),
    ("S28", "    return plant.packages is not None " + "and not (base / plant.dir / \"go.mod\").is_file()\n",
     "    return False\n", ["S29"]),
    ("S29", "    rc, out, err = run_go(argv, clone " + "/ plant.dir, env)\n", "    rc, out, err = run_go(argv, clone, env)\n",
     ["S28"]),
    ("S67", "    for folder in [str(cwd), " + "*on_path]:", "    for folder in [*on_path]:", ["S26b"]),
    ("S68", "            texts[key] = " + "baseline_in_clone(base, plant)\n", "            texts[key] = run_baseline(base, plant)\n",
     ["S6c", "S27b"]),
    ("S63", "    return [k for k in range(count) if k % n " + "== i - 1]", "    return [k for k in range(count) if k % n == 0]",
     []),
]


def applies(table: dict[str, str], name: str) -> bool:
    return table.get(name, here_family()) == here_family()


def run_cases(mod: ModuleType, ctx: Context, names: list[str]) -> dict[str, str | None]:
    mod.GO_RUNNER = ctx.runner
    results = {}
    for name in names:
        try:
            results[name] = CASES[name](mod, ctx)
        except Exception as exc:  # a case that crashes on a planted script reports it
            results[name] = f"raised {exc.__class__.__name__}: {first_line(str(exc))}"
    return results


def load_mutant(source: str, old: str, new: str, root: Path, i: int) -> ModuleType:
    path = root / f"plant_mutant_{i}.py"
    write_text(path, source.replace(old, new, 1))
    spec = importlib.util.spec_from_file_location(f"plant_mutant_{i}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses look their module up while the class is built
    spec.loader.exec_module(mod)
    return mod


def split_skips(results: dict[str, str | None]) -> dict[str, str]:
    """Remove the skipped cases from results and return them with their reasons, in CASES' order (0004-MADR G)."""
    names = [name for name in CASES if isinstance(results.get(name), Skip)]
    return {name: str(results.pop(name)) for name in names}


def judge_plant(row: str, neighbours: list[str], planted: dict[str, str | None],
                skipped: dict[str, str] | None = None) -> str | None:
    """Why a self-plant does not hold, or None: it must fail its own case and every other case run must hold. A case
    the clean run did not skip and the plant turns into a skip counts as failing."""
    clean_skips = skipped or {}
    failing = [name for name, problem in planted.items()
               if problem and (not isinstance(problem, Skip) or name not in clean_skips)]
    if row not in failing:
        return f"case {row} still holds"
    others = [name for name in failing if name != row]
    if not others:
        return None
    undeclared = [name for name in others if name not in neighbours]
    parts = [f"also fails {', '.join(others)}"]
    if undeclared:
        parts.append(f"undeclared neighbour(s) {', '.join(undeclared)}")
    return "; ".join(parts)


def shard_plants(count: int, shard: tuple[int, int] | None) -> list[int]:
    """The self-plants a shard runs, by index into SELF_PLANTS: those k with k % n == i - 1; all of them without a
    shard (0004-MADR J4, O1, S63)."""
    if shard is None:
        return list(range(count))
    i, n = shard
    return [k for k in range(count) if k % n == i - 1]


def parse_shard(text: str) -> tuple[int, int] | None:
    """--shard's value, i/n with 1 <= i <= n; None when it is not one."""
    m = re.fullmatch(r"(\d+)/(\d+)", text)
    if not m:
        return None
    i, n = int(m.group(1)), int(m.group(2))
    return (i, n) if 1 <= i <= n else None


def self_test(budget: float | None, full: bool = False, shard: tuple[int, int] | None = None) -> int:
    if os.environ.get(S49_CHILD):
        print("plant.py: --self-test does not run inside S49's child", file=sys.stderr)
        return 2
    if shutil.which("go") is None or shutil.which("git") is None:
        print("FAIL self-test: go and git must be on PATH", flush=True)
        return 2
    start = time.monotonic()
    saved = {k: os.environ.get(k) for k in SELFTEST_ENV}
    os.environ.update(SELFTEST_ENV)
    bad = runs = checks = 0
    print(f"self-test: mode {'full (every case under every self-plant)' if full else 'local (own case and declared neighbours)'}"
          f", on {here_family()}", flush=True)
    try:
        with tempfile.TemporaryDirectory(prefix="pl-st-") as tmp:
            ctx = Context(Path(tmp))
            names = [name for name in CASES if applies(CASE_ONLY_ON, name)]
            for name in CASES:
                if name not in names:
                    print(f"skip case {name}: {CASE_ONLY_ON[name]} only", flush=True)
            results = run_cases(sys.modules[__name__], ctx, names)
            runs += len(names)
            skipped = split_skips(results)
            for name, reason in skipped.items():
                print(f"skip case {name}: {reason}", flush=True)
            for name, problem in results.items():
                print(f"{'FAIL' if problem else 'ok'} case {name}" + (f": {problem}" if problem else ""), flush=True)
                bad += bool(problem)
                checks += 1
            for note in sorted(ctx.notes):
                print(note, flush=True)
            source = Path(__file__).read_text(encoding="utf-8")
            mutants = ctx.scratch("mutants")
            in_shard = set(shard_plants(len(SELF_PLANTS), shard))
            for i, (row, old, new, neighbours) in enumerate(SELF_PLANTS):
                if i not in in_shard:
                    continue
                if not applies(PLANT_ONLY_ON, row):
                    print(f"skip self-plant {row}: {PLANT_ONLY_ON[row]} only", flush=True)
                    continue
                if row in skipped:
                    print(f"skip self-plant {row}: its case is skipped on this host", flush=True)
                    continue
                checks += 1
                unknown = [n for n in [row, *neighbours] if n not in CASES]
                if unknown or source.count(old) != 1:
                    bad += 1
                    why = f"unknown case(s) {', '.join(unknown)}" if unknown else \
                        f"anchor found {source.count(old)} times, want 1"
                    print(f"FAIL self-plant {row}: {why}", flush=True)
                    continue
                chosen = names if full else [n for n in names if n == row or n in neighbours]
                try:
                    mod = load_mutant(source, old, new, mutants, i)
                    planted = run_cases(mod, ctx, chosen)
                except Exception as exc:
                    bad += 1
                    print(f"FAIL self-plant {row}: the mutant did not load: {exc.__class__.__name__}", flush=True)
                    continue
                runs += len(chosen)
                problem = judge_plant(row, neighbours, planted, skipped)
                if problem:
                    bad += 1
                    print(f"FAIL self-plant {row}: {problem}", flush=True)
                else:
                    print(f"ok self-plant {row}: case {row} reports it ({planted[row]}); "
                          f"{len(chosen) - 1} other case(s) hold", flush=True)
    finally:
        for key, value in saved.items():
            if value is None:
                os.environ.pop(key, None)
            else:
                os.environ[key] = value
    took = time.monotonic() - start
    print(f"self-test: took {took:.1f} s")
    print(f"self-test: {runs} case runs")
    if budget is not None:
        checks += 1
        if took > budget:
            bad += 1
            print(f"FAIL self-test: took {took:.1f} s, budget {budget:g} s")
    print(f"self-test: {checks} checks, {checks - bad} passed, {bad} failed")
    return 1 if bad else 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
