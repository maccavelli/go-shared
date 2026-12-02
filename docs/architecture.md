# Architecture

How this repository is put together, as it is now. This file carries no
history and no rationale — when you want to know *why* something is this
way, the decision records under [decisions/](decisions/) hold the argument,
and [README.md](README.md) points at the ones people ask for most.

## What it is

go-shared holds the scripts and tools that the owner's Go repositories share: repository-level
checks and helpers that more than one repository runs, so a fix lands once. A consuming repository
runs a tool from a sibling checkout of this repository, and adopts it in its own records.

## Tree

```text
README.md                 repository entry; links here
AGENTS.md                 agent instructions
LICENSE                   Apache License 2.0
.markdownlint-cli2.jsonc  fleet Markdown style
.gitattributes            LF on every platform
scripts/check_records.py  record numbering and link check
scripts/check_libs.py     library-compatibility check, run against a consuming repository
scripts/check_disclosure.py home-path disclosure check, run against a consuming repository
scripts/plant.py          runs a record's plants on scratch clones of a consuming repository
tools/check_rows.py       this repository's own check of the 0004 record's rows against a self-test's output
docs/
  README.md               ToC and the "I want to…" matrix
  architecture.md         this file
  decisions/              MADR/PLAN pairs
  reports/                numbered observations (not created yet)
  guides/                 unnumbered how-to documents (not created yet)
```

## Tools

### `scripts/check_libs.py`

Checks a Go repository against the latest semver tag of each library its `check_libs.json` names.
From the consuming repository's root:

```bash
python3 ../go-shared/scripts/check_libs.py --repo .
```

It clones the consumer's committed `HEAD` into a scratch directory, then for each library runs
`go get` and `go mod tidy`, `go build`, `go vet` for linux, darwin and windows, `go test` on the
configured packages, apidiff from the pinned version, govulncheck, and the library's GitHub
security advisories. It needs the network. `--self-test` runs offline. Exit 0 is all checks
passing, 1 is a failing check, and 2 is a usage or config error. Why it is built this way:
[0002-MADR-shared-library-compatibility-check.md](decisions/0002-MADR-shared-library-compatibility-check.md).

### `scripts/check_disclosure.py`

Scans a repository's tracked files for a real user-home path — macOS, Linux, or Windows,
Windows in either separator and either case — with a concrete account segment, and prints
only file, line and category. A placeholder account (`<user>`, `~`, `$HOME`,
`%USERPROFILE%`) passes, and so does a line that demonstrates redaction with a full `<…>`
token, on itself or the adjacent line. A file with a NUL byte is binary and skipped; a
tracked file that cannot be read is a tool error. From the consuming repository's root:

```bash
python3 ../go-shared/scripts/check_disclosure.py --repo .
```

It needs no network; `--self-test` runs the rules offline and needs no git. Exit 0 is no
finding, 1 is a finding, and 2 is a tool error: an unreadable tracked file, a `--repo` that
is not a directory, or a git failure. Why it is built this way:
[0003-MADR-house-disclosure-check.md](decisions/0003-MADR-house-disclosure-check.md).

### `scripts/plant.py`

Runs a record's plants against a consuming repository. Each plant is one change on a scratch clone, never in the
consumer's working tree. From the consuming repository's root:

```bash
python3 ../go-shared/scripts/plant.py --repo . plants.json
```

The plants file is a JSON object: `plants`, a list of `{name, row, file, old, new, packages, test}` or
`{name, row, file, old, new, command, want}` with optional keys (`edits`, `dir`, `forbid`, `timeout`), plus
`require_tags` and a `setup` command. A file it cannot accept is refused before anything runs.
`--only NAME` runs one plant, and only that plant's baseline.

