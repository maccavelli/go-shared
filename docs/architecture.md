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
scripts/check_claims.py   checks a record's evidence rows against the revisions, pages and commands they cite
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

### `scripts/check_claims.py`

Checks a record's evidence rows: each claimed line still holds its anchor at the revision it names, each fetched
page still has its digest and its line, each command still prints what it claims. From the consuming repository's
root, as gobble-cli's gate g10 runs it (MADR 0004, AP7; each right-hand `<name>` is a path on the host, never
written in a record):

```bash
python3 ../go-shared/scripts/check_claims.py docs/decisions/<record>.md --format index \
  --repo gobble-cli=. --repo dotfiles=<dotfiles> --fetched <fetched> \
  --placeholder '<gobble>=.' --placeholder '<scratch>=<scratch>'
```

The same command with `--rev gobble-cli=HEAD` added re-reads that repository's rows at `HEAD` instead of their
pinned revision, so it lists each moved line with its new line and each gone anchor; it fails wherever one moved.

It reads two formats, detected per record by their tables, not their headings; a record holding both needs
`--format`. The index format is every table whose header row is exactly
`| Id | Claim | Location | Anchor | Revision | Mark |`, under any heading (`--heading TEXT` reads only the tables
under a heading of that text). A table under any other header, such as one of retired rows, is never read. Each
row's Mark is one of three:

- `read`: Location `path:N` or `path:N-M`, relative, with no `..` and no backslash; Revision ``<name> `<rev>` ``,
  read with git at that revision, or `<name> working tree`. One line of the range must hold the Anchor. A miss
  names every line at the same revision that holds it, `found at [M, …]`, or says `found nowhere in <path>`; an
  unknown revision, an absent path and a directory or gitlink each have a line of their own. `<name>` is one
  directory name, never `.` or `..`. A working-tree path that resolves outside the checkout through a symlink or a
  junction is refused, not read.
- `fetched`: Location `<URL>:N`; Revision ``fetched <YYYY-MM-DD>, sha256 `<16 hex>` ``. The copy is
  `<slug>/<slug>.md` under `--fetched`, the slug being the URL's path with `/` as `__` and no `.md`; its SHA-256
  must begin with those digits and its line N must hold the Anchor. A slug that is `.` or `..`, holds a backslash
  or starts with a drive letter, or a copy that resolves outside `--fetched`, is refused.
- `run`: Location a command, `git` or `python3` only. It is split as a shell splits words, then each `--placeholder
  <name>=VALUE` is replaced inside each argument, so a value holding spaces or backslashes stays one argument; it is
  never run through a shell. A `--placeholder` name not of the form `<name>` (letters, digits, `-` or `_` in angle
  brackets) is bad usage, exit 2. A `<name>` left over fails the row unrun. It runs in the record's top-level and
  is killed, with its process tree, after 120 s. The Anchor `exit=N` checks the exit status; `(empty)` exit 0 and
  nothing but white space on standard output; `^text` that standard output has a non-empty line and that every
  non-empty line starts with text; any other text must be in the output, standard output and standard error
  together.

Every git call the checker makes is limited to 120 s and killed with its process tree after it: the row fails
naming the git subcommand, and git is not run again in that checkout, so its later rows fail at once.

A row with a cell missing, an unknown Mark, a Revision not of its Mark's form, other than six cells, or a duplicate
Id is reported, and so is a six-cell row that a blank line split off the table. Lines are split on `\n` alone, one
trailing `\r` dropped, so line N is git's line N; a file that is not UTF-8 is read with replacement. In a cell, `\|`
is a literal pipe, and a double-backtick span may hold a backtick. The marker format is go-llmprovider-sdk's: a
`<!-- claims: NAME=REV -->` line and rows ``| E12 | claim | `path:N` | `text` |``.

Repositories are found in this order: `--repo NAME=DIR`; `self`, the top-level of the work tree holding the record;
then a directory `NAME` holding `.git` under each `--search` directory, by default the parent of the record's
top-level and its parent. A sibling found that way may be behind its remote; pass `--repo` then.

