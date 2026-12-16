#!/usr/bin/env python3
"""Check a record's evidence: each claimed line still holds its anchor at its revision, each run still prints it.

Decided by docs/decisions/0004-MADR-house-the-plant-tool.md (A9, as amended by Amendments B and P), built in
phases by docs/decisions/0004-PLAN-house-the-plant-tool.md; P3a builds the frame and the index format, P3b the
marker format's failure lines and the modes --changed, --json, --fixes and --plants. Derived from two checkers:
go-llmprovider-sdk tools/claims.py at b468122 (the marker format, the repository search, --rev) and gobble-cli's
record-0076 P1 draft scripts/check_claims.py, SHA-256 b07819b0618769e9 (the evidence index: read, fetched and run
rows, its cell reading and its fetched copies' layout).

Usage:
  python3 <go-shared>/scripts/check_claims.py RECORD... [--format marker|index] [--repo NAME=DIR]...
                   [--rev NAME=REV]... [--search DIR]... [--fetched DIR] [--placeholder NAME=VALUE]...
                   [--heading TEXT]
  python3 <go-shared>/scripts/check_claims.py --self-test [--full] [--budget SECONDS]

Two formats, detected per record by their tables, not their headings (0004-MADR B5):

* index: every table whose header row is exactly | Id | Claim | Location | Anchor | Revision | Mark |, under any
  heading (--heading TEXT reads only the tables under a heading of that text). No other table is read, so a
  table of retired rows under another header is never checked (C39). Mark is read, fetched or run (C25):
  - read: Location `path:N` or `path:N-M`, relative, with no `..` component and no backslash (C26, C36); Revision
    "<name> `<rev>`", read with git at rev, or at REV when --rev NAME=REV names the repository (C35), or
    "<name> working tree". One line of the range must hold Anchor. <name> is one directory name, never . or ..
    (C43); a working-tree path that resolves outside the tree through a symlink or a junction is refused (C41).
  - fetched: Location `<URL>:N`; Revision "fetched <YYYY-MM-DD>, sha256 `<16 hex>`". The copy is
    DIR/<slug>/<slug>.md under --fetched DIR, the slug being the URL's path with "/" as "__" and no ".md"
    (C34); its SHA-256 must begin with those 16 digits and its line N must hold Anchor. A slug that is . or ..,
    holds a backslash or starts with a drive letter, or a copy that resolves outside DIR, is refused (C42).
  - run: Location a command, git or python3 only (python3 is this interpreter). It is split as a shell would split
    it, then each --placeholder <name> is replaced inside each argument (C27); it is never run through a shell. It
    runs in the record's top-level, killed with its process tree after 120 s (C29). Anchor exit=N checks the exit
    status, (empty) exit 0 and no standard output, ^text that every non-empty line of standard output starts
    with text, and any other text must appear in the output, decoded leniently (C37).
  A miss names every line at the same revision that holds the anchor: "; found at [M, ...]", or
  "; found nowhere in <path>" (C24). Lines are split on "\\n" only, one trailing "\\r" dropped (C32). In a cell,
  \\| is a literal |, and a ``double-backtick`` span may hold a backtick (C33).
* marker: a <!-- claims: NAME=REV ... --> line alone on its line, and rows | E12 | claim | `path:N` | `text` |,
  `name:path:N` for another repository; the text must be on line N at the marker's revision (--rev overrides).

A record holding both formats needs --format. Repositories are found in this order: --repo NAME=DIR; then `self`,
the top-level of the work tree holding the record; then a directory NAME holding .git under each --search DIR, by
default the parent of the record's top-level and that parent's parent (0004-MADR B6). A sibling found that way
may be behind; pass --repo then.

Every git call is limited to 120 s and killed with its process tree after it (C44): the row is a FAIL naming
the git subcommand, and git is not run again in that checkout, so its later rows fail at once.

Output: the first line is `check_claims.py: go-shared <rev>` (`git describe --always --dirty` of this script's
checkout, or `unversioned`); then `FAIL <record>: <id> (line N): <why>` for each failing row, the check going on;
then `claims: <record>: P of T pass` for each record.

Exit status: 0 when every row of every record passes; 1 when a row fails or is malformed, or a named record holds
no evidence rows; 2 on bad usage (a --placeholder NAME not of the form <name> included, C45), a record that is not
a file, cannot be read or is not UTF-8, a record holding
both formats without --format, or a Python older than 3.12. --self-test exits 0 when every check holds, 1 when one
does not, and 2 without git on PATH; it runs each self-plant against its own case and its declared neighbours,
and --full runs it against every case.
"""

from __future__ import annotations

import argparse
import contextlib
import hashlib
import importlib.util
import io
import json
import os
import re
import shlex
import shutil
import signal
import subprocess
import sys
import tempfile
import time
import traceback
import urllib.parse
from collections.abc import Iterator
from dataclasses import dataclass, field
from pathlib import Path
from types import ModuleType

# --- production -------------------------------------------------------------------------------------------------

MIN_PYTHON = (3, 12)
INDEX_HEADER = ["Id", "Claim", "Location", "Anchor", "Revision", "Mark"]
MARKS = ("read", "fetched", "run")
ALLOWED_COMMANDS = ("git", "python3")
RUN_TIMEOUT = 120.0  # seconds for a run row (0004-MADR A9); case C29 lowers it
GIT = ["git"]  # how every git read is started; case C44 puts a stand-in that hangs in its place
GIT_TIMEOUT = 120.0  # seconds for each git call (0004-MADR C44); case C44 lowers it
KILL_WAIT = 5.0  # seconds to wait for a run row's or a git call's process to die after a kill
SELFTEST_CHILD = "CHECK_CLAIMS_SELFTEST_CHILD"  # set in case C21's child, which must not run a whole self-test
GIT_REV_RE = re.compile(r"^(?P<name>[\w.-]+) `(?P<rev>[^`]+)`$")
TREE_RE = re.compile(r"^(?P<name>[\w.-]+) working tree$")
FETCHED_RE = re.compile(r"^fetched \d{4}-\d{2}-\d{2}, sha256 `(?P<sha>[0-9a-f]{16})`$")
LINE_PART_RE = re.compile(r"(?P<start>\d+)(?:-(?P<end>\d+))?")
PLACEHOLDER_RE = re.compile(r"<[A-Za-z0-9_-]+>")
DRIVE_RE = re.compile(r"^[A-Za-z]:")
CELL_SPLIT_RE = re.compile(r"(?<!\\)\|")
HEADING_RE = re.compile(r"^#{1,6}\s+(?P<text>.*?)\s*#*\s*$")
MARKER_RE = re.compile(r"^[ \t]*<!--\s*claims:\s*(.*?)\s*-->[ \t]*$")
MARKER_ROW_RE = re.compile(r"^\|\s*([A-Z]\d+)\s*\|.*\|\s*`([^`]+)`\s*\|\s*(.+?)\s*\|\s*$")


def check_python(version: tuple) -> str | None:
    """The refusal for an interpreter older than the floor, or None."""
    if tuple(version[:2]) < MIN_PYTHON:
        return f"check_claims.py needs Python 3.12 or later; this is {version[0]}.{version[1]}"
    return None


def first_line(text: str | None) -> str:
    for line in (text or "").splitlines():
        if line.strip():
            return line.strip()[:240]
    return ""


def decode_git_path(raw: bytes) -> str:
    """A path git printed, decoded as the file system encodes names, never by the locale."""
    return os.fsdecode(raw).rstrip("\r\n")


class GitTimeout(Exception):
    """A git call that outlived GIT_TIMEOUT, its process tree killed (0004-MADR C44); its text is the FAIL reason."""


def run_bounded(argv: list[str], cwd: Path | None, timeout: float | None,
                env: dict[str, str] | None = None) -> tuple[int | None, bytes, bytes, str | None]:
    """Run argv, never through a shell, in a process group of its own, its output in temporary files that no pipe a
    grandchild holds can block: (exit, stdout, stderr, why). why is "timed out after <N> s", the process tree killed
    (0004-MADR C29, C44), else None. A command that cannot be started raises OSError."""
    group = ({"creationflags": subprocess.CREATE_NEW_PROCESS_GROUP} if os.name == "nt"
             else {"start_new_session": True})
    with tempfile.TemporaryFile() as out_file, tempfile.TemporaryFile() as err_file:
        proc = subprocess.Popen(argv, cwd=cwd, env=env, stdout=out_file, stderr=err_file, stdin=subprocess.DEVNULL,
                                **group)
        try:
            rc = proc.wait(timeout=timeout)
        except subprocess.TimeoutExpired:
            kill_tree(proc)
            return None, b"", b"", f"timed out after {timeout:g} s"
        out_file.seek(0)
        err_file.seek(0)
        return rc, out_file.read(), err_file.read(), None


def git_call(args: list[str], env: dict[str, str] | None = None) -> subprocess.CompletedProcess:
    """Run git with args (`-C DIR SUB ...`), bounded by GIT_TIMEOUT (0004-MADR C44). Raises GitTimeout, naming the
    subcommand, when it times out, and OSError when git cannot be started."""
    rc, out, err, why = run_bounded([*GIT, *args], None, GIT_TIMEOUT, env)
    if why:
        raise GitTimeout(f"git {args[2] if len(args) > 2 else ''} {why}")
    return subprocess.CompletedProcess([*GIT, *args], rc, out, err)


def revision() -> str:
    """This script's go-shared revision, or "unversioned" when it is not in a checkout of its own, or "unknown (…)"
    when git timed out finding it (0004-MADR C44)."""
    here = Path(__file__).resolve()
    try:
        top = git_call(["-C", str(here.parent), "rev-parse", "--show-toplevel"])
        mine = Path(decode_git_path(top.stdout)) / "scripts" / "check_claims.py"
        if top.returncode != 0 or not mine.is_file() or not mine.samefile(here):
            return "unversioned"
        rev = git_call(["-C", str(here.parent), "describe", "--always", "--dirty"])
    except OSError:
        return "unversioned"
    except GitTimeout as exc:
        return f"unknown ({exc})"
    text = rev.stdout.decode("utf-8", errors="replace").strip()
    return text if rev.returncode == 0 and text else "unversioned"


def split_lines(text: str) -> list[str]:
    """Lines as git counts them: split on "\\n" only, one trailing "\\r" dropped from each (0004-MADR C32)."""
    parts = text.split("\n")
    if parts and parts[-1] == "":
        parts.pop()
    return [p[:-1] if p.endswith("\r") else p for p in parts]


def is_row(line: str) -> bool:
    return line.lstrip().startswith("|")


def cells(line: str) -> list[str]:
    """A table row's cells, split at each pipe that is not escaped."""
    text = line.strip()
    if text.startswith("|"):
        text = text[1:]
    if text.endswith("|") and not text.endswith("\\|"):
        text = text[:-1]
    return [c.strip() for c in CELL_SPLIT_RE.split(text)]


def separator(row: list[str]) -> bool:
    return bool(row) and all(c and set(c) <= set(":- ") for c in row)