`--repo` must be the top of a git work tree; a `--repo` that is a symlink loop is refused with one line. The tool
builds a base, a `git clone --shared` of `--repo` with its
working tree committed on top (tracked changes, untracked files git does not ignore, deletions). It stages with
`core.autocrlf=input`, and a tracked file that matches `.gitignore` is force-added, so it is kept. It never touches
the consumer's index. Paths git prints are decoded as the file system encodes names, not by the locale.
`setup` then runs in the base, in its own process group. Past `--setup-timeout` (default 600 s) the whole group
is killed, the run prints `FAIL setup: timed out after <N> s`, and it exits 1. If the group kill fails, `setup`
itself is killed, and a process that still will not die is named in that line. Otherwise
`setup`'s outputs are committed in the base with `git add --force`. A plant's `dir` that is then not a
directory stops the run, exit 2, `dir <dir> is not a directory`. Each distinct `go test` or command the file
names runs once before any plant, each in a clone of the base of its own, so what one writes reaches no other,
as with the plants; a red baseline stops the run: a command whose executable is
not found is `baseline fails: <command>: cannot run <name>: not found`, exit 2. So does a plant's `want`
(a command plant's) or `forbid` text already in its unplanted output, since that plant could never be judged.

Each plant then gets its own `git -c core.autocrlf=false` clone of the base. Its anchor is replaced exactly once,
and its `go test` or command runs there, in `dir`. For a `go test` plant, `dir` must hold a `go.mod`, so it can
name a nested module; a `dir` without one is that plant's `FAIL … no go.mod in <dir>` line, not exit 2. An edit target or a `dir` that resolves outside the clone through a symlink, or
through a symlink loop, is refused, and nothing is written. A target that cannot be read, because a component is a
file or permission is denied, is reported as `cannot read <file>`. `--keep` keeps the clones. Otherwise each is
removed, read-only entries included.
On Windows, removal retries for about five seconds while another process still holds a file open. A clone that
cannot be removed is reported as a `FAIL` line and the run goes on; a base that cannot be removed is exit 2.

The first output line names the revision that ran, `plant.py: go-shared <rev>`, or `unversioned` outside a
checkout. Then comes one line per plant, then `plants: N run, C caught, F not caught`.

Each plant's `go test -json` output is read for its failures:

- each `file.go:N: message` line of a failing test, `t.Log` lines included;
- a failing test that printed no such line, such as a panic;
- each test that `go test` names under `running tests:` after a timeout, even when another test of the package
  failed, with the `file.go:N:` lines it printed before the timeout;
- each test that was running and never finished, such as one that called `os.Exit`, as `<test> did not finish`,
  with its printed lines. A test `t.Parallel()` left paused is not counted, and neither is any test still running
  when a failed test of the package panicked, since the panic ended the test binary. A failed test's `panic:` line
  counts as that end only when it follows the test's last `--- FAIL:` line, which `testing` prints before it
  panics again, and no test started or continued after it. A line the failed test printed itself, before its
  last `--- FAIL:` line, hides no other test. A line placed after it hides the tests still running only when it
  also carries `testing`'s marks: `[recovered` on the `panic:` line or one of its tab-indented continuation lines,
  or `testing`'s own `runtime.Goexit` message, with a `goroutine N … [running…]:` stack after it. A line a
  running sibling wrote, such as a non-Go child's crash on stderr, or a Go child's that was never recovered,
  has neither, so it hides nothing (MADR 0004,
  K2, K5, M1, N2, S65). A Go child process whose crash went through `recover` and a re-panic, such as a
  re-executed test binary or a command-line tool the test builds and runs, prints both when its output is passed
  through, and is not told apart (FU10, N6);
- a `panic:` or `fatal error:` line outside any test, such as `TestMain` panicking after `m.Run`, as a package
  failure;
- a package that failed with none of these, such as a build error.

A `TestMain` that exits non-zero after `m.Run` without a panic, while a test also failed, is not seen: `go test`
prints nothing that separates the two (MADR 0004, O5).

Known limits, each a `FAIL` where a reader would say caught, never a false `CAUGHT` (MADR 0004, J3, J6):

- L1: a panic or `fatal error:` that ends the binary with no `fail` event, such as a panic in a goroutine a test
  started, leaves the tests still running counted as `did not finish`;
- L2: a subtest's ancestors count as other tests. A subtest that calls `os.Exit` leaves its parent `did not
  finish`, and a timed-out subtest's parent is named under `running tests:` too;
- L3: in a run of parallel tests, a sibling's output can take a real panic's line, so the panic does not count
  and the sibling `did not finish`;
- L4: with `GOTRACEBACK=none` in the environment a real panic prints no stack, so the tests still running are
  counted as `did not finish` (MADR 0004, N2).

Naming those tests in the plant's `test` list, or planting elsewhere, avoids each of them.

A plant is `CAUGHT` when at least one failure exists and every failure is the row's. A failure is the row's when it
is tagged `[<row>]`, or, when it is untagged and `require_tags` is false, when it is in the plant's own `test`.
A test that covers several rows tags its message with all of them, comma-separated with no spaces, such as
`t.Errorf("[S1,S1s,S1b,W8] …")`: the failure is then the row's for a plant of any row in the list (MADR 0004,
S66). The
own test must be among the failures, unless `test` is null. `want`, when given, must be in a failure line of the own
test, or of any failure when `test` is null.
A package failure is never the row's. Anything else is a `FAIL` line that says why: nothing failed, another row's
tag, no tag, another test, the own test missing, the package failure, or `want` not found.

A `command` plant runs its argument list in `dir`, never through a shell, in a process group of its own; the
executable, a bare name, is looked up in `dir` first and then in each absolute `PATH` directory, never in the
tool's own working directory, as `shutil.which` checks a file, `PATHEXT` included on Windows. Its output and errors are read
together as UTF-8, `\r\n` made `\n`. Past `timeout` (seconds, default 300) the process tree is killed and the
plant is `FAIL … timed out after <N> s`. It is `CAUGHT` when it exits non-zero and its output holds `want`, with
the first line holding it; otherwise `nothing failed` or `want <text> not in the output`. For either runner, a
`forbid` text in the output is `FAIL … forbidden text <text> in the output`, checked first. Race and host plants
arrive in P2b.

`--self-test` needs `go` and `git`, and runs offline. Each of its cases has a plant of the script itself, which must
fail that case and no other. A maintainer declares each plant's neighbours, the cases that run the code the plant
changes, as the fourth field of its `SELF_PLANTS` entry. Locally, each plant runs against its own case and its
neighbours, in about three minutes on this Mac. `--self-test --full` runs every plant against every case, and
reports a plant that fails a case it did not declare. A row whose condition exists on one family of
systems runs its check there only and prints `skip` elsewhere. `--budget SECONDS` makes a self-test that runs
longer fail, as one more check. `--full` and `--budget` are refused without `--self-test`, and `--self-test`
takes only `--full`, `--budget` and `--shard`, and refuses a plants file. Without `go` or `git` on `PATH` it exits 2 at once. Inside a
child that its own case S49 started, it does not run at all, so no process of a killed child can outlive the case.
On one host the full matrix takes up to about three and a half hours, so it runs in shards: `--self-test --full
--shard I/N` prints `self-test: shard I/N`, runs every case clean, then the self-plants whose index `k` in
`SELF_PLANTS` has `k % N == I - 1`; the `N` shards together run every plant once. `--shard` without `--full`, or
outside `1 <= I <= N`, is exit 2. The shard counts per operating system follow MADR 0004 J4's rule (O2).

`tools/check_rows.py` is this repository's own maintainer tool, run by no consumer. It checks that every row of the
0004 MADR's tables is in its phase map, and with `--phase` and a self-test's output, that every case row of each phase
so far has a case and a self-plant.

Exit 0 is every plant caught. Exit 1 is one not caught, or `setup` timed out. Exit 2 is a tool error: a refused file,
a bad `--repo`, git that cannot be run or fails, a failing `setup`, a red baseline, a base that cannot be removed, or
Python older than 3.12. Why it is built this way:
[0004-MADR-house-the-plant-tool.md](decisions/0004-MADR-house-the-plant-tool.md).

## What is not here

- No `Makefile`; the gates run as plain commands, listed in `AGENTS.md`.
- No CI workflow.
- No Go module: nothing here is imported at build time.