The first output line is `check_claims.py: go-shared <rev>`, or `unversioned`. Each failing row prints `FAIL
<record>: <id> (line N): <why>` and the check goes on; each record ends with `claims: <record>: P of T pass`. Exit
0 is every row passing; 1 is a failing or malformed row, or a record with no evidence rows; 2 is a record that is
not a file, cannot be read or is not UTF-8, a record holding both formats without `--format`, bad usage, or Python
older than 3.12. `--self-test` needs `git`, `go` and `gopls` v0.23.0 and runs offline, one case per row with a plant
of the script for each, as `plant.py`'s does; without `git` or `go` on `PATH`, or without `gopls` at that version, it
exits 2. The modes `--changed`, `--json`, `--fixes` and `--plants` arrive in the 0004 PLAN's phase P3b.

#### The symbol mode, `--symbols`

`--symbols` checks the Go symbols a record cites, not lines: a code span holding a relative `.go` path, then a code
span holding a symbol (`F`, `T.m`), with only white space between them, in prose, a table cell or a list item, and
across a soft line break. Fenced blocks are skipped; a fence still open at the record's end fails, and a line of
inline code in three backticks opens no fence, as CommonMark reads it. gobble-cli's 0089 runs it as its gate g10
(MADR 0004, AR13):

```bash
python3 ../go-shared/scripts/check_claims.py --symbols --built <the built phases> --deleted-at 5cc4f77 \
  docs/decisions/0089-MADR-<slug>.md docs/decisions/0089-PLAN-<slug>.md
```

Each cite runs `go doc -u -c ./<dir> <Symbol>` from the nearest `go.mod` at or above its directory, with `GOWORK=off`,
`GOTOOLCHAIN=local`, `GOPROXY=off` and `GOFLAGS=-mod=readonly` replacing the caller's values, so nothing is fetched or
written; every go call is limited to 120 s, and after one times out go is not run again in that tree. go doc's
verdict is read from every line of its standard error, since go can print a module-lookup warning first. When the cited
file exists, the symbol must also be declared in it, found by a search in gofmt's layout; a symbol in a file the
host's build leaves out (another system's, a build tag's) is found by that search. A cite of a `_test.go` file is
checked by the search alone. A missing directory under an existing top-level one fails; a directory holding no Go
file, such as another repository's path, is `OTHER`, counted and not failing. go's messages are made
repository-relative before they are printed. A module whose `go` line needs a newer go than the host's is exit 2
before any cite is checked.

Markers, each alone on its line: `<!-- symbols: at <rev> -->` opens a history region whose cites are read at that
revision, in a temporary `git clone --shared` checkout, never a worktree; `<!-- symbols: at <rev> in <name> -->`
opens one of another repository, found as above, its revision replaced by `--rev <name>=REV`;
`<!-- symbols: end -->` closes it, and so does the next `at`. `<!-- symbols: names -->` marks the names table,
`| Symbol | Package | Built in | Deleted in |`: a name built in a phase not in `--built` is `SKIP`, one built and
deleted by the record is `SKIP` once its deleting phase is built, and one only deleted is read at `--deleted-at REV`.
A row built in a built phase is checked itself, cited or not. A row's phases must be phase headings of the records
named, and its Package a directory holding Go files. An unclosed region, a stray `end`, and a malformed or look-alike
marker (`<!--symbols: end-->`, `<!-- Symbols: …`) each fail. A names row whose go doc timed out fails, whatever its
`_test.go` files declare. `--rev self=REV` reads every working-tree cite at REV; `--repo self=DIR` names `self` for
records outside any work tree. Every `--repo` and `--search` path is resolved once, against the directory the tool was
started in; a `--repo` DIR must be a directory, and `self`'s the top level of a git work tree.

