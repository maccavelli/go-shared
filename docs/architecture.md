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

The plants file is a JSON object: `plants`, a list of `{name, row, file, old, new, packages, test}` with optional
keys, plus `require_tags` and a `setup` command. A file it cannot accept is refused before anything runs.
`--only NAME` runs one plant, and only that plant's baseline.

`--repo` must be the top of a git work tree; a `--repo` that is a symlink loop is refused with one line. The tool
builds a base, a `git clone --shared` of `--repo` with its
working tree committed on top (tracked changes, untracked files git does not ignore, deletions). It stages with
`core.autocrlf=input`, and a tracked file that matches `.gitignore` is force-added, so it is kept. It never touches
the consumer's index. Paths git prints are decoded as the file system encodes names, not by the locale.
`setup` then runs in the base, in its own process group. Past `--setup-timeout` (default 600 s) the whole group
is killed, the run prints `FAIL setup: timed out after <N> s`, and it exits 1. If the group kill fails, `setup`
itself is killed, and a process that still will not die is named in that line. Otherwise
`setup`'s outputs are committed in the base with `git add --force`. Each distinct `go test` the file names runs
once on the base before any plant, and a red baseline stops the run.

Each plant then gets its own `git -c core.autocrlf=false` clone of the base. Its anchor is replaced exactly once,
and its `go test` runs there. An edit target or a `dir` that resolves outside the clone through a symlink, or
through a symlink loop, is refused, and nothing is written. A target that cannot be read, because a component is a
file or permission is denied, is reported as `cannot read <file>`. `--keep` keeps the clones. Otherwise each is
removed, read-only entries included.
On Windows, removal retries for about five seconds while another process still holds a file open. A clone that
cannot be removed is reported as a `FAIL` line and the run goes on; a base that cannot be removed is exit 2.

The first output line names the revision that ran, `plant.py: go-shared <rev>`, or `unversioned` outside a
checkout. Then comes one line per plant, then `plants: N run, C caught, F not caught`.

So far this is phase P1a of the plan. Judging whether a plant was caught arrives in P1b; until then, each plant
that runs is reported as `not judged until P1b`. Command plants arrive in P2a, and race and host plants in P2b.

`--self-test` needs `go` and `git`, and runs offline. Each of its cases has a plant of the script itself, which must
fail that case and no other. A maintainer declares each plant's neighbours, the cases that run the code the plant
changes, as the fourth field of its `SELF_PLANTS` entry. Locally, each plant runs against its own case and its
neighbours, in about a minute on this Mac. `--self-test --full`, which CI runs, runs every plant against every
case, and reports a plant that fails a case it did not declare. A row whose condition exists on one family of
systems runs its check there only and prints `skip` elsewhere. `--budget SECONDS` makes a self-test that runs
longer fail, as one more check. `--full` and `--budget` are refused without `--self-test`, and `--self-test`
refuses every other flag and a plants file.

Exit 0 is every plant caught. Exit 1 is one not caught, or `setup` timed out. Exit 2 is a tool error: a refused file,
a bad `--repo`, git that cannot be run or fails, a failing `setup`, a red baseline, a base that cannot be removed, or
Python older than 3.12. Why it is built this way:
[0004-MADR-house-the-plant-tool.md](decisions/0004-MADR-house-the-plant-tool.md).

## What is not here

- No `Makefile`; the gates run as plain commands, listed in `AGENTS.md`.
- No CI workflow.
- No Go module: nothing here is imported at build time.
