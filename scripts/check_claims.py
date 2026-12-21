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
  python3 <go-shared>/scripts/check_claims.py --symbols RECORD... [--built P0,P1,...] [--deleted-at REV]
                   [--repo NAME=DIR]... [--rev NAME=REV]... [--search DIR]...
  python3 <go-shared>/scripts/check_claims.py --files --symbol PATH:SYMBOL... [--against PLAN --phase PN]
                   [--repo self=DIR] [--rev self=REV]
  python3 <go-shared>/scripts/check_claims.py --self-test [--full] [--budget SECONDS]

The symbol mode, --symbols (0004-MADR Amendment R, AR4 to AR7; the PLAN's P3c), checks each cite of a Go symbol,
`path.go` `Symbol`, with `go doc -u -c` from the nearest go.mod, and that the symbol is declared in the cited file;
history regions (<!-- symbols: at REV [in NAME] --> ... <!-- symbols: end -->) are read at their revision in a
temporary --shared clone, and the names table (<!-- symbols: names -->) skips names not built yet. It prints
`FAIL <record>: <path> <Symbol> (line N): <why>`, `SKIP …` and `OTHER …` lines and `symbols: <record>: P of T pass,
S skipped, O other`; it exits 0 with no FAIL, 1 with one (a code fence still open at a record's end is one), and 2 on
bad usage, a record it cannot read, a record named twice, a --repo NAME=DIR whose DIR is missing or not a directory (or,
for self, not the top level of a git work tree), a record in no work tree without --repo self=DIR, a missing
--deleted-at, go not on PATH, or a module needing a newer go. Repository paths are resolved against the directory the
tool was started in. Every go call runs with GOWORK=off, GOTOOLCHAIN=local, GOPROXY=off and GOFLAGS=-mod=readonly,
limited to 120 s; go doc's verdict is read from every line of its standard error.

The Files mode, --files (0004-MADR Amendment R, AR4 and AR8; the PLAN's P3d), finds each --symbol's declaration in its
file (its column counted in UTF-8 bytes) and runs `gopls references -d` there under GOOS linux, darwin and windows, and
`gopls call_hierarchy` once for a function or a method. It prints `gopls: <version>`, then `file <path>`, `callee
<path>` and `outside <path>` lines, sorted and repository-relative with /; with --against PLAN --phase PN, `FAIL
<plan>: <PN>: <path> is not in the Files list (from PATH:SYMBOL)` for each scanned file the phase's Files block does
not cover (a directory entry ending in / covers the files under it; a .go path entry its own path; a .go base name a
file of that name only in a directory the block names); and `files: F files from K symbols`. A symbol that cannot be
scanned, or a gopls line of neither location form, is `FAIL --symbol PATH:SYMBOL: <why>`. It exits 0 with no FAIL, 1
with one, and 2 on bad usage, a PLAN it cannot read, a phase with no heading or no Files block, go or gopls not on PATH,
or a gopls whose version is not the pinned v0.23.0. Every gopls call has the symbol mode's environment and is limited to
300 s.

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
does not, and 2 without git, go or gopls v0.23.0 on PATH; it runs each self-plant against its own case and its declared
neighbours,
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

# --- the symbol mode (0004-MADR Amendment R, AR4 to AR7; the PLAN's P3c) ------------------------------------------

GO = ["go"]  # how go is started; case C59 puts a stand-in that hangs in its place
GO_TIMEOUT = 120.0  # seconds for each go call (0004-MADR AR7); case C59 lowers it
TOOL_CACHE: dict[tuple, tuple[int | None, bytes, bytes, str | None]] | None = None  # set only by --self-test (AR10)
TOOL_REAL: tuple[str, ...] | None = None  # set only by --self-test: GO as it was when the self-test started (C77)
GOPLS_REAL: tuple[str, ...] | None = None  # set only by --self-test: GOPLS as it was when the self-test started (C77)
CHECKOUT_DIR: Path | None = None  # where temporary checkouts are made; case C60 sets it to see them removed
PHASE_RE = re.compile(r"P\d+[a-z]?")
IDENT = r"[^\W\d]\w*"
SYMBOL_RE = re.compile(rf"{IDENT}(?:\.{IDENT})?")
CITE_PATH_RE = re.compile(r"[A-Za-z0-9_./-]+\.go")
NAME_BOUNDARY = r"(?=[ \t,=(\[]|$)"  # what may follow NAME on a block, field or name-list line: one constant (C78)
NAMES_HEADER = ["Symbol", "Package", "Built in", "Deleted in"]
AT_MARKER_RE = re.compile(r"<!-- symbols: at (?P<rev>\S+)(?: in (?P<name>\S+))? -->")
LOOKALIKE_RE = re.compile(r"<!--\s*symbols", re.IGNORECASE)
FENCE_RE = re.compile(r" {0,3}(?P<run>`{3,}|~{3,})")
LIST_ITEM_RE = re.compile(r"\s*(?:[*+-]|\d+\.)\s")
POSITION_RE = re.compile(r"(?P<file>[^\s:][^:]*?):(?P<line>\d+):(?P<col>\d+): (?P<msg>.*)")
GO_VERSION_RE = re.compile(r"(?:go)?1\.(?P<minor>\d+)(?:(?P<pre>beta|rc)(?P<n>\d+)|\.(?P<patch>\d+))?")
PATH_TAIL_RE = re.compile(r"(?:[^\s'\":]|:(?!\d))*")
ABS_PATH_RE = re.compile(r"(?<![\w.~:<-])/(?=[^\s/])[^\s'\":]*|\b[A-Za-z]:[\\/][^\s'\":]*|\\\\[^\s'\":]+")
METHOD_HEAD = r"^func \((?:" + IDENT + r" )?\*?(?P<recv>" + IDENT + r")(?:\[[^\]]*\])?\) "
BLOCK_OPEN_RE = re.compile(r"(?:type|var|const) \(")


class CannotRun(Exception):
    """go could not be started: the run stops with exit 2 (0004-MADR AR4)."""


class NeedDeletedAt(Exception):
    """A cite needs --deleted-at, and it was not given: exit 2 (0004-MADR AR6)."""


def tool_env(goos: str | None = None) -> dict[str, str]:
    """The environment of every go and gopls call: the caller's, with the four pinned values each replaced on its own
    (0004-MADR AR7, C84, C88)."""
    env = dict(os.environ)
    env["GOWORK"] = "off"
    env["GOTOOLCHAIN"] = "local"
    env["GOPROXY"] = "off"
    env["GOFLAGS"] = "-mod=readonly"
    if goos:
        env["GOOS"] = goos
    return env


def tool_call(argv: list[str], cwd: Path | None, timeout: float | None,
              goos: str | None = None) -> tuple[int | None, bytes, bytes, str | None]:
    """The seam every go and gopls call goes through, bounded (0004-MADR AR10). Under --self-test its results are cached
    by (argument list, working directory, GOOS, limit); a call that timed out, or one whose tool is not the real go or
    gopls the self-test started with, is never stored (C77)."""
    key = (tuple(argv), str(cwd), goos or "", timeout)
    if TOOL_CACHE is not None and key in TOOL_CACHE:
        return TOOL_CACHE[key]
    try:
        result = run_bounded(argv, cwd, timeout, tool_env(goos))
    except OSError as exc:
        raise CannotRun(f"cannot run {Path(argv[0]).name}: {exc.strerror or exc}") from exc
    real = any(tool is not None and tuple(argv[:len(tool)]) == tool for tool in (TOOL_REAL, GOPLS_REAL))
    if TOOL_CACHE is not None and result[3] is None and real:
        TOOL_CACHE[key] = result
    return result


def go_version_key(text: str | None) -> tuple[int, int, int, int] | None:
    """A go version in Go's order, 1.N before 1.NrcK before 1.N.0 before 1.N.1; None when it cannot be read (0004-MADR
    AR7, C83)."""
    m = GO_VERSION_RE.fullmatch(text or "")
    if not m:
        return None
    if m.group("pre"):
        return 1, int(m.group("minor")), 1 if m.group("pre") == "beta" else 2, int(m.group("n"))
    if m.group("patch") is not None:
        return 1, int(m.group("minor")), 3, int(m.group("patch"))
    return 1, int(m.group("minor")), 0, 0


def single_spans(text: str) -> list[tuple[int, int, str]]:
    """(start, end, text) of each single-backtick code span: a run of one backtick, closed by the next run of exactly one
    (0004-MADR AR5). A longer run opens a span that is never part of a cite; a run with no closer is literal."""
    out: list[tuple[int, int, str]] = []
    i, size = 0, len(text)
    while i < size:
        if text[i] != "`":
            i += 1
            continue
        j = i
        while j < size and text[j] == "`":
            j += 1
        run, k, close = j - i, j, -1
        while k < size:
            if text[k] != "`":
                k += 1
                continue
            m = k
            while m < size and text[m] == "`":
                m += 1
            if m - k == run:
                close = k
                break
            k = m
        if close < 0:
            i = j
            continue
        if run == 1:
            out.append((i, close + 1, text[j:close]))
        i = close + run
    return out


def cite_path(text: str) -> bool:
    """Whether a span begins a cite: a relative, /-separated path of ASCII letters, digits, _, -, . and /, ending in .go,
    with no .. component (0004-MADR AR5, C26's rule, O14)."""
    return bool(CITE_PATH_RE.fullmatch(text)) and not text.startswith("/") and ".." not in text.split("/")


@dataclass
class Region:
    rev: str
    name: str  # "self", or the repository an `in <name>` marker names
    line: int


@dataclass
class Cite:
    path: str
    symbol: str
    line: int
    region: Region | None


@dataclass
class NamesRow:
    line: int
    symbols: list[str]
    package: str
    built: str | None
    deleted: str | None


@dataclass
class Reading:
    """What one record holds for the symbol mode: its cites, its marker and table faults, its names rows, its headings."""
    cites: list[Cite] = field(default_factory=list)
    faults: list[tuple[int, str]] = field(default_factory=list)
    rows: list[NamesRow] = field(default_factory=list)
    headings: list[str] = field(default_factory=list)


def unit_cites(unit: list[tuple[int, str]], region: Region | None, reading: Reading, seen: set) -> None:
    """The cites of one unit, its lines joined with one space, each character keeping its line (0004-MADR AR5)."""
    text, line_of = "", []
    for k, (n, line) in enumerate(unit):
        if k:
            text += " "
            line_of.append(n)
        text += line
        line_of.extend([n] * len(line))
    spans = single_spans(text)
    k = 0
    while k + 1 < len(spans):
        _, end, path = spans[k]
        start, _, symbol = spans[k + 1]
        if cite_path(path) and not text[end:start].strip() and SYMBOL_RE.fullmatch(symbol):
            line = line_of[spans[k][0]]
            if (path, symbol, line) not in seen:
                seen.add((path, symbol, line))
                reading.cites.append(Cite(path, symbol, line, region))
            k += 2
        else:
            k += 1


def symbol_cell(cell: str) -> tuple[list[str] | None, str | None]:
    """A names row's Symbol cell: code spans, each pair separated by a comma and one space; the first other text ends
    the list (0004-MADR AR6)."""
    spans = single_spans(cell)
    if not spans or spans[0][0] != 0:
        return None, "the Symbol cell does not begin with a code span"
    names = [spans[0][2]]
    for prev, nxt in zip(spans, spans[1:]):
        if cell[prev[1]:nxt[0]] != ", ":
            break
        names.append(nxt[2])
    bad = [name for name in names if not SYMBOL_RE.fullmatch(name)]
    if bad:
        return None, f"`{bad[0]}` is not a Go identifier or TYPE.NAME"
    return names, None


def names_row(row: list[str], line: int) -> tuple[NamesRow | None, str | None]:
    """One names row, or why it is malformed (0004-MADR AR6)."""
    if len(row) != 4:
        return None, f"{len(row)} cells, want 4"
    symbols, why = symbol_cell(row[0])
    if symbols is None:
        return None, why
    spans = single_spans(row[1])
    if len(spans) != 1 or (spans[0][0], spans[0][1]) != (0, len(row[1])):
        return None, f"the Package cell {row[1]!r} is not one code span"
    package = spans[0][2]
    if package.startswith("/") or "\\" in package or ".." in package.split("/"):
        return None, f"Package {package} is not a relative directory"
    phases: list[str | None] = []
    for label, cell in (("Built in", row[2]), ("Deleted in", row[3])):
        if cell == "—":
            phases.append(None)
        elif PHASE_RE.fullmatch(cell):
            phases.append(cell)
        else:
            return None, f"{label} {cell!r} is not a phase or —"
    if phases == [None, None]:
        return None, "Built in and Deleted in are both —"
    return NamesRow(line, symbols, package, phases[0], phases[1]), None


def read_names(lines: list[str], marker: int, reading: Reading) -> None:
    """The names table after the marker on line `marker`: the first table, with only blank lines between, under the exact
    header (0004-MADR AR6, RD5)."""
    i = marker
    while i < len(lines) and not lines[i].strip():
        i += 1
    if not (i + 1 < len(lines) and is_row(lines[i]) and cells(lines[i]) == NAMES_HEADER and is_row(lines[i + 1])
            and separator(cells(lines[i + 1]))):
        reading.faults.append((marker, "no names table after the names marker"))
        return
    i += 2
    while i < len(lines) and is_row(lines[i]):
        row, why = names_row(cells(lines[i]), i + 1)
        if row is None:
            reading.faults.append((i + 1, f"names row: {why}"))
        else:
            reading.rows.append(row)
        i += 1


def read_symbols(lines: list[str]) -> Reading:
    """A record's cites, markers and names rows (0004-MADR AR5, AR6): fences skipped, units joined, markers alone on
    their lines, look-alikes failing."""
    reading = Reading()
    seen: set = set()
    unit: list[tuple[int, str]] = []
    region: Region | None = None
    fence: tuple[str, int, int] | None = None  # (its character, its length, its opening line)

    def flush() -> None:
        if unit:
            unit_cites(unit, region, reading, seen)
            unit.clear()

    for n, line in enumerate(lines, 1):
        if fence:
            closer = FENCE_RE.match(line)
            if (closer and closer.group("run")[0] == fence[0] and len(closer.group("run")) >= fence[1]
                    and not line[closer.end():].strip()):
                fence = None
            continue
        opened = FENCE_RE.match(line)
        if opened and opened.group("run")[0] == "`" and "`" in line[opened.end():]:
            opened = None  # CommonMark: a backtick fence's info string holds no backtick, so this is inline code (C92)
        if opened:
            flush()
            fence = (opened.group("run")[0], len(opened.group("run")), n)
            continue
        text = line.strip()
        if LOOKALIKE_RE.match(text):
            flush()
            at = AT_MARKER_RE.fullmatch(text)
            if at:
                region = Region(at.group("rev"), at.group("name") or "self", n)
            elif text == "<!-- symbols: end -->":
                if region is None:
                    reading.faults.append((n, "symbols: end with no region open"))
                region = None
            elif text == "<!-- symbols: names -->":
                read_names(lines, n, reading)
            else:
                reading.faults.append((n, "malformed marker"))
            continue
        if not text:
            flush()
            continue
        heading = heading_text(line)
        if heading is not None or is_row(line) or LIST_ITEM_RE.match(line):
            flush()
            unit.append((n, line))
            if heading is not None:
                reading.headings.append(heading)
            if heading is not None or is_row(line):
                flush()
            continue
        unit.append((n, line))
    flush()
    if region is not None:
        reading.faults.append((region.line, "history region opened here is not closed"))
    if fence is not None:  # its lines stay skipped, as CommonMark renders an unclosed fence to the end (C92)
        reading.faults.append((fence[2], "code fence opened here is not closed"))
    return reading


def phase_heading(phase: str, headings: list[str]) -> bool:
    """Whether a heading's text begins with phase and then ., : or white space (0004-MADR AR6, AR8)."""
    return any(h.startswith(phase) and (len(h) == len(phase) or h[len(phase)] in ".:" or h[len(phase)].isspace())
               for h in headings)


def struct_bodies(lines: list[str], typ: str) -> list[tuple[int, list[str], str]]:
    """(index of the first member line, the member lines, their indent) of each struct or interface declaring typ: at the
    top level, `type TYPE … struct {` up to the `}` at the line's start; in a `type (` block, one indent deeper, up to
    `\\t}` (0004-MADR AR7, C79)."""
    t = re.escape(typ)
    top = re.compile(rf"^type {t}(?=[ \[]).*(?:struct|interface) \{{\s*$")
    grouped = re.compile(rf"^\t{t}(?=[ \[]).*(?:struct|interface) \{{\s*$")
    body_indent = "\t\t"  # a type ( block's struct: its fields one indent deeper (C79)
    out: list[tuple[int, list[str], str]] = []
    block = False
    i = 0
    while i < len(lines):
        line = lines[i]
        if block and line.startswith(")"):
            block = False
        elif not block and line.startswith("type ("):
            block = True
        elif not block and top.match(line):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("}"):
                j += 1
            out.append((i + 1, lines[i + 1:j], "\t"))
            i = j
        elif block and grouped.match(line):
            j = i + 1
            while j < len(lines) and not lines[j].startswith("\t}"):
                j += 1
            out.append((i + 1, lines[i + 1:j], body_indent))
            i = j
        i += 1
    return out


def byte_col(line: str, index: int) -> int:
    """A 1-based column counted in UTF-8 bytes, as gopls counts it (0004-MADR AR8, C69b)."""
    return len(line[:index].encode("utf-8")) + 1


def declares(lines: list[str], symbol: str) -> tuple[int, int] | None:
    """Where a file's lines declare symbol, in gofmt's layout: (line, byte column of the name); else None (0004-MADR
    AR7's declaration search). A file not in gofmt's layout can hide a declaration: a FAIL, the safe direction."""
    if "." in symbol:
        typ, name = symbol.split(".", 1)
        return member_of(lines, typ, name)
    n = re.escape(symbol)
    rules = [re.compile(rf"^func ({n})[(\[]"), re.compile(METHOD_HEAD + rf"({n})[(\[]"),
             re.compile(rf"^(?:type|var|const) ({n})[ \[,=]"),
             re.compile(rf"^(?:var|const) (?:{IDENT}, )+({n})" + NAME_BOUNDARY)]
    member = re.compile(rf"^\t(?:{IDENT}, )*({n})" + NAME_BOUNDARY)
    block = False
    for i, line in enumerate(lines, 1):
        if block:
            if line.startswith(")"):
                block = False
                continue
            m = member.match(line)
            if m:
                return i, byte_col(line, m.start(1))
            continue
        if BLOCK_OPEN_RE.fullmatch(line.rstrip()):
            block = True
            continue
        for rule in rules:
            m = rule.match(line)
            if m:
                return i, byte_col(line, m.start(m.lastindex))
    return None


def member_of(lines: list[str], typ: str, name: str) -> tuple[int, int] | None:
    """Where TYPE.NAME is declared: a method of that type, or a field, an embedded field or an interface method in its
    struct or interface (0004-MADR AR7)."""
    n = re.escape(name)
    method = re.compile(METHOD_HEAD + rf"({n})[(\[]")
    for i, line in enumerate(lines, 1):
        m = method.match(line)
        if m and m.group("recv") == typ:
            return i, byte_col(line, m.start(2))
    for first, body, indent in struct_bodies(lines, typ):
        field_re = re.compile(rf"^{indent}(?:{IDENT}, )*({n})" + NAME_BOUNDARY)
        embedded = re.compile(rf"^{indent}\*?(?:{IDENT}\.)?({n})(?:[ \t]|$)")
        for k, line in enumerate(body):
            m = field_re.match(line) or embedded.match(line)
            if m:
                return first + k + 1, byte_col(line, m.start(1))
    return None


def embedded_types(lines: list[str], typ: str, qualified: bool) -> list[str]:
    """The types embedded in typ's struct, each by its last segment, a leading * and a package qualifier stripped; with
    qualified False, only those of the same package (0004-MADR AR7, C79)."""
    out = []
    for _, body, indent in struct_bodies(lines, typ):
        rule = re.compile(rf"^{indent}\*?(?:(?P<q>{IDENT})\.)?(?P<e>{IDENT})\s*(?:`[^`]*`)?\s*(?://.*)?$")
        for line in body:
            m = rule.match(line)
            if m and (qualified or not m.group("q")):
                out.append(m.group("e"))
    return out


def alias_of(lines: list[str], typ: str) -> str | None:
    """X when typ is declared `type TYPE = X`, at the top level or in a `type (` block, with * and a package qualifier
    stripped (0004-MADR AR7, C79)."""
    rule = re.compile(rf"^(?:type |\t){re.escape(typ)} = \*?(?:{IDENT}\.)?(?P<x>{IDENT})")
    for line in lines:
        m = rule.match(line)
        if m:
            return m.group("x")
    return None


def relative_message(text: str, spellings: list[str], modules: list[tuple[str, str]]) -> str:
    """A go message made repository-relative (0004-MADR C80): each absolute path under the tree read becomes relative,
    the root `.`, printed with /; a module path becomes its package's directory; any other absolute path `<abs>`. On
    Windows a root is matched in each of its spellings and without regard to case."""
    nt = os.name == "nt"
    seps = "/\\" if nt else "/"
    for form in spellings:
        out, i = [], 0
        for m in re.finditer(re.escape(form), text, re.IGNORECASE if nt else 0):
            if m.start() < i:
                continue
            k = m.end()
            if k < len(text) and text[k] not in seps:
                continue
            tail = PATH_TAIL_RE.match(text, k).group(0)
            out.append(text[i:m.start()] + (tail.replace("\\", "/").strip("/") or "."))
            i = k + len(tail)
        text = "".join(out) + text[i:]
    for path, directory in modules:
        def local(m: re.Match, directory: str = directory) -> str:
            sub = m.group("sub").strip("/")
            return (f"{directory}/{sub}" if directory != "." else sub) if sub else directory
        text = re.sub(rf"(?<![\w./-]){re.escape(path)}(?P<sub>(?:/[\w.-]+)*)(?![\w./-])", local, text)
    return ABS_PATH_RE.sub("<abs>", text)


def remove_tree(path: Path) -> None:
    """Remove a temporary checkout, read-only files included (plant.py's removal, 0004-MADR A4)."""
    def writable(func, target, _exc) -> None:
        with contextlib.suppress(OSError):
            os.chmod(target, 0o700)
            func(target)
    shutil.rmtree(path, onexc=writable)


@dataclass
class Tree:
    """Where a cite is read: a repository's working tree (rev None), or a temporary checkout of it at rev."""
    name: str
    rev: str | None
    root: Path | None
    problem: str | None = None
    go_hung: str | None = None
    gopls_hung: str | None = None  # a gopls call timed out in this tree: gopls is not run here again (AR8)
    spellings: list[str] = field(default_factory=list)

    @property
    def where(self) -> str:
        return f" in {self.name}'s working tree" if self.rev is None else f" at {self.name} {self.rev}"


@dataclass
class SymbolOptions:
    repos: dict[str, Path]
    revs: dict[str, str]
    search: list[Path]
    built: list[str]
    deleted_at: str | None
    self_top: str | None = None  # git's spelling of --repo self=DIR's top level (C89)


PASS: tuple[str, str | None] = ("pass", None)


class Symbols:
    """One run of the symbol mode over its records (0004-MADR AR6, AR7)."""

    def __init__(self, opts: SymbolOptions, git: Git, self_dir: Path, self_top: str | None) -> None:
        self.opts = opts
        self.git = git
        self.self_dir = self_dir
        self.self_top = self_top
        self.search = opts.search or [self_dir.parent, self_dir.parent.parent]
        self.trees: dict[tuple[str, str | None], Tree] = {}
        self.temps: list[Path] = []
        self.texts: dict[tuple[str, str], list[str] | None] = {}
        self.names: dict[tuple[str, str], tuple[str, NamesRow]] = {}

    def close(self) -> None:
        for holder in self.temps:
            remove_tree(holder)

    def git_step(self, repo: Path, args: list[str]) -> subprocess.CompletedProcess:
        if repo in self.git.hung:
            raise GitTimeout(f"not run: {self.git.hung[repo]} earlier in this checkout")
        try:
            return git_call(args)
        except GitTimeout as exc:
            self.git.hung[repo] = str(exc)
            raise

    def checkout(self, name: str, repo: Path, rev: str) -> tuple[Path | None, str | None]:
        """A temporary checkout of repo at rev: a --shared clone, never a worktree, so nothing is written in the
        repository's .git (0004-MADR AR7, RD1); or why not."""
        known = self.git.has_commit(repo, rev)
        if not known:
            return None, f"revision {rev} not in {name}"
        full = self.git.run(repo, "rev-parse", "--verify", "--quiet", f"{rev}^{{commit}}")
        commit = full.stdout.decode("ascii", errors="replace").strip()
        holder = Path(tempfile.mkdtemp(prefix="cc-sym-", dir=CHECKOUT_DIR))
        self.temps.append(holder)
        (holder / "no-hooks").mkdir()
        dest = holder / "tree"
        for args in (["-C", str(holder), "clone", "--shared", "--no-checkout", "--quiet", "-c", "core.autocrlf=false",
                      "-c", f"core.hooksPath={holder / 'no-hooks'}", str(repo), str(dest)],
                     ["-C", str(dest), "checkout", "--quiet", "--detach", commit]):
            done = self.git_step(repo, args)
            if done.returncode != 0:
                why = first_line(done.stderr.decode("utf-8", errors="replace"))
                return None, f"cannot check out {rev} of {name}: {why}"
        return dest, None

    def spellings(self, root: Path, top: str | None) -> list[str]:
        """Each spelling of a tree's root that a go message may hold (0004-MADR AR7's C80 note)."""
        forms = {str(root)}
        with contextlib.suppress(OSError):
            forms.add(os.path.realpath(root))
        if os.name == "nt":
            if top is None:
                found, _ = toplevel(root)
                top = str(found) if found else None
            if top:
                forms.add(top)
            forms |= {f.replace("\\", "/") for f in forms} | {f.replace("/", "\\") for f in forms}
        return sorted({f.rstrip("/\\") for f in forms if f.rstrip("/\\")}, key=len, reverse=True)

    def tree(self, name: str, repo: Path, rev: str | None) -> Tree:
        key = (str(repo), rev)
        if key not in self.trees:
            tree = Tree(name, rev, repo if rev is None else None)
            if rev is not None:
                try:
                    tree.root, tree.problem = self.checkout(name, repo, rev)
                except GitTimeout as exc:
                    tree.problem = str(exc)
            if tree.root is not None:
                top = self.self_top if (rev is None and repo == self.self_dir) else None
                tree.spellings = self.spellings(tree.root, top)
            self.trees[key] = tree
        return self.trees[key]

    @property
    def self_tree(self) -> Tree:
        rev = self.opts.revs.get("self")
        return self.tree("self", self.self_dir, rev)

    def find_repo(self, name: str) -> Path | None:
        """A region's repository, in B6's order: --repo, then each search directory."""
        if name in self.opts.repos:
            return self.opts.repos[name]
        for base in self.search:
            if (base / name / ".git").exists():
                return base / name
        return None

    def lines(self, tree: Tree, rel: str) -> list[str]:
        key = (str(tree.root), rel)
        if key not in self.texts:
            try:
                blob = (tree.root / rel).read_bytes() if inside(tree.root, rel) else None
            except OSError:
                blob = None
            self.texts[key] = split_lines(blob.decode("utf-8", errors="replace")) if blob is not None else None
        return self.texts[key] or []

    def is_file(self, tree: Tree, rel: str | None) -> bool:
        return rel is not None and inside(tree.root, rel) and (tree.root / rel).is_file()

    def go_files(self, tree: Tree, d: str, tests: bool | None = None) -> list[str]:
        """The directory's .go files, repository-relative: test files only, none of them, or all (tests None)."""
        try:
            names = sorted(p.name for p in (tree.root / d).iterdir() if p.suffix == ".go" and p.is_file())
        except OSError:
            return []
        if tests is not None:
            names = [n for n in names if n.endswith("_test.go") == tests]
        return [n if d == "." else f"{d}/{n}" for n in names]

    def declared(self, tree: Tree, rel: str, symbol: str) -> bool:
        return declares(self.lines(tree, rel), symbol) is not None

    def classify(self, tree: Tree, d: str) -> str:
        """package (it holds a .go file), missing (absent under a top-level directory of the tree), or other (0004-MADR
        AR7, RD10)."""
        here = tree.root / d
        if inside(tree.root, d) and here.is_dir():
            return "package" if self.go_files(tree, d) else "other"
        first = d.split("/")[0]
        if d != "." and inside(tree.root, first) and (tree.root / first).is_dir():
            return "missing"
        return "other"

    def module_of(self, tree: Tree, d: str) -> str | None:
        """The nearest directory at or above d, inside the tree, that holds a go.mod (0004-MADR AR7, RD3)."""
        parts = [] if d == "." else d.split("/")
        for k in range(len(parts), -1, -1):
            cand = "/".join(parts[:k]) or "."
            if inside(tree.root, cand) and (tree.root / cand / "go.mod").is_file():
                return cand
        return None

    def module_path(self, tree: Tree, module: str) -> str | None:
        for line in self.lines(tree, "go.mod" if module == "." else f"{module}/go.mod"):
            m = re.match(r"^module\s+(\S+)", line)
            if m:
                return m.group(1).strip('"')
        return None

    def go_line(self, tree: Tree, module: str) -> str | None:
        for line in self.lines(tree, "go.mod" if module == "." else f"{module}/go.mod"):
            m = re.match(r"^go\s+(\S+)", line)
            if m:
                return m.group(1)
        return None

    def go_doc(self, tree: Tree, module: str, d: str, symbol: str) -> tuple[int | None, str, str, str | None]:
        """go doc on d's package from its module: (exit, its first message line, the text its forms are read from, why
        it did not run) (AR7, RD2, RD3). The forms are read from every line of standard error, since go may print other
        lines before go doc's own (C91); the first line is the text of an unparsed failure."""
        if tree.go_hung:
            return None, "", "", f"not run: {tree.go_hung} earlier in this tree"
        cwd = tree.root / module
        rel = Path(os.path.relpath(tree.root / d, cwd)).as_posix()
        argv = [*GO, "doc", "-u", "-c", "." if rel == "." else f"./{rel}", symbol]
        rc, outb, errb, why = tool_call(argv, cwd, GO_TIMEOUT)
        if why:
            tree.go_hung = f"go doc {why}"
            return None, "", "", tree.go_hung
        stderr = errb.decode("utf-8", errors="replace")
        message = first_line(stderr) or first_line(outb.decode("utf-8", errors="replace"))
        forms = stderr or message
        return rc, message, forms, None

    def unparsed(self, tree: Tree, d: str, module: str, message: str) -> str:
        """Any other go doc failure, its paths made relative (0004-MADR AR7, C80)."""
        path = self.module_path(tree, module)
        text = relative_message(message, tree.spellings, [(path, module)] if path else [])
        body = text[len("doc: "):] if text.startswith("doc: ") else text
        m = POSITION_RE.fullmatch(body)
        if m:
            return f"{d} does not parse{tree.where}: {m.group('file')}:{m.group('line')}:{m.group('col')}: {m.group('msg')}"
        return f"go doc: {text}"

    def search_files(self, tree: Tree, files: list[str], symbol: str, why: str) -> tuple[str, str | None]:
        return PASS if any(self.declared(tree, f, symbol) for f in files) else ("fail", why)

    def judge(self, tree: Tree, d: str, module: str, path: str | None, symbol: str) -> tuple[str, str | None]:
        """A cite of path's symbol in package d, or with path None a names row's symbol (0004-MADR AR7)."""
        where = tree.where
        if path is not None and path.endswith("_test.go"):
            files = [path] if self.is_file(tree, path) else self.go_files(tree, d, tests=True)
            return self.search_files(tree, files, symbol, f"no declaration of {symbol} in {path}{where}")
        rc, message, forms, why = self.go_doc(tree, module, d, symbol)
        if why:
            return "fail", why
        exists = self.is_file(tree, path)
        if rc == 0:
            if not exists or self.declared(tree, path, symbol):
                return PASS
            hits = [f for f in self.go_files(tree, d) if self.declared(tree, f, symbol)]
            found = f"declared in {', '.join(hits)}" if hits else f"go doc finds it in {d}"
            return "fail", f"{symbol} is not declared in {path}{where}; {found}"
        missing = "no symbol " in forms or "no method or field " in forms
        fallback = "no such package" in forms
        if not missing and not fallback:
            return "fail", self.unparsed(tree, d, module, message)
        if missing:
            if exists and self.declared(tree, path, symbol):
                return PASS
            if "no method or field " in forms and "." in symbol:
                return self.member(tree, d, path, symbol, exists)
            return "fail", f"no symbol {symbol} in {d}{where}"
        files = [path] if exists else self.go_files(tree, d, tests=False)
        return self.search_files(tree, files, symbol,
                                 f"no symbol {symbol} in {d}{where} (no package for this system; its files searched)")

    def member(self, tree: Tree, d: str, path: str | None, symbol: str, exists: bool) -> tuple[str, str | None]:
        """go doc's `no method or field TYPE.NAME`: an embedded field passes; an alias or a promoted member fails with
        the name to cite (0004-MADR AR7, C79)."""
        typ, name = symbol.split(".", 1)
        texts = [self.lines(tree, f) for f in self.go_files(tree, d, tests=False)]
        if not exists and any(name in embedded_types(lines, typ, qualified=True) for lines in texts):
            return PASS
        for lines in texts:
            alias = alias_of(lines, typ)
            if alias:
                return "fail", f"{typ} is an alias of {alias}; cite {alias}.{name}"
        for lines in texts:
            for inner in embedded_types(lines, typ, qualified=False):
                if any(declares(other, f"{inner}.{name}") for other in texts):
                    return "fail", f"{name} is promoted into {typ} from {inner}; cite {inner}.{name}"
        return "fail", f"no method or field {symbol} in {d}{tree.where}"

    def row_for(self, d: str, symbol: str) -> NamesRow | None:
        """The names row of (directory, symbol), or for TYPE.NAME with no row of its own, of (directory, TYPE)."""
        found = self.names.get((d, symbol)) or (self.names.get((d, symbol.split(".")[0])) if "." in symbol else None)
        return found[1] if found else None

    def deleted_tree(self) -> Tree:
        if self.opts.deleted_at is None:
            raise NeedDeletedAt()
        return self.tree("self", self.self_dir, self.opts.deleted_at)

    def plan(self, cite: Cite) -> tuple:
        """Where a cite is read and how it ends, as far as can be known before go runs (0004-MADR AR6, AR7)."""
        d = cite.path.rpartition("/")[0] or "."
        region, named = cite.region, None
        if region is not None and region.name == "self":
            tree = self.tree("self", self.self_dir, region.rev)
        elif region is not None:
            refused = repo_name_problem(region.name)
            if refused:
                return "fail", refused
            repo = self.find_repo(region.name)
            if repo is None:
                return "fail", no_checkout(region.name)
            rev = self.opts.revs.get(region.name, region.rev)
            tree, named = self.tree(region.name, repo, rev), region.name
        else:
            tree = self.self_tree
            row = self.row_for(d, cite.symbol)
            if row is not None:
                built = self.opts.built
                if row.built and row.built not in built:
                    return "skip", f"built in {row.built}, not built"
                if row.built and row.deleted in built:
                    return "skip", f"built in {row.built} and deleted in {row.deleted}"
                if row.deleted in built and not row.built:
                    tree = self.deleted_tree()
        if tree.problem:
            return "fail", tree.problem
        kind = self.classify(tree, d)
        if kind == "missing":
            return "fail", f"{d} is not a directory{tree.where}"
        if kind == "other":
            return ("fail" if named else "other"), f"{d} holds no Go package{tree.where}"
        module = self.module_of(tree, d)
        if module is None:
            return "fail", f"no go.mod above {d}{tree.where}"
        return "check", tree, d, module, cite.path, cite.symbol

    def plan_rows(self, rows: list[NamesRow]) -> list[tuple[int, tuple]]:
        """Each names row's Package check, and the own check of each row built in a built phase and not deleted in one
        (0004-MADR AR6, C81, RD8)."""
        out: list[tuple[int, tuple]] = []
        built = self.opts.built
        for row in rows:
            if (row.built and row.built not in built) or (row.built and row.deleted in built):
                continue
            if row.deleted in built and not row.built:
                if self.opts.deleted_at is None:
                    continue
                tree = self.deleted_tree()
            else:
                tree = self.self_tree
            if tree.problem:
                out.append((row.line, ("fail", f"names row: Package {row.package}: {tree.problem}")))
                continue
            if self.classify(tree, row.package) != "package":
                out.append((row.line, ("fail", f"names row: Package {row.package} is not a directory of self holding "
                                                "Go files")))
                continue
            if row.built in built and row.deleted not in built:
                module = self.module_of(tree, row.package)
                out.extend((row.line, ("own", row, symbol, tree, module)) for symbol in row.symbols)
        return out

    def own(self, row: NamesRow, symbol: str, tree: Tree, module: str | None) -> tuple[str, str | None]:
        """A names row's symbol, built in a built phase, checked at the tree, cited or not (0004-MADR AR6, RD8). The
        _test.go search runs only when go doc ran: a timeout, or go marked hung in the tree, stays a FAIL (C93)."""
        if module is None:
            kind, why = "fail", f"no go.mod above {row.package}{tree.where}"
        else:
            kind, why = self.judge(tree, row.package, module, None, symbol)
            if kind == "fail" and not tree.go_hung and any(self.declared(tree, f, symbol)
                                                          for f in self.go_files(tree, row.package, True)):
                kind = "pass"
        if kind == "pass":
            return PASS
        return "fail", f"names row: {symbol} is built in {row.built}, which is built, but {why}"

    def go_too_new(self, reached: list[tuple[Tree, str]]) -> list[str]:
        """The refusal of each module whose go line needs a newer go than this one (0004-MADR AR7, C83)."""
        rc, outb, _, why = tool_call([*GO, "env", "GOVERSION"], None, GO_TIMEOUT)
        words = outb.decode("utf-8", errors="replace").split() if rc == 0 and not why else []
        version = words[0] if words else ""
        have = go_version_key(version)
        if have is None:
            return []
        out: list[str] = []
        for tree, module in reached:
            need = self.go_line(tree, module)
            key = go_version_key(need)
            line = f"check_claims.py: {module}/go.mod needs go >= {need}; this go is {version} (GOTOOLCHAIN=local)"
            if key is not None and key > have and line not in out:
                out.append(line)
        return out

    def merge_names(self, readings: list[tuple[str, Reading]],
                    headings: list[str]) -> tuple[dict[str, list[tuple[int, str]]], dict[str, list[NamesRow]]]:
        """One names table for the run, each row's phases validated against the run's headings (0004-MADR AR6, C81):
        the faults of each record, and the rows each record keeps."""
        faults: dict[str, list[tuple[int, str]]] = {shown: [] for shown, _ in readings}
        kept: dict[str, list[NamesRow]] = {shown: [] for shown, _ in readings}
        for shown, reading in readings:
            for row in reading.rows:
                bad = [f"{label} {phase}, which is no phase heading of the records named"
                       for label, phase in (("built in", row.built), ("deleted in", row.deleted))
                       if phase and not phase_heading(phase, headings)]
                if bad:
                    faults[shown].extend((row.line, f"names row: {why}") for why in bad)
                    continue
                twice = next(((s, self.names[(row.package, s)]) for s in row.symbols
                              if (row.package, s) in self.names), None)
                if twice:
                    symbol, (first, other) = twice
                    faults[shown].append((row.line, f"names row: {symbol} in {row.package} is also on line "
                                                     f"{other.line} of {first}"))
                    continue
                for symbol in row.symbols:
                    self.names[(row.package, symbol)] = (shown, row)
                kept[shown].append(row)
        return faults, kept

    def run(self, texts: list[tuple[str, list[str]]]) -> int:
        readings = [(shown, read_symbols(lines)) for shown, lines in texts]
        headings = [h for _, reading in readings for h in reading.headings]
        bad_built = [p for p in self.opts.built if not phase_heading(p, headings)]
        row_faults, kept = self.merge_names(readings, headings)
        plans: dict[str, list] = {}
        rows: dict[str, list] = {}
        try:
            for shown, reading in readings:
                plans[shown] = [self.plan(cite) for cite in reading.cites]
                rows[shown] = self.plan_rows(kept[shown])
        except NeedDeletedAt:
            print("check_claims.py: --deleted-at REV is needed: names deleted in a built phase are cited",
                  file=sys.stderr, flush=True)
            return 2
        reached = [(p[1], p[3]) for ps in plans.values() for p in ps if p[0] == "check"]
        reached += [(item[3], item[4]) for rs in rows.values() for _, item in rs
                    if item[0] == "own" and item[4] is not None]
        too_new = self.go_too_new(reached)
        if too_new:
            for line in too_new:
                print(line, file=sys.stderr, flush=True)
            return 2
        failed = False
        for phase in bad_built:
            print(f"FAIL --built: {phase} is no phase heading of the records named", flush=True)
            failed = True
        for shown, reading in readings:
            events: list[tuple[int, str]] = [(n, f"FAIL {shown}: line {n}: {why}") for n, why in reading.faults]
            events += [(n, f"FAIL {shown}: line {n}: {why}") for n, why in row_faults[shown]]
            for n, item in rows[shown]:
                kind, why = self.own(*item[1:]) if item[0] == "own" else item
                if kind != "pass":
                    events.append((n, f"FAIL {shown}: line {n}: {why}"))
            kinds = []
            for cite, plan in zip(reading.cites, plans[shown]):
                kind, why = self.judge(*plan[1:]) if plan[0] == "check" else plan
                kinds.append(kind)
                if kind != "pass":
                    label = {"fail": "FAIL", "skip": "SKIP", "other": "OTHER"}[kind]
                    events.append((cite.line, f"{label} {shown}: {cite.path} {cite.symbol} (line {cite.line}): {why}"))
            events.sort(key=lambda event: event[0])
            for _, text in events:
                print(text, flush=True)
            failed = failed or any(text.startswith("FAIL ") for _, text in events)
            total = len(reading.cites)
            if not reading.cites:
                print(f"FAIL {shown}: no symbol cites", flush=True)
                failed = True
            passed = kinds.count("pass")
            print(f"symbols: {shown}: {passed} of {total} pass, {kinds.count('skip')} skipped, {kinds.count('other')} "
                  "other", flush=True)
        return 1 if failed else 0


def record_lines(shown: str) -> tuple[list[str] | None, str | None]:
    """A record's lines, or the refusal (exit 2) for one that is not a file, cannot be read or is not UTF-8 (C2, C31)."""
    where = Path(shown)
    if not where.is_file():
        return None, f"check_claims.py: {shown}: not a file"
    try:
        blob = where.read_bytes()
    except OSError as exc:
        return None, f"check_claims.py: {shown}: cannot read: {exc.strerror or exc}"
    try:
        return split_lines(blob.decode("utf-8")), None
    except UnicodeDecodeError as exc:
        return None, f"check_claims.py: {shown}: not UTF-8 at byte {exc.start}"


def self_checkout(records: list[str], opts: SymbolOptions) -> tuple[Path | None, str | None, str | None]:
    """`self` for every record of the run: --repo self=DIR, else the one work tree holding them all (C82); with git's
    spelling of its top-level, when git gave one."""
    if "self" in opts.repos:
        return opts.repos["self"], opts.self_top, None
    tops: dict[str, Path] = {}
    for shown in records:
        top, why = toplevel(Path(shown).resolve().parent)
        if why:
            return None, None, f"check_claims.py: {why}"
        if top is None:
            return None, None, f"check_claims.py: {shown} is in no git work tree: pass --repo self=DIR"
        tops[str(top)] = top
    if len(tops) > 1:
        return None, None, "check_claims.py: the records are in two work trees: pass --repo self=DIR"
    spelled = next(iter(tops))
    return tops[spelled], spelled, None


def repo_path(value: str) -> Path:
    """A repository path the symbol mode is given, by --repo or --search, resolved once against the directory the tool was
    started in, so every later read, a temporary checkout's clone included, sees an absolute path (0004-MADR AR7, C90)."""
    return Path(value).resolve()


def repo_problem(name: str, path: Path) -> tuple[str | None, str | None]:
    """Why a --repo DIR cannot be used, or None; and, for self, git's spelling of its top level (0004-MADR AR7, C89):
    it must be a directory, and self's must be the top level of a git work tree."""
    if not path.exists():
        return "no such directory", None
    if not path.is_dir():
        return "not a directory", None
    if name != "self":
        return None, None
    top, why = toplevel(path)
    if why:
        return why, None
    try:
        same = top is not None and os.path.samefile(top, path)
    except OSError:
        same = False
    if not same:
        return "not the top level of a git work tree", None
    return None, str(top)


def symbol_options(args: argparse.Namespace, built: list[str]) -> tuple[SymbolOptions | None, str | None]:
    """The symbol mode's options, every repository path through one normaliser (0004-MADR AR7, C89, C90); or the
    refusal (exit 2) of a --repo DIR that cannot be used. Raises ValueError on a malformed NAME=VALUE."""
    repos: dict[str, Path] = {}
    self_top = None
    for name, value in pairs(args.repo, "--repo").items():
        path = repo_path(value)
        unusable, top = repo_problem(name, path)
        if unusable:
            return None, f"check_claims.py: --repo {name}={value}: {unusable}"
        repos[name] = path
        if name == "self":
            self_top = top
    return SymbolOptions(repos=repos, revs=pairs(args.rev, "--rev"), search=[repo_path(s) for s in args.search],
                         built=built, deleted_at=args.deleted_at, self_top=self_top), None


def run_symbols(records: list[str], opts: SymbolOptions) -> int:
    """The symbol mode: each record's cites checked by Go symbol, its exit status (0004-MADR AR4)."""
    if shutil.which(GO[0]) is None:
        print("check_claims.py: cannot run go: not on PATH", file=sys.stderr, flush=True)
        return 2
    texts = []
    for shown in records:
        lines, refusal = record_lines(shown)
        if lines is None:
            print(refusal, file=sys.stderr, flush=True)
            return 2
        texts.append((shown, lines))
    first_of: dict[tuple[int, int], str] = {}
    for shown in records:  # a record named twice, under any spelling, is refused: the same file by identity (C94)
        found = os.stat(shown)
        same = (found.st_dev, found.st_ino)
        if same in first_of:
            print(f"check_claims.py: {shown}: named twice (the same file as {first_of[same]})", file=sys.stderr, flush=True)
            return 2
        first_of[same] = shown
    self_dir, self_top, refusal = self_checkout(records, opts)
    if self_dir is None:
        print(refusal, file=sys.stderr, flush=True)
        return 2
    checker = Symbols(opts, Git(), self_dir, self_top)
    try:
        return checker.run(texts)
    except CannotRun as exc:
        print(f"check_claims.py: {exc}", file=sys.stderr, flush=True)
        return 2
    except OSError as exc:  # git cannot be run where a revision is read
        print(f"check_claims.py: cannot run git: {exc.strerror or exc}", file=sys.stderr, flush=True)
        return 2
    finally:
        checker.close()

# --- the Files mode (0004-MADR Amendment R, AR4 and AR8; the PLAN's P3d) --------------------------------------------

GOPLS = ["gopls"]  # how gopls is started; cases C59b, C72, C86 and C87 put a stand-in in its place
GOPLS_TIMEOUT = 300.0  # seconds for each gopls call (0004-MADR AR8); case C59b lowers it
GOPLS_VERSION = "v0.23.0"  # the pin (0004-MADR C87, DN7): moving it is an amendment of the record
GOPLS_INSTALL = f"go install golang.org/x/tools/gopls@{GOPLS_VERSION}"
GOOS_RUNS = ("linux", "darwin", "windows")  # gopls references runs once under each, in this order (AR8, C69)
GOPLS_VERSION_RE = re.compile(r"golang\.org/x/tools/gopls (?P<v>\S+)")
LOCATION_TAIL_RE = re.compile(r":\d+:\d+-(?:\d+:)?\d+$")
CALL_LINE_RE = re.compile(r"(?:caller|callee)\[\d+\]: .* in (?P<loc>.+)|identifier: .* in (?P<id>.+)")


def host_goos() -> str:
    """The GOOS a call made without one runs under: the caller's GOOS, else this system's."""
    return os.environ.get("GOOS") or {"win32": "windows", "darwin": "darwin"}.get(sys.platform, "linux")


def symbol_spec(value: str) -> tuple[str, str] | None:
    """A --symbol PATH:SYMBOL split at its last colon, PATH by AR5's path rule and SYMBOL by its symbol rule; else None
    (0004-MADR AR8, C65)."""
    path, sep, symbol = value.rpartition(":")
    return (path, symbol) if sep and cite_path(path) and SYMBOL_RE.fullmatch(symbol) else None


def gopls_location(text: str) -> str | None:
    """The file of a gopls location, `<file>:<line>:<col>-<end>` or `<file>:<line>:<col>-<line>:<col>`, matched from the
    right so that a Windows drive letter's colon stays in the file; None for a text of neither form (0004-MADR AR8, C68)."""
    m = LOCATION_TAIL_RE.search(text)
    if not m or not m.start():
        return None
    return text[:m.start()]


def call_target(line: str) -> str | None:
    """The location a call_hierarchy line names last, a caller's, a callee's or the identifier's; None for any other line
    (0004-MADR AR8, C86)."""
    m = CALL_LINE_RE.fullmatch(line)
    return (m.group("loc") or m.group("id")) if m else None


def gopls_relative(path: str, roots: list[str], fold: bool) -> str | None:
    """path relative to the first of roots that holds it, its parts joined with /; None when none holds it (0004-MADR
    AR8, C68). With fold, as os.path.normcase compares on Windows, \\ and / are one separator and case is ignored."""
    def parts(text: str) -> list[str]:
        return [p for p in (text.replace("\\", "/") if fold else text).split("/") if p]

    def key(items: list[str]) -> list[str]:
        return [p.lower() for p in items] if fold else items

    mine = parts(path)
    for root in roots:
        base = parts(root)
        if base and len(mine) > len(base) and key(mine[:len(base)]) == key(base):
            return "/".join(mine[len(base):])
    return None


def gopls_version(argv: list[str]) -> tuple[str, str | None]:
    """The first line `gopls version` prints, and the refusal (exit 2) when it names another version than the pin or
    cannot be read (0004-MADR AR8, C87); the self-test's requirement reads the same (C58b)."""
    rc, outb, _, why = tool_call([*argv, "version"], None, GOPLS_TIMEOUT)
    line = "" if why else first_line(outb.decode("utf-8", errors="replace"))
    m = GOPLS_VERSION_RE.fullmatch(line)
    if why or rc != 0 or not m:
        return line, f"check_claims.py: cannot read gopls version: {line or why or f'exit {rc}'}"
    if m.group("v") != GOPLS_VERSION:
        return line, f"check_claims.py: gopls {m.group('v')} is not the pinned {GOPLS_VERSION} ({GOPLS_INSTALL})"
    return line, None


def phase_section(lines: list[str], phase: str) -> list[str] | None:
    """The lines under the first heading whose text begins with phase and then ., : or white space, up to the next
    heading of its level or higher; None when there is no such heading (0004-MADR AR8). A fenced line is no heading."""
    out: list[str] = []
    level: int | None = None
    fence: tuple[str, int] | None = None
    for line in lines:
        opened = FENCE_RE.match(line)
        if fence:
            if (opened and opened.group("run")[0] == fence[0] and len(opened.group("run")) >= fence[1]
                    and not line[opened.end():].strip()):
                fence = None
        elif opened and not (opened.group("run")[0] == "`" and "`" in line[opened.end():]):
            fence = (opened.group("run")[0], len(opened.group("run")))
        else:
            text = heading_text(line)
            if text is not None:
                depth = len(line) - len(line.lstrip("#"))
                if level is not None and depth <= level:
                    break
                if level is None and phase_heading(phase, [text]):
                    level = depth
                    continue
        if level is not None:
            out.append(line)
    return out if level is not None else None


def files_spans(section: list[str]) -> list[str] | None:
    """The code spans of a section's Files block, from a line beginning **Files** to the next line beginning **, or to
    the section's end; None when the section has no such block (0004-MADR AR8)."""
    block: list[str] | None = None
    for line in section:
        if block is None:
            if line.startswith("**Files**"):
                block = [line]
        elif line.startswith("**"):
            break
        else:
            block.append(line)
    return None if block is None else [text for _, _, text in single_spans(" ".join(block))]


def covered(path: str, spans: list[str]) -> bool:
    """Whether a Files block's spans cover a scanned file (0004-MADR AR8, C85). A directory entry, ending in /, covers every
    file under it; a path entry, a .go entry holding /, its own path; a base name, a .go entry without /, a file of that
    name only in a directory the block names: a path entry's directory, or a directory entry itself."""
    dirs = [s.rstrip("/") for s in spans if s.endswith("/") and s.rstrip("/")]
    paths = {s for s in spans if s.endswith(".go") and "/" in s}
    bases = {s for s in spans if s.endswith(".go") and "/" not in s}
    named = set(dirs) | {p.rpartition("/")[0] for p in paths}
    if path in paths or any(path.startswith(d + "/") for d in dirs):
        return True
    folder, _, base = path.rpartition("/")
    return base in bases and folder in named


class Files:
    """One run of the Files mode over its symbols, in one tree (0004-MADR AR8)."""

    def __init__(self, checker: Symbols, tree: Tree) -> None:
        self.checker = checker
        self.tree = tree
        self.fold = os.name == "nt"
        self.files: dict[str, str] = {}  # each scanned file, and the first PATH:SYMBOL that named it
        self.callees: set[str] = set()
        self.outside: set[str] = set()
        self.failed = False

    def fail(self, label: str, why: str) -> None:
        self.failed = True
        print(f"FAIL --symbol {label}: {why}", flush=True)

    def shown(self, text: str) -> str:
        """A gopls message or line made repository-relative (0004-MADR C80, AR8's C86 note)."""
        return relative_message(text, self.tree.spellings, [])

    def where(self, path: str) -> str | None:
        """A file gopls named, repository-relative; None outside the repository. The path is compared as given, then
        resolved (0004-MADR AR8)."""
        rel = gopls_relative(path, self.tree.spellings, self.fold)
        if rel is None:
            with contextlib.suppress(OSError, ValueError):
                rel = gopls_relative(os.path.realpath(path), self.tree.spellings, self.fold)
        return rel

    def gopls(self, sub: str, loc: str, goos: str | None) -> tuple[list[str], str | None]:
        """One bounded gopls call in the tree: its non-blank output lines, or why it gave none. A call past
        GOPLS_TIMEOUT has its process tree killed, and gopls is not run in that tree again (0004-MADR AR8, C59b)."""
        shown_os = goos or host_goos()
        if sub == "references":
            rc, outb, errb, why = tool_call([*GOPLS, "references", "-d", loc], self.tree.root, GOPLS_TIMEOUT, goos)
        else:
            rc, outb, errb, why = tool_call([*GOPLS, "call_hierarchy", loc], self.tree.root, GOPLS_TIMEOUT)
        if why:
            self.tree.gopls_hung = f"gopls {sub} {why} (GOOS={shown_os})"
            return [], self.tree.gopls_hung
        if rc != 0:
            text = first_line(errb.decode("utf-8", errors="replace")) or first_line(outb.decode("utf-8", errors="replace"))
            return [], f"gopls {sub} exited {rc} (GOOS={shown_os}): {self.shown(text)}"
        return [ln.strip() for ln in outb.decode("utf-8", errors="replace").splitlines() if ln.strip()], None

    def scan(self, path: str, symbol: str) -> None:
        """One symbol: its position, the files of its references under each GOOS, and its callees (0004-MADR AR8)."""
        label = f"{path}:{symbol}"
        if self.tree.problem:
            self.fail(label, self.tree.problem)
            return
        if self.tree.gopls_hung:
            self.fail(label, f"not run: {self.tree.gopls_hung} earlier in this tree")
            return
        lines = self.checker.lines(self.tree, path)
        pos = declares(lines, symbol)
        if pos is None:
            self.fail(label, f"no declaration of {symbol} in {path}")
            return
        loc = f"{path}:{pos[0]}:{pos[1]}"
        found: set[str] = set()
        for goos in GOOS_RUNS:
            out, why = self.gopls("references", loc, goos)
            if why:
                self.fail(label, why)
                if self.tree.gopls_hung:
                    return
                continue
            seen: set[str] = set()
            for line in out:
                file = gopls_location(line)
                if file is None:
                    self.fail(label, f"gopls references printed a line the tool cannot read (GOOS={goos}): {self.shown(line)}")
                    continue
                rel = self.where(file)
                if rel is None:
                    self.outside.add(self.shown(file))
                else:
                    seen.add(rel)
            found |= seen
        for rel in found:
            self.files.setdefault(rel, label)
        if lines[pos[0] - 1].startswith("func "):  # a function or a method: its callees, never compared
            self.callees_of(label, loc)

    def callees_of(self, label: str, loc: str) -> None:
        out, why = self.gopls("call_hierarchy", loc, None)
        if why:
            self.fail(label, why)
            return
        for line in out:
            target = call_target(line)
            file = gopls_location(target) if target else None
            if file is None:
                self.fail(label, f"gopls call_hierarchy printed a line the tool cannot read (GOOS={host_goos()}): "
                                 f"{self.shown(line)}")
                continue
            if line.startswith("callee["):
                rel = self.where(file)
                if rel is not None:
                    self.callees.add(rel)

    def report(self) -> None:
        """The scan's lines, each kind sorted, repository-relative with / (0004-MADR AR4)."""
        for kind, items in (("file", self.files), ("callee", self.callees), ("outside", self.outside)):
            for item in sorted(items):
                print(f"{kind} {item}", flush=True)

    def compare(self, spans: list[str] | None, against: str | None, phase: str | None) -> list[str]:
        """With --against, each scanned file the phase's Files block does not cover, as a FAIL line (0004-MADR AR8)."""
        lacking = [] if spans is None else [rel for rel in sorted(self.files) if not covered(rel, spans)]
        for rel in lacking:
            print(f"FAIL {against}: {phase}: {rel} is not in the Files list (from {self.files[rel]})", flush=True)
        return lacking

    def finish(self, symbols: int, spans: list[str] | None, lacking: list[str], phase: str | None) -> int:
        """The summary line and the exit status: 1 on any FAIL line, else 0 (0004-MADR AR4)."""
        tail = "" if spans is None else f", {len(lacking)} not in {phase}'s Files list"
        print(f"files: {len(self.files)} files from {symbols} symbols{tail}", flush=True)
        return 1 if self.failed or lacking else 0


def run_files(specs: list[tuple[str, str]], against: str | None, phase: str | None, opts: SymbolOptions) -> int:
    """The Files mode: the files gopls finds for each symbol, and with --against those its phase's Files list lacks; its
    exit status (0004-MADR AR4, AR8)."""
    spans: list[str] | None = None
    if against is not None and phase is not None:
        lines, refusal = record_lines(against)
        if lines is None:
            print(refusal, file=sys.stderr, flush=True)
            return 2
        section = phase_section(lines, phase)
        if section is None:
            print(f"check_claims.py: --phase {phase}: no heading for {phase} in {against}", file=sys.stderr, flush=True)
            return 2
        spans = files_spans(section)
        if spans is None:
            print(f"check_claims.py: {phase}: no Files block in {against}", file=sys.stderr, flush=True)
            return 2
    if not shutil.which(GO[0]):
        print("check_claims.py: cannot run go: not on PATH", file=sys.stderr, flush=True)
        return 2
    if shutil.which(GOPLS[0]) is None:
        print(f"check_claims.py: cannot run gopls: not on PATH (install golang.org/x/tools/gopls@{GOPLS_VERSION})",
              file=sys.stderr, flush=True)
        return 2
    try:
        version, refusal = gopls_version([*GOPLS])
    except CannotRun as exc:
        print(f"check_claims.py: {exc}", file=sys.stderr, flush=True)
        return 2
    if refusal:
        print(refusal, file=sys.stderr, flush=True)
        return 2
    self_dir, self_top = opts.repos.get("self"), opts.self_top
    if self_dir is None:
        top, why = toplevel(Path.cwd())
        if why or top is None:
            print(f"check_claims.py: {why}" if why else "check_claims.py: the current directory is in no git work tree: "
                  "pass --repo self=DIR", file=sys.stderr, flush=True)
            return 2
        self_dir, self_top = top, str(top)
    checker = Symbols(opts, Git(), self_dir, self_top)
    try:
        print(f"gopls: {version}", flush=True)
        scanner = Files(checker, checker.self_tree)
        for path, symbol in specs:
            scanner.scan(path, symbol)
        scanner.report()
        lacking = scanner.compare(spans, against, phase)
        return scanner.finish(len(specs), spans, lacking, phase)
    except CannotRun as exc:
        print(f"check_claims.py: {exc}", file=sys.stderr, flush=True)
        return 2
    except OSError as exc:  # git cannot be run where a revision is read
        print(f"check_claims.py: cannot run git: {exc.strerror or exc}", file=sys.stderr, flush=True)
        return 2
    finally:
        checker.close()


def files_refusal(args: argparse.Namespace) -> str | None:
    """Why the Files mode refuses its command line (exit 2), or None (0004-MADR AR4, AR8, C65)."""
    if args.symbols:
        return "check_claims.py: --files and --symbols exclude each other"
    other = [flag for flag, value in (("--format", args.format), ("--heading", args.heading),
                                      ("--fetched", args.fetched), ("--built", args.built),
                                      ("--deleted-at", args.deleted_at)) if value is not None]
    other += [flag for flag, values in (("--placeholder", args.placeholder), ("--search", args.search)) if values]
    if other:
        return f"check_claims.py: --files refuses {other[0]}"
    if args.records:
        return f"check_claims.py: --files takes no RECORD, not {args.records[0]}"
    for flag, values in (("--repo", args.repo), ("--rev", args.rev)):
        named = [value for value in values if value.partition("=")[0] != "self"]
        if named:
            return f"check_claims.py: --files takes {flag} self=... only, not {named[0]}"
    if not args.symbol:
        return "check_claims.py: --files needs --symbol PATH:SYMBOL"
    if args.phase is not None and args.against is None:
        return "check_claims.py: --phase needs --against PLAN"
    if args.against is not None and args.phase is None:
        return "check_claims.py: --against needs --phase PN"
    bad = [value for value in args.symbol if symbol_spec(value) is None]
    if bad:
        return (f"check_claims.py: --symbol {bad[0]}: want PATH:SYMBOL, PATH a relative /-separated path ending in .go "
                "and SYMBOL a Go identifier or TYPE.NAME")
    return None


def main(argv: list[str] | None = None) -> int:
    refusal = check_python(sys.version_info)
    if refusal:
        print(refusal, file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0], allow_abbrev=False)
    ap.add_argument("records", nargs="*", metavar="RECORD", help="a record whose evidence rows are checked")
    ap.add_argument("--symbols", action="store_true",
                    help="check the records' Go symbol cites with go doc (0004-MADR Amendment R)")
    ap.add_argument("--built", metavar="P0,P1,...", help="with --symbols: the phases built ('' for none)")
    ap.add_argument("--deleted-at", metavar="REV", help="with --symbols: the revision a deleted name is read at")
    ap.add_argument("--files", action="store_true",
                    help="list the files gopls finds for each --symbol, compared with a phase's Files list "
                         "(0004-MADR Amendment R)")
    ap.add_argument("--symbol", action="append", default=[], metavar="PATH:SYMBOL",
                    help="with --files: a symbol the phase changes, PATH relative to the repository")
    ap.add_argument("--against", metavar="PLAN", help="with --files: the PLAN holding the phase's Files list")
    ap.add_argument("--phase", metavar="PN", help="with --files and --against: the phase whose Files list is compared")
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
                           or args.placeholder or args.heading or args.symbols or args.built is not None
                           or args.deleted_at is not None or args.files or args.symbol or args.against is not None
                           or args.phase is not None):
        print("check_claims.py: --self-test takes only --full and --budget", file=sys.stderr)
        return 2
    if args.self_test:
        return self_test(args.budget, args.full)
    lone = [flag for flag, value in (("--symbol", args.symbol), ("--against", args.against), ("--phase", args.phase))
            if value]
    if lone and not args.files:
        print(f"check_claims.py: {lone[0]} goes only with --files", file=sys.stderr)
        return 2
    if args.files:
        refused = files_refusal(args)
        if refused:
            print(refused, file=sys.stderr)
            return 2
    built: list[str] = []
    if not args.symbols:
        alone = [flag for flag, value in (("--built", args.built), ("--deleted-at", args.deleted_at))
                 if value is not None]
        if alone:
            print(f"check_claims.py: {alone[0]} goes only with --symbols", file=sys.stderr)
            return 2
    else:
        refused = [flag for flag, value in (("--format", args.format), ("--heading", args.heading),
                                            ("--fetched", args.fetched), ("--placeholder", args.placeholder))
                   if value]
        if refused:
            print(f"check_claims.py: --symbols refuses {refused[0]}", file=sys.stderr)
            return 2
        built = args.built.split(",") if args.built else []
        malformed_items = [item for item in built if not PHASE_RE.fullmatch(item)]
        if malformed_items:
            print(f"check_claims.py: --built item {malformed_items[0]!r} is not a phase: P, digits and an optional "
                  "lower-case letter", file=sys.stderr)
            return 2
    print(f"check_claims.py: go-shared {revision()}", flush=True)
    if args.files:
        try:
            opts, refusal = symbol_options(args, [])
        except ValueError as exc:
            print(f"check_claims.py: {exc}", file=sys.stderr)
            return 2
        if opts is None:
            print(refusal, file=sys.stderr, flush=True)
            return 2
        return run_files([symbol_spec(value) for value in args.symbol], args.against, args.phase, opts)
    if not args.records:
        ap.print_usage(sys.stderr)
        return 2
    if args.symbols:
        try:
            sym, refusal = symbol_options(args, built)
        except ValueError as exc:
            print(f"check_claims.py: {exc}", file=sys.stderr)
            return 2
        if sym is None:
            print(refusal, file=sys.stderr, flush=True)
            return 2
        return run_symbols(args.records, sym)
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
# The symbol mode's fixtures (0004-MADR AR10): gofix, three commits (Old, then Mid, then New), every go.mod at go 1.22.
P_BASE = ('package p\n\nimport "example.com/gofix/q"\n\n// F is the fixture\'s most cited function.\n'
          "func F() int { return q.H() }\n\nfunc g() {}\n\nvar v = 1\n\nconst (\n\tC = 1\n\tD = 2\n)\n\n"
          "type T struct {\n\tf int\n}\n\nfunc (T) M() {}\n\ntype t struct{}\n\nfunc (x t) m() {}\n\n"
          "func (x *t) pm() {}\n\ntype I interface {\n\tDo()\n}\n\ntype G[K comparable] struct {\n\tkey K\n}\n\n"
          "func (x G[K]) Get() K { return x.key }\n\nfunc Map[V any](v V) V { return v }\n")
P_COMMITS = (P_BASE + "\nfunc Old() {}\n\nfunc Gone() {}\n", P_BASE + "\nfunc Mid() {}\n", P_BASE + "\nfunc New() {}\n")
SHAPES_GO = ("package shapes\n\ntype E struct {\n\tX int\n}\n\nfunc (E) Promoted() {}\n\ntype Q struct{}\n\n"
             "func (Q) QM() {}\n\ntype T struct {\n\tE\n\t*Q\n\tName  int\n\tNameX int\n}\n\ntype A = E\n\n"
             "type (\n\tG struct {\n\t\tInner int\n\t}\n\tH int\n)\n\nconst (\n\tLong = iota\n\tLongerName\n)\n\n"
             "var One, Two int\n")
GOFIX_FILES = {
    ".gitignore": "records/\n",
    "go.mod": "module example.com/gofix\n\ngo 1.22\n",
    "p/q.go": "package p\n\nfunc Helper() {}\n",
    "p/tree.go": "package p\n\ntype Tree struct{}\n\nfunc (Tree) Admit() {}\n\nfunc (Tree) Stop() {}\n\nfunc (Tree) Wait() {}\n",
    "p/p_test.go": ('package p\n\nimport "testing"\n\nfunc helperOnlyInTest() int { return F() }\n\n'
                    'func TestF(t *testing.T) {\n\tif helperOnlyInTest() != 1 {\n\t\tt.Fatal("F")\n\t}\n}\n'),
    "p/w_windows.go": "package p\n\nfunc WinOnly() int { return F() }\n",
    "p/l_linux.go": "package p\n\nfunc linuxOnly() int { return F() }\n",
    "p/tag.go": "//go:build integration\n\npackage p\n\nfunc Tagged() int { return F() }\n",
    "q/q.go": "package q\n\n// H is called by p.F.\nfunc H() int {\n\treturn 1\n}\n",
    "use/use.go": ('package use\n\nimport "example.com/gofix/p"\n\nfunc Use() int { return p.F() }\n\n'
                   "func UsePos() int {\n\tp.Pos{}.M()\n\treturn p.Pos{Fld: 1}.Fld + p.B2 + p.NonASCII\n}\n"),
    # C69b's positions: a method, a field of a struct written across lines, a second name on a var line, and a name on
    # a line holding non-ASCII text, each referenced from use/use.go (0004-MADR AR10, AR15).
    "p/pos.go": ("package p\n\ntype Pos struct {\n\tFld int\n}\n\nfunc (Pos) M() {}\n\nvar A2, B2 int\n\n"
                 "var ä, NonASCII = 1, 2\n"),
    "broken/b.go": "package broken\n\nfunc B() int { return undefinedName }\n",
    "syntax/s.go": "package syntax\n\nfunc S( {\n}\n",
    "nested/go.mod": "module example.com/nested\n\ngo 1.22\n",
    "nested/n/n.go": "package n\n\nfunc N() {}\n",
    "shapes/shapes.go": SHAPES_GO,
    "tagonly/t.go": "//go:build integration\n\npackage tagonly\n\nfunc W() {}\n",
    "docs/readme.md": "# docs\n\nNo Go here.\n",
}
O_COMMITS = ("package o\n\nfunc Alpha() {}\n\nfunc Beta() {}\n", "package o\n\nfunc Alpha() {}\n\nfunc Gamma() {}\n")
# C91's module: it requires a dependency no module cache holds, so go prints its lookup warning before go doc's line.
GDEP_FILES = {
    ".gitignore": "records/\n",
    "go.mod": "module example.com/gdep\n\ngo 1.22\n\nrequire example.com/dep v1.0.0\n",
    "p/p.go": ('package p\n\nimport "example.com/dep"\n\nfunc F() { dep.X() }\n\ntype E struct {\n\tX int\n}\n\n'
               "type T struct {\n\tE\n}\n"),
}
# C59's and C77's stand-in for go: `hanggo.py MARKS ROOT ARGS...` answers `env GOVERSION` with go1.22.0, hangs on
# `doc` when run in ROOT (recording its process id and a count in MARKS), and otherwise runs the real go with ARGS.
HANGGO_PY = ("import os, shutil, subprocess, sys, time\n"
             "marks, root, args = sys.argv[1], sys.argv[2], sys.argv[3:]\n"
             "if args[:2] == ['env', 'GOVERSION']:\n"
             "    print('go1.22.0')\n"
             "    sys.exit(0)\n"
             "same = os.path.normcase(os.path.realpath(os.getcwd())) == os.path.normcase(os.path.realpath(root))\n"
             "if args[:1] == ['doc'] and same:\n"
             "    with open(os.path.join(marks, 'hang.pid'), 'w') as fh:\n"
             "        fh.write(str(os.getpid()))\n"
             "    with open(os.path.join(marks, 'hang.count'), 'a') as fh:\n"
             "        fh.write('x')\n"
             "    time.sleep(10)\n"
             "    sys.stderr.write('doc: no symbol ' + args[-1] + ' in package example.com/gofix\\n')\n"
             "    sys.exit(1)\n"
             "sys.exit(subprocess.run([shutil.which('go'), *args]).returncode)\n")
# The Files mode's gopls stand-ins (0004-MADR AR10; the PLAN's P3d Files): `goplsstand.py MODE MARKS ARGS...` answers
# `version` with v0.23.0, or with v0.22.0 (MODE v022) or `gopls: unknown` (MODE unknown); on `references` it hangs,
# recording its process id and a count in MARKS (MODE hang, C59b), or exits 2 (MODE exit2, C72); else it prints nothing.
GOPLSSTAND_PY = ("import os, sys, time\n"
                 "mode, marks, args = sys.argv[1], sys.argv[2], sys.argv[3:]\n"
                 "if args[:1] == ['version']:\n"
                 "    print({'v022': 'golang.org/x/tools/gopls v0.22.0', 'unknown': 'gopls: unknown'}.get(\n"
                 "        mode, 'golang.org/x/tools/gopls v0.23.0'))\n"
                 "    sys.exit(0)\n"
                 "if args[:1] == ['references'] and mode == 'hang':\n"
                 "    with open(os.path.join(marks, 'hang.pid'), 'w') as fh:\n"
                 "        fh.write(str(os.getpid()))\n"
                 "    with open(os.path.join(marks, 'hang.count'), 'a') as fh:\n"
                 "        fh.write('x')\n"
                 "    time.sleep(10)\n"
                 "    sys.exit(0)\n"
                 "if args[:1] == ['references'] and mode == 'exit2':\n"
                 "    sys.stderr.write('gopls: the stand-in exits 2 at this position\\n')\n"
                 "    sys.exit(2)\n"
                 "sys.exit(0)\n")


def unreadable_py(root: str) -> str:
    """C86's stand-in, written after the fixture with its resolved absolute root: on `references` one well-formed line, in
    gopls's one-line form, and one line of neither form holding the root, its path built with the host's separator."""
    return ("import os, sys\n"
            f"ROOT = {root!r}\n"
            "path = os.path.join(ROOT, 'p', 'p.go')\n"
            "args = sys.argv[1:]\n"
            "if args[:1] == ['version']:\n"
            "    print('golang.org/x/tools/gopls v0.23.0')\n"
            "elif args[:1] == ['references']:\n"
            "    print(path + ':3:6-7')\n"
            "    print('something else in ' + path)\n"
            "sys.exit(0)\n")


# The PLAN fixture of C71, C72 and C85: P5 and P7 with Files blocks, P17 (whose prose names use/use.go, read only if
# P7's section ran on past its heading), and P8 with no Files block. P7's block runs to its section's end.
PLAN_MD = ("# The Files mode's plan fixture\n\n### P5. Fifth\n\n**Files**: `p/` and `use.go`; spans that are no entries: "
           "`Tree.Admit`, `a.links`.\n\n**Rows.** C85.\n\n### P7. Seventh\n\n**Files**:\n\n"
           "* `p/` (a directory), `use/gone.go` (a path entry), `use.go` (a base name)\n"
           "* `docs/x.md` (a document the phase names)\n\n### P17. Seventeenth\n\nTouches `use/use.go`.\n\n"
           "**Files**: `use/`.\n\n### P8. Eighth, with no Files block\n\nNothing to list.\n")
PLAN_C71_MD = PLAN_MD.replace(", `use.go` (a base name)\n", "\n")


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
        write_bytes(self.helpers / "hanggo.py", HANGGO_PY.encode())
        self.tool_cache: dict[tuple, tuple] = {}  # the seam's cache, shared by every mutant of the run (AR10)
        self.notes: dict[str, str] = {}  # what a case could not run on this host, printed on its ok line
        self.symbol_trees()
        self.files_fixtures()

    def files_fixtures(self) -> None:
        """The Files mode's additions (the PLAN's P3d Files), written once, before any case: the plan fixture and its C71
        copy in gofix's ignored records/; the gopls stand-ins; C86's, holding gofix's resolved root; and C58b's directory
        holding only a `gopls` (on Windows a `gopls.cmd`) whose version is v0.22.0."""
        if PLAN_C71_MD == PLAN_MD:
            raise RuntimeError("C71's plan copy is the plan fixture: its anchor moved")
        self.plan = self.gofix / "records" / "plan.md"
        self.plan_c71 = self.gofix / "records" / "plan-c71.md"
        write_bytes(self.plan, PLAN_MD.encode("utf-8"))
        write_bytes(self.plan_c71, PLAN_C71_MD.encode("utf-8"))
        write_bytes(self.helpers / "goplsstand.py", GOPLSSTAND_PY.encode())
        self.unreadable = self.helpers / "goplsc86.py"
        write_bytes(self.unreadable, unreadable_py(os.path.realpath(self.gofix)).encode("utf-8"))
        self.v022 = self.root / "gopls-v022"
        script = self.helpers / "goplsv022.py"
        write_bytes(script, b"print('golang.org/x/tools/gopls v0.22.0')\n")
        if os.name == "nt":
            write_bytes(self.v022 / "gopls.cmd", f'@"{sys.executable}" "{script}" %*\r\n'.encode())
        else:
            write_bytes(self.v022 / "gopls", f"#!{sys.executable}\nprint('golang.org/x/tools/gopls v0.22.0')\n".encode())
            os.chmod(self.v022 / "gopls", 0o755)

    def commit(self, repo: Path, files: dict[str, str], message: str) -> str:
        for rel, text in files.items():
            write_bytes(repo / rel, text.encode("utf-8"))
        fixture_git(self, repo, "add", "-A")
        fixture_git(self, repo, "commit", "-q", "-m", message)
        return fixture_git(self, repo, "rev-parse", "HEAD")

    def symbol_trees(self) -> None:
        """The symbol mode's fixture repositories (0004-MADR AR10), written once, before any case: gofix, other, nomod
        and newgo under trees/; a go.work naming no module in a sibling directory, outside every tree and its parents
        (C84); and a directory in no work tree (C82)."""
        trees = self.root / "trees"
        self.gofix, self.other, self.nomod, self.newgo = (trees / n for n in ("gofix", "other", "nomod", "newgo"))
        for repo in (self.gofix, self.other, self.nomod, self.newgo):
            repo.mkdir(parents=True)
            fixture_git(self, repo, "init", "-q")
        self.g1 = self.commit(self.gofix, {**GOFIX_FILES, "p/p.go": P_COMMITS[0]}, "first: Old")
        self.g2 = self.commit(self.gofix, {"p/p.go": P_COMMITS[1]}, "second: Old renamed Mid")
        self.g3 = self.commit(self.gofix, {"p/p.go": P_COMMITS[2]}, "third: Mid renamed New")
        write_bytes(self.gofix / "p" / "p.go", (P_COMMITS[2] + "\nfunc Dirty() {}\n").encode())  # uncommitted (C66)
        write_bytes(self.gofix / "p" / "new.go", b"package p\n\nfunc Fresh() {}\n")  # untracked (C66)
        mod = {".gitignore": "records/\n", "go.mod": "module example.com/other\n\ngo 1.22\n"}
        self.o1 = self.commit(self.other, {**mod, "o/o.go": O_COMMITS[0]}, "first")
        self.o2 = self.commit(self.other, {"o/o.go": O_COMMITS[1]}, "second: Beta renamed Gamma")
        self.n1 = self.commit(self.nomod, {".gitignore": "records/\n", "x/x.go": "package x\n\nfunc X() {}\n"}, "one")
        self.commit(self.newgo, {".gitignore": "records/\n", "go.mod": "module example.com/newgo\n\ngo 1.999\n",
                                 "p/p.go": "package p\n\nfunc F() {}\n"}, "one")
        self.gdep = trees / "gdep"  # C91: its module requires a dependency the empty module cache lacks
        self.gdep.mkdir()
        fixture_git(self, self.gdep, "init", "-q")
        self.commit(self.gdep, GDEP_FILES, "one")
        self.modcache = self.root / "modcache"
        self.modcache.mkdir()
        self.gowork = self.root / "gowork" / "go.work"
        write_bytes(self.gowork, b"go 1.22\n")
        self.notree = self.root / "notree"
        self.notree.mkdir()

    def srec(self, name: str, text: str, repo: Path | None = None) -> Path:
        """A symbol-mode record, written in repo's ignored records/ directory (gofix by default), so `self` is repo."""
        path = (repo or self.gofix) / "records" / f"{name}.md"
        write_bytes(path, text.encode("utf-8"))
        return path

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


# --- the symbol mode's cases (0004-MADR AR10; the PLAN's P3c) -------------------------------------------------------

SUMMARY_RE = re.compile(r"^symbols: (?P<rec>.+): (?P<p>\d+) of (?P<t>\d+) pass, (?P<s>\d+) skipped, (?P<o>\d+) other$")
WT = " in self's working tree"


def count(out: str, rec: Path, which: str) -> int | None:
    """One count of a record's summary line: p, t, s or o. A case reads only the count its row names (AR15, FIX-4)."""
    for line in out.splitlines():
        m = SUMMARY_RE.match(line)
        if m and m.group("rec") == str(rec):
            return int(m.group(which))
    return None


def summarised(out: str, rec: Path) -> bool:
    """Whether the record's summary line was printed, whatever its counts."""
    return any((m := SUMMARY_RE.match(line)) and m.group("rec") == str(rec) for line in out.splitlines())


def marked(out: str) -> list[str]:
    return [line for line in out.splitlines() if line.startswith(("FAIL ", "SKIP ", "OTHER "))]


def line_no(text: str, needle: str, nth: int = 1) -> int:
    """The line number of the nth line of text holding needle."""
    hits = [n for n, line in enumerate(text.split("\n"), 1) if needle in line]
    return hits[nth - 1] if len(hits) >= nth else 0


def cite_line(kind: str, rec: Path, text: str, path: str, symbol: str, why: str, nth: int = 1) -> str:
    return f"{kind} {rec}: {path} {symbol} (line {line_no(text, f'`{path}` `{symbol}`', nth)}): {why}"


def symbols_run(mod: ModuleType, ctx: Context, name: str, text: str, wants: list[str], *flags: object,
                repo: Path | None = None) -> str | None:
    """One record in one --symbols run: its FAIL, SKIP and OTHER lines must be exactly wants, in that order, its summary
    line printed (its counts are not read: a case reads only a count its row names), and the exit 1 when one is a FAIL,
    else 0."""
    rec = ctx.srec(name, text, repo)
    rc, out, err = run_main(mod, ["--symbols", rec, *flags])
    want_rc = 1 if any(w.startswith("FAIL ") for w in wants) else 0
    return expect(rc == want_rc and marked(out) == [w.replace("<rec>", str(rec)) for w in wants]
                  and summarised(out, rec), f"exit {rc}; want {want_rc}, the record's summary line and the lines "
                                            f"{[w.replace('<rec>', '…') for w in wants]}, got {marked(out)!r}", out, err)


def case_c46(mod: ModuleType, ctx: Context) -> str | None:
    text = ("# C46\n\nProse cites `p/p.go` `F` in a sentence.\n\n| Where | What |\n| :--- | :--- |\n"
            "| a cell | `p/p.go` `G` |\n\n* a list item citing `p/p.go` `T.M`\n* the next item\n\n"
            "A cite wrapped across a soft line break, `p/q.go`\n`Helper`, is read whole.\n\n"
            "Not cites: `runtime.rs` `x`, `v1.38.0` `types_gen.go`, ``p/p.go`` `Map`, and the second name of\n\n"
            "`p/p.go` `F`, `Missing`.\n")
    rec = ctx.srec("c46", text)
    bare = ctx.srec("c46-none", "# C46, no cite\n\nOnly `p/p.go` alone, and `F`, `G` with no path.\n")
    rc, out, err = run_main(mod, ["--symbols", rec, bare])
    ok = (rc == 1 and count(out, rec, "t") == 5 and "Missing" not in out
          and marked(out) == [f"FAIL {bare}: no symbol cites"])
    if not ok:
        return expect(False, f"exit {rc}; want 1, T 5 (got {count(out, rec, 't')}), no line naming Missing, and "
                             "only the second record's no symbol cites", out, err)
    crlf = ctx.srec("c46-crlf", text.replace("\n", "\r\n"))
    runs = [run_main(mod, ["--symbols", r]) for r in (rec, crlf)]
    same = [(rc, out.replace(str(r), "<rec>")) for (rc, out, _), r in zip(runs, (rec, crlf))]
    return expect(same[0] == same[1] and same[0][0] == 0, f"LF and CRLF: {same!r}; want the same output, exit 0")


def case_c47(mod: ModuleType, ctx: Context) -> str | None:
    text = ("# C47\n\nOutside: `p/p.go` `F`.\n\n```\n`p/p.go` `Missing`\n<!-- symbols: at nosuch -->\n```\n\n"
            "~~~go title\n`p/p.go` `Missing`\n<!-- symbols: at nosuch -->\n~~~\n\nAfter: `p/p.go` `g`.\n")
    rec = ctx.srec("c47", text)
    rc, out, err = run_main(mod, ["--symbols", rec])
    return expect(rc == 0 and not marked(out) and count(out, rec, "t") == 2,
                  f"exit {rc}; want 0, no line, T 2 (got {count(out, rec, 't')})", out, err)


def case_c48(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C48\n\n`p/p.go` `Missing`\n\n`p/p.go` `T.Missing`\n\n`p/p.go` `F`\n"
    rec = ctx.srec("c48", text)
    rc, out, err = run_main(mod, ["--symbols", rec])
    wants = [cite_line("FAIL", rec, text, "p/p.go", "Missing", "no symbol Missing in p" + WT),
             cite_line("FAIL", rec, text, "p/p.go", "T.Missing", "no method or field T.Missing in p" + WT)]
    return expect(rc == 1 and marked(out) == wants and count(out, rec, "p") == 1 and count(out, rec, "t") == 3,
                  f"exit {rc}; want 1, the two lines, and 1 of 3 pass (got P {count(out, rec, 'p')})", out, err)


def case_c49(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C49\n\n<!-- symbols: at {ctx.g1} -->\n\n`p/p.go` `Old`\n\n<!-- symbols: end -->\n\n"
            "Outside: `p/p.go` `Old`\n\n`p/p.go` `New`\n\n`p/gone.go` `f`\n")
    return symbols_run(mod, ctx, "c49", text, [cite_line("FAIL", Path("<rec>"), text, "p/p.go", "Old",
                                                         "no symbol Old in p" + WT, 2),
                                               cite_line("FAIL", Path("<rec>"), text, "p/gone.go", "f",
                                                         "no symbol f in p" + WT)])


def case_c50(mod: ModuleType, ctx: Context) -> str | None:
    text = ("# C50\n\n`p/p_test.go` `helperOnlyInTest`\n\n`p/p_test.go` `TestGone`\n\n`p/p.go` `helperOnlyInTest`\n\n"
            "`p/gone_test.go` `helperOnlyInTest`\n")
    rec = Path("<rec>")
    return symbols_run(mod, ctx, "c50", text, [
        cite_line("FAIL", rec, text, "p/p_test.go", "TestGone", "no declaration of TestGone in p/p_test.go" + WT),
        cite_line("FAIL", rec, text, "p/p.go", "helperOnlyInTest", "no symbol helperOnlyInTest in p" + WT)])


def case_c51(mod: ModuleType, ctx: Context) -> str | None:
    names = ["t", "t.m", "t.pm", "m", "T.f", "I.Do", "g", "v", "C"]
    text = "# C51\n\n" + "".join(f"`p/p.go` `{n}`\n\n`p/gone.go` `{n}`\n\n" for n in names)
    return symbols_run(mod, ctx, "c51", text, [])


def case_c52(mod: ModuleType, ctx: Context) -> str | None:
    return symbols_run(mod, ctx, "c52", "# C52\n\n`p/p.go` `G`\n\n`p/p.go` `G.Get`\n\n`p/p.go` `Map`\n", [])


def case_c53(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C53\n\n`p/p.go` `Helper`\n\n`p/gone.go` `F`\n"
    return symbols_run(mod, ctx, "c53", text, [cite_line(
        "FAIL", Path("<rec>"), text, "p/p.go", "Helper", f"Helper is not declared in p/p.go{WT}; declared in p/q.go")])


def case_c54(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C54\n\n`p/w_windows.go` `WinOnly`\n\n`p/tag.go` `Tagged`\n\n`p/w_windows.go` `NotThere`\n"
    return symbols_run(mod, ctx, "c54", text, [cite_line("FAIL", Path("<rec>"), text, "p/w_windows.go", "NotThere",
                                                         "no symbol NotThere in p" + WT)])


C55_LINE = "syntax does not parse in self's working tree: syntax/s.go:3:9: expected ')', found '{'"


def case_c55(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C55\n\n`broken/b.go` `B`\n\n`syntax/s.go` `S`\n"
    rec = ctx.srec("c55", text)
    rc, out, err = run_main(mod, ["--symbols", rec])
    lines = marked(out)
    head = f"FAIL {rec}: syntax/s.go S (line {line_no(text, '`S`')}): "
    return expect(rc == 1 and len(lines) == 1 and lines[0].startswith(head + C55_LINE),
                  f"exit {rc}; want 1 and one line beginning {C55_LINE!r}", out, err)


def case_c56(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C56\n\n`nested/n/n.go` `N`\n\n<!-- symbols: at {ctx.n1} in nomod -->\n\n`x/x.go` `X`\n\n"
            "<!-- symbols: end -->\n\n`nested/n/n.go` `Nope`\n")
    rec = Path("<rec>")
    return symbols_run(mod, ctx, "c56", text, [
        cite_line("FAIL", rec, text, "x/x.go", "X", f"no go.mod above x at nomod {ctx.n1}"),
        cite_line("FAIL", rec, text, "nested/n/n.go", "Nope", "no symbol Nope in nested/n" + WT)],
        "--repo", f"nomod={ctx.nomod}")


def case_c57(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C57\n\n`types_gen.go` `SubagentUpdate`\n\n`vendorx/x.go` `X`\n\n`docs/a.go` `X`\n\n`p/nosuch/x.go` `X`\n\n"
            f"<!-- symbols: at {ctx.o1} in other -->\n\n`zz/x.go` `X`\n\n<!-- symbols: end -->\n")
    rec = ctx.srec("c57", text)
    rc, out, err = run_main(mod, ["--symbols", rec, "--repo", f"other={ctx.other}"])
    wants = [cite_line("OTHER", rec, text, "types_gen.go", "SubagentUpdate", ". holds no Go package" + WT),
             cite_line("OTHER", rec, text, "vendorx/x.go", "X", "vendorx holds no Go package" + WT),
             cite_line("OTHER", rec, text, "docs/a.go", "X", "docs holds no Go package" + WT),
             cite_line("FAIL", rec, text, "p/nosuch/x.go", "X", "p/nosuch is not a directory" + WT),
             cite_line("FAIL", rec, text, "zz/x.go", "X", f"zz holds no Go package at other {ctx.o1}")]
    return expect(rc == 1 and marked(out) == wants and count(out, rec, "o") == 3,
                  f"exit {rc}; want 1, the five lines and O 3 (got {count(out, rec, 'o')})", out, err)


def case_c58(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.srec("c58", "# C58\n\n`p/p.go` `F`\n")
    env = {**os.environ, "PATH": str(ctx.scratch("c58-empty-path"))}
    proc = subprocess.run([sys.executable, str(mod.__file__), "--symbols", str(rec)], cwd=ctx.scratch("c58"),
                          env=env, capture_output=True, text=True, timeout=120)
    if not (proc.returncode == 2 and "check_claims.py: cannot run go: not on PATH" in proc.stderr.splitlines()
            and "Traceback" not in proc.stderr and "symbols:" not in proc.stdout):
        return expect(False, f"no go for --symbols: exit {proc.returncode}; want 2 and the PATH line",
                      proc.stdout, proc.stderr)
    git_dir = Path(shutil.which("git")).parent
    if shutil.which("go", path=str(git_dir)):
        ctx.notes["C58"] = "the --self-test input not run: git's directory holds go on this host"
        return None
    env = {**os.environ, "PATH": str(git_dir), SELFTEST_CHILD: "1"}
    proc = subprocess.run([sys.executable, str(mod.__file__), "--self-test"], cwd=ctx.scratch("c58b"), env=env,
                          capture_output=True, text=True, timeout=120)
    return expect(proc.returncode == 2 and "FAIL self-test: go must be on PATH" in proc.stdout.splitlines()
                  and "Traceback" not in proc.stderr,
                  f"--self-test with git and no go: exit {proc.returncode}; want 2 and the go line",
                  proc.stdout, proc.stderr)


def case_c59(mod: ModuleType, ctx: Context) -> str | None:
    marks = ctx.scratch("c59")  # a fresh stand-in argument list each run, so no cache entry is ever shared (C77)
    text = (f"# C59\n\n`p/gone.go` `F`\n\n`p/p.go` `G`\n\n<!-- symbols: at {ctx.g3} -->\n\n`p/p.go` `F`\n\n"
            "<!-- symbols: end -->\n")
    rec = ctx.srec("c59", text)
    saved = mod.GO, mod.GO_TIMEOUT
    try:
        mod.GO, mod.GO_TIMEOUT = [sys.executable, str(ctx.helpers / "hanggo.py"), str(marks), str(ctx.gofix)], 2.0
        rc, out, err = run_main(mod, ["--symbols", rec])
    finally:
        mod.GO, mod.GO_TIMEOUT = saved
    wants = [cite_line("FAIL", rec, text, "p/gone.go", "F", "go doc timed out after 2 s"),
             cite_line("FAIL", rec, text, "p/p.go", "G", "not run: go doc timed out after 2 s earlier in this tree")]
    problem = expect(rc == 1 and marked(out) == wants, f"exit {rc}; want 1, F timed out, G not run, the region's "
                                                       "F checked", out, err)
    return problem or process_gone(marks / "hang.pid", "hanggo.py")


def git_state(repo: Path) -> tuple[bytes, bool]:
    proc = subprocess.run(["git", "-C", str(repo), "status", "--porcelain"], capture_output=True, check=False)
    return proc.stdout, (repo / ".git" / "worktrees").exists()


def case_c60(mod: ModuleType, ctx: Context) -> str | None:
    unknown = "0123456789abcdef0123456789abcdef01234567"
    text = (f"# C60\n\n<!-- symbols: at {ctx.g1} -->\n\n`p/p.go` `Old`\n\n<!-- symbols: at {ctx.g2} -->\n\n"
            f"`p/p.go` `Mid`\n\n<!-- symbols: end -->\n\n`p/p.go` `New`\n\n<!-- symbols: at {unknown} -->\n\n"
            "`p/p.go` `F`\n\n<!-- symbols: end -->\n")
    before = git_state(ctx.gofix)
    holders = ctx.scratch("c60-checkouts")
    saved = mod.CHECKOUT_DIR
    try:
        mod.CHECKOUT_DIR = holders
        problem = symbols_run(mod, ctx, "c60", text, [cite_line("FAIL", Path("<rec>"), text, "p/p.go", "F",
                                                                f"revision {unknown} not in self")])
    finally:
        mod.CHECKOUT_DIR = saved
    left = sorted(p.name for p in holders.iterdir())
    return problem or expect(git_state(ctx.gofix) == before and not before[1] and not left,
                             f"after the run: status and worktrees {git_state(ctx.gofix)!r}, before {before!r}; "
                             f"checkouts left {left}")


def case_c61(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C61\n\n<!-- symbols: end -->\n\n`p/p.go` `F`\n\n<!-- symbols: at -->\n<!-- symbols: maybe -->\n"
            f"<!-- symbols: at x\n\nThe marker `<!-- symbols: end -->` in a code span is prose.\n\n"
            f"<!-- symbols: at {ctx.g1} -->\n\n`p/p.go` `Old`\n")
    at = line_no(text, f"at {ctx.g1}")
    wants = [f"FAIL <rec>: line {line_no(text, 'end -->')}: symbols: end with no region open",
             f"FAIL <rec>: line {line_no(text, 'at -->')}: malformed marker",
             f"FAIL <rec>: line {line_no(text, 'maybe')}: malformed marker",
             f"FAIL <rec>: line {line_no(text, 'at x')}: malformed marker",
             f"FAIL <rec>: line {at}: history region opened here is not closed"]
    return symbols_run(mod, ctx, "c61", text, wants)


def case_c61b(mod: ModuleType, ctx: Context) -> str | None:
    looks = ["<!--symbols: end-->", "<!-- Symbols: at x -->", "<!--  symbols: names -->", "<!-- symbolsx -->"]
    text = ("# C61b\n\n`p/p.go` `F`\n\n" + "".join(f"{look}\n\n" for look in looks)
            + "In a sentence, `<!--symbols: end-->` is prose.\n")
    wants = [f"FAIL <rec>: line {line_no(text, look)}: malformed marker" for look in looks]
    return symbols_run(mod, ctx, "c61b", text, wants)


PHASES = "### P1. First\n\n### P2. Second\n\n"
NAMES = "<!-- symbols: names -->\n\n| Symbol | Package | Built in | Deleted in |\n| :--- | :--- | :--- | :--- |\n"


def case_c62(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C62\n\n{PHASES}{NAMES}| `Tree` | `p` | P1 | — |\n"
            "| `Tree.Admit`, `Tree.Stop` (see `NotAName`) | `p` | P1 | — |\n\n"
            "`p/tree.go` `Tree.Admit`\n\n`p/tree.go` `Tree.Wait`\n\n`p/p.go` `NotAName`\n")
    rec = ctx.srec("c62", text)
    second = ctx.srec("c62-second", "# C62, a second record\n\n`p/tree.go` `Tree.Stop`\n")
    rc, out, err = run_main(mod, ["--symbols", rec, second, "--built", ""])
    not_built = "built in P1, not built"
    wants = [cite_line("SKIP", rec, text, "p/tree.go", "Tree.Admit", not_built),
             cite_line("SKIP", rec, text, "p/tree.go", "Tree.Wait", not_built),
             cite_line("FAIL", rec, text, "p/p.go", "NotAName", "no symbol NotAName in p" + WT),
             f"SKIP {second}: p/tree.go Tree.Stop (line 3): {not_built}"]
    if not (rc == 1 and marked(out) == wants):
        return expect(False, f"--built '': exit {rc}; want 1, three SKIP lines and NotAName failing", out, err)
    rc, out, err = run_main(mod, ["--symbols", rec, second, "--built", "P1"])
    return expect(rc == 1 and marked(out) == [wants[2]], f"--built P1: exit {rc}; want 1, NotAName alone failing",
                  out, err)


def case_c63(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C63\n\n{PHASES}{NAMES}| `Gone` | `p` | — | P2 |\n| `Temp` | `p` | P1 | P2 |\n\n"
            "`p/p.go` `Gone`\n\n`p/p.go` `Temp`\n")
    problem = symbols_run(mod, ctx, "c63", text, [cite_line("SKIP", Path("<rec>"), text, "p/p.go", "Temp",
                                                            "built in P1 and deleted in P2")],
                          "--built", "P1,P2", "--deleted-at", ctx.g1)
    if problem:
        return problem
    rc, out, err = run_main(mod, ["--symbols", ctx.gofix / "records" / "c63.md", "--built", "P1,P2"])
    want = "check_claims.py: --deleted-at REV is needed: names deleted in a built phase are cited"
    return expect(rc == 2 and want in err.splitlines() and not marked(out),
                  f"no --deleted-at: exit {rc}; want 2 and {want!r}", out, err)


def case_c64(mod: ModuleType, ctx: Context) -> str | None:
    text = f"# C64\n\n{PHASES}{NAMES}| `Never` | `p` | P1 | — |\n\n`p/p.go` `F`\n"
    row = line_no(text, "`Never`")
    return symbols_run(mod, ctx, "c64", text, [f"FAIL <rec>: line {row}: names row: Never is built in P1, which is "
                                               f"built, but no symbol Never in p{WT}"], "--built", "P1")


def case_c65(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.srec("c65", "# C65\n\n`p/p.go` `F`\n")
    # Each input passes only when stderr names its own flag or value (P3c build pass 3, AR17), as a word: `--symbol` in
    # `--symbols` does not count. From P3d the Files mode's inputs are the tool's own refusals, which replace argparse's
    # `unrecognized arguments` of P3c (the PLAN's P3d step 3.1); a --symbol value is refused by the Files mode, so those
    # inputs run with --files and no record.
    inputs = [(["--symbols", "--built", "P1,phase2", rec], "phase2"), (["--built", "P1", rec], "--built"),
              (["--symbols", "--format", "index", rec], "--format"),
              (["--symbols", "--placeholder", "<a>=b", rec], "--placeholder"),
              (["--symbol", "p/p.go:F", rec], "--symbol"), (["--files", "--symbol", "p/p.go:F", "--phase", "P1"], "--phase"),
              (["--files"], "--files")]
    inputs += [(["--files", "--symbol", value], value) for value in ("/abs/p.go:F", "../p.go:F", "p\\p.go:F", "p/p.go")]
    for flags, name in inputs:
        rc, out, err = run_main(mod, flags)
        word = re.compile(r"(?<![\w-])" + re.escape(name) + r"(?![\w-])")
        if not (rc == 2 and any(word.search(line) for line in err.splitlines()) and "symbols:" not in out
                and "claims:" not in out and summary_of(out) is None):
            return expect(False, f"{flags}: exit {rc}; want 2, stderr naming {name!r}, nothing checked", out, err)
    return None


def case_c66(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C66\n\n`p/p.go` `Dirty`\n\n`p/new.go` `Fresh`\n"
    files = [ctx.gofix / "p" / "p.go", ctx.gofix / "p" / "new.go"]
    before = ([f.read_bytes() for f in files], git_state(ctx.gofix))
    problem = symbols_run(mod, ctx, "c66", text, [])
    rec = Path("<rec>")
    problem = problem or symbols_run(mod, ctx, "c66", text, [
        cite_line("FAIL", rec, text, "p/p.go", "Dirty", "no symbol Dirty in p at self HEAD"),
        cite_line("FAIL", rec, text, "p/new.go", "Fresh", "no symbol Fresh in p at self HEAD")], "--rev", "self=HEAD")
    after = ([f.read_bytes() for f in files], git_state(ctx.gofix))
    return problem or expect(after == before and not before[1][1], "the working tree, its status or .git/worktrees "
                                                                   "changed")


def case_c67(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C67\n\n{PHASES}{NAMES}| `Alpha` | `o` | P1 | — |\n\n<!-- symbols: at {ctx.o1} in other -->\n\n"
            f"`o/o.go` `Alpha`\n\n`o/o.go` `Beta`\n\n<!-- symbols: end -->\n\n<!-- symbols: at {ctx.o1} in missing -->\n\n"
            "Missing: `o/o.go` `Alpha`\n\n<!-- symbols: end -->\n")
    rec = Path("<rec>")
    gone = cite_line("FAIL", rec, text, "o/o.go", "Alpha", "no checkout of missing (pass --repo missing=DIR)", 2)
    for flags in (["--repo", f"other={ctx.other}"], []):
        problem = symbols_run(mod, ctx, "c67", text, [gone], *flags)
        if problem:
            return f"{flags or 'found by the search'}: {problem}"
    return symbols_run(mod, ctx, "c67", text, [
        cite_line("FAIL", rec, text, "o/o.go", "Beta", f"no symbol Beta in o at other {ctx.o2}"), gone],
        "--rev", f"other={ctx.o2}")


def case_c77(mod: ModuleType, ctx: Context) -> str | None:
    marks = ctx.scratch("c77")
    stand = [sys.executable, str(ctx.helpers / "hanggo.py"), str(marks), str(ctx.gofix), "doc", "-u", "-c", "./p", "F"]
    real = [*mod.GO, "env", "GOVERSION"]
    saved = mod.TOOL_CACHE, mod.TOOL_REAL
    cache: dict = {}  # a fresh cache: this case's own, never the run's shared one (AR15; ratified, AR17)
    try:
        mod.TOOL_CACHE, mod.TOOL_REAL = cache, tuple(mod.GO)
        for _ in range(2):
            mod.tool_call(stand, ctx.gofix, 2.0)
        ran = len((marks / "hang.count").read_text()) if (marks / "hang.count").exists() else 0
        got = [mod.tool_call(real, ctx.gofix, limit) for limit in (120.0, 60.0, 120.0)]
    finally:
        mod.TOOL_CACHE, mod.TOOL_REAL = saved
    stored = sorted(key[3] for key in cache if list(key[0]) == real)
    # The third call is served from the cache: it returns the very tuple the first stored (P3c build pass 3, AR17).
    served = got[2] is got[0] and got[1] is not got[0]
    problem = expect(ran == 2 and stored == [60.0, 120.0] and served and not any(list(key[0]) == stand for key in cache),
                     f"the stand-in ran {ran} times (want 2); the real go's entries {stored} (want [60.0, 120.0]); the "
                     f"third call served from the cache: {served} (want True)")
    return problem or process_gone(marks / "hang.pid", "hanggo.py")


def case_c78(mod: ModuleType, ctx: Context) -> str | None:
    names = ["Long", "LongerName", "Lon", "T.Name", "T.NameX", "T.Nam", "Two", "Tw"]
    text = "# C78\n\n" + "".join(f"`shapes/shapes.go` `{n}`\n\n" for n in names)
    rec = Path("<rec>")
    return symbols_run(mod, ctx, "c78", text, [
        cite_line("FAIL", rec, text, "shapes/shapes.go", "Lon", "no symbol Lon in shapes" + WT),
        cite_line("FAIL", rec, text, "shapes/shapes.go", "T.Nam", "no method or field T.Nam in shapes" + WT),
        cite_line("FAIL", rec, text, "shapes/shapes.go", "Tw", "no symbol Tw in shapes" + WT)])


def case_c79(mod: ModuleType, ctx: Context) -> str | None:
    names = ["G.Inner", "H", "T.E", "T.Q", "A"]
    text = ("# C79\n\n" + "".join(f"`shapes/shapes.go` `{n}`\n\n" for n in names) + "`shapes/gone.go` `T.E`\n\n"
            + "".join(f"`shapes/shapes.go` `{n}`\n\n" for n in ("T.X", "T.Promoted", "A.Promoted")))
    rec, path = Path("<rec>"), "shapes/shapes.go"
    return symbols_run(mod, ctx, "c79", text, [
        cite_line("FAIL", rec, text, path, "T.X", "X is promoted into T from E; cite E.X"),
        cite_line("FAIL", rec, text, path, "T.Promoted", "Promoted is promoted into T from E; cite E.Promoted"),
        cite_line("FAIL", rec, text, path, "A.Promoted", "A is an alias of E; cite E.Promoted")])


def case_c80(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C80\n\n`tagonly/t.go` `W`\n\n`tagonly/gone.go` `W`\n\n`tagonly/t.go` `Nope`\n\n`syntax/s.go` `S`\n"
    rec = ctx.srec("c80", text)
    rc, out, err = run_main(mod, ["--symbols", rec])
    nope = cite_line("FAIL", rec, text, "tagonly/t.go", "Nope",
                     f"no symbol Nope in tagonly{WT} (no package for this system; its files searched)")
    syntax = f"FAIL {rec}: syntax/s.go S (line {line_no(text, '`S`')}): {C55_LINE}"
    lines = marked(out)
    # Laid out under A10: a syntax-error line, when there is one, must be C55's; under C55's plant there is none.
    rest = [line for line in lines if line != nope]
    leaks = [str(ctx.gofix), os.path.realpath(ctx.gofix), str(Path.home()), "example.com/gofix"]
    shown = (out + err).replace(str(rec), "<rec>")  # the record's own path is the caller's, not go's
    leaked = [leak for leak in leaks for line in shown.splitlines()
              if leak in line and not line.startswith("check_claims.py: go-shared")]
    return expect(rc == 1 and nope in lines and all(line.startswith(syntax) for line in rest) and len(rest) <= 1
                  and not leaked, f"exit {rc}; want 1, Nope's line, at most C55's syntax line, no leak (leaked "
                                  f"{len(leaked)})", out, err)


def case_c81(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C81\n\n{PHASES}{NAMES}| `Helper` | `p` | P15 | — |\n| `Map` | `p` | — | P16 |\n"
            "| `X1` | `pp` | — | P2 |\n| `X2` | `docs` | — | P2 |\n\n`p/q.go` `Helper`\n\n`p/p.go` `Map`\n")
    rows = [f"FAIL <rec>: line {line_no(text, '`Helper` |')}: names row: built in P15, which is no phase heading of the "
            "records named",
            f"FAIL <rec>: line {line_no(text, '`Map` |')}: names row: deleted in P16, which is no phase heading of the "
            "records named",
            f"FAIL <rec>: line {line_no(text, '`pp`')}: names row: Package pp is not a directory of self holding Go files",
            f"FAIL <rec>: line {line_no(text, '`docs`')}: names row: Package docs is not a directory of self holding Go "
            "files"]
    problem = symbols_run(mod, ctx, "c81", text, rows)
    if problem:
        return f"no --built: {problem}"
    return symbols_run(mod, ctx, "c81", text, ["FAIL --built: P15 is no phase heading of the records named", *rows],
                       "--built", "P1,P15")


def case_c82(mod: ModuleType, ctx: Context) -> str | None:
    probe = subprocess.run(["git", "-C", str(ctx.notree), "rev-parse", "--show-toplevel"], capture_output=True)
    if probe.returncode == 0:
        return f"the scratch directory is in a work tree ({first_line(probe.stdout.decode())}): the case cannot run here"
    text = "# C82\n\n`p/p.go` `F`\n\n`p/p.go` `Missing`\n"
    orig = ctx.srec("c82", text)
    copy = ctx.notree / "c82.md"
    write_bytes(copy, text.encode())
    rc_a, out_a, _ = run_main(mod, ["--symbols", orig])
    rc_b, out_b, err_b = run_main(mod, ["--symbols", copy, "--repo", f"self={ctx.gofix}"])
    if not (rc_a == rc_b == 1 and out_a.replace(str(orig), "<rec>") == out_b.replace(str(copy), "<rec>")):
        return expect(False, f"with --repo self=: exit {rc_b}; want the original's output (exit {rc_a})", out_b, err_b)
    rc, out, err = run_main(mod, ["--symbols", copy])
    want = f"check_claims.py: {copy} is in no git work tree: pass --repo self=DIR"
    if not (rc == 2 and want in err.splitlines()):
        return expect(False, f"no --repo self=: exit {rc}; want 2 and {want!r}", out, err)
    theirs = ctx.srec("c82", "# C82, other\n\n`o/o.go` `Alpha`\n", ctx.other)
    rc, out, err = run_main(mod, ["--symbols", orig, theirs])
    want = "check_claims.py: the records are in two work trees: pass --repo self=DIR"
    return expect(rc == 2 and want in err.splitlines(), f"two work trees: exit {rc}; want 2 and {want!r}", out, err)


def case_c83(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.srec("c83", "# C83\n\n`p/p.go` `F`\n\nAgain: `p/p.go` `F`\n", ctx.newgo)
    rc, out, err = run_main(mod, ["--symbols", rec])
    lines = [line for line in err.splitlines() if line.strip()]
    want = re.compile(r"check_claims\.py: \./go\.mod needs go >= 1\.999; this go is go\S+ \(GOTOOLCHAIN=local\)")
    return expect(rc == 2 and len(lines) == 1 and want.fullmatch(lines[0]) is not None and not marked(out)
                  and "symbols:" not in out, f"exit {rc}; want 2 and the one go.mod line on stderr", out, err)


def case_c84(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C84\n\n`p/p.go` `F`\n\n`p/gone.go` `Tagged`\n"
    rec = ctx.srec("c84", text)
    base = {k: v for k, v in os.environ.items() if k not in ("GOWORK", "GOFLAGS")}
    runs = []
    for env in ({**base, "GOWORK": str(ctx.gowork), "GOFLAGS": "-tags=integration"}, base):
        proc = subprocess.run([sys.executable, str(mod.__file__), "--symbols", str(rec)], cwd=ctx.scratch("c84"),
                              env=env, capture_output=True, text=True, timeout=120)
        runs.append((proc.returncode, proc.stdout))
    want = [cite_line("FAIL", rec, text, "p/gone.go", "Tagged", "no symbol Tagged in p" + WT)]
    return expect(runs[0] == runs[1] and runs[1][0] == 1 and marked(runs[1][1]) == want,
                  f"with the caller's GOWORK and GOFLAGS: {runs[0][0]} {marked(runs[0][1])}; with neither: "
                  f"{runs[1][0]} {marked(runs[1][1])}; want the same, exit 1, Tagged alone failing")


def case_c89(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.srec("c89", "# C89\n\n`p/p.go` `F`\n\n`p/p.go` `Missing`\n")
    missing, afile = ctx.root / "c89-nosuch", ctx.gofix / "go.mod"
    top = "not the top level of a git work tree"
    inputs = [("self", missing, "no such directory"), ("self", afile, "not a directory"), ("self", ctx.gofix / "p", top),
              ("self", ctx.notree, top), ("other", missing, "no such directory"), ("other", afile, "not a directory")]
    for name, value, why in inputs:
        rc, out, err = run_main(mod, ["--symbols", rec, "--repo", f"{name}={value}"])
        want = f"check_claims.py: --repo {name}={value}: {why}"
        if not (rc == 2 and [line for line in err.splitlines() if line.strip()] == [want] and not marked(out)
                and "symbols:" not in out):
            return expect(False, f"--repo {name}={value}: exit {rc}; want 2, only {want!r}, nothing checked", out, err)
    return None


def case_c90(mod: ModuleType, ctx: Context) -> str | None:
    text = (f"# C90\n\n{PHASES}{NAMES}| `Gone` | `p` | — | P2 |\n\n<!-- symbols: at {ctx.g1} -->\n\n`p/p.go` `Old`\n\n"
            f"<!-- symbols: end -->\n\n<!-- symbols: at {ctx.o1} in other -->\n\n`o/o.go` `Beta`\n\n<!-- symbols: end -->\n\n"
            "`p/p.go` `Gone`\n\n`p/p.go` `Missing`\n")
    rec = ctx.srec("c90", text)
    trees = ctx.gofix.parent
    # One checkout of gofix at <first> serves the region, --deleted-at and --rev; one of other serves `in other`.
    common = ["--symbols", rec, "--built", "P1,P2", "--deleted-at", ctx.g1, "--rev", f"self={ctx.g1}"]
    twin = run_main(mod, [*common, "--repo", f"self={ctx.gofix}", "--repo", f"other={ctx.other}"])
    if not summarised(twin[1], rec):
        return expect(False, f"the absolute run: exit {twin[0]}; want its summary line", twin[1], twin[2])
    here = os.getcwd()
    try:
        os.chdir(trees)  # the relative paths are read from the directory holding the trees (AR10)
        for relative in (["--repo", "self=gofix", "--repo", "other=other"], ["--repo", "self=gofix", "--search", "."],
                         ["--repo", "self=gofix"]):
            got = run_main(mod, [*common, *relative])
            if got[:2] != twin[:2]:
                return expect(False, f"{relative}: exit {got[0]}, the absolute run's {twin[0]}; want its output, its "
                                     f"FAIL lines {fails(twin[1])!r}", got[1], got[2])
    finally:
        os.chdir(here)
    return None


def case_c91(mod: ModuleType, ctx: Context) -> str | None:
    text = "# C91\n\n`p/p.go` `T.E`\n\n`p/p.go` `Missing`\n\n`p/p.go` `T.Nope`\n"
    rec = Path("<rec>")
    saved = os.environ.get("GOMODCACHE")
    os.environ["GOMODCACHE"] = str(ctx.modcache)  # empty: go prints its lookup warning first, and fetches nothing
    try:
        return symbols_run(mod, ctx, "c91", text, [
            cite_line("FAIL", rec, text, "p/p.go", "Missing", "no symbol Missing in p" + WT),
            cite_line("FAIL", rec, text, "p/p.go", "T.Nope", "no method or field T.Nope in p" + WT)], repo=ctx.gdep)
    finally:
        if saved is None:
            os.environ.pop("GOMODCACHE", None)
        else:
            os.environ["GOMODCACHE"] = saved


def case_c92(mod: ModuleType, ctx: Context) -> str | None:
    text = ("# C92\n\n`p/p.go` `F`\n\n```x``` is inline code, not a fence.\n\n`p/p.go` `g`\n\n```go\n`p/p.go` `Missing`\n\n"
            "Still in the open fence.\n")
    rec = ctx.srec("c92", text)
    rc, out, err = run_main(mod, ["--symbols", rec])
    want = [f"FAIL {rec}: line {line_no(text, '```go')}: code fence opened here is not closed"]
    return expect(rc == 1 and marked(out) == want and count(out, rec, "t") == 2 and "Missing" not in out,
                  f"exit {rc}; want 1, only {want!r}, T 2 (got {count(out, rec, 't')}), no line naming Missing", out, err)


def case_c93(mod: ModuleType, ctx: Context) -> str | None:
    """A names row's own check called directly (as C68 calls the parser): with the tree marked hung; unmarked; and with
    go doc itself timing out through a stand-in seam that takes no limit, so C59's plant (the limit not passed) leaves
    this case holding (A10)."""
    opts = mod.SymbolOptions(repos={}, revs={}, search=[], built=["P1"], deleted_at=None)
    row = mod.NamesRow(line=11, symbols=["helperOnlyInTest"], package="p", built="P1", deleted=None)
    real = mod.tool_call

    def timing_out(argv: list[str], cwd: Path | None, timeout: float | None,
                   goos: str | None = None) -> tuple[int | None, bytes, bytes, str | None]:
        if "doc" in argv:
            return None, b"", b"", "timed out after 2 s"  # as run_bounded reports a timeout (AR7)
        return real(argv, cwd, timeout, goos)

    got, marks = [], []
    for hung, seam in (("go doc timed out after 2 s", real), (None, real), (None, timing_out)):
        checker = mod.Symbols(opts, mod.Git(), ctx.gofix, None)
        try:
            tree = checker.self_tree
            tree.go_hung = hung  # as AR7's bound marks a tree whose go doc timed out
            mod.tool_call = seam
            got.append(checker.own(row, "helperOnlyInTest", tree, "."))
            marks.append(tree.go_hung)
        finally:
            mod.tool_call = real
            checker.close()
    head = "names row: helperOnlyInTest is built in P1, which is built, but "
    want = [("fail", head + "not run: go doc timed out after 2 s earlier in this tree"), ("pass", None),
            ("fail", head + "go doc timed out after 2 s")]
    return expect(got == want and marks[2] == "go doc timed out after 2 s",
                  f"the own check, go marked hung, not, and go doc timing out: {got!r}, the last tree marked "
                  f"{marks[2]!r}; want {want!r}, marked 'go doc timed out after 2 s'")


def case_c94(mod: ModuleType, ctx: Context) -> str | None:
    rec = ctx.srec("c94", f"# C94\n\n{PHASES}{NAMES}| `Helper` | `p` | P1 | — |\n\n`p/q.go` `Helper`\n")
    seconds = [rec, rec.parent / ".." / "records" / rec.name]
    upper = rec.with_name(rec.name.upper())  # the same file where the file system folds case, probed here (C94)
    if upper.exists() and os.path.samefile(upper, rec):
        seconds.append(upper)
    else:
        ctx.notes["C94"] = "the upper-case run not made: this file system does not fold case"
    for second in seconds:
        rc, out, err = run_main(mod, ["--symbols", rec, second, "--built", "P1"])
        want = f"check_claims.py: {second}: named twice (the same file as {rec})"
        if not (rc == 2 and [line for line in err.splitlines() if line.strip()] == [want] and not marked(out)
                and "symbols:" not in out):
            return expect(False, f"{second} after {rec}: exit {rc}; want 2, only {want!r}, nothing checked", out, err)
    return None

# --- the Files mode's cases (0004-MADR Amendment R, AR10; the PLAN's P3d) --------------------------------------------

GOOS_ORDER = ("linux", "darwin", "windows")  # AR8's order, written here so a case does not lean on the code it tests


def files_run(mod: ModuleType, ctx: Context, *flags: object) -> tuple[int | None, str, str]:
    """One --files run in this process, its repository gofix (the self-test's own directory is another work tree)."""
    return run_main(mod, ["--files", *flags, "--repo", f"self={ctx.gofix}"])


def listed(out: str, kind: str) -> list[str]:
    """The paths of the output's `file`, `callee` or `outside` lines, in their order."""
    return [line[len(kind) + 1:] for line in out.splitlines() if line.startswith(kind + " ")]


def summary_of(out: str) -> str | None:
    return next((line for line in out.splitlines() if line.startswith("files: ")), None)


def swapped(mod: ModuleType, name: str, value: object):
    """A context manager that puts value in the module's name for its body and the old value back after."""
    @contextlib.contextmanager
    def swap() -> Iterator[None]:
        saved = getattr(mod, name)
        setattr(mod, name, value)
        try:
            yield
        finally:
            setattr(mod, name, saved)
    return swap()


def case_c58b(mod: ModuleType, ctx: Context) -> str | None:
    git_dir, go_dir = (str(Path(shutil.which(tool)).parent) for tool in ("git", "go"))
    tools = os.pathsep.join(dict.fromkeys([git_dir, go_dir]))
    # The first two inputs run with a scratch directory alone on PATH, holding only links to the git and go that
    # shutil.which found (on Windows .cmd shims), so gopls is absent on every host, even where all three share a
    # directory (0004-MADR C58b, the 2026-12-21 note).
    bare = ctx.scratch("c58b-tools")
    for tool in ("git", "go"):
        target = shutil.which(tool)
        if os.name == "nt":
            write_bytes(bare / f"{tool}.cmd", f'@"{target}" %*\r\n'.encode())
        else:
            os.symlink(target, bare / tool)
    need = "FAIL self-test: gopls v0.23.0 must be on PATH (go install golang.org/x/tools/gopls@v0.23.0)"
    runs = [(["--files", "--symbol", "p/p.go:F"], str(bare), "stderr",
             "check_claims.py: cannot run gopls: not on PATH (install golang.org/x/tools/gopls@v0.23.0)"),
            (["--self-test"], str(bare), "stdout", need),
            (["--self-test"], os.pathsep.join([str(ctx.v022), tools]), "stdout", need + "; found v0.22.0")]
    for flags, path, stream, want in runs:
        env = {**os.environ, "PATH": path, SELFTEST_CHILD: "1"}
        proc = subprocess.run([sys.executable, str(mod.__file__), *flags], cwd=ctx.gofix, env=env, capture_output=True,
                              text=True, timeout=120)
        got = proc.stderr if stream == "stderr" else proc.stdout
        if not (proc.returncode == 2 and want in got.splitlines() and "Traceback" not in proc.stderr
                and summary_of(proc.stdout) is None):
            return expect(False, f"{flags} with PATH {'holding v0.22.0 first' if 'found' in want else 'without gopls'}: "
                                 f"exit {proc.returncode}; want 2 and {want!r} on {stream}", proc.stdout, proc.stderr)
    return None


def case_c59b(mod: ModuleType, ctx: Context) -> str | None:
    marks = ctx.scratch("c59b")  # a fresh stand-in argument list each run, so no cache entry is ever shared (C77)
    stand = [sys.executable, str(ctx.helpers / "goplsstand.py"), "hang", str(marks)]
    with swapped(mod, "GOPLS", stand), swapped(mod, "GOPLS_TIMEOUT", 2.0):
        rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F")
    want = ["FAIL --symbol p/p.go:F: gopls references timed out after 2 s (GOOS=linux)"]
    ran = len((marks / "hang.count").read_text()) if (marks / "hang.count").exists() else 0
    problem = expect(rc == 1 and fails(out) == want and ran == 1,
                     f"exit {rc}; want 1, only {want!r}, the stand-in run once (ran {ran})", out, err)
    return problem or process_gone(marks / "hang.pid", "goplsstand.py")


def case_c68(mod: ModuleType, ctx: Context) -> str | None:
    """The parser called directly, with the root and the case rule passed in, so the Windows forms run on every host."""
    forms = [(r"C:\W\gofix", True, [r"C:\w\gofix\p\p.go:4:6-7", r"c:\w\gofix\use\use.go:5:25-26",
                                     r"C:\w\gofix\q\q.go:3:1-4:2"],
              r"callee[0]: ranges 5:25-26 in c:\w\gofix\use\use.go from/to function F in C:\w\gofix\p\p.go:4:6-7"),
             ("/w/gofix", False, ["/w/gofix/p/p.go:4:6-7", "/w/gofix/use/use.go:5:25-26", "/w/gofix/q/q.go:3:1-4:2"],
              "callee[0]: ranges 5:25-26 in /w/gofix/use/use.go from/to function F in /w/gofix/p/p.go:4:6-7")]
    for root, fold, refs, callee in forms:
        files = []
        for line in refs:
            file = mod.gopls_location(line)
            files.append(mod.gopls_relative(file, [root], fold) if file is not None else None)
        target = mod.call_target(callee)
        file = mod.gopls_location(target) if target else None
        callee_file = mod.gopls_relative(file, [root], fold) if file is not None else None
        if sorted(f for f in files if f) != ["p/p.go", "q/q.go", "use/use.go"] or callee_file != "p/p.go":
            return f"root {root}: references read as {files}, the callee as {callee_file!r}; want p/p.go, use/use.go, " \
                   "q/q.go and the callee p/p.go"
    return None


def case_c69(mod: ModuleType, ctx: Context) -> str | None:
    rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F")
    want = ["p/l_linux.go", "p/p.go", "p/p_test.go", "p/w_windows.go", "use/use.go"]
    return expect(rc == 0 and listed(out, "file") == want and not fails(out)
                  and summary_of(out) == "files: 5 files from 1 symbols",
                  f"exit {rc}; want 0 and the file lines {want}, got {listed(out, 'file')}", out, err)


def case_c69b(mod: ModuleType, ctx: Context) -> str | None:
    for spec in ("p/pos.go:Pos.M", "p/pos.go:Pos.Fld", "p/pos.go:B2", "p/pos.go:NonASCII"):
        rc, out, err = files_run(mod, ctx, "--symbol", spec)
        if not (rc == 0 and listed(out, "file") == ["p/pos.go", "use/use.go"] and not fails(out)):
            return expect(False, f"{spec}: exit {rc}; want 0 and the files p/pos.go and use/use.go, got "
                                 f"{listed(out, 'file')}", out, err)
    return None


def case_c70(mod: ModuleType, ctx: Context) -> str | None:
    calls: list[list[str]] = []
    real = mod.tool_call

    def counting(argv: list[str], cwd: Path | None, timeout: float | None,
                 goos: str | None = None) -> tuple[int | None, bytes, bytes, str | None]:
        calls.append(list(argv))
        return real(argv, cwd, timeout, goos)

    with swapped(mod, "tool_call", counting):
        rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:T")
    hier = [argv for argv in calls if "call_hierarchy" in argv]
    if not (rc == 0 and not listed(out, "callee") and not hier and summary_of(out)):
        return expect(False, f"T, a type: exit {rc}; want 0, no callee line and no call_hierarchy run (ran {len(hier)})",
                      out, err)
    rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F")
    return expect(rc == 0 and listed(out, "callee") == ["q/q.go"],
                  f"F: exit {rc}; want 0 and one callee line, q/q.go, got {listed(out, 'callee')}", out, err)


def case_c71(mod: ModuleType, ctx: Context) -> str | None:
    rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F", "--against", ctx.plan, "--phase", "P7")
    if not (rc == 0 and not fails(out) and "docs/x.md" not in out
            and (summary_of(out) or "").endswith(", 0 not in P7's Files list")):
        return expect(False, f"P7: exit {rc}; want 0, no FAIL line and no line naming docs/x.md", out, err)
    rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F", "--against", ctx.plan_c71, "--phase", "P7")
    want = [f"FAIL {ctx.plan_c71}: P7: use/use.go is not in the Files list (from p/p.go:F)"]
    return expect(rc == 1 and fails(out) == want, f"P7 without use.go: exit {rc}; want 1 and only {want!r}", out, err)


def case_c72(mod: ModuleType, ctx: Context) -> str | None:
    rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:Nope", "--symbol", "p/p.go:F")
    want = ["FAIL --symbol p/p.go:Nope: no declaration of Nope in p/p.go"]
    if not (rc == 1 and fails(out) == want and "use/use.go" in listed(out, "file")):
        return expect(False, f"Nope beside F: exit {rc}; want 1, only {want!r}, and F still scanned", out, err)
    for phase, line in (("P9", f"check_claims.py: --phase P9: no heading for P9 in {ctx.plan}"),
                        ("P8", f"check_claims.py: P8: no Files block in {ctx.plan}")):
        rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F", "--against", ctx.plan, "--phase", phase)
        if not (rc == 2 and line in err.splitlines() and summary_of(out) is None):
            return expect(False, f"--phase {phase}: exit {rc}; want 2 and {line!r}", out, err)
    stand = [sys.executable, str(ctx.helpers / "goplsstand.py"), "exit2", str(ctx.helpers)]
    with swapped(mod, "GOPLS", stand):
        rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F")
    want = [f"FAIL --symbol p/p.go:F: gopls references exited 2 (GOOS={goos}): gopls: the stand-in exits 2 at this "
            "position" for goos in GOOS_ORDER]
    return expect(rc == 1 and fails(out) == want and not listed(out, "file"),
                  f"gopls exiting 2: exit {rc}; want 1 and one line per GOOS, {want!r}", out, err)


def case_c85(mod: ModuleType, ctx: Context) -> str | None:
    rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F", "--against", ctx.plan, "--phase", "P5")
    want = [f"FAIL {ctx.plan}: P5: use/use.go is not in the Files list (from p/p.go:F)"]
    return expect(rc == 1 and fails(out) == want, f"P5: exit {rc}; want 1 and only {want!r}", out, err)


def case_c86(mod: ModuleType, ctx: Context) -> str | None:
    with swapped(mod, "GOPLS", [sys.executable, str(ctx.unreadable)]):
        rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F")
    want = [f"FAIL --symbol p/p.go:F: gopls references printed a line the tool cannot read (GOOS={goos}): something "
            "else in p/p.go" for goos in GOOS_ORDER]
    roots = {str(ctx.gofix), os.path.realpath(ctx.gofix)}
    roots |= {r.replace("\\", "/") for r in roots}
    leaked = [line for line in (out + err).splitlines() for r in roots if r in line]
    return expect(rc == 1 and fails(out) == want and listed(out, "file") == ["p/p.go"] and not listed(out, "callee")
                  and not leaked, f"exit {rc}; want 1, one line per GOOS {want!r}, file p/p.go, no callee line, no "
                                  f"absolute root (leaked {len(leaked)})", out, err)


def case_c87(mod: ModuleType, ctx: Context) -> str | None:
    for mode, want in (("v022", "check_claims.py: gopls v0.22.0 is not the pinned v0.23.0 (go install "
                                "golang.org/x/tools/gopls@v0.23.0)"),
                       ("unknown", "check_claims.py: cannot read gopls version: gopls: unknown")):
        stand = [sys.executable, str(ctx.helpers / "goplsstand.py"), mode, str(ctx.helpers)]
        with swapped(mod, "GOPLS", stand):
            rc, out, err = files_run(mod, ctx, "--symbol", "p/p.go:F")
        if not (rc == 2 and want in err.splitlines() and summary_of(out) is None and not listed(out, "file")):
            return expect(False, f"gopls version {mode}: exit {rc}; want 2, {want!r}, no symbol scanned", out, err)
    return None


def case_c88(mod: ModuleType, ctx: Context) -> str | None:
    base = {k: v for k, v in os.environ.items() if k != "GOFLAGS"}
    runs = []
    for env in (base, {**base, "GOFLAGS": "-tags=integration"}):
        proc = subprocess.run([sys.executable, str(mod.__file__), "--files", "--symbol", "p/p.go:F"], cwd=ctx.gofix,
                              env=env, capture_output=True, text=True, timeout=1200)
        runs.append((proc.returncode, proc.stdout))
    return expect(runs[0] == runs[1] and all(summary_of(out) for _, out in runs)
                  and not any("file p/tag.go" in out.splitlines() for _, out in runs),
                  f"without GOFLAGS: exit {runs[0][0]}, files {listed(runs[0][1], 'file')}; with "
                  f"GOFLAGS=-tags=integration: exit {runs[1][0]}, files {listed(runs[1][1], 'file')}; want the same "
                  "lines and exit, and no p/tag.go")


CASES = {
    "C1": case_c1, "C2": case_c2, "C3": case_c3, "C3b": case_c3b, "C4": case_c4, "C9": case_c9, "C10": case_c10,
    "C11": case_c11, "C12": case_c12, "C13": case_c13, "C14": case_c14, "C20": case_c20, "C21": case_c21,
    "C23": case_c23, "C24": case_c24, "C25": case_c25, "C26": case_c26, "C27": case_c27, "C28": case_c28,
    "C29": case_c29, "C30": case_c30, "C31": case_c31, "C32": case_c32, "C33": case_c33, "C34": case_c34,
    "C35": case_c35, "C36": case_c36, "C37": case_c37, "C38": case_c38, "C39": case_c39, "C41": case_c41,
    "C42": case_c42, "C43": case_c43, "C44": case_c44, "C45": case_c45,
    "C46": case_c46, "C47": case_c47, "C48": case_c48, "C49": case_c49, "C50": case_c50, "C51": case_c51,
    "C52": case_c52, "C53": case_c53, "C54": case_c54, "C55": case_c55, "C56": case_c56, "C57": case_c57,
    "C58": case_c58, "C59": case_c59, "C60": case_c60, "C61": case_c61, "C61b": case_c61b, "C62": case_c62,
    "C63": case_c63, "C64": case_c64, "C65": case_c65, "C66": case_c66, "C67": case_c67, "C77": case_c77,
    "C78": case_c78, "C79": case_c79, "C80": case_c80, "C81": case_c81, "C82": case_c82, "C83": case_c83,
    "C84": case_c84, "C89": case_c89, "C90": case_c90, "C91": case_c91, "C92": case_c92,
    "C93": case_c93, "C94": case_c94,
    "C58b": case_c58b, "C59b": case_c59b, "C68": case_c68, "C69": case_c69, "C69b": case_c69b, "C70": case_c70,
    "C71": case_c71, "C72": case_c72, "C85": case_c85, "C86": case_c86, "C87": case_c87, "C88": case_c88,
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
    # The symbol mode's plants (0004-MADR Amendment R, AR10). C67's differs from its row's Plant cell, swapped under
    # A10 because "`in <name>` ignored" also failed C56 and C57 (the PLAN's P3c pass 2 entries). C47's is narrowed to
    # the tilde fence under A10, because every fence untracked also failed C92 (the PLAN's P3c pass 3 entries).
    ("C46", "        unit.append((n, " + "line))\n    flush()\n",
     "        flush()\n        unit.append((n, line))\n    flush()\n", ["C47", "C61"]),
    ("C47", "FENCE_RE = re.compile(r\" {0,3}(?P<run>`{3,}|" + "~{3,})\")", "FENCE_RE = re.compile(r\" {0,3}(?P<run>`{3,})\")",
     ["C46", "C61"]),
    ("C48", "            passed = kinds." + "count(\"pass\")\n",
     "            passed = total - kinds.count(\"skip\") - kinds.count(\"other\")\n", ["C46", "C47", "C57"]),
    ("C49", "\"-u\", \"-c\", \"." + "\" if rel", "\"-u\", \".\" if rel", ["C51", "C53"]),
    ("C50", "        if path is not None and path." + "endswith(\"_test.go\"):\n", "        if False:\n", ["C53"]),
    ("C51", "[*GO, \"doc\", \"-u\", " + "\"-c\",", "[*GO, \"doc\", \"-c\",", ["C49", "C52"]),
    ("C52", "r\")(?:\\[[^\\]]*\\])?" + "\\) \"", "r\")\\) \"", ["C51"]),
    ("C53", "            if not exists or self." + "declared(tree, path, symbol):\n", "            if True:\n",
     ["C50", "C54"]),
    ("C54", "            if exists and self." + "declared(tree, path, symbol):\n",
     "            if exists and \"no symbol \" not in forms and self.declared(tree, path, symbol):\n",
     ["C48", "C53"]),
    ("C55", "        if not missing and " + "not fallback:\n", "        if False:\n", ["C54", "C80"]),
    ("C56", "        cwd = tree.root " + "/ module\n", "        cwd = tree.root\n", ["C80"]),
    ("C57", "        if d != \".\" and inside(tree.root, " + "first) and (tree.root / first).is_dir():\n",
     "        if False:\n", ["C56"]),
    ("C58", "    if shutil.which(GO[0]) " + "is None:\n", "    if False:\n", []),
    ("C59", "tool_call(argv, cwd, " + "GO_TIMEOUT)", "tool_call(argv, cwd, None)", ["C77"]),
    ("C60", "                region = Region(at.group(\"rev\"), " + "at.group(\"name\") or \"self\", n)\n",
     "                region = region or Region(at.group(\"rev\"), at.group(\"name\") or \"self\", n)\n", ["C49", "C61"]),
    ("C61", "    if region is not " + "None:\n        reading.faults.append((region.line",
     "    if False:\n        reading.faults.append((region.line", ["C60"]),
    ("C61b", "        if LOOKALIKE_RE." + "match(text):\n", "        if text.startswith(\"<!-- symbols\"):\n", ["C61"]),
    ("C62", "self.names.get((d, symbol)) or (self.names.get((d, symbol." + "split(\".\")[0])) if \".\" in symbol else None)",
     "self.names.get((d, symbol))", ["C63"]),
    ("C63", "                if row.deleted in built and " + "not row.built:\n                    tree = self.deleted_tree()",
     "                if False:\n                    tree = self.deleted_tree()", ["C62", "C64"]),
    ("C64", "            if row.built in built and " + "row.deleted not in built:\n", "            if False:\n",
     ["C62", "C81"]),
    ("C65", "        if malformed_" + "items:\n", "        if False:\n", ["C81"]),
    ("C66", "        rev = self.opts.revs." + "get(\"self\")\n", "        rev = None\n", ["C60"]),
    ("C67", "            rev = self.opts.revs." + "get(region.name, region.rev)\n", "            rev = region.rev\n",
     ["C56", "C57"]),
    ("C77", "    if TOOL_CACHE is not None and " + "result[3] is None and real:\n",
     "    if TOOL_CACHE is not None:\n", ["C59"]),
    ("C78", "NAME_BOUNDARY = r\"(?=[ \\t,=(\\[]" + "|$)\"", "NAME_BOUNDARY = r\"\"", ["C79"]),
    ("C79", "    body_indent = " + "\"\\t\\t\"", "    body_indent = \"\\t\"", ["C78"]),
    ("C80", "        fallback = \"no such " + "package\" in forms\n", "        fallback = False\n", ["C55", "C56"]),
    ("C81", "                       if phase and not " + "phase_heading(phase, headings)]\n",
     "                       if False]\n", ["C62", "C63", "C64"]),
    ("C82", "    if \"self\" in " + "opts.repos:\n", "    if False:\n", []),
    ("C83", "        too_new = self." + "go_too_new(reached)\n", "        too_new = []\n", []),
    ("C84", "    env[\"GOWORK\"] = " + "\"off\"\n", "    pass\n", []),
    # P3c build pass 3 (0004-MADR AR17).
    ("C89", "        if " + "unusable:\n", "        if False:\n", []),
    ("C90", "    return Path(value)." + "resolve()\n", "    return Path(value)\n", []),
    ("C91", "        forms = stderr " + "or message\n", "        forms = message\n", ["C54", "C79", "C80"]),
    ("C92", "    if fence is " + "not None:  #", "    if False:  #", ["C47", "C61"]),
    ("C93", "if kind == \"fail\" and not " + "tree.go_hung and", "if kind == \"fail\" and", ["C64", "C59"]),
    ("C94", "        if same in " + "first_of:\n", "        if False:\n", ["C82"]),
    # The Files mode's plants (0004-MADR Amendment R, AR10; the PLAN's P3d).
    ("C58b", "    if shutil.which(GOPLS[0]) " + "is None:\n", "    if False:\n", ["C87"]),
    ("C59b", "\"references\", \"-d\", loc], self.tree.root, " + "GOPLS_TIMEOUT",
     "\"references\", \"-d\", loc], self.tree.root, None", ["C69"]),
    ("C68", "LOCATION_TAIL_RE = re.compile(r\":\\d+:\\d+-(?:\\d+:)?" + "\\d+$\")",
     "LOCATION_TAIL_RE = re.compile(r\":\\d+:\\d+-\\d+$\")", ["C69"]),
    ("C69", "            found " + "|= seen\n", "            found = seen\n", ["C69b", "C88"]),
    ("C69b", "    return len(line[:index]." + "encode(\"utf-8\")) + 1\n", "    return index + 1\n", ["C69"]),
    ("C70", "                    self.callees." + "add(rel)\n", "                    pass\n", ["C69"]),
    ("C71", "                if level is not None and " + "depth <= level:\n", "                if False:\n",
     ["C72", "C85"]),
    ("C72", "        pos = declares(lines, " + "symbol)\n", "        pos = declares(lines, symbol) or (1, 1)\n", ["C69"]),
    ("C85", "    return base in bases and " + "folder in named\n", "    return base in bases\n", ["C71"]),
    ("C86", "                    self.fail(label, f\"gopls references printed a line the tool " + "cannot read",
     "                    pass  # self.fail(label, f\"gopls references printed a line the tool cannot read", ["C69"]),
    ("C87", "        version, refusal = gopls_" + "version([*GOPLS])\n", "        version, refusal = \"\", None\n",
     ["C58b"]),
    ("C88", "    env[\"GOFLAGS\"] = " + "\"-mod=readonly\"\n", "    pass\n", ["C84"]),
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
    if shutil.which("go") is None:  # the symbol mode's cases need go (0004-MADR AR10, C58)
        print("FAIL self-test: go must be on PATH", flush=True)
        return 2
    gopls = shutil.which("gopls")  # the Files mode's cases need gopls at the pin (0004-MADR C76, C58b)
    need = f"FAIL self-test: gopls {GOPLS_VERSION} must be on PATH ({GOPLS_INSTALL})"
    if gopls is None:
        print(need, flush=True)
        return 2
    try:
        line, wrong = gopls_version([gopls])  # the path which returned, gopls.cmd on Windows, never a bare name
    except CannotRun as exc:
        line, wrong = str(exc), "cannot run"
    if wrong:
        named = GOPLS_VERSION_RE.fullmatch(line)
        print(f"{need}; found {named.group('v') if named else line}", flush=True)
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
        me = sys.modules[__name__]
        me.TOOL_CACHE, me.TOOL_REAL = ctx.tool_cache, tuple(me.GO)  # one cache for the run, every mutant's (AR10)
        me.GOPLS_REAL = tuple(me.GOPLS)
        results = run_cases(me, ctx, names)
        runs += len(names)
        for name, problem in results.items():
            note = f": {ctx.notes[name]}" if name in ctx.notes and not problem else ""
            print(f"{'FAIL' if problem else 'ok'} case {name}" + (f": {problem}" if problem else note), flush=True)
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
                mod.TOOL_CACHE, mod.TOOL_REAL = ctx.tool_cache, tuple(mod.GO)
                mod.GOPLS_REAL = tuple(mod.GOPLS)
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