def heading_text(line: str) -> str | None:
    m = HEADING_RE.match(line) if line.startswith("#") else None
    return m.group("text") if m else None


def code_span(cell: str) -> str:
    """The text of a cell that is one code span: `x`, or ``x`` and `` x `` for text holding a backtick, with one
    padding space dropped on each side; \\| in it is a literal | (0004-MADR C33)."""
    cell = cell.strip()
    if cell.startswith("``") and cell.endswith("``") and len(cell) >= 4:
        inner = cell[2:-2]
        if inner.startswith(" ") and inner.endswith(" ") and inner.strip():
            inner = inner[1:-1]
    elif cell.startswith("`") and cell.endswith("`") and len(cell) >= 2:
        inner = cell[1:-1]
    else:
        inner = cell
    return inner.replace("\\|", "|")


def pairs(values: list[str], flag: str) -> dict[str, str]:
    out: dict[str, str] = {}
    for value in values:
        name, sep, rest = value.partition("=")
        if not sep or not name or not rest:
            raise ValueError(f"{flag} wants NAME=VALUE, not {value!r}")
        out[name] = rest
    return out


@dataclass
class Options:
    fmt: str | None = None
    repos: dict[str, Path] = field(default_factory=dict)
    revs: dict[str, str] = field(default_factory=dict)
    search: list[Path] = field(default_factory=list)
    fetched: Path | None = None
    placeholders: dict[str, str] = field(default_factory=dict)
    heading: str | None = None


@dataclass
class IndexRow:
    cells: list[str]
    line_no: int


def formats_in(lines: list[str]) -> list[str]:
    """The formats a record holds: a claims marker line; a table under the index's exact header (0004-MADR B5)."""
    found = []
    if any(MARKER_RE.match(line) for line in lines):
        found.append("marker")
    if any(cells(line) == INDEX_HEADER for line in lines if is_row(line)):
        found.append("index")
    return found


def read_index(lines: list[str], heading: str | None) -> tuple[list[IndexRow], list[int]]:
    """The rows of every index table, and the line numbers of six-cell rows that a blank line split off an index
    table before the next heading (0004-MADR C25). A table is a header row and a separator row; only a table whose
    header is the index header is read (B5, C39)."""
    rows: list[IndexRow] = []
    outside: list[int] = []
    current: str | None = None
    after_index = False
    i = 0
    while i < len(lines):
        text = heading_text(lines[i])
        if text is not None:
            current, after_index = text, False
        if not is_row(lines[i]):
            i += 1
            continue
        start = i
        while i < len(lines) and is_row(lines[i]):
            i += 1
        block = lines[start:i]
        header = cells(block[0])
        is_table = len(block) >= 2 and separator(cells(block[1]))
        if is_table and header == INDEX_HEADER and heading in (None, current):
            for offset, raw in enumerate(block[2:], start=2):
                rows.append(IndexRow(cells(raw), start + offset + 1))
            after_index = True
        elif after_index and not is_table:
            outside.extend(start + k + 1 for k, raw in enumerate(block) if len(cells(raw)) == 6)
    return rows, outside


def malformed(row: IndexRow) -> str | None:
    """Why an index row is malformed, or None (0004-MADR C13, C25)."""
    if len(row.cells) != 6:
        return f"malformed row: {len(row.cells)} cells, want 6"
    ident, _, location, anchor, rev, mark = row.cells
    if not ident:
        return "malformed row: the Id cell is empty"
    if not code_span(location):
        return "malformed row: the Location cell is empty"
    if not code_span(anchor):
        return "malformed row: the Anchor cell is empty"
    if mark not in MARKS:
        return f"malformed row: Mark {mark!r} is not read, fetched or run"
    if mark == "read" and not (GIT_REV_RE.match(rev) or TREE_RE.match(rev)):
        return f"malformed row: a read row's Revision is <name> `<rev>` or <name> working tree, not {rev!r}"
    if mark == "fetched" and not FETCHED_RE.match(rev):
        return f"malformed row: a fetched row's Revision is fetched <YYYY-MM-DD>, sha256 `<16 hex>`, not {rev!r}"
    return None


def parse_line_part(text: str) -> tuple[tuple[int, int] | None, str | None]:
    """A Location's line part, N or N-M, as (start, end); or why it is malformed (0004-MADR C36)."""
    m = LINE_PART_RE.fullmatch(text)
    if not m:
        return None, "no line number" if not text else f"the line part {text!r} is not N or N-M"
    start = int(m.group("start"))
    end = int(m.group("end") or start)
    if start < 1:
        return None, "lines count from 1"
    if end < start:
        return None, f"the range {text} is reversed"
    return (start, end), None


def parse_location(loc: str) -> tuple[tuple[str, int, int] | None, str | None]:
    """A read row's Location, path:N or path:N-M, as (path, start, end); or why it is refused (0004-MADR C26, C36)."""
    path, sep, line_part = loc.rpartition(":")
    if not sep:
        return None, "no line part (want path:N or path:N-M)"
    if not path:
        return None, "no path"
    if path.startswith(("/", "\\")) or DRIVE_RE.match(path):
        return None, "the path is absolute"
    if "\\" in path:
        return None, "the path holds a \\"
    if ".." in path.split("/"):
        return None, "the path holds a .. component"
    span, why = parse_line_part(line_part)
    if span is None:
        return None, why
    return (path, span[0], span[1]), None


def anchor_problem(lines: list[str], start: int, end: int, anchor: str, where: str, name: str) -> str | None:
    """None when a line of start..end holds anchor; else why, naming every line that holds it (0004-MADR C9,
    C24). where is the location and revision, "<path>:<range> at <name> <rev>"; name is the file's."""
    if end > len(lines):
        return f"line {end} past the end of {name} ({len(lines)} lines)"
    if any(anchor in lines[n - 1] for n in range(start, end + 1)):
        return None
    found = [i + 1 for i, line in enumerate(lines) if anchor in line]
    tail = f"found at [{', '.join(str(n) for n in found)}]" if found else f"found nowhere in {name}"
    return f"anchor not on {where}; {tail}"


def inside(root: Path, rel: str | Path) -> bool:
    """Whether root/rel, with every symlink (and Windows junction) resolved, is inside root resolved: the one path
    rule for every read from a directory tree (0004-MADR C41, C42; plant.py's D2, S40). A path that cannot be
    resolved is not inside."""
    try:
        return (root / rel).resolve().is_relative_to(root.resolve())
    except (OSError, RuntimeError):  # RuntimeError: a symlink loop, on Python 3.12
        return False


def fetched_path(root: Path, url: str) -> tuple[Path | None, str | None]:
    """A fetched copy's path: the URL's path with "/" as "__" and no ".md", as <slug>/<slug>.md (0004-MADR C34);
    or why it is refused: a slug that is . or .., holds a backslash or starts with a drive letter, on every system
    alike, or a path that resolves outside root (C42)."""
    path = urllib.parse.urlparse(url).path.strip("/")
    if path.endswith(".md"):
        path = path[:-3]
    slug = path.replace("/", "__")
    if slug in (".", ".."):
        return None, f"its slug `{slug}` is . or .."
    if "\\" in slug:
        return None, f"its slug `{slug}` holds a \\"
    if DRIVE_RE.match(slug):
        return None, "its slug starts with a drive letter"
    if not inside(root, Path(slug, f"{slug}.md")):
        return None, "its path resolves outside --fetched"
    return root / slug / f"{slug}.md", None


def repo_name_problem(name: str) -> str | None:
    """Why a row's repository name cannot name a checkout, or None: it must be one directory name, not . or .., so
    that it never resolves outside a search directory (0004-MADR C43)."""
    if not name or name in (".", "..") or Path(name).name != name:
        return f"repository name {name!r} refused: a repository is one directory name, not . or .."
    return None


def substitute(text: str, placeholders: dict[str, str]) -> str:
    for name, value in placeholders.items():
        text = text.replace(name, value)
    return text


def no_checkout(name: str) -> str:
    return f"no checkout of {name} (pass --repo {name}=DIR)"


def kill_tree(proc: subprocess.Popen) -> bool:
    """Kill proc and every process it started; whether it died within KILL_WAIT. When the group kill fails, proc
    itself is killed (as plant.py's kill_tree, 0004-MADR E1)."""
    try:
        if os.name == "nt":
            done = subprocess.run(["taskkill", "/T", "/F", "/PID", str(proc.pid)], capture_output=True,
                                  check=False, timeout=KILL_WAIT)
            grouped = done.returncode == 0
        else:
            os.killpg(proc.pid, signal.SIGKILL)
            grouped = True
    except (OSError, subprocess.TimeoutExpired):
        grouped = False
    if not grouped:
        with contextlib.suppress(OSError):
            proc.kill()
    try:
        proc.wait(timeout=KILL_WAIT)
    except subprocess.TimeoutExpired:
        return False
    return True


def run_command(argv: list[str], cwd: Path) -> tuple[int | None, str, str, str | None]:
    """Run a run row's argument list in cwd, never through a shell, in a process group of its own: (exit, stdout,
    stderr, why). why is "timed out after <N> s" (the tree killed) or "cannot run <name>: …", else None."""
    try:
        rc, raw_out, raw_err, why = run_bounded(argv, cwd, RUN_TIMEOUT)
    except OSError as exc:
        return None, "", "", f"cannot run {argv[0]}: {exc.strerror or exc}"
    if why:
        return None, "", "", why
    stdout, stderr = (raw.decode("utf-8", errors="replace").replace("\r\n", "\n")
                      for raw in (raw_out, raw_err))
    return rc, stdout, stderr, None


def judge_run(anchor: str, rc: int, stdout: str, stderr: str) -> str | None:
    """A run row's anchor against its run, as gobble's draft judges it (0004-MADR A9)."""
    if anchor == "(empty)":
        if rc == 0 and not stdout.strip():
            return None
        return f"exit {rc}, output {first_line(stdout)!r}; want none"
    if anchor.startswith("exit="):
        want = anchor[len("exit="):]
        if not want.isdigit():
            return f"anchor {anchor!r} is not exit=N"
        return None if rc == int(want) else f"exit {rc}, want {want}"
    if anchor.startswith("^"):
        prefix = anchor[1:]
        lines = [line for line in stdout.splitlines() if line.strip()]
        if not lines:
            return "no output"
        bad = [line for line in lines if not line.startswith(prefix)]
        return None if not bad else f"{len(bad)} line(s) do not start with {prefix!r}: {bad[0]!r}"
    out = stdout + stderr
    return None if anchor in out else f"{anchor!r} not in the output ({first_line(out)!r})"