Each failing cite prints `FAIL <record>: <path> <Symbol> (line N): <why>`, each skipped one `SKIP …`, each other
repository's `OTHER …`; each record ends with `symbols: <record>: P of T pass, S skipped, O other`. Exit 0 is no
`FAIL`; 1 is any `FAIL`, a `--built` phase that is no phase heading, a code fence left open, or a record with no
symbol cite; 2 is a refused flag (`--format`, `--heading`, `--fetched`, `--placeholder`), a `--built` item that is not
a phase, a `--repo` DIR that cannot be used, a missing `--deleted-at` that a cite needs, a record in no work tree or
records in two without `--repo self=DIR`, a record named twice (the same file by identity, however it is spelled), a
record that is not a file or not UTF-8, `go` not on `PATH`, or a module that needs a newer go.

#### The Files mode, `--files`

`--files` lists the files a phase touches through the symbols it changes, and compares them with the phase's Files
list. gobble-cli's 0089 runs it as its step 0 (MADR 0004, AR13), from its repository's root:

```bash
python3 ../go-shared/scripts/check_claims.py --files --symbol acpserver/minion.go:linkFor \
  --against docs/decisions/0089-PLAN-<slug>.md --phase P3
```

Each `--symbol PATH:SYMBOL`, split at its last colon, names a repository-relative `.go` path and a symbol (`F`, `T.m`).
Its position is its declaration in that file, found by the symbol mode's search in gofmt's layout, its column counted
in UTF-8 bytes as gopls counts it; a symbol not declared there fails. At that position `gopls references -d` runs three
times, under `GOOS` `linux`, `darwin` and `windows`, and the files of the union are listed, the declaration's own
included; files under another build tag (`integration`) are not, and the caller's `GOFLAGS` never reaches gopls. For a
function or a method, `gopls call_hierarchy` runs once, and the repository's files holding its callees are listed and
never compared.
gopls's locations are read from the right, so a Windows drive letter's colon stays in the path, and made
repository-relative under each spelling of the root, case and separator folded on Windows; a gopls line of neither
location form fails its symbol, printed relative.

With `--against PLAN --phase PN`, the section is the first heading whose text begins with `PN` and then `.`, `:` or
white space, up to the next heading of its level or higher, and its Files block runs from a line beginning `**Files**`
to the next line beginning `**`. Of the block's code spans, one ending in `/` is a directory entry, covering every file
under it; a `.go` span holding `/` a path entry, covering its own path; a `.go` span without `/` a base name, covering a
file of that name only in a directory the same block names, a path entry's directory or a directory entry itself. Any
other span (`Tree.Admit`, `docs/x.md`) is no entry. A scanned file no entry covers fails; an entry no file matches does
not.

`gopls` must be on `PATH` at the pin, v0.23.0, read from `gopls version` before any scan; install it with
`go install golang.org/x/tools/gopls@v0.23.0`. Every gopls call has the symbol mode's environment and is limited to
300 s; after one times out, gopls is not run again in that tree. The mode writes nothing in the tree; gopls keeps its
cache outside it. `--repo self=DIR` names the repository, else the work tree holding the current directory, and
`--rev self=REV` scans a temporary checkout at REV.

The output is the revision line, `gopls: <version>`, then `file <path>`, `callee <path>` and `outside <path>` lines,
sorted, repository-relative with `/`; with `--against`, `FAIL <plan>: <PN>: <path> is not in the Files list (from
PATH:SYMBOL)` for each file the list lacks; a symbol that cannot be scanned is `FAIL --symbol PATH:SYMBOL: <why>`; last,
`files: F files from K symbols`, with `, M not in <PN>'s Files list` under `--against`. Exit 0 is no `FAIL`; 1 is any
`FAIL`; 2 is bad usage (`--files` with `--symbols`, a claims-mode or symbol-mode flag, a record, a `--repo` or `--rev`
other than `self`, no `--symbol`, `--phase` without `--against` or the reverse, a malformed `--symbol`), a PLAN that
cannot be read, a phase with no heading or no Files block, `go` or `gopls` not on `PATH`, or a gopls whose version is not
the pin.

## What is not here

- No `Makefile`; the gates run as plain commands, listed in `AGENTS.md`.
- No CI workflow.
- No Go module: nothing here is imported at build time.