def check_run(command: str, anchor: str, placeholders: dict[str, str], cwd: Path) -> str | None:
    """A run row: split first, then each placeholder replaced inside each argument (0004-MADR C27); a placeholder
    left is a FAIL and nothing runs (C28); only git and python3 run (C12)."""
    try:
        argv = [substitute(arg, placeholders) for arg in shlex.split(command)]
    except ValueError as exc:
        return f"cannot split the command: {exc}"
    if not argv:
        return "the command is empty"
    leftover = next((m.group(0) for arg in argv if (m := PLACEHOLDER_RE.search(arg))), None)
    if leftover:
        return f"placeholder {leftover} not given (--placeholder {leftover}=PATH)"
    if argv[0] not in ALLOWED_COMMANDS:
        return f"command {argv[0]} not allowed (only {' and '.join(ALLOWED_COMMANDS)})"
    if argv[0] == "python3":
        argv[0] = sys.executable
    rc, stdout, stderr, why = run_command(argv, cwd)
    if why:
        return why
    return judge_run(anchor, rc, stdout, stderr)


class Git:
    """Reads at a revision, each once per run: a commit probe (C23), the object's type (C38), the blob. Each git call
    is bounded (C44); after one times out in a checkout, git is not run there again, so its later rows fail at once."""

    def __init__(self) -> None:
        self.commits: dict[tuple[Path, str], bool] = {}
        self.entries: dict[tuple[Path, str, str], tuple[str, str] | None] = {}
        self.blobs: dict[tuple[Path, str], bytes | None] = {}
        self.hung: dict[Path, str] = {}

    def run(self, repo: Path, *args: str) -> subprocess.CompletedProcess:
        if repo in self.hung:
            raise GitTimeout(f"not run: {self.hung[repo]} earlier in this checkout")
        env = {**os.environ, "GIT_LITERAL_PATHSPECS": "1"}
        try:
            return git_call(["-C", str(repo), *args], env)
        except GitTimeout as exc:
            self.hung[repo] = str(exc)
            raise

    def has_commit(self, repo: Path, rev: str) -> bool:
        key = (repo, rev)
        if key not in self.commits:
            self.commits[key] = self.run(repo, "cat-file", "-e", f"{rev}^{{commit}}").returncode == 0
        return self.commits[key]

    def entry(self, repo: Path, rev: str, rel: str) -> tuple[str, str] | None:
        """(type, object id) of rel at rev, from `git ls-tree`; None when rel is not there."""
        key = (repo, rev, rel)
        if key not in self.entries:
            found = None
            proc = self.run(repo, "ls-tree", "--full-tree", "-z", rev, "--", rel)
            if proc.returncode == 0:
                for item in proc.stdout.split(b"\0"):
                    meta, tab, name = item.partition(b"\t")
                    if tab and decode_git_path(name) == rel:
                        _, kind, oid = meta.decode("ascii", errors="replace").split(" ")
                        found = (kind, oid)
            self.entries[key] = found
        return self.entries[key]

    def blob(self, repo: Path, oid: str) -> bytes | None:
        key = (repo, oid)
        if key not in self.blobs:
            proc = self.run(repo, "cat-file", "blob", oid)
            self.blobs[key] = proc.stdout if proc.returncode == 0 else None
        return self.blobs[key]


def toplevel(directory: Path) -> tuple[Path | None, str | None]:
    """The top-level of the work tree holding directory, or None; and why, when git timed out finding it (C44)."""
    try:
        proc = git_call(["-C", str(directory), "rev-parse", "--show-toplevel"])
    except OSError:
        return None, None
    except GitTimeout as exc:
        return None, f"{exc}, finding the record's top-level"
    return (Path(decode_git_path(proc.stdout)) if proc.returncode == 0 and proc.stdout.strip() else None), None


def guarded(check, *args: str) -> str | None:
    """A row's check, with a git call that timed out read as its FAIL reason (0004-MADR C44)."""
    try:
        return check(*args)
    except GitTimeout as exc:
        return str(exc)


class Record:
    """One record's checks, with its repositories found as 0004-MADR B6 orders them."""

    def __init__(self, path: Path, opts: Options, git: Git) -> None:
        self.path = path
        self.opts = opts
        self.git = git
        here = path.resolve().parent
        if here in git.hung:  # a toplevel that timed out is not run again in this directory (C44)
            self.top, self.top_problem = None, f"not run: {git.hung[here]} earlier in this checkout"
        else:
            self.top, self.top_problem = toplevel(here)
            if self.top_problem:
                git.hung[here] = self.top_problem
        default = [self.top.parent, self.top.parent.parent] if self.top else []
        self.search = opts.search or default

    def repo(self, name: str) -> Path | None:
        if name in self.opts.repos:
            return self.opts.repos[name]
        if name == "self":
            if self.top_problem:
                raise GitTimeout(self.top_problem)
            return self.top
        for base in self.search:
            candidate = base / name
            if (candidate / ".git").exists():
                return candidate
        return None

    def at_revision(self, repo: Path, name: str, rev: str, rel: str) -> tuple[bytes | None, str | None]:
        """rel's bytes at rev; or why not: an unknown revision (C23), an absent path (C23), not a file (C38)."""
        if not self.git.has_commit(repo, rev):
            return None, f"revision {rev} not in {name}"
        found = self.git.entry(repo, rev, rel)
        if found is None:
            return None, f"{rel} not at {name} {rev}"
        kind, oid = found
        if kind != "blob":
            return None, f"{rel} is not a file at {name} {rev}"
        data = self.git.blob(repo, oid)
        return (data, None) if data is not None else (None, f"cannot read {rel} at {name} {rev}")

    def in_tree(self, repo: Path, name: str, rel: str) -> tuple[bytes | None, str | None]:
        """rel's bytes in repo's working tree; or why not: it resolves outside the tree through a symlink or a
        junction (C41), it is absent (C23) or a directory (C38), or it cannot be read."""
        if not inside(repo, rel):
            return None, f"{rel} resolves outside {name}'s working tree"
        target = repo / rel
        if not os.path.lexists(target):
            return None, f"{rel} not in {name}'s working tree"
        if target.is_dir():
            return None, f"{rel} is not a file in {name}'s working tree"
        try:
            data = target.read_bytes()
        except OSError as exc:
            return None, f"cannot read {rel} in {name}'s working tree: {exc.strerror or exc}"
        return data, None

    def check_read(self, location: str, anchor: str, revision_cell: str) -> str | None:
        parsed, why = parse_location(location)
        if parsed is None:
            return f"malformed location `{location}`: {why}"
        rel, start, end = parsed
        m = GIT_REV_RE.match(revision_cell)
        name = (m or TREE_RE.match(revision_cell)).group("name")
        refused = repo_name_problem(name)
        if refused:
            return refused
        repo = self.repo(name)
        if repo is None:
            return no_checkout(name)
        rng = f"{start}" if start == end else f"{start}-{end}"
        if m:
            rev = self.opts.revs.get(name, m.group("rev"))
            data, problem = self.at_revision(repo, name, rev, rel)
            where = f"{rel}:{rng} at {name} {rev}"
        else:
            data, problem = self.in_tree(repo, name, rel)
            where = f"{rel}:{rng} in {name}'s working tree"
        if problem:
            return problem
        text = data.decode("utf-8", errors="replace")
        return anchor_problem(split_lines(text), start, end, anchor, where, rel)

    def check_fetched(self, location: str, anchor: str, revision_cell: str) -> str | None:
        url_part, sep, line_part = location.rpartition(":")
        if not sep or not url_part:
            return f"malformed location `{location}`: no line part (want <URL>:N)"
        span, why = parse_line_part(line_part)
        if span is None:
            return f"malformed location `{location}`: {why}"
        url = url_part.strip("<>")
        sha = FETCHED_RE.match(revision_cell).group("sha")
        if self.opts.fetched is None:
            return "a fetched row needs --fetched DIR"
        copy, refused = fetched_path(self.opts.fetched, url)
        if copy is None:
            return f"fetched copy of {url} refused: {refused}"
        try:
            data = copy.read_bytes()
        except OSError:
            return f"no fetched copy of {url} ({copy.parent.name}/{copy.name} under --fetched)"
        digest = hashlib.sha256(data).hexdigest()
        if not digest.startswith(sha):
            return f"the fetched copy's sha256 begins {digest[:16]}, not {sha}"
        lines = split_lines(data.decode("utf-8", errors="replace"))
        rng = f"{span[0]}" if span[0] == span[1] else f"{span[0]}-{span[1]}"
        return anchor_problem(lines, span[0], span[1], anchor, f"{url}:{rng} in its fetched copy", url)

    def check_index_row(self, row: IndexRow) -> str | None:
        _, _, location, anchor, revision_cell, mark = row.cells
        loc, want = code_span(location), code_span(anchor)
        if mark == "run":
            cwd = self.top or self.path.resolve().parent
            return check_run(loc, want, self.opts.placeholders, cwd)
        if mark == "fetched":
            return self.check_fetched(loc, want, revision_cell)
        return self.check_read(loc, want, revision_cell)

    def index_checks(self, lines: list[str]) -> Iterator[tuple[str | None, int, str | None]]:
        rows, outside = read_index(lines, self.opts.heading)
        seen: dict[str, int] = {}
        for row in rows:
            ident = row.cells[0] if row.cells and row.cells[0] else "(no id)"
            problem = malformed(row)
            if problem is None and ident in seen:
                problem = f"duplicate id, first on line {seen[ident]}"
            seen.setdefault(ident, row.line_no)
            if problem is None:
                problem = guarded(self.check_index_row, row)
            yield ident, row.line_no, problem
        for line_no in outside:
            yield None, line_no, "row outside the table"

    def marker_checks(self, lines: list[str]) -> Iterator[tuple[str | None, int, str | None]]:
        """The marker format's rows (the SDK's tools/claims.py); its failure lines are P3b's cases C5 to C8."""
        revs: dict[str, str] = {}
        for n, line in enumerate(lines, 1):
            m = MARKER_RE.match(line)
            if m:
                for item in m.group(1).split():
                    name, sep, rev = item.partition("=")
                    if not sep or not name or not rev:
                        yield "marker", n, f"malformed marker item {item!r}: want NAME=REV"
                    else:
                        revs[name] = rev
                break
        revs.update(self.opts.revs)
        for n, line in enumerate(lines, 1):
            m = MARKER_ROW_RE.match(line)
            if m:
                yield m.group(1), n, guarded(self.check_marker_row, m.group(2), m.group(3), revs)

    def check_marker_row(self, where: str, text_cell: str, revs: dict[str, str]) -> str | None:
        cell = text_cell.strip()
        if not (cell.startswith("`") and cell.endswith("`") and len(cell) >= 2):
            return f"the text cell is not code: {cell!r}"
        want = code_span(cell)
        parts = where.split(":")
        if len(parts) not in (2, 3) or not parts[-1].isdigit() or int(parts[-1]) < 1:
            return f"malformed location `{where}`: want path:N or name:path:N"
        name = parts[0] if len(parts) == 3 else "self"
        rel, num = parts[-2], int(parts[-1])
        refused = repo_name_problem(name)
        if refused:
            return refused
        repo = self.repo(name)
        if repo is None:
            return f"no checkout of {name} (pass --repo {name}=DIR)"
        rev = revs.get(name)
        if rev is None:
            return f"no revision for {name} (add it to the claims marker or pass --rev {name}=REV)"
        data, problem = self.at_revision(repo, name, rev, rel)
        if problem:
            return problem
        lines = split_lines(data.decode("utf-8", errors="replace"))
        got = lines[num - 1] if num <= len(lines) else ""
        if want in got:
            return None
        found = [i + 1 for i, line in enumerate(lines) if want in line]
        return f"line {num} is {got.strip()[:90]!r}; text found at {found}" if found else \
            f"line {num} is {got.strip()[:90]!r}; text found nowhere in {rel}"


def report(record: str, checks: Iterator[tuple[str | None, int, str | None]]) -> tuple[int, int]:
    """Print a FAIL line for each failing check, going on to the next; (checks, failures)."""
    total = failed = 0
    for ident, line_no, problem in checks:
        total += 1
        if problem:
            failed += 1
            label = f"{ident} (line {line_no})" if ident is not None else f"line {line_no}"
            print(f"FAIL {record}: {label}: {problem}", flush=True)
    return total, failed


def check_record(shown: str, opts: Options, git: Git) -> int:
    """Check one record; its exit status (0, 1 or 2)."""
    path = Path(shown)
    if not path.is_file():
        print(f"check_claims.py: {shown}: not a file", file=sys.stderr, flush=True)
        return 2
    try:
        data = path.read_bytes()
    except OSError as exc:
        print(f"check_claims.py: {shown}: cannot read: {exc.strerror or exc}", file=sys.stderr, flush=True)
        return 2
    try:
        text = data.decode("utf-8")
    except UnicodeDecodeError as exc:
        print(f"check_claims.py: {shown}: not UTF-8 at byte {exc.start}", file=sys.stderr, flush=True)
        return 2
    lines = split_lines(text)
    found = formats_in(lines)
    if opts.fmt:
        fmt = opts.fmt
    elif len(found) > 1:
        print(f"check_claims.py: {shown}: holds both formats, marker and index; pass --format marker or "
              "--format index", file=sys.stderr, flush=True)
        return 2
    else:
        fmt = found[0] if found else None
    rec = Record(path, opts, git)
    checks = rec.index_checks(lines) if fmt == "index" else rec.marker_checks(lines) if fmt == "marker" else iter(())
    total, failed = report(shown, checks)
    if not total:
        print(f"FAIL {shown}: no evidence rows", flush=True)
        failed = 1
    print(f"claims: {shown}: {total - failed if total else 0} of {total} pass", flush=True)
    return 1 if failed else 0


def main(argv: list[str] | None = None) -> int:
    refusal = check_python(sys.version_info)
    if refusal:
        print(refusal, file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("records", nargs="*", metavar="RECORD", help="a record whose evidence rows are checked")
    ap.add_argument("--format", choices=("marker", "index"), help="the format to read, for a record holding both")
    ap.add_argument("--repo", action="append", default=[], metavar="NAME=DIR", help="a repository's checkout")
    ap.add_argument("--rev", action="append", default=[], metavar="NAME=REV",
                    help="read that repository's rows at REV, not at their pinned revision")
    ap.add_argument("--search", action="append", default=[], metavar="DIR",
                    help="look for a repository NAME as DIR/NAME (default: beside the record's top-level, and one up)")
    ap.add_argument("--fetched", metavar="DIR", help="the directory of fetched copies")
    ap.add_argument("--placeholder", action="append", default=[], metavar="NAME=VALUE",
                    help="a <name> in a run row's command, and what it stands for")
    ap.add_argument("--heading", metavar="TEXT", help="read only the index tables under a heading of this text")
    ap.add_argument("--self-test", action="store_true", help="test this script on fixture repositories and records")
    ap.add_argument("--full", action="store_true",
                    help="with --self-test: run every case under every self-plant (CI), not own case and neighbours")
    ap.add_argument("--budget", type=float, metavar="SECONDS",
                    help="with --self-test: fail when it takes longer, in seconds")
    args = ap.parse_args(argv)
    if not args.self_test and (args.full or args.budget is not None):
        print("check_claims.py: --full and --budget go with --self-test", file=sys.stderr)
        return 2
    if args.self_test and (args.records or args.format or args.repo or args.rev or args.search or args.fetched
                           or args.placeholder or args.heading):
        print("check_claims.py: --self-test takes only --full and --budget", file=sys.stderr)
        return 2
    if args.self_test:
        return self_test(args.budget, args.full)
    print(f"check_claims.py: go-shared {revision()}", flush=True)
    if not args.records:
        ap.print_usage(sys.stderr)
        return 2
    try:
        opts = Options(fmt=args.format, repos={k: Path(v) for k, v in pairs(args.repo, "--repo").items()},
                       revs=pairs(args.rev, "--rev"), search=[Path(s) for s in args.search],
                       fetched=Path(args.fetched) if args.fetched else None,
                       placeholders=pairs(args.placeholder, "--placeholder"), heading=args.heading)
    except ValueError as exc:
        print(f"check_claims.py: {exc}", file=sys.stderr)
        return 2
    bad_names = [name for name in opts.placeholders if not PLACEHOLDER_RE.fullmatch(name)]
    if bad_names:  # a bare name would be replaced wherever its text appears in a command (0004-MADR C45)
        print(f"check_claims.py: --placeholder wants <name>=VALUE, not {bad_names[0]!r}: <name> is letters, digits, "
              "- or _ in angle brackets", file=sys.stderr)
        return 2
    git = Git()
    worst = 0
    try:
        for shown in args.records:
            worst = max(worst, check_record(shown, opts, git))
    except OSError as exc:  # git cannot be run
        print(f"check_claims.py: cannot run git: {exc.strerror or exc}", file=sys.stderr)
        return 2
    return worst

# --- self-test --------------------------------------------------------------------------------------------------

FIXTURE_GIT = ["-c", "user.name=fixture", "-c", "user.email=fixture@invalid", "-c", "commit.gpgsign=false",
               "-c", "core.autocrlf=false", "-c", "init.defaultBranch=main"]
A_TXT = "first line\nsecond: the anchor\nthird line\n"
SEPS_TXT = "one\ntwo\x0cmid\u2028more\nthe anchor three\n"
CRLF_TXT = "alpha\r\nbeta\r\nthe anchor three\r\n"
PIPES_TXT = ('if !seen[id] && (f.Cwd == "" || s.cwd == f.Cwd) {\n'
             "The Agent **MUST NOT** send `subagent_update` unless the Client advertised `subagents`.\n"
             '\tError *Error `json:"error,omitempty"`\n')
R_FIRST = "alpha\nbeta\ngamma\ndelta\n"
R_SECOND = "alpha\nnew line\nbeta\ndelta\n"
PAGE_URL = "https://example.com/page.md"
PAGE_TEXT = "# Page\n\nThe spec **MUST** say this.\n"
W1_URL = "https://agentclientprotocol.com/protocol/v1/subagents.md"
W1_TEXT = "# Subagents\n\nThe Agent **MUST NOT** send `subagent_update` unless the Client advertised `subagents`.\n"
ARGV_PY = ("import json, os, sys\n"
           "args = sys.argv[1:]\n"
           "plural = '' if len(args) == 1 else 's'\n"
           "print(str(len(args)) + ' arg' + plural + ': ' + json.dumps(args))\n"
           "with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'argv.json'), 'w') as fh:\n"
           "    fh.write(json.dumps(args))\n")
SLEEP_PY = ("import os, time\n"
            "with open(os.path.join(os.path.dirname(os.path.abspath(__file__)), 'sleep.pid'), 'w') as fh:\n"
            "    fh.write(str(os.getpid()))\n"
            "time.sleep(30)\n")
EMIT_PY = "import sys\nsys.stdout.buffer.write(bytes([0xff, 0x6f, 0x6b, 0x0a]))\n"
# C44's stand-in for git: `hang.py SUB ARGS...` hangs (recording its process id) when ARGS is `-C DIR SUB ...`, and
# otherwise runs the real git with ARGS, so that only the one git subcommand under test outlives the limit.
HANG_PY = ("import os, subprocess, sys, time\n"
           "sub, args = sys.argv[1], sys.argv[2:]\n"
           "if len(args) > 2 and args[2] == sub:\n"
           "    here = os.path.dirname(os.path.abspath(__file__))\n"
           "    with open(os.path.join(here, 'hang.pid'), 'w') as fh:\n"
           "        fh.write(str(os.getpid()))\n"
           "    with open(os.path.join(here, 'hang.count'), 'a') as fh:\n"
           "        fh.write('x')\n"
           "    time.sleep(10)\n"
           "    sys.exit(1)\n"
           "sys.exit(subprocess.run(['git', *args]).returncode)\n")
HEADER = "| Id | Claim | Location | Anchor | Revision | Mark |\n| :--- | :--- | :--- | :--- | :--- | :--- |\n"
RUN_NOTE = "this host"


def write_bytes(path: Path, data: bytes) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_bytes(data)


def fixture_git(ctx: "Context", repo: Path, *args: str) -> str:
    proc = subprocess.run(["git", *FIXTURE_GIT, "-c", f"core.hooksPath={ctx.nohooks}", *args], cwd=repo,
                          capture_output=True, check=True)
    return proc.stdout.decode("utf-8", errors="replace").strip()


class Context:
    """What the cases share: a fixture repository, a two-commit repository, fetched copies and helper scripts."""

    def __init__(self, root: Path) -> None:
        self.root = root
        self.count = 0
        self.nohooks = root / "no-hooks"
        self.nohooks.mkdir()
        self.fix = root / "fix"
        self.fix.mkdir()
        fixture_git(self, self.fix, "init", "-q")
        for name, data in (("a.txt", A_TXT.encode()), ("wt.txt", b"committed text\n"),
                           ("latin.txt", b"\xff line one\nthe anchor\n"), ("seps.txt", SEPS_TXT.encode()),
                           ("crlf.txt", CRLF_TXT.encode()), ("pipes.txt", PIPES_TXT.encode()),
                           ("dir/inner.txt", b"inside\n")):
            write_bytes(self.fix / name, data)
        fixture_git(self, self.fix, "add", "-A")
        fixture_git(self, self.fix, "commit", "-q", "-m", "one")
        first = fixture_git(self, self.fix, "rev-parse", "HEAD")
        fixture_git(self, self.fix, "update-index", "--add", "--cacheinfo", f"160000,{first},sub")
        fixture_git(self, self.fix, "commit", "-q", "-m", "two: a gitlink")
        self.head = fixture_git(self, self.fix, "rev-parse", "HEAD")
        write_bytes(self.fix / "wt.txt", b"line one\nworking-tree anchor\n")  # a working-tree edit (C10)
        self.helpers = self.fix / "helpers"
        for name, text in (("argv.py", ARGV_PY), ("sleep.py", SLEEP_PY), ("emit.py", EMIT_PY), ("hang.py", HANG_PY)):
            write_bytes(self.helpers / name, text.encode())
        self.rev2 = root / "rev2"
        self.rev2.mkdir()
        fixture_git(self, self.rev2, "init", "-q")
        write_bytes(self.rev2 / "r.txt", R_FIRST.encode())
        fixture_git(self, self.rev2, "add", "-A")
        fixture_git(self, self.rev2, "commit", "-q", "-m", "first")
        self.rev2_first = fixture_git(self, self.rev2, "rev-parse", "HEAD")
        write_bytes(self.rev2 / "r.txt", R_SECOND.encode())
        fixture_git(self, self.rev2, "commit", "-q", "-a", "-m", "second: beta moved, gamma deleted")
        self.fetched = root / "fetched"
        write_bytes(self.fetched / "page" / "page.md", PAGE_TEXT.encode())
        write_bytes(self.fetched / "protocol__v1__subagents" / "protocol__v1__subagents.md", W1_TEXT.encode())
        self.page_sha = hashlib.sha256(PAGE_TEXT.encode()).hexdigest()[:16]
        self.w1_sha = hashlib.sha256(W1_TEXT.encode()).hexdigest()[:16]

    @property
    def at(self) -> str:
        return f"self `{self.head}`"

    def scratch(self, name: str) -> Path:
        self.count += 1
        path = self.root / f"{self.count:04d}-{name}"
        path.mkdir()
        return path

    def record(self, name: str, rows: list[str], repo: Path | None = None, tail: str = "") -> Path:
        """A record holding one evidence index, written inside repo (the fixture by default) so that `self` is it."""
        text = f"# {name}\n\n## Evidence index\n\n{HEADER}" + "".join(r + "\n" for r in rows) + tail + "\n## After\n"
        return self.write(name, text, repo)

    def write(self, name: str, text: str, repo: Path | None = None) -> Path:
        path = (repo or self.fix) / "records" / f"{name}.md"
        write_bytes(path, text.encode("utf-8"))
        return path


def span(text: str) -> str:
    text = text.replace("|", "\\|")
    return f"`` {text} ``" if "`" in text else f"`{text}`"


def row(rid: str, loc: str, anchor: str, revision: str, mark: str = "read") -> str:
    return f"| {rid} | a claim | {span(loc)} | {span(anchor)} | {revision} | {mark} |"


def run_main(mod: ModuleType, argv: list[object]) -> tuple[int | None, str, str]:
    """Run mod.main in this process, capturing its output; an exception is rc None with its traceback."""
    out, err = io.StringIO(), io.StringIO()
    rc: int | None
    with contextlib.redirect_stdout(out), contextlib.redirect_stderr(err):
        try:
            rc = mod.main([str(a) for a in argv])
        except SystemExit as exc:
            rc = exc.code if isinstance(exc.code, int) else 2
        except Exception:  # a planted script that crashes is reported by its case
            rc = None
            err.write(traceback.format_exc())
    return rc, out.getvalue(), err.getvalue()


def fails(out: str) -> list[str]:
    return [line for line in out.splitlines() if line.startswith("FAIL ")]


def expect(cond: bool, what: str, out: str = "", err: str = "") -> str | None:
    if cond:
        return None
    return f"{what}; stdout {first_line(out)!r}; FAIL lines {fails(out)!r}; stderr {first_line(err)!r}"


def each(mod: ModuleType, records: list[Path], wants: list[str], *flags: object) -> str | None:
    """Run every record in one command; each must give exactly one FAIL line, holding its own wanted text."""
    rc, out, err = run_main(mod, [*records, *flags])
    lines = fails(out)
    got = [[ln for ln in lines if ln.startswith(f"FAIL {rec}:")] for rec in records]
    ok = rc == 1 and len(lines) == len(records) and all(len(g) == 1 and w in g[0] for g, w in zip(got, wants))
    return expect(ok, f"exit {rc}; want 1 with one FAIL line per record holding {wants}", out, err)


def case_c1(mod: ModuleType, ctx: Context) -> str | None:
    old = mod.check_python((3, 11, 0))
    new = mod.check_python((3, 12, 0))
    return expect(bool(old) and "3.12" in old and new is None, f"check_python gave {old!r} and {new!r}")


def case_c2(mod: ModuleType, ctx: Context) -> str | None:
    for target in (ctx.fix / "records" / "no-such-record.md", ctx.scratch("c2-a-directory")):
        rc, out, err = run_main(mod, [target])
        if rc != 2 or f"{target}: not a file" not in err:
            return expect(False, f"{target.name}: exit {rc}; want 2 and '<record>: not a file' on stderr", out, err)
    return None


def case_c3(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C3\n\n<!-- claims: self={ctx.head} -->\n\n## Marker rows\n\n| Id | Claim | Location | Text |\n"
            "| :--- | :--- | :--- | :--- |\n| E1 | a line | `a.txt:2` | `the anchor` |\n\n## Evidence index\n\n"
            f"{HEADER}{row('IX1', 'a.txt:3', 'third line', ctx.at)}\n")
    rec = ctx.write("c3", text)
    rc, out, err = run_main(mod, [rec])
    if rc != 2 or "marker" not in err or "index" not in err:
        return expect(False, f"no --format: exit {rc}; want 2 naming both formats", out, err)
    for fmt in ("index", "marker"):
        rc, out, err = run_main(mod, [rec, "--format", fmt])
        if rc != 0 or f"claims: {rec}: 1 of 1 pass" not in out:
            return expect(False, f"--format {fmt}: exit {rc}; want 0 and 1 of 1 pass", out, err)
    return None


def case_c3b(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C3b\n\n<!-- claims: self={ctx.head} -->\n\n## Evidence index\n\n| Id | Claim | Location | Text |\n"
            "| :--- | :--- | :--- | :--- |\n| E1 | a line | `a.txt:2` | `the anchor` |\n"
            "| E2 | another | `a.txt:1` | `first line` |\n")
    rec = ctx.write("c3b", text)
    rc, out, err = run_main(mod, [rec])
    return expect(rc == 0 and f"claims: {rec}: 2 of 2 pass" in out and not fails(out),
                  f"exit {rc}; want 0 and 2 of 2 pass, read as the marker format", out, err)


def case_c4(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.write("c4", "# C4\n\n## Notes\n\nProse only, and no evidence.\n")
    rc, out, err = run_main(mod, [rec])
    return expect(rc == 1 and f"FAIL {rec}: no evidence rows" in out, f"exit {rc}; want 1 and no evidence rows",
                  out, err)


def case_c9(mod: ModuleType, ctx: Context) -> str | None:
    good = ctx.record("c9-good", [row("P1", "a.txt:1-3", "third line", ctx.at), row("P2", "a.txt:2", "the anchor", ctx.at)])
    absent = ctx.record("c9-absent", [row("P3", "a.txt:1", "not on any line", ctx.at)])
    past = ctx.record("c9-past", [row("P4", "a.txt:9", "first line", ctx.at)])
    problem = each(mod, [absent, past], [f"anchor not on a.txt:1 at self {ctx.head}", "line 9 past the end of a.txt"])
    if problem:
        return problem
    rc, out, err = run_main(mod, [good])
    return expect(rc == 0 and f"claims: {good}: 2 of 2 pass" in out, f"in range: exit {rc}; want 0", out, err)


def case_c10(mod: ModuleType, ctx: Context) -> str | None:
    dir_link(ctx.fix / "inlink", ctx.fix / "dir")  # a link that stays inside the tree is read through (C41)
    good = ctx.record("c10-good", [row("W1", "wt.txt:2", "working-tree anchor", "self working tree"),
                                   row("W3", "inlink/inner.txt:1", "inside", "self working tree")])
    bad = ctx.record("c10-bad", [row("W2", "wt.txt:1", "committed text", "self working tree")])
    rc, out, err = run_main(mod, [good])
    if rc != 0 or f"claims: {good}: 2 of 2 pass" not in out:
        return expect(False, f"the working tree's line: exit {rc}; want 0", out, err)
    return each(mod, [bad], ["anchor not on wt.txt:1 in self's working tree"])


def case_c11(mod: ModuleType, ctx: Context) -> str | None:
    other = ("1" if ctx.page_sha[0] == "0" else "0") + ctx.page_sha[1:]
    loc = f"<{PAGE_URL}>:3"
    digest = ctx.record("c11-digest", [row("F1", loc, "**MUST** say", f"fetched 2026-12-16, sha256 `{other}`", "fetched")])
    missing = ctx.record("c11-missing", [row("F2", "<https://example.com/gone.md>:1", "x",
                                             f"fetched 2026-12-16, sha256 `{ctx.page_sha}`", "fetched")])
    good = ctx.record("c11-good", [row("F3", loc, "**MUST** say", f"fetched 2026-12-16, sha256 `{ctx.page_sha}`",
                                       "fetched")])
    problem = each(mod, [digest, missing], ["sha256", "no fetched copy of https://example.com/gone.md"],
                   "--fetched", ctx.fetched)
    return problem or each(mod, [good], ["a fetched row needs --fetched DIR"])


def case_c12(mod: ModuleType, ctx: Context) -> str | None:
    rows = [row("X1", "git cat-file -e HEAD:none.txt", "exit=128", RUN_NOTE, "run"),
            row("X2", "git diff --cached", "(empty)", RUN_NOTE, "run"),
            row("X3", "git log --format=commit-%h", "^commit-", RUN_NOTE, "run"),
            row("X4", "git rev-parse --is-inside-work-tree", "true", RUN_NOTE, "run"),
            row("X5", "python3 helpers/argv.py a ; b", '3 args: ["a", ";", "b"]', RUN_NOTE, "run"),
            row("X6", "echo hello", "hello", RUN_NOTE, "run")]
    rec = ctx.record("c12", rows)
    rc, out, err = run_main(mod, [rec])
    lines = fails(out)
    if not (rc == 1 and len(lines) == 1 and "X6" in lines[0] and "command echo not allowed" in lines[0]
            and f"claims: {rec}: 5 of 6 pass" in out):
        return expect(False, f"exit {rc}; want 1, X6 alone failing as not allowed, 5 of 6 pass", out, err)
    wrong = [("exit=128", "git cat-file -e HEAD:a.txt", "exit 0, want 128"),
             ("(empty)", "git rev-parse --is-inside-work-tree", "want none"),
             ("^nope-", "git log --format=commit-%h", "do not start with 'nope-'"),
             ("false", "git rev-parse --is-inside-work-tree", "'false' not in the output")]
    records = [ctx.record(f"c12-wrong-{i}", [row(f"Y{i}", cmd, anchor, RUN_NOTE, "run")])
               for i, (anchor, cmd, _) in enumerate(wrong)]
    return each(mod, records, [w for _, _, w in wrong])


def case_c13(mod: ModuleType, ctx: Context) -> str | None:
    short = ctx.record("c13-short", ["| M1 | a claim | `a.txt:1` | `first line` | read |"])
    dup = ctx.record("c13-dup", [row("D1", "a.txt:1", "first line", ctx.at), row("D1", "a.txt:2", "the anchor", ctx.at)])
    return each(mod, [short, dup], ["malformed row: 5 cells, want 6", "duplicate id"])


def case_c14(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.record("c14", [row("T1", "a.txt:1", "the anchor", ctx.at), row("T2", "a.txt:2", "first line", ctx.at),
                             row("T3", "a.txt:3", "third line", ctx.at)])
    rc, out, err = run_main(mod, [rec])
    lines = fails(out)
    return expect(rc == 1 and len(lines) == 2 and "T1 (line" in lines[0] and "T2 (line" in lines[1]
                  and f"claims: {rec}: 1 of 3 pass" in out, f"exit {rc}; want 1, T1 and T2 failing, 1 of 3 pass",
                  out, err)


def case_c20(mod: ModuleType, ctx: Context) -> str | None:
    loose = ctx.scratch("loose") / "check_claims.py"
    shutil.copy2(mod.__file__, loose)
    repo = ctx.scratch("versioned") / "gs"
    write_bytes(repo / "scripts" / "check_claims.py", Path(mod.__file__).read_bytes())
    fixture_git(ctx, repo, "init", "-q")
    fixture_git(ctx, repo, "add", "-A")
    fixture_git(ctx, repo, "commit", "-q", "-m", "versioned")
    head = fixture_git(ctx, repo, "rev-parse", "--short", "HEAD")
    lines = []
    for script in (loose, repo / "scripts" / "check_claims.py"):
        proc = subprocess.run([sys.executable, str(script), "absent.md"], cwd=ctx.scratch("cwd"),
                              capture_output=True, text=True)
        lines.append((proc.returncode, first_line(proc.stdout)))
    want = [(2, "check_claims.py: go-shared unversioned"), (2, f"check_claims.py: go-shared {head}")]
    return expect(len(head) >= 4 and [(rc, ln[:len(w)]) for (rc, ln), (_, w) in zip(lines, want)] == want,
                  f"first lines {lines}, want {want}")


def case_c21(mod: ModuleType, ctx: Context) -> str | None:
    env = {**os.environ, "PATH": "", SELFTEST_CHILD: "1"}
    try:
        proc = subprocess.run([sys.executable, str(mod.__file__), "--self-test"], cwd=ctx.scratch("c21"), env=env,
                              capture_output=True, text=True, timeout=60)
    except subprocess.TimeoutExpired:
        return "the child self-test did not end within 60 s"
    return expect(proc.returncode == 2 and "FAIL self-test: git must be on PATH" in proc.stdout,
                  f"exit {proc.returncode}; want 2 and the PATH line", proc.stdout, proc.stderr)


def case_c23(mod: ModuleType, ctx: Context) -> str | None:
    unknown = "0123456789abcdef0123456789abcdef01234567"
    records = [ctx.record("c23-file", [row("V1", "absent.txt:1", "x", ctx.at)]),
               ctx.record("c23-rev", [row("V2", "a.txt:1", "first line", f"self `{unknown}`")]),
               ctx.record("c23-tree", [row("V3", "absent.txt:1", "x", "self working tree")])]
    return each(mod, records, [f"absent.txt not at self {ctx.head}", f"revision {unknown} not in self",
                               "absent.txt not in self's working tree"])


def case_c24(mod: ModuleType, ctx: Context) -> str | None:
    records = [ctx.record("c24-moved", [row("Y1", "a.txt:2", "third line", ctx.at)]),
               ctx.record("c24-gone", [row("Y2", "a.txt:1", "a deleted anchor", ctx.at)]),
               ctx.record("c24-twice", [row("Y3", "a.txt:2", "line", ctx.at)])]
    return each(mod, records, ["; found at [3]", "; found nowhere in a.txt", "; found at [1, 3]"])


def case_c25(mod: ModuleType, ctx: Context) -> str | None:
    loc, anchor = "`a.txt:1`", "`first line`"
    records = [ctx.record("c25-id", [f"|  | a claim | {loc} | {anchor} | {ctx.at} | read |"]),
               ctx.record("c25-location", [f"| Z2 | a claim |  | {anchor} | {ctx.at} | read |"]),
               ctx.record("c25-anchor", [f"| Z3 | a claim | {loc} |  | {ctx.at} | read |"]),
               ctx.record("c25-mark", [f"| Z4 | a claim | {loc} | {anchor} | {ctx.at} | grep |"]),
               ctx.record("c25-revision", [f"| Z5 | a claim | {loc} | {anchor} | self {ctx.head} | read |"]),
               ctx.record("c25-fetched", [f"| Z6 | a claim | `<{PAGE_URL}>:3` | `say` | {ctx.at} | fetched |"]),
               ctx.record("c25-split", [row("Z7", "a.txt:1", "first line", ctx.at)],
                          tail="\n" + row("Z8", "a.txt:2", "the anchor", ctx.at) + "\n")]
    wants = ["(no id) (line 7): malformed row: the Id cell is empty", "malformed row: the Location cell is empty",
             "malformed row: the Anchor cell is empty", "malformed row: Mark 'grep' is not read, fetched or run",
             "malformed row: a read row's Revision", "malformed row: a fetched row's Revision",
             ": line 9: row outside the table"]
    return each(mod, records, wants, "--fetched", ctx.fetched)


def case_c26(mod: ModuleType, ctx: Context) -> str | None:
    cells = ["/a.txt:1", "C:/a.txt:1", "../a.txt:1", "dir\\a.txt:1"]
    records = [ctx.record(f"c26-{i}", [row(f"L{i}", loc, "first line", ctx.at)]) for i, loc in enumerate(cells)]
    wants = ["malformed location `/a.txt:1`: the path is absolute", "malformed location `C:/a.txt:1`: the path is absolute",
             "malformed location `../a.txt:1`: the path holds a .. component",
             "malformed location `dir\\a.txt:1`: the path holds a \\"]
    return each(mod, records, wants)


def case_c27(mod: ModuleType, ctx: Context) -> str | None:
    if os.name == "nt":
        value = str(ctx.scratch("c27"))  # the runner's temporary path, which holds backslashes
    else:
        target = ctx.scratch("c27") / "a b\\c"
        target.mkdir()
        value = str(target)
    (ctx.helpers / "argv.json").unlink(missing_ok=True)
    rec = ctx.record("c27", [row("A1", "python3 <fix>/argv.py <dir>", "1 arg", RUN_NOTE, "run")])
    rc, out, err = run_main(mod, [rec, "--placeholder", f"<fix>={ctx.helpers}", "--placeholder", f"<dir>={value}"])
    try:
        got = json.loads((ctx.helpers / "argv.json").read_text(encoding="utf-8"))
    except (OSError, ValueError):
        got = None
    return expect(rc == 0 and got == [value], f"exit {rc}, argv {got!r}; want 0 and [{value!r}]", out, err)


def case_c28(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.record("c28", [row("H1", "git -C <nobody> status", "exit=0", RUN_NOTE, "run")])
    return each(mod, [rec], ["placeholder <nobody> not given (--placeholder <nobody>=PATH)"])


def case_c29(mod: ModuleType, ctx: Context) -> str | None:
    pidfile = ctx.helpers / "sleep.pid"
    pidfile.unlink(missing_ok=True)
    rec = ctx.record("c29", [row("S1", "python3 helpers/sleep.py", "exit=0", RUN_NOTE, "run"),
                             row("S2", "git rev-parse --is-inside-work-tree", "true", RUN_NOTE, "run")])
    saved = mod.RUN_TIMEOUT
    mod.RUN_TIMEOUT = 2.0
    try:
        rc, out, err = run_main(mod, [rec])
    finally:
        mod.RUN_TIMEOUT = saved
    lines = fails(out)
    problem = expect(rc == 1 and len(lines) == 1 and "S1" in lines[0] and "timed out after 2 s" in lines[0]
                     and f"claims: {rec}: 1 of 2 pass" in out, f"exit {rc}; want 1, S1 timed out, 1 of 2 pass", out, err)
    return problem or process_gone(pidfile)


def process_gone(pidfile: Path, helper: str = "sleep.py") -> str | None:
    """None when the process the helper recorded is gone within 3 s; else why, after killing the survivor."""
    if not pidfile.is_file():
        return f"{helper} did not record its process"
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
    return f"the run's process {pid} survived its time limit"


def alive(pid: int) -> bool:
    if os.name == "nt":
        proc = subprocess.run(["tasklist", "/FI", f"PID eq {pid}", "/NH"], capture_output=True, text=True)
        return str(pid) in proc.stdout
    try:
        os.kill(pid, 0)
    except ProcessLookupError:
        return False
    except PermissionError:
        return True
    return True


def case_c30(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.record("c30", [row("N1", "a.txt:1", "first line", f"no-such-repo-c30 `{ctx.head}`")])
    return each(mod, [rec], ["no checkout of no-such-repo-c30 (pass --repo no-such-repo-c30=DIR)"])


def case_c31(mod: ModuleType, ctx: Context) -> str | None:
    data = b"# C31\n\nCaf\xe9, in Latin-1.\n"
    rec = ctx.fix / "records" / "c31-latin1.md"
    write_bytes(rec, data)
    rc, out, err = run_main(mod, [rec])
    want = f"check_claims.py: {rec}: not UTF-8 at byte {data.index(bytes([0xe9]))}"
    if rc != 2 or want not in err or fails(out):
        return expect(False, f"a Latin-1 record: exit {rc}; want 2 and {want!r}", out, err)
    good = ctx.record("c31-file", [row("U1", "latin.txt:2", "the anchor", ctx.at),
                                   row("U2", "latin.txt:2", "the anchor", "self working tree")])
    rc, out, err = run_main(mod, [good])
    return expect(rc == 0 and f"claims: {good}: 2 of 2 pass" in out, f"a 0xff byte in a file: exit {rc}; want 0",
                  out, err)


def case_c32(mod: ModuleType, ctx: Context) -> str | None:
    if mod.split_lines("a\r\nb\r\n") != ["a", "b"]:
        return f"split_lines kept a carriage return: {mod.split_lines(CRLF_TXT)!r}"
    rec = ctx.record("c32", [row("K1", "seps.txt:3", "the anchor three", ctx.at),
                             row("K2", "crlf.txt:3", "the anchor three", "self working tree")])
    rc, out, err = run_main(mod, [rec])
    return expect(rc == 0 and f"claims: {rec}: 2 of 2 pass" in out, f"exit {rc}; want 0, 2 of 2 pass", out, err)


def case_c33(mod: ModuleType, ctx: Context) -> str | None:
    rows = ['| G29 | escaped pipes | `pipes.txt:1` | `if !seen[id] && (f.Cwd == "" \\|\\| s.cwd == f.Cwd) {` | '
            f"{ctx.at} | read |",
            "| W1 | a double-backtick span | `pipes.txt:2` | ``The Agent **MUST NOT** send `subagent_update` unless "
            f"the Client advertised `subagents`.`` | {ctx.at} | read |",
            f'| K38 | a padded span | `pipes.txt:3` | `` Error *Error `json:"error,omitempty"` `` | {ctx.at} | read |']
    rec = ctx.record("c33", rows)
    rc, out, err = run_main(mod, [rec])
    return expect(rc == 0 and f"claims: {rec}: 3 of 3 pass" in out, f"exit {rc}; want 0, 3 of 3 pass", out, err)


def case_c34(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.record("c34", [f"| W1 | a fetched page | `<{W1_URL}>:3` | ``The Agent **MUST NOT** send "
                             f"`subagent_update` unless the Client advertised `subagents`.`` | "
                             f"fetched 2026-11-28, sha256 `{ctx.w1_sha}` | fetched |"])
    rc, out, err = run_main(mod, [rec, "--fetched", ctx.fetched])
    return expect(rc == 0 and f"claims: {rec}: 1 of 1 pass" in out, f"exit {rc}; want 0, 1 of 1 pass", out, err)


def case_c35(mod: ModuleType, ctx: Context) -> str | None:
    pinned = f"self `{ctx.rev2_first}`"
    page = f"fetched 2026-12-16, sha256 `{ctx.page_sha}`"
    moved = ctx.record("c35-moved", [row("R1", "r.txt:2", "beta", pinned), row("R3", "r.txt:1", "alpha", pinned),
                                     row("RR", "git rev-parse --is-inside-work-tree", "true", RUN_NOTE, "run"),
                                     row("RF", f"<{PAGE_URL}>:3", "**MUST** say", page, "fetched")], repo=ctx.rev2)
    gone = ctx.record("c35-gone", [row("R2", "r.txt:3", "gamma", pinned), row("R4", "r.txt:4", "delta", pinned)],
                      repo=ctx.rev2)
    rc, out, err = run_main(mod, [moved, gone, "--fetched", ctx.fetched])
    if rc != 0 or fails(out):
        return expect(False, f"pinned: exit {rc}; want 0", out, err)
    problem = each(mod, [moved, gone], ["R1 (line 7): anchor not on r.txt:2 at self HEAD; found at [3]",
                                        "R2 (line 7): anchor not on r.txt:3 at self HEAD; found nowhere in r.txt"],
                   "--fetched", ctx.fetched, "--rev", "self=HEAD")
    if problem:
        return problem
    rc, out, err = run_main(mod, [moved, gone, "--fetched", ctx.fetched, "--rev", "self=HEAD"])
    return expect(f"claims: {moved}: 3 of 4 pass" in out and f"claims: {gone}: 1 of 2 pass" in out,
                  "with --rev: want 3 of 4 and 1 of 2 pass", out, err)


def case_c36(mod: ModuleType, ctx: Context) -> str | None:
    cells = ["a.txt", "a.txt:", "a.txt:0", "a.txt:x", "a.txt:9-3"]
    records = [ctx.record(f"c36-{i}", [row(f"Q{i}", loc, "first line", ctx.at)]) for i, loc in enumerate(cells)]
    wants = ["malformed location `a.txt`: no line part", "malformed location `a.txt:`: no line number",
             "malformed location `a.txt:0`: lines count from 1", "malformed location `a.txt:x`: the line part 'x'",
             "malformed location `a.txt:9-3`: the range 9-3 is reversed"]
    return each(mod, records, wants)


def case_c37(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.record("c37", [row("O1", "python3 helpers/emit.py", "ok", RUN_NOTE, "run")])
    rc, out, err = run_main(mod, [rec])
    return expect(rc == 0 and f"claims: {rec}: 1 of 1 pass" in out, f"exit {rc}; want 0, 1 of 1 pass", out, err)


def case_c38(mod: ModuleType, ctx: Context) -> str | None:
    records = [ctx.record("c38-tree", [row("B1", "dir:1", "inside", ctx.at)]),
               ctx.record("c38-gitlink", [row("B2", "sub:1", "x", ctx.at)]),
               ctx.record("c38-wt", [row("B3", "dir:1", "inside", "self working tree")])]
    return each(mod, records, [f"dir is not a file at self {ctx.head}", f"sub is not a file at self {ctx.head}",
                               "dir is not a file in self's working tree"])


def case_c39(mod: ModuleType, ctx: Context) -> str | None:
    index = row("R3", "r.txt:1", "alpha", f"self `{ctx.rev2_first}`")
    retired = ("\n## Retired evidence\n\n| Id | Claim | Location | Anchor | Retired | Reason |\n"
               "| :--- | :--- | :--- | :--- | :--- | :--- |\n"
               "| R2 | gamma | `r.txt:3` | `gamma` | 2026-12-16 | deleted in the second commit |\n")
    kept = ctx.record("c39-retired", [index], repo=ctx.rev2, tail=retired)
    back = ctx.record("c39-back", [index, row("R2", "r.txt:3", "gamma", "self `HEAD`")], repo=ctx.rev2)
    rc, out, err = run_main(mod, [kept, "--rev", "self=HEAD"])
    if rc != 0 or fails(out):
        return expect(False, f"the row retired: exit {rc}; want 0", out, err)
    return each(mod, [back], ["R2 (line 8): anchor not on r.txt:3 at self HEAD"], "--rev", "self=HEAD")


def dir_link(link: Path, target: Path) -> None:
    """A link to a directory, made once: a symlink on POSIX, a junction on Windows, which needs no privilege."""
    if os.path.lexists(link):
        return
    if os.name == "nt":
        subprocess.run(["cmd", "/c", "mklink", "/J", str(link), str(target)], capture_output=True, check=True)
    else:
        os.symlink(target, link, target_is_directory=True)


def case_c41(mod: ModuleType, ctx: Context) -> str | None:
    outside = ctx.root / "outside"
    write_bytes(outside / "secret.txt", b"secret anchor\n")
    dir_link(ctx.fix / "linkdir", outside)
    records = [ctx.record("c41-dir", [row("E1", "linkdir/secret.txt:1", "secret anchor", "self working tree")])]
    wants = ["E1 (line 7): linkdir/secret.txt resolves outside self's working tree"]
    if os.name != "nt":  # a file symlink needs a privilege on Windows; the directory junction above does not
        if not os.path.lexists(ctx.fix / "link.txt"):
            os.symlink(os.path.join("..", "outside", "secret.txt"), ctx.fix / "link.txt")
        records.append(ctx.record("c41-file", [row("E2", "link.txt:1", "secret anchor", "self working tree")]))
        wants.append("E2 (line 7): link.txt resolves outside self's working tree")
    return each(mod, records, wants)  # a link that stays inside is C10's input, read through


def case_c42(mod: ModuleType, ctx: Context) -> str | None:
    pages = ctx.root / "outside-pages"
    write_bytes(pages / "out.md", PAGE_TEXT.encode())
    write_bytes(ctx.root / "...md", PAGE_TEXT.encode())  # where the copy of a URL whose path is `..` would be read
    dir_link(ctx.fetched / "out", pages)
    revision_cell = f"fetched 2026-12-16, sha256 `{ctx.page_sha}`"
    urls = ["https://example.com/..", "https://example.com/a\\b.md", "https://example.com/C:/x.md",
            "https://example.com/out.md"]
    records = [ctx.record(f"c42-{i}", [row(f"J{i}", f"<{url}>:3", "**MUST** say", revision_cell, "fetched")])
               for i, url in enumerate(urls)]
    wants = ["fetched copy of https://example.com/.. refused: its slug `..` is . or ..",
             "fetched copy of https://example.com/a\\b.md refused: its slug `a\\b` holds a \\",
             "fetched copy of https://example.com/C:/x.md refused: its slug starts with a drive letter",
             "fetched copy of https://example.com/out.md refused: its path resolves outside --fetched"]
    return each(mod, records, wants, "--fetched", ctx.fetched)


def case_c43(mod: ModuleType, ctx: Context) -> str | None:
    up = ctx.record("c43-up", [row("N2", "a.txt:1", "first line", f".. `{ctx.head}`")])
    here = ctx.record("c43-here", [row("N3", "a.txt:1", "first line", f". `{ctx.head}`")])
    # Each search directory, joined with `..` or `.`, is the fixture's own checkout: unrefused, both rows pass.
    return each(mod, [up, here], ["N2 (line 7): repository name '..' refused", "N3 (line 7): repository name '.' refused"],
                "--search", ctx.fix / "records", "--search", ctx.fix)


def case_c44(mod: ModuleType, ctx: Context) -> str | None:
    pidfile = ctx.helpers / "hang.pid"
    pidfile.unlink(missing_ok=True)
    hang = [sys.executable, str(ctx.helpers / "hang.py")]
    # Two records of one checkout, read in one run: the first's git call hangs, the second's is not run.
    rec = ctx.record("c44", [row("H1", "a.txt:1", "first line", ctx.at),
                             row("H3", "git rev-parse --is-inside-work-tree", "true", RUN_NOTE, "run")])
    later = ctx.record("c44-later", [row("H2", "a.txt:2", "the anchor", ctx.at)])
    top = ctx.record("c44-top", [row("H4", "a.txt:1", "first line", ctx.at)])
    top2 = ctx.record("c44-top2", [row("H5", "a.txt:1", "first line", ctx.at)])
    counts = ctx.helpers / "hang.count"
    saved = getattr(mod, "GIT", None), getattr(mod, "GIT_TIMEOUT", None)
    try:
        mod.GIT, mod.GIT_TIMEOUT = [*hang, "cat-file"], 2.0
        rc, out, err = run_main(mod, [rec, later])
        lines = fails(out)
        problem = expect(rc == 1 and len(lines) == 2 and "H1 (line 7): git cat-file timed out after 2 s" in lines[0]
                         and "H2 (line 7): not run: git cat-file timed out after 2 s earlier" in lines[1]
                         and f"claims: {rec}: 1 of 2 pass" in out,
                         f"a hung git cat-file: exit {rc}; want 1, H1 timed out, H2 not run, H3 passing", out, err)
        problem = problem or process_gone(pidfile, "hang.py")
        if problem:
            return problem
        mod.GIT = [*hang, "rev-parse"]
        counts.unlink(missing_ok=True)
        rc, out, err = run_main(mod, [top, top2])
        lines = fails(out)
        ran = len(counts.read_text()) if counts.exists() else 0
        problem = expect(rc == 1 and len(lines) == 2 and "H4 (line 7): git rev-parse timed out after 2 s, finding "
                         "the record's top-level" in lines[0] and "H5 (line 7): not run: git rev-parse timed out" in lines[1]
                         and ran <= 2,  # the revision line's call (C20's plant drops it), then the first record's only
                         f"a hung git rev-parse: exit {rc}, run {ran} times; want 1, H4 timed out finding the top-level, "
                         "H5 not run, git run at most twice (the revision line, one record)", out, err)
        if problem:
            return problem
        got = mod.revision()  # called directly, so that C20's plant (no first line) does not reach this case
        return expect(got == "unknown (git rev-parse timed out after 2 s)", f"the revision line read {got!r}")
    finally:
        mod.GIT, mod.GIT_TIMEOUT = saved


def case_c45(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.record("c45", [row("PH1", "a.txt:1", "first line", ctx.at)])
    for value in ("gobble=.", "<a b>=x", "<>=x"):
        rc, out, err = run_main(mod, [rec, "--placeholder", value])
        name = value.rpartition("=")[0]
        if rc != 2 or f"--placeholder wants <name>=VALUE, not {name!r}" not in err or "claims:" in out:
            return expect(False, f"--placeholder {value}: exit {rc}; want 2 and the usage line, no row checked",
                          out, err)
    return None


CASES = {
    "C1": case_c1, "C2": case_c2, "C3": case_c3, "C3b": case_c3b, "C4": case_c4, "C9": case_c9, "C10": case_c10,
    "C11": case_c11, "C12": case_c12, "C13": case_c13, "C14": case_c14, "C20": case_c20, "C21": case_c21,
    "C23": case_c23, "C24": case_c24, "C25": case_c25, "C26": case_c26, "C27": case_c27, "C28": case_c28,
    "C29": case_c29, "C30": case_c30, "C31": case_c31, "C32": case_c32, "C33": case_c33, "C34": case_c34,
    "C35": case_c35, "C36": case_c36, "C37": case_c37, "C38": case_c38, "C39": case_c39, "C41": case_c41,
    "C42": case_c42, "C43": case_c43, "C44": case_c44, "C45": case_c45,
}

# Each row's plant: one change to a copy of this script, after which that row's case, and no other, must report a
# problem (0004-MADR A10). Each anchor is split so that this table does not hold it too. The last field is the
# plant's declared neighbours (0004-MADR C2): cases that run the code it changes, which must still hold.
# `--self-test` runs each plant against its own case and its neighbours; `--self-test --full` runs it against every
# case, and a plant that fails a case it did not declare is reported as an undeclared neighbour.
# Two plants differ from their rows' Plant cells, swapped under A10 because the first choice also failed another
# case (the PLAN's P3a pass 1 record): C14's prints only a record's first failure (the loop stopping there also
# failed C29 and C35), and C24's lists only the first line holding the anchor (no search also failed C35).
SELF_PLANTS = [
    ("C1", "MIN_PYTHON = (3, " + "12)", "MIN_PYTHON = (3, 1)", ["C20"]),
    ("C2", "    if not path." + "is_file():\n", "    if False:\n", ["C31", "C4"]),
    ("C3", "    elif len(found) " + "> 1:\n", "    elif False:\n", ["C3b", "C4"]),
    ("C3b", "    if any(cells(line) == INDEX_HEADER " + "for line in lines if is_row(line)):\n",
     "    if any(heading_text(line) == \"Evidence index\" for line in lines):\n", ["C3", "C4"]),
    ("C4", "    if not " + "total:\n", "    if False:\n", ["C14", "C3"]),
    ("C9", "    if end > " + "len(lines):\n", "    if False:\n", ["C24", "C35"]),
    ("C10", "            data = target." + "read_bytes()\n",
     "            data = subprocess.run([\"git\", \"-C\", str(repo), \"show\", \"HEAD:\" + rel], "
     "capture_output=True).stdout\n", ["C23", "C31", "C32", "C38"]),
    ("C11", "        if not digest." + "startswith(sha):\n", "        if False:\n", ["C34", "C35"]),
    ("C12", "    if argv[0] not " + "in ALLOWED_COMMANDS:\n", "    if False:\n", ["C27", "C28", "C37"]),
    ("C13", "            if problem is None and " + "ident in seen:\n", "            if False:\n", ["C25"]),
    ("C14", "            print(f\"FAIL {record}: {label}: " + "{problem}\", flush=True)\n",
     "            if failed == 1:\n                print(f\"FAIL {record}: {label}: {problem}\", flush=True)\n",
     ["C4", "C9", "C29", "C35"]),
    ("C20", "    print(f\"check_claims.py: go-shared " + "{revision()}\", flush=True)\n", "    pass\n", ["C2"]),
    ("C21", "    if shutil.which(\"git\") " + "is None:\n", "    if False:\n", []),
    ("C23", "        if not self.git.has_" + "commit(repo, rev):\n", "        if False:\n", ["C35", "C38"]),
    ("C24", "    found = [i + 1 for i, line in enumerate(lines) if anchor " + "in line]\n",
     "    found = [i + 1 for i, line in enumerate(lines) if anchor in line][:1]\n", ["C9", "C35"]),
    ("C25", "                rows.append(IndexRow(cells(raw), " + "start + offset + 1))\n",
     "                rows.extend([IndexRow(cells(raw), start + offset + 1)] if cells(raw)[0] else [])\n",
     ["C13"]),
    ("C26", "    if \"\\\\\" " + "in path:\n", "    if False:\n", ["C36", "C23"]),
    ("C27", "argv = [substitute(arg, placeholders) " + "for arg in shlex.split(command)]",
     "argv = shlex.split(substitute(command, placeholders))", ["C12", "C28"]),
    ("C28", "    if left" + "over:\n", "    if False:\n", ["C27", "C12"]),
    ("C29", "run_bounded(argv, cwd, " + "RUN_TIMEOUT)", "run_bounded(argv, cwd, None)", ["C12"]),
    ("C30", "            return no_" + "checkout(name)\n", "            return None\n", ["C23"]),
    ("C31", "        text = data." + "decode(\"utf-8\")\n", "        text = data.decode(\"utf-8\", errors=\"replace\")\n",
     ["C2"]),
    ("C32", "    parts = text." + "split(\"\\n\")\n", "    parts = text.splitlines()\n", ["C10", "C31"]),
    ("C33", "    return inner." + "replace(\"\\\\|\", \"|\")\n", "    return inner\n", ["C34"]),
    ("C34", "    slug = path." + "replace(\"/\", \"__\")\n", "    slug = path\n", ["C11"]),
    ("C35", "            rev = self.opts.revs." + "get(name, m.group(\"rev\"))\n",
     "            rev = m.group(\"rev\")\n", ["C9", "C39"]),
    ("C36", "    if not " + "m:\n        return None, \"no line number\"",
     "    if False:\n        return None, \"no line number\"", ["C26"]),
    ("C37", "raw.decode(\"utf-8\", " + "errors=\"replace\")", "raw.decode(\"utf-8\")", ["C12"]),
    ("C38", "        if kind " + "!= \"blob\":\n", "        if False:\n", ["C23"]),
    ("C39", "if is_table and header == " + "INDEX_HEADER and", "if is_table and len(header) == 6 and",
     ["C3", "C3b", "C25"]),
    ("C41", "        if not inside(repo, " + "rel):\n", "        if False:\n", ["C10", "C23", "C38"]),
    ("C42", "    if not inside(root, " + "Path(slug, f\"{slug}.md\")):\n", "    if False:\n", ["C11", "C34"]),
    ("C43", "    if not name or name in (\".\", \"..\") or " + "Path(name).name != name:\n", "    if False:\n",
     ["C23", "C30"]),
    ("C44", "run_bounded([*GIT, *args], None, " + "GIT_TIMEOUT, env)", "run_bounded([*GIT, *args], None, None, env)",
     ["C9", "C23"]),
    ("C45", "    if bad_" + "names:", "    if False:", ["C27", "C28"]),
]


def run_cases(mod: ModuleType, ctx: Context, names: list[str]) -> dict[str, str | None]:
    results = {}
    for name in names:
        try:
            results[name] = CASES[name](mod, ctx)
        except Exception as exc:  # a case that crashes on a planted script reports it
            results[name] = f"raised {exc.__class__.__name__}: {first_line(str(exc))}"
    return results


def load_mutant(source: str, old: str, new: str, root: Path, i: int) -> ModuleType:
    path = root / f"claims_mutant_{i}.py"
    write_bytes(path, source.replace(old, new, 1).encode("utf-8"))
    spec = importlib.util.spec_from_file_location(f"claims_mutant_{i}", path)
    mod = importlib.util.module_from_spec(spec)
    sys.modules[spec.name] = mod  # dataclasses look their module up while the class is built
    spec.loader.exec_module(mod)
    return mod


def judge_plant(row_id: str, neighbours: list[str], planted: dict[str, str | None]) -> str | None:
    """Why a self-plant does not hold, or None: it must fail its own case, and every other case run must hold."""
    failing = [name for name, problem in planted.items() if problem]
    if row_id not in failing:
        return f"case {row_id} still holds"
    others = [name for name in failing if name != row_id]
    if not others:
        return None
    undeclared = [name for name in others if name not in neighbours]
    parts = [f"also fails {', '.join(others)}"]
    if undeclared:
        parts.append(f"undeclared neighbour(s) {', '.join(undeclared)}")
    return "; ".join(parts)


def self_test(budget: float | None, full: bool = False) -> int:
    if shutil.which("git") is None:
        print("FAIL self-test: git must be on PATH", flush=True)
        return 2
    if os.environ.get(SELFTEST_CHILD):
        print("check_claims.py: --self-test does not run inside C21's child", file=sys.stderr)
        return 3
    start = time.monotonic()
    bad = runs = checks = 0
    print(f"self-test: mode {'full (every case under every self-plant)' if full else 'local (own case and declared neighbours)'}"
          f", on {'windows' if os.name == 'nt' else 'posix'}", flush=True)
    with tempfile.TemporaryDirectory(prefix="cc-st-") as tmp:
        ctx = Context(Path(tmp))
        names = list(CASES)
        results = run_cases(sys.modules[__name__], ctx, names)
        runs += len(names)
        for name, problem in results.items():
            print(f"{'FAIL' if problem else 'ok'} case {name}" + (f": {problem}" if problem else ""), flush=True)
            bad += bool(problem)
            checks += 1
        source = Path(__file__).read_text(encoding="utf-8")
        mutants = ctx.scratch("mutants")
        for i, (row_id, old, new, neighbours) in enumerate(SELF_PLANTS):
            checks += 1
            unknown = [n for n in [row_id, *neighbours] if n not in CASES]
            if unknown or source.count(old) != 1:
                bad += 1
                why = f"unknown case(s) {', '.join(unknown)}" if unknown else \
                    f"anchor found {source.count(old)} times, want 1"
                print(f"FAIL self-plant {row_id}: {why}", flush=True)
                continue
            chosen = names if full else [n for n in names if n == row_id or n in neighbours]
            try:
                mod = load_mutant(source, old, new, mutants, i)
                planted = run_cases(mod, ctx, chosen)
            except Exception as exc:
                bad += 1
                print(f"FAIL self-plant {row_id}: the mutant did not load: {exc.__class__.__name__}", flush=True)
                continue
            runs += len(chosen)
            problem = judge_plant(row_id, neighbours, planted)
            if problem:
                bad += 1
                print(f"FAIL self-plant {row_id}: {problem}", flush=True)
            else:
                print(f"ok self-plant {row_id}: case {row_id} reports it ({planted[row_id]}); "
                      f"{len(chosen) - 1} other case(s) hold", flush=True)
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
