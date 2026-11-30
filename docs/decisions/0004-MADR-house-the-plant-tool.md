---
status: accepted
date: 2026-11-29
decision-makers: Project Owner
consulted: "go-llmprovider-sdk tools/plant.py, tools/_common.py, tools/claims.py, tools/releasewindow.py and tools/test_tools.py at HEAD b468122 (plant.py last changed in 08d3b77); acp-go-sdk2 tools/plants.py and tools/test_tools.py at HEAD 89083a5; gobble-cli's record-0076 P1 drafts plant.py and check_claims.py (untracked, moved to the session scratch directory on 2026-11-29; sha256 7042b0b4a5b415f9 and b07819b0618769e9), gobble-cli 0076-PLAN at HEAD 1a2d0e0 plus its working-tree amendments; magic-cli-remote 0251-MADR and 0251-PLAN (untracked) and Makefile at HEAD 5ace3995; mcp-server-duckduckgo Makefile and .github/workflows/ci.yml at HEAD b71ebee; the fleet run-on-host script. All read 2026-11-29; no file outside this repository was changed."
informed: maintainers of gobble-cli, magic-cli-remote, go-llmprovider-sdk and acp-go-sdk2
---

# House the plant tool in go-shared

**Accepted 2026-11-29.** The owner, 2026-11-29 (AskUserQuestion), exact: **"Approve and build now (Recommended)"**. Option text: "It unblocks gobble 0076 P1's open rows and magic-cli-remote 0251's P0." Amendments A and B are part of the accepted record.

**Amended 2026-11-29 (Amendment A, record pass 2).** The owner's rulings on the missing-cases review and on DN1 to DN3 are in Amendment A, at the end. Where it says so, it supersedes a decision, a row or a consumer's change text below; the original text is kept as written, with a dated note at each superseded place.

## Context and Problem Statement

The owner's program rule for every phase of every record is that "every plant is one production change on a scratch clone via the repo's `tools/plant.py`, caught only by its own row's test failing; quote the failing line". Three repositories carry, or are about to carry, their own program for that rule, and a fourth (magic-cli-remote, its 0251 record) was about to port one. On 2026-11-29 the owner asked: "why isn't the plants tooling implemented in the go-shared repo which exists to house shared go tooling?" The owner then ruled, with the label **"House it in go-shared now; consumers use that (Recommended)"**, whose option text reads:

> A go-shared record builds one plant tool (and the claims checker, if it is shared too) from the best of the three copies, with its tests. gobble 0076 P1 and magic-cli-remote 0251 consume it instead of their own; the SDK and acp-go-sdk2 copies retire in their next records. 0076 P1 pauses its tool step until go-shared's lands and gets a small amendment.

[0001-MADR-scaffold-go-shared-workspace.md](0001-MADR-scaffold-go-shared-workspace.md) created this repository so that a tool several repositories run lives once. [0002-MADR-shared-library-compatibility-check.md](0002-MADR-shared-library-compatibility-check.md) and [0003-MADR-house-disclosure-check.md](0003-MADR-house-disclosure-check.md) set the pattern this record follows: one standard-library Python script under `scripts/`, `--repo` defaulting to `.`, an offline `--self-test` that is this repository's pre-add gate for the script, and a consumer that runs it from a sibling checkout (`GO_SHARED ?= ../go-shared`, 0002-MADR D3, 0003-MADR D3), with a CI checkout pinned to a commit when a consumer's workflow needs it (0003-MADR D7).

### The three copies, read 2026-11-29

**go-llmprovider-sdk `tools/plant.py`** (106 lines, its 0035-MADR D1 and 0047-MADR D2):

* The spec is one JSON object: top-level `packages`, `run` (a `go test -run` regexp) or `command` (an argument list that replaces `go test`), and `plants`, each `{name, file, old, new}`, where `old` and `new` may instead be `old_file` and `new_file` read relative to the spec (`plant.py:6-12`, `plant.py:59`).
* It makes one scratch clone with `_common.scratch_clone` (`_common.py:78-108`): `git clone --shared`, the working tree laid over it (untracked non-ignored files copied, deletions removed), committed with `git commit-tree` so no hook runs. The clone keeps history and tags.
* Each plant replaces `old`, which must occur once, runs the command, and restores the file in the same clone (`plant.py:74-85`).
* A plant is caught when the command exits non-zero (`plant.py:86-90`); which test failed is not judged, only narrowed beforehand by `run`. It prints up to twelve lines matching a fixed regexp (`plant.py:37-41`).
* Exit 0 all caught, 1 one not caught, 2 a bad spec or an `old` that does not match once (`plant.py:95-102`).
* Its tests are four `unittest` cases on a one-test Go module (`test_tools.py:488-530`). `tools/releasewindow.py:192-205` drives it with `--root CLONE` and a `command` spec over a Python test subset, planting a test file (`scripts/test_gates.py`), and maps its exit codes to labels.

**acp-go-sdk2 `tools/plants.py`** (164 lines, its 0031-MADR):

* The spec is a JSON list of `{name, edits:[{file, old, new}], pkg, run, want}` with optional `host`, `timeout`, `race`, `module`; a missing or unknown key refuses the file (`plants.py:37-64`).
* Each plant gets its own `shutil.copytree` of the tree, `.git` excluded (`plants.py:36`, `plants.py:116-122`).
* A plant fails "as required" when its `go test -run <run> <pkg>` exits non-zero and the output holds `want` (`plants.py:129`). A `host` plant runs through the repository's own `tools/remote.py` (`plants.py:72-85`).
* Exit 0 only when every plant failed as required, else 1; a bad file is 2 (`plants.py:139-160`). Its tests are `PlantsTest` (`test_tools.py:464-600`).

**gobble-cli's 0076 P1 draft `scripts/plant.py`** (402 lines, specified by gobble 0076-PLAN P1 and its rules "Row tags" and "Plants", `0076-PLAN…:134-140`, `:1194-1200`):

* The spec is a JSON list of `{name, row, file, old, new, packages, test}` and optional `race`; types, row ids and unique names are checked (`plant.py:57-128`).
* Each plant gets a fresh copy of the files `git ls-files --cached --others --exclude-standard` lists, without `.git` (`plant.py:131-145`).
* It runs `go test -json -count=1` with `GOWORK=off` and reads every failure: a `file.go:N: message` line of a failing test, or a test or package that failed with no such line (`plant.py:162-189`).
* A plant is caught when at least one test failed, every failure's message begins with the plant's row tag (`[R57]`), and the row's own test is among the failures unless `test` is null, a row only gobble's wire check asserts (`plant.py:192-205`). A `race` plant is refused off the Linux machine (`plant.py:208-219`).
* It prints `CAUGHT <name>: <first failure>` or `FAIL <name>: <why>` and goes on (`plant.py:248-258`). Exit 0, 1, or 2 on bad usage (`plant.py:38-39`).
* `--self-test` runs five plants on a fixture module (anchor missing, nothing fails, own test, wire check only, another row's tag) and four plants of the script itself, each a mutated copy that a case must report (`plant.py:286-372`); its run printed `self-test: 9 checks, 9 passed, 0 failed`.

What differs, in one place:

| | SDK `plant.py` | acp `plants.py` | gobble draft `plant.py` |
| :--- | :--- | :--- | :--- |
| Scratch | one shared clone with history, file restored after each plant | a `.git`-less copy per plant | a `.git`-less copy of the listed files per plant |
| Runner | `go test` or any argument list | `go test`, or `remote.py` on a host | `go test -json` |
| "Its own row's test" | narrowed by `-run`, not judged | `want` text in the output | every failure tagged with the row; own test among them |
| An anchor that does not match | exit 2 | plant not as required, exit 1 | `FAIL`, exit 1, next plant |
| Self-test | none in the file; four unittest cases | none in the file; `PlantsTest` | `--self-test` with plants of itself |

None of the three runs the tree unplanted first, so a test that already fails makes a plant look caught in the SDK's and acp's copies. None names which revision of the tool ran.

### The claims checkers are two formats, each used by one repository

* **go-llmprovider-sdk `tools/claims.py`** (348 lines) reads rows ``| E12 | claim | `path:line` | `text` |`` anywhere in a record (`claims.py:70`) against revisions named once in a `<!-- claims: self=REV other=REV -->` comment (`claims.py:73`), finds other repositories by searching beside its own root (`claims.py:111-121`), and adds `--changed`, `--fixes` and `--plants` of false claims.
* **gobble's 0076 draft `scripts/check_claims.py`** (414 lines) reads one six-column table under the heading "Evidence index" (`check_claims.py:98-120`), with a per-row Revision cell that is a git revision, a working tree, or a fetched page's SHA-256 (`check_claims.py:58-60`), and `run` rows that execute `git` or `python3` and compare output or exit status (`check_claims.py:149-175`).
* acp-go-sdk2 (`tools/` holds no claims tool) and magic-cli-remote (`scripts/` holds none) have none.

The two formats share no row shape and no revision syntax. Each is pinned in its own repository's records: gobble's 0076 PLAN alone holds 352 rows in its format (`0076-PLAN…:3953`).

### How consumers reach go-shared today

* **magic-cli-remote** runs `check_libs.py` from the sibling: `GO_SHARED ?= ../go-shared` and a `test -f` guard that prints "clone go-shared beside this repository or set GO_SHARED" and fails (`Makefile:294-300`). It is not in CI (0002-MADR D7).
* **mcp-server-duckduckgo** runs `check_disclosure.py` the same way (`Makefile:15`, `Makefile:126-127`, with no guard) and, in CI, fetches this repository at a pinned commit into the runner's temporary directory and passes it as `GO_SHARED` (`.github/workflows/ci.yml:17-31`, pinned to `3e92bda`, this repository's HEAD). That is 0003-MADR D7 in use.
* **gobble-cli, go-llmprovider-sdk, acp-go-sdk2 and magic-cli-remote** each run their own byte copy of `scripts/check_records.py`, which comes from the workspace-scaffolding templates, not from here. The SDK and acp-go-sdk2 run their own `scripts/check_disclosure.py` copies (SDK `Makefile:127`, acp `Makefile:35`); 0003-MADR's "Neutral" consequence leaves them until their own records move. gobble-cli runs no disclosure target. dotfiles holds only the template copy of `check_records.py` and calls nothing here.

The plant tool is a phase-execution tool, not a CI gate: plants run on scratch copies during a phase, and their output is quoted in that phase's execution record. The one CI touch point is gobble's draft, which put `check-plant` (`plant.py --self-test`) into `make preflight` (the draft `Makefile`, line 208), and gobble's CI runs `make preflight` on three operating systems (gobble `.github/workflows/ci.yml:94-96`).

### Hosts

The fleet runs every `-race` test on the Linux machine through `run-on-host --need linux --race`. `run-on-host` ships its working directory, not a sibling (`rsync -a --delete` or `tar` of `.`, run-on-host's docstring, lines 24-29). A plant tool that lives in a sibling checkout cannot be run *on* the remote host by `run-on-host` from the consumer; it can send its scratch copy there. `run-on-host` exits 75 and writes `RUN-ON-HOST-RESULT {"need":…,"ran":false,…}` when nothing ran, and writes a `"fallback":true` result line when a `--need any` run fell back to this host (its docstring, lines 60-83).

### Python floor

The owner's rule is the standard library only, floor 3.12. This repository's `AGENTS.md` says "standard-library Python or … Go" (`AGENTS.md:8-12`) and names no floor; 0002-MADR D1 and 0003-MADR D1 say "standard-library Python 3 only". They do not differ from the owner's rule; they are silent on the floor. magic-cli-remote's `AGENTS.md:53` sets 3.9 for that repository's own scripts. This Mac runs Python 3.14.10.

## Decision Drivers

* **One implementation.** A fix to plant judgement lands once; four repositories run the same file.
* **The program rule, judged, not narrowed.** "Caught only by its own row's test failing" is decided from which tests failed, not assumed from a `-run` filter.
* **Never the live tree.** Every plant runs on a scratch copy, and the consumer's working tree and index are unchanged by any run.
* **Every failure reported, every plant run.** A harness prints a FAIL line naming each failing case and goes on to the next.
* **Covers what each consumer already needs.** gobble's row tags and wire-only rows; acp's `want` text, nested modules, `-race` and other hosts; the SDK's non-Go command runner and its plants that read git tags; magic-cli-remote's Dart and Python rows.
* **The tool is tested by its own plants.** Its self-test runs plants of itself and must report each.
* **Standard-library Python, floor 3.12**, and nothing that writes a real path.

## Considered Options

* **A. One `scripts/plant.py` here, built from the gobble draft's judgement and self-test, the SDK's clone and command runner, and acp's `want`, nested modules and hosts; the claims checkers stay where they are.**
* **B. Move the gobble draft here unchanged.**
* **C. Keep a copy per repository.**
* **D. One tool here that also houses a claims checker.**

## Decision Outcome

Chosen option: "A. One `scripts/plant.py` here, built from the gobble draft's judgement and self-test, the SDK's clone and command runner, and acp's `want`, nested modules and hosts; the claims checkers stay where they are.", because it is the only option under which all four consumers can retire or skip their own copy. B serves gobble alone: its `.git`-less copy breaks the SDK's tag-reading plants, it has no command runner for the SDK's and magic-cli-remote's non-Go rows, and its row-tag rule rejects every untagged test in the SDK and acp. C is what the owner's ruling ended. D is decided against in D9.

### The decisions

* **D1 — `scripts/plant.py`, standard-library Python, floor 3.12.** The name follows `scripts/check_*.py` here and gobble's draft name. The docstring names this record and the three sources above. The script refuses to run on an older interpreter (S1). It holds no hostname, account name or machine path.
* **D2 — The command line.**

  ```text
  python3 <go-shared>/scripts/plant.py [--repo DIR] PLANTS.json [--only NAME] [--keep] [--run-on-host PATH]
  python3 <go-shared>/scripts/plant.py --self-test
  ```

  `--repo` is the consumer's working tree and defaults to `.` (0002-MADR D3, 0003-MADR D2). `--only` runs one named plant. `--keep` keeps each scratch copy and prints its path. `--run-on-host` names the fleet's `run-on-host` script, run as `python3 PATH …`; a `race` or `host` plant needs it (D6). *(2026-11-29, Amendment A, M2: run as `sys.executable PATH …`, not `python3`.)*
* **D3 — The plants file is one JSON object.**

  ```json
  {"require_tags": false,
   "plants": [
     {"name": "subtracts", "row": "R12", "file": "calc/calc.go", "old": "a + b", "new": "a - b",
      "packages": ["./calc"], "test": "TestAdd_0012"}
   ]}
  ```

  * Required in each plant: `name` (unique in the file), `row` (an id such as `R57`, `PL106a` or `A6`: a letter, then letters, digits or `-`), `file` (relative to the repository root, inside it), `old` (non-empty) and `new` (may be empty), and either `packages` (a non-empty list of `go test` patterns) or `command` (a non-empty argument list).
  * `old_file` and `new_file` may replace `old` and `new`: the text of that file, relative to the plants file (the SDK's 0047-MADR D2). Giving both forms of one field is refused.
  * `test`: the row's own test, a name or a list of names, each matching that test or any of its subtests. `null` is allowed only when `require_tags` is true, for a row that only a shared check asserts (gobble's wire check).
  * Optional: `want` (text that must appear in the own test's failure output, or in a command's output), `dir` (the directory the command runs in, relative, default `.`; for `packages` it must hold a `go.mod`), `timeout` (`go test -timeout`, default `300s`), `race` (boolean), `host` (`linux`, `darwin` or `windows`).
  * `command` requires `want` and takes neither `race`, `host`, `test` nor `timeout`.
  * `require_tags` (top level, default false) makes every failure need a row tag (gobble's rule B1).
  * A missing key, an unknown key, a wrong type, a duplicate name, a path that is absolute or contains `..` or `\`, or one of the combinations refused above refuses the whole file with exit 2 before anything runs.
  * *(2026-11-29, Amendment A: D3 gains a top-level `setup` (I2), a plant's `edits` list (M3), `forbid` and a `timeout` on `command` plants (I3), and refuses a `packages` item starting with `-` (I7); A3 holds the amended rules.)*
* **D4 — The scratch copy is a clone, per plant, never the live tree.** First a base: `git clone --shared` of `--repo` into a new temporary directory, the working tree laid over it (tracked changes, untracked files git does not ignore, deletions removed), and the result committed there with `git commit-tree`, so no hook runs, history and tags are kept, and the consumer's index is never touched (the SDK's `scratch_clone`). Ignored files are not copied. Each plant then gets its own `git clone --shared` of the base, so one plant never sees another's change. The plant's `old` is replaced in that clone and left uncommitted. Copies are removed when the plant ends, unless `--keep`. *(2026-11-29, Amendment A: a `race` or `host` plant's clone is a shallow, self-contained `git clone --depth 1` instead (B1, A4); a plant clone that cannot be made is a `FAIL` line (M4); removal handles read-only files on Windows (M1).)*
* **D5 — The baseline runs first.** Before any plant, each distinct command the file names is run once on the base, the way its plants run it (through `run-on-host` for a `race` or `host` plant, D6). A command that fails unplanted stops the run with exit 2, naming the command and its first failure, because no plant can be judged against a tree that is already red. *(2026-11-29, Amendment A: the baseline key, `--only`, `setup`, a `want` already present unplanted, and a baseline that `run-on-host` refuses are in A5.)*
* **D6 — How a plant runs.**
  * `packages`: `go test -json -count=1 -timeout <timeout> <packages>` in `<clone>/<dir>`, with `GOWORK=off`, and `-race` with `CGO_ENABLED=1` for a `race` plant. No `-run` filter: every test in the packages runs, so a failure outside the row's own test is seen.
  * `command`: the argument list, in `<clone>/<dir>`, never through a shell.
  * A `race` plant, or one with `host`, runs as `python3 <run-on-host> --need <host, default linux> [--race] -- <the go test command>` with the plant's clone as the working directory, so `run-on-host` ships the clone. Without `--run-on-host`, such a plant is a `FAIL`, and the run goes on.
  * A run that `run-on-host` reports as not run (exit 75 with `"ran":false`) or as a fallback (`"fallback":true`) is a `FAIL` naming the cause; it does not count.
  * *(2026-11-29, Amendment A: `run-on-host` forwards no environment, so the remote command carries `env GOWORK=off [CGO_ENABLED=1]` in its argument list (B2); a fallback counts when `ran_on` is the requested host, and a bare exit 75 or a run with no JSON events is a `FAIL` (I4); A6.)*
* **D7 — When a plant is caught.** A failure is a `file.go:N: message` line printed by a failing test, a failing test that printed none (a panic, a timeout), or a package that failed outside any test (a build error, a panic in `TestMain`). A failure is the row's when its message begins with the row's tag `[<row>]`, or, when it has no tag and `require_tags` is false, when its test is the row's own test. A package failure outside any test is never the row's. A plant is caught when at least one failure exists, every failure is the row's, the own test (when `test` is not null) is among the failing tests, and `want` (when given) appears in the own test's failure output. For a `command` plant: the command exits non-zero and its output holds `want`. Anything else is a `FAIL` with the reason. *(2026-11-29, Amendment A: where `want` is searched when `test` is null or a list, a timed-out test, log lines under `require_tags` (I1), and `forbid` are in A7.)*
* **D8 — Output and exit status.** The first line is `plant.py: go-shared <rev>`, from `git describe --always --dirty` in the script's directory, or `unversioned` outside a git checkout, so a consumer's execution record names the revision it ran. Then one line per plant, every plant run even after a failure: `CAUGHT <name> [<row>]: <first failure>` or `FAIL <name> [<row>]: <why>`. Then `plants: N run, C caught, F not caught`. Exit 0 when every plant is caught; 1 when any is not (an anchor that does not match once included); 2 on a usage error, a refused plants file, a `--repo` that is not a git working tree, a git failure building the base, a red baseline, or an interpreter older than 3.12. A tool error goes to stderr, never as a traceback. *(2026-11-29, Amendment A, I7: a `--repo` that is not the top of its work tree is exit 2 too; S5b.)*
* ~~**D9 — The claims checkers stay in their repositories.**~~ *(2026-11-29, Amendment A: superseded by A9; the owner ruled DN1 "One checker for both formats".)* The SDK's and gobble's are two evidence formats with no shared row or revision syntax, and each has exactly one repository writing records in it. `AGENTS.md:11-12` keeps a tool only one repository needs in that repository. A shared claims checker would first need one format, which is a decision about every record in two repositories, not about a script. This is open to the owner as DN1.
* **D10 — `--self-test`, and the plants of the plant tool.** `--self-test` writes a fixture Go module and a stub `run-on-host` into a temporary directory and runs one case per decided row of the state table below, each with the input that row names, comparing the verdict and a word of the reason. It then runs each entry of `SELF_PLANTS`: one change to a temporary copy of `plant.py`, loaded as a module, whose named case must then fail (gobble's draft, `plant.py:302-372`). It needs `go` and `git` on `PATH`, runs offline (`GOFLAGS=-mod=mod`, `GOPROXY=off`, `GOTOOLCHAIN=local`, `GOWORK=off`), and prints one `ok`/`FAIL` line per case and per self-plant, then `self-test: N checks, P passed, F failed`. Exit 0 when every check holds, 1 when one does not, 2 when `go` or `git` is missing. It is this repository's pre-add gate for the script, added to `AGENTS.md` in the same change, as 0002-MADR D8 and 0003-MADR D4 did. *(2026-11-29, Amendment A, I6: every self-plant runs every case and must fail its own case and no other, A10; DN2 adds this repository's CI on three operating systems, A11.)*
* **D11 — The consumer contract.**
  * **Locally**, from the consumer's root: `python3 "$(GO_SHARED)/scripts/plant.py" --repo . <plants.json>`, with `GO_SHARED ?= ../go-shared` in the consumer's Makefile and the guard magic-cli-remote already uses (`Makefile:296-300`): when `$(GO_SHARED)/scripts/plant.py` is absent it prints "clone go-shared beside this repository or set GO_SHARED" and exits 2. A missing sibling is a stop for the agent running the phase; there is no vendored fallback.
  * **Plants files** are phase scratch, as the program rule has it; a consumer commits none unless its own record says so.
  * **Pinning.** The consumer's record names the go-shared commit it first requires (the commit that implements this record's phase it needs). Each run's first line (D8) is quoted in the consumer's execution record, so a stale sibling shows as an older revision. A `dirty` revision does not count as evidence.
  * **CI.** *(2026-11-29, Amendment A: DN2 ruled; the self-tests run in this repository's own CI, A11, and no consumer runs them.)* Plants are not a CI gate. Whether a consumer runs `--self-test` anywhere is DN2; if a consumer's CI ever runs it, the checkout is 0003-MADR D7's pinned fetch, as `mcp-server-duckduckgo` does (`ci.yml:17-31`).
  * **Python.** The consumer's host needs Python 3.12 or later to run the tool. A consumer's own floor for its own scripts (magic-cli-remote's 3.9) is unchanged.
* **D12 — Migration, consumers first, in their own records.** This repository never writes to a consumer. gobble-cli 0076 P1 and magic-cli-remote 0251 P0 consume the tool first; go-llmprovider-sdk and acp-go-sdk2 retire their copies in their next records. The text each needs is under More Information. gobble's 0076 P1 tool step waits for this record's P1 commit; a phase of theirs that needs a `race`, `host` or `command` plant waits for P2.

### State table

*(2026-11-29, Amendment A: S31 is amended and rows S3b to S36, C1 to C21, W1 to W3 and F1 are added in A12; the phase column is superseded by A13's phases.)*

Every row is decided. A row's test is a `--self-test` case of the same id unless the row says otherwise; its plant is a `SELF_PLANTS` entry, one change to a copy of `plant.py`, that makes that case fail. P names the PLAN phase that builds it.

| Row | Condition | Outcome | Test | Plant | P |
| :--- | :--- | :--- | :--- | :--- | :--- |
| S1 | interpreter older than 3.12 | exit 2, stderr `plant.py needs Python 3.12 or later` | case S1: the version check called with `(3, 11)` | the comparison against `(3, 1)` | P1 |
| S2 | plants file unreadable, not JSON, not an object, or `plants` absent or empty | exit 2, stderr names the file and the fault; nothing runs | case S2: one input per fault | the empty-list check removed | P1 |
| S3 | a plant with a missing, unknown or mistyped key, a duplicate name, an escaping path, both `old` and `old_file`, `test` null without `require_tags`, `command` with `packages` or without `want`, `command` with `race`, `host`, `test` or `timeout` | exit 2, stderr names the plant's position and the key; nothing runs | case S3: one input per fault | the unknown-key check removed | P1 |
| S4 | `--only NAME` names no plant | exit 2, stderr names it | case S4 | the filter returns every plant | P1 |
| S5 | `--repo` is not a directory, not a git working tree, or git fails while building the base | exit 2, stderr, no traceback | case S5: a missing path and a plain directory | the `CalledProcessError` catch removed | P1 |
| S6 | a command fails on the unplanted base | exit 2, `baseline fails: <command>: <first failure>`; no plant runs | case S6: a fixture whose test fails unplanted | the baseline run skipped | P1 |
| S7 | `old` found 0 or 2+ times, or `file` absent or unreadable in the copy | `FAIL <name> [<row>]: anchor found N times in <file>, want exactly 1` (or `cannot read <file>`); next plant; exit 1 | case S7: missing, repeated, absent file | the count check changed to `> 1` | P1 |
| S8 | the plant changes nothing any test sees | `FAIL …: nothing failed`; exit 1 | case S8 | the nothing-failed check removed | P1 |
| S9 | the own test fails and every failure is in it, untagged, `require_tags` false | `CAUGHT <name> [<row>]: <first failure line>` | case S9 | an untagged failure in the own test not counted as the row's | P1 |
| S10 | a failure in another test, untagged | `FAIL …: a failure is not the row's: <test>: <line>` | case S10 | any test's failure counted as the row's | P1 |
| S11 | a failure tagged with another row, in any test | `FAIL …: a failure names another row, [<tag>]: <test>: <line>` | case S11 (the draft's `other-row`) | another row's tag accepted | P1 |
| S12 | `require_tags` true and a failure with no tag, even in the own test | `FAIL …: a failure names no row: <test>: <line>` | case S12 | `require_tags` ignored | P1 |
| S13 | `test` null, `require_tags` true, every failure tagged with the row, in other tests | `CAUGHT` | case S13 (the draft's `wire-only`) | a null `test` treated as a name that must fail | P1 |
| S14 | `test` named, every failure tagged with the row, the own test not among them | `FAIL …: its own test <name> is not among the failures (<names>)` | case S14 | the own-test check removed | P1 |
| S15 | a package fails outside any test (a build error) | `FAIL …: package <pkg> failed outside any test` | case S15: a plant that breaks compilation | a package failure counted as the row's | P1 |
| S16 | the own test fails with no `file.go:N:` line (a panic) | counted as the own test's failure; `CAUGHT` when S9's other conditions hold | case S16: a plant that panics in the own test | a line-less failure dropped, so S8 is reported | P1 |
| S17 | `want` given and absent from the own test's failure output | `FAIL …: want <text> not in the failures` | case S17 | the `want` check removed | P1 |
| S18 | the consumer's tree after any run | `git status --porcelain` and the planted file's bytes in `--repo` are unchanged | case S18: status and bytes compared before and after a run | the plant applied to `--repo` instead of the clone | P1 |
| S19 | uncommitted edits, untracked non-ignored files, an ignored file, a deleted tracked file | the first two are in the copy; the ignored file is not; the deleted file is absent | case S19: a plant whose anchor exists only in an uncommitted edit is applied; a test that asserts the ignored file is absent passes | untracked files not copied | P1 |
| S20 | two plants with the same anchor | each is applied to its own clone; both run | case S20 | one clone reused for every plant | P1 |
| S21 | `--keep` | each copy kept, `kept <name>: <path>` printed; without it, every copy removed | case S21: a temporary directory counted before and after | copies removed even with `--keep` | P1 |
| S22 | a file with a caught and an uncaught plant | both lines printed in order, the summary `plants: 2 run, 1 caught, 1 not caught`, exit 1 | case S22 | the loop stops after the first `FAIL` | P1 |
| S23 | every plant caught | summary counts all caught; exit 0 | case S23 | exit 1 returned on success | P1 |
| S24 | the first output line | `plant.py: go-shared <rev>`, or `unversioned` when the script is not in a git checkout | case S24: the script run from a copy outside any checkout | the revision line not printed | P1 |
| S25 | `--self-test` with `go` or `git` missing from `PATH` | exit 2, `FAIL self-test: go and git must be on PATH` | a subprocess of `--self-test` with a `PATH` lacking both, inside the self-test | the `which` check removed, so a traceback exits 1 | P1 |
| S26 | a `command` plant whose command exits non-zero with `want` in its output | `CAUGHT <name> [<row>]: <first line holding want>` | case S26: a Python `unittest` fixture | the exit-status check removed | P2 |
| S27 | a `command` plant exiting 0, or non-zero without `want` | `FAIL …: nothing failed` or `FAIL …: want <text> not in the output` | case S27 | the `want` check in the command path removed | P2 |
| S28 | `dir` names a directory with no `go.mod` for a `packages` plant | `FAIL …: no go.mod in <dir>` | case S28 | the `go.mod` check removed | P2 |
| S29 | `dir` given for a nested module | the test runs in `<clone>/<dir>`; `CAUGHT` when its test fails | case S29: a fixture with a nested module | `dir` ignored | P2 |
| S30 | a `race` or `host` plant without `--run-on-host` | `FAIL …: a race or host plant needs --run-on-host` | case S30 | the check removed, so the plant runs here | P2 |
| S31 | a `race` plant with `--run-on-host` | the stub receives `--need linux --race -- go test -json -race …`, runs in the plant's clone, `CGO_ENABLED=1` | case S31: the stub records its arguments and working directory | `--race` dropped from the `run-on-host` arguments | P2 |
| S32 | `run-on-host` exits 75 with `"ran":false`, or prints `"fallback":true` | `FAIL …: did not run on <host>: <why>` or `FAIL …: fell back to <ran_on>; does not count` | case S32: the stub in each mode | the result-line check removed | P2 |
| S33 | `--self-test` on this Mac, the Linux machine and the Windows laptop | exit 0 on each | not a case: the PLAN's P2 gate runs it on each host through `run-on-host` | none: a host either runs it or does not; said so | P2 |
| O1 | git submodules | out of scope: no consumer has one; a submodule's files are not in the copy | none | none | — |
| O2 | interrupt or kill mid-run | out of scope: `finally` removes the current copy on an interrupt; a killed run leaves a `plant-*` directory in the system temporary directory | none | none | — |
| O3 | plants run in parallel | out of scope: plants run one at a time; a host's queue is `run-on-host`'s | none | none | — |
| O4 | Dart or other test output parsed per test | out of scope: a `command` plant is judged by exit status and `want` | none | none | — |

### Consequences

* Good, because one judgement, "every failure is the row's", replaces three: a plant caught by another test is reported in every repository, not only in gobble.
* Good, because the baseline run (D5) closes a gap all three copies share: a red tree can no longer make a plant look caught.
* Good, because the revision line (D8) makes the tool's version part of each phase's evidence, which a sibling checkout otherwise hides (0002-MADR's "Bad" consequence).
* Good, because the tool's own plants live in its self-test, and this repository's pre-add gate runs them.
* Neutral, because each consumer converts its plant specs once; the change list is below. The owner is the only user, so the old formats get no compatibility path.
* Neutral, because the SDK's and gobble's claims checkers stay two programs (D9, DN1).
* Bad, because a `race` or `host` plant depends on the fleet's `run-on-host` path, passed by the consumer; the tool cannot find it on its own.
* Bad, because running every test in the packages, not a `-run` subset, makes a plant slower than the SDK's narrowed run, and exposes unrelated flaky tests as `FAIL` lines.
* Bad, because gobble's P1 waits for this record's P1 commit.

### Confirmation

Compliance is the exit of each phase of [0004-PLAN-house-the-plant-tool.md](0004-PLAN-house-the-plant-tool.md): `python3 scripts/plant.py --self-test` exits 0 with one case per decided row and every `SELF_PLANTS` entry reported; a scratch copy of the script with one planted break exits 1 naming its case; `check_records.py --check-all`, markdownlint and `check_disclosure.py` exit 0. The script does not exist until that plan runs; `docs/architecture.md` gains it in the same implementation, not before.

## Pros and Cons of the Options

### A. One `scripts/plant.py` from the best of the three

* Good, because each consumer's need is in one file: row tags and wire-only rows (gobble), `want`, nested modules and hosts (acp), a command runner and a clone with history (SDK), Dart and Python rows by the command runner (magic-cli-remote).
* Good, because the gobble draft's judgement and self-test are the most complete of the three and carry over.
* Bad, because it is larger than any one copy, about 650 lines with its self-test.

### B. Move the gobble draft here unchanged

* Good, because it exists and its self-test passes.
* Bad, because its `.git`-less copy breaks plants whose tests read git state, as the SDK's `releasewindow.py` plants do (`releasewindow.py:197-205` runs them on clones with tags).
* Bad, because it has no runner for a non-Go test, and its tag rule rejects every untagged test the SDK and acp have.

### C. A copy per repository

* Good, because each repository runs without a sibling.
* Bad, because the copies already differ in judgement, scratch method and exit codes, and the owner's ruling ends that.

### D. Also house a claims checker

* Good, because both checkers serve the same program rule (evidence re-grounded at each phase's base).
* Bad, because they are two formats, each with one user, and choosing one format rewrites one repository's records.

## Decisions needed

*(2026-11-29, Amendment A: all three ruled, DN1 against the recommendation; A1 quotes the rulings.)*

* **DN1 — The claims checker.**
  1. **Out of this record (Recommended).** gobble's `check_claims.py` lands in gobble-cli under its 0076 P1, the SDK keeps `tools/claims.py`, and a later go-shared record houses one when a second repository writes records in the same format. Cost: gobble commits a 414-line checker in its own tree.
  2. **House gobble's format here as a P3.** gobble 0076 consumes it; the SDK keeps its own until a record of its own moves its evidence format. Cost: one more phase here, and gobble's P1 waits for it too.
  3. **One checker that reads both formats.** Cost: the largest tool, two parsers in one file, and every option of both kept.
* **DN2 — Where `--self-test` runs besides this repository.**
  1. **Only here (Recommended).** It is this repository's pre-add gate; consumers run plants, not the tool's tests. gobble's draft `check-plant` target leaves its `preflight`, so no consumer CI needs a go-shared checkout. Cost: a consumer learns of a broken tool only when it runs plants, and the revision line names what ran.
  2. **Consumers may run it locally in `preflight`, never in CI.** Cost: CI's `make preflight` must skip it, which needs a variable in each Makefile.
  3. **Consumers run it in CI too, by 0003-MADR D7's pinned fetch.** Cost: each consumer workflow gains a fetch step and a pin to bump.
* **DN3 — The Python floor in `AGENTS.md`.**
  1. **3.12 for tools decided from this record on (Recommended).** `AGENTS.md` says so in one sentence; `check_libs.py` and `check_disclosure.py` keep their unstated floor until a record of their own. Cost: two floors in one repository for a while.
  2. **3.12 for every script here now.** Cost: two older tools declared at a floor no gate has checked them against, and magic-cli-remote's guard for `check_libs.py` needs nothing but a 3.12 host.
  3. **3.9, matching magic-cli-remote.** Cost: against the owner's rule; no `match`, no `except*`, and the 3.10 union syntax only under `from __future__ import annotations`.

## More Information

* Charter: [0001-MADR-scaffold-go-shared-workspace.md](0001-MADR-scaffold-go-shared-workspace.md). The `--repo` and `--self-test` pattern: [0002-MADR-shared-library-compatibility-check.md](0002-MADR-shared-library-compatibility-check.md) and [0003-MADR-house-disclosure-check.md](0003-MADR-house-disclosure-check.md) (D3 and D7 for the consumer contract).
* Implementation plan: [0004-PLAN-house-the-plant-tool.md](0004-PLAN-house-the-plant-tool.md).
* Other repositories' records are cited by repository and filename, because a relative link cannot reach them: gobble-cli `docs/decisions/0076-PLAN-minion-sub-agents-on-any-model-over-in-process-acp.md` (P1, R96, rules "Row tags" and "Plants", B1); magic-cli-remote `docs/decisions/0251-MADR-an-optional-schema-standard-for-the-phone-wire.md` (DN5) and its PLAN (P0.3, E-plant); go-llmprovider-sdk `docs/decisions/0035-MADR-maintainer-tools-in-python.md` (D1) and `docs/decisions/0047-MADR-keep-five-more-scratch-helpers-as-tools.md` (D2, D5); acp-go-sdk2 `docs/decisions/0031-MADR-verification-tools-in-repository.md`.

### What each consumer changes, as text for its own record

*(2026-11-29, Amendment A: amended by A14, which adds the claims checker's migration, corrects the SDK's line ranges, and adds acp's `want` and `edits` notes.)*

**gobble-cli, an amendment to 0076 (P1):**

1. P1 "Files": strike `scripts/plant.py`. Plants run as `python3 "$(GO_SHARED)/scripts/plant.py" --repo . <plants.json>` with `GO_SHARED ?= ../go-shared` and the missing-sibling guard (go-shared 0004-MADR D11).
2. R96: the plant tool is go-shared's `scripts/plant.py` at or after the commit that implements go-shared 0004-PLAN P1. R96's test is go-shared's `--self-test`, whose cases S7, S8, S9, S11 and S13 are the draft's five cases; the P1 Tests row and the Row map's R96 line point there, and the run's first line is quoted.
3. Plants files become `{"require_tags": true, "plants": [...]}`; the keys are unchanged; `test` may be a list; a `race` plant needs `--run-on-host <path to run-on-host>` and waits for go-shared 0004-PLAN P2.
4. `Makefile`: no `check-plant` target and no `check-plant` line in `preflight` (DN2 option 1); `GO_SHARED ?= ../go-shared`.
5. `AGENTS.md` and `docs/guides/developing.md`: the plant line points at go-shared's `docs/guides/writing-a-plants-file.md` instead of describing a local script.
6. Gate g11 reads `python3 "$(GO_SHARED)/scripts/plant.py" --repo . <plant file>`; evidence rows E9 and E37 are re-pinned to go-shared's script and its self-test line.
7. `scripts/check_claims.py`: per DN1; under option 1 it stays in P1 unchanged.
8. P1's tool step pauses until go-shared 0004-PLAN P1 is committed; the bump and the claims checker need not wait.

**magic-cli-remote, an amendment to 0251:**

1. DN5 is answered by go-shared 0004-MADR: none of its three options; P0.3 reads "go-shared's `scripts/plant.py`, at or after the commit that implements go-shared 0004-PLAN P2" (P2 because its Dart and Python rows need the command runner).
2. E-plant reads `python3 "$(GO_SHARED)/scripts/plant.py" --repo . <plants.json>`; a Go row uses `packages` and `test`; a Dart row uses `command` (for example `["flutter", "test", "test/wire_corpus_test.dart"]`), `dir: "apps/mobile"` and `want`; M1's Python row uses `command` with `want`.
3. The MADR's fact "No generator, no fuzzing, no plant tool" (`0251-MADR…:67-69`) gains a dated note: the plant tool is go-shared's.
4. `Makefile`: `GO_SHARED` exists (`Makefile:294`); a `plant` target with the same guard as `check-libs` (`Makefile:296-300`).
5. The tool needs Python 3.12 on the host that runs it; the repository's 3.9 rule for its own scripts (`AGENTS.md:53`) is unchanged.

**go-llmprovider-sdk, its next record:**

1. Retire `tools/plant.py`, its four `TestPlant` cases (`tools/test_tools.py:488-530`), its row in `tools/README.md:17`, and the line in `AGENTS.md:195`.
2. `tools/releasewindow.py:192-205` calls go-shared's script with a `command` plant per state (`command` its Python test subset, `want` the failing case's text, `row` and `name`), and its exit mapping changes: an anchor that does not match is exit 1 with a `FAIL` line, and a red baseline is exit 2. The two releasewindow cases at `tools/test_tools.py:697-720` follow.
3. Spec conversion: the top-level `packages` and `run` move into each plant as `packages` and `test` (a `-run` regexp becomes the test names it matched); `old_file` and `new_file` carry over.
4. `tools/_common.scratch_clone` stays while another SDK tool uses it.

**acp-go-sdk2, its next record:**

1. Retire `tools/plants.py`, `PlantsTest` (`tools/test_tools.py:464-600`), and its lines in `tools/README.md:37` and `:48`.
2. Spec conversion: a one-entry `edits` becomes `file`, `old`, `new` (a plant with several edits becomes one anchor or several plants); `pkg` becomes `packages`, `run` becomes `test`, `module` becomes `dir`; `want`, `timeout`, `race` and `host` carry over, with `--run-on-host` in place of `tools/remote.py`; `--tree` becomes `--repo`; the log under `--out` gives way to standard output.

## Amendment A — 2026-11-29: record pass 2

The missing-cases review of this record returned 2 blocking, 8 important and 4 minor findings. The owner ruled on the open ones and on DN1 to DN3 the same day. This amendment records the rulings as decided rows, adds the cases the review found, and supersedes the decisions it names. Where it contradicts the text above, it governs.

### A1 — The owner's rulings, exact (AskUserQuestion, 2026-11-29)

* **B1, remote clones:** "Shallow self-contained clone (Recommended)". Option text: "`git clone --depth 1`: complete on its own, but no history or tags; documented that remote plants can't read history." Rows S31b and S31c.
* **I1, log lines:** "Consumers tag every line of a tagged test (Recommended)". A documented rule for consumers; the tool stays strict. Row S16b.
* **I2, ignored files:** "A `setup` command run once before the baseline (Recommended)". Row S19b.
* **I6, the plant rule:** "Keep the rule; give each case its own plant (Recommended)". The rule is not reworded; every self-test case has its own plant, which fails that case and no other (A10).
* **DN1, the claims checker:** "One checker for both formats", against this record's recommendation. A9 designs it; rows C1 to C21.
* **DN2, the self-test:** "go-shared's own CI on three OSes (Recommended)". A11; rows W1 to W3.
* **DN3, the floor:** "3.12 for every script now (Recommended)". A15; row F1.

### A2 — Evidence added, read or run 2026-11-29

* **A timeout under `go test -json`** (go1.27.4, a scratch module, `<scratch>/go-shared-plant/probe-timeout.txt`): a test that outlives `-timeout 2s` produces no `fail` event for the test. Its output carries `panic: test timed out after 2s`, then `running tests:` and the test's name with its time, and only the package gets a `fail` event. Stack lines read `probe_test.go:8 +0x28`, which the `file.go:N: message` failure form does not match.
* **A log line under `go test -json`** (same probe): `t.Logf("context line")` prints `probe_test.go:11: context line`, the same form as a failure (`probe_test.go:12: [R1] the assertion`), inside the failing test's output.
* **`run-on-host` runs every remote command through `bash -lc`** (`run-on-host:1146-1148`, and `:1155-1156` unqueued), with only the argument list, so the remote command sees no environment variable the caller set. `env NAME=VALUE …` in the argument list works on each host, the Windows laptop included, because each runs bash.
* **dotfiles `docs/decisions/0037-MADR-run-on-host-leaves-git-ignored-files-out-of-the-copy.md`** (untracked in dotfiles, read at its decisions D1.1 and D1.3, lines 73-75): the copy becomes `git ls-files -z --cached --others --exclude-standard` from the working directory, plus its `.git` when that directory is the top of the work tree. A `git clone --shared` holds `objects/info/alternates`, an absolute path on this Mac, so its `.git` is incomplete on another host.
* **The three existing scripts on Python 3.12.15** (this Mac's Homebrew `python3.12`, run with `-B` from this repository's root): `check_records.py --check-all` exited 0; `check_disclosure.py --self-test` exited 0, its last case `a rendered finding carries no account and no source-line text: ok`; `check_libs.py --self-test` exited 0, its last case `an undeclared govulncheck runs pinned: ok`.
* **CI conventions** (gobble-cli `.github/workflows/ci.yml:1-60` at `1a2d0e0`; the fleet's workflows): `permissions: contents: read`; one run per ref with `cancel-in-progress`; a matrix of `ubuntu-24.04`, `macos-15`, `windows-2025` with `fail-fast: false`; actions pinned by full SHA with a version comment, `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` (42 uses) and `actions/setup-go@b7ad1dad31e06c5925ef5d2fc7ad053ef454303e # v7.0.0` (34 uses); `persist-credentials: false`. No fleet workflow uses `actions/setup-python`; its `v7.1.0` tag, published 2026-10-22, resolves to commit `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0` (`gh api repos/actions/setup-python/git/ref/tags/v7.1.0`). The fleet pins actionlint at `v1.7.12`.
* **Claims checkers elsewhere:** none in acp-go-sdk2 (`tools/`, `scripts/`) or magic-cli-remote (`scripts/`, `tools/`); a search of their Python files for "claims" or "evidence index" found nothing. The SDK's `tools/claims.py` is imported by `tools/gate.py:45` and run by it on changed records holding a marker (`gate.py:129-137`), tested by `TestClaims` (`tools/test_tools.py:1179-1372`), and described at `tools/README.md:28` and `:35-44` and `AGENTS.md:222`.
* **A correction:** the SDK's `TestPlant` is `tools/test_tools.py:494-551`, with its fixture constants at `:488-492`; "`:488-530`" above is short.

### A3 — The plants file, amended (D3)

* **`setup`** (top level, optional): an argument list run once in the base clone before the baseline (A5), never through a shell. Files it leaves that git does not track are copied from the base into each plant clone, so generated or ignored files the tests need reach every plant. A `setup` that exits non-zero, or whose executable is not found, stops the run with exit 2, `setup failed: <first line>`. *(2026-11-29, Amendment B: `setup`'s outputs are committed into the base with `git add -f` instead of copied, so they reach remote plants; B4, S19c.)*
* **`edits`** (per plant, optional): a list of `{file, old | old_file, new | new_file}`, each anchor found exactly once in its file, all applied to the same clone, for one production change that needs more than one anchor. A plant gives either `file`/`old`/`new` or `edits`, never both.
* **`forbid`** (per plant, optional): a list of texts. When any appears in the run's output, the plant is a `FAIL`, whatever else holds (for example `Compilation failed`, `ModuleNotFoundError`).
* **`timeout` on a `command` plant**: seconds, default 300; the command is killed when it is exceeded. On a `packages` plant `timeout` stays `go test -timeout`'s duration.
* **`packages`**: an item that starts with `-` is refused, so a flag cannot enter the `go test` arguments.

### A4 — The scratch copy, amended (D4)

* **A `race` or `host` plant's clone is shallow and self-contained** (B1): `git clone --depth 1 file://<base>`, the plant applied there, and `setup`'s files copied in. It holds one commit and no tags. A plant whose tests read history or tags cannot run remotely, and the guide says so. *(2026-11-29, Amendment B: the URL is `Path.as_uri()` of the base, B8.)*
* **A clone that cannot be made** (the per-plant clone, the shallow clone, or the copy of `setup`'s files) is `FAIL <name> [<row>]: cannot make the plant's clone: <git's first line>`, and the run goes on (M4). The base clone failing stays exit 2 (S5).
* **Removal** uses `shutil.rmtree` with an `onexc` handler that clears the read-only bit and retries (M1); Python 3.12 provides `onexc`, and `onerror` is deprecated there. Scratch directories take the short prefix `pl-`. Files the tool writes are written with `newline=""`.

### A5 — The baseline, amended (D5)

* The baseline key is (`packages`, `dir`, `race`, `host`, `timeout`) for a Go plant and (`command`, `dir`, `timeout`) for a command plant. Plants that share a key share one baseline run.
* With `--only NAME`, only that plant's key runs a baseline.
* `setup` runs before any baseline.
* A command plant's `want` found in its key's unplanted output stops the run with exit 2, `want <text> already in the unplanted output of <command>`, because such a plant could never be judged.
* A baseline that `run-on-host` refuses (exit 75 with `"ran":false`) is reported on stderr as `baseline did not run on <host>: <why>`. Each plant of that key prints `FAIL <name> [<row>]: skipped: host unavailable`, the other plants run, and the run exits 2.

### A6 — How a plant runs, amended (D6)

* **The remote command carries its environment in its arguments** (B2): `<sys.executable> <run-on-host> --need <host> [--race] -- env GOWORK=off [CGO_ENABLED=1] go test -json [-race] -count=1 -timeout <timeout> <packages>`, with the shallow clone as the working directory. `CGO_ENABLED=1` is present when `race` is true.
* **A command's executable** is resolved with `shutil.which` before the run, so `flutter.bat` on Windows is found through `PATHEXT`. When it is not found, the plant is `FAIL …: cannot run <name>: not found`, never a traceback.
* **`run-on-host`'s results.** A `"fallback":true` result whose `ran_on` is the requested host counts, and the plant is judged as usual; any other fallback is a `FAIL`. An exit 75 with no result line, or a non-zero exit whose output holds no `go test -json` event, is `FAIL …: run-on-host exited <N>`.

### A7 — When a plant is caught, amended (D7)

* **Where `want` is searched.** With `test` a name, in the failure lines of that test and its subtests. With a list, in the failure lines of any listed test that failed. With `test` null, in every failure line of the row. For a command plant, in its whole output.
* **A timed-out test** (A2) is a failure of the test that `go test` names under `running tests:`, with the line `panic: test timed out after <d>`. It carries no tag. With `require_tags` false and that test the own test, it is the row's; with `require_tags` true it is `a failure names no row`. When no test is named, it is a package failure.
* **Log lines** (I1). Every `file.go:N: message` line in a failing test's output is read as a failure, so an untagged `t.Log` line under `require_tags` true is `a failure names no row`. The tool does not separate log lines from failures; consumers that use `require_tags` tag every line a tagged test prints, `t.Log` included. The guide states the rule.
* **`forbid`** is checked over the whole output of both runners before anything else.

### A8 — `--repo`, amended (D8)

`--repo` must be the top of its work tree: `git rev-parse --show-toplevel` run there must print the same resolved path. A subdirectory is exit 2, `--repo is not the top of its work tree: <toplevel>`.

### A9 — One claims checker for both formats (supersedes D9)

* **`scripts/check_claims.py`**, standard library, Python 3.12 or later. It is derived from go-llmprovider-sdk `tools/claims.py` at `b468122` and from gobble-cli's 0076 draft `check_claims.py` (sha256 `b07819b0618769e9`); the docstring names both and this record.
* **Command line.**

  ```text
  <python> <go-shared>/scripts/check_claims.py RECORD... [--format marker|index] [--repo NAME=DIR]... [--rev NAME=REV]...
           [--search DIR]... [--fetched DIR] [--placeholder NAME=VALUE]... [--heading TEXT] [--json] [--fixes OUT.json]
  <python> <go-shared>/scripts/check_claims.py --changed [--root DIR] [the same options]
  <python> <go-shared>/scripts/check_claims.py --plants SPEC.json [the same options]
  <python> <go-shared>/scripts/check_claims.py --self-test
  ```

* **The formats, detected per record.**
  * The SDK's **marker** format: a `<!-- claims: NAME=REV ... -->` comment alone on its line, and rows ``| E12 | claim | `path:N` | `text` |``, or `name:path:N` for another repository; the text must be on line N at the marker's revision (`--rev` overrides one name).
  * gobble's **index** format: the six-column table `| Id | Claim | Location | Anchor | Revision | Mark |` under the heading `Evidence index` (`--heading`). A row's Revision is a git revision, a working tree or a fetched page's SHA-256, or its Mark is `run`.
  * A record holding both is exit 2 unless `--format` says which. A record named on the command line holding neither is `FAIL <record>: no evidence rows`. *(2026-11-29, Amendment B: the index format is detected by its six-column header row, not by the heading, since the SDK's marker records also carry an "Evidence index" heading; B5, C3b.)*
* **Repositories, the same for both formats.** `--repo NAME=DIR` first. Then `self` is the top of the work tree that holds the record. Then a directory `NAME` with a `.git` under each `--search` directory, by default the parent of the record's top-level and that parent's parent. Files at a revision are read with `git show REV:PATH`, never from the working tree, except a `working tree` row.
* **`run` rows** run only `git` or `python3` (`python3` becomes `sys.executable`), from `shlex.split` of the cell after `--placeholder` substitution, never through a shell. The working directory is the record's top-level, with a 120-second timeout. The anchors are `exit=N`, `(empty)`, `^prefix` and plain text, as in gobble's draft.
* **Modes.**
  * `--changed` checks the records under `docs/decisions/` and `docs/reports/` that `git status --porcelain --untracked-files=all` lists in `--root` (default `.`). It passes over a record holding neither format, with a line saying so, unless `--rev` is given (the SDK's 0095-MADR FU20).
  * `--json` prints one object: `ok`, `fixes`, and per record `record`, `format`, `error`, `passed`, `total` and `rows`.
  * `--fixes OUT.json` writes `{file, old, new}` for each failing single-line row whose text or anchor is on exactly one other line at the same revision.
  * `--plants SPEC.json` takes `{record, plants: [{name, old | old_file, new | new_file}]}`. The record must pass unplanted, else exit 2. Each plant is applied to a temporary copy, checked as if it stood at the record's path (its `self` and search directories), and must make the check fail. A plant not caught, or whose anchor is not found exactly once, is a `FAIL` line and exit 1. The record is never changed.
* **Output and exits, as `plant.py`'s.** The first line is `check_claims.py: go-shared <rev>`. Each failing row prints `FAIL <record>: <id> (line N): <why>` and the check goes on; each record ends with `claims: <record>: P of T pass`. Exit 0 when every row of every checked record passes, and with `--plants` when the record passes and every plant is caught. Exit 1 on a failing, missing, malformed or duplicate row, a named record with no rows, or a plant not caught or not matching. Exit 2 on a usage error, an unreadable record, two formats without `--format`, a `--plants` record that fails unplanted, an interpreter older than 3.12, or a self-test without `git`.
* **`--self-test`** builds a fixture repository, a fetched copy and one record in each format, runs one case per C row, and runs `SELF_PLANTS` under A10's rule. It needs `git`, and runs offline.
* The two scripts share no module: each stands alone, as `check_libs.py` and `check_disclosure.py` do. The interpreter check and the revision line are a few lines repeated in each.

### A10 — Each self-test case has its own plant (I6; amends D10)

Every row's case has its own `SELF_PLANTS` entry. A self-plant passes when its own case reports a problem and every other case still holds; a plant that breaks a second case is replaced by another plant for the same row, and the swap is recorded in the PLAN.

To keep the full matrix fast, `plant.py`'s self-test runs `go test` through one seam that caches results by (the planted tree's content digest, the argument list, the environment the tool sets). A mutant that changes what is applied or what is run therefore runs for real, and the rest reuse the clean run's results. Its target is under five minutes on this Mac. A slower run is a stop, not a reason to sample. *(2026-11-29, Amendment B: the five-minute target is superseded by the budget measured in P1a, B2, rows T1 and T2.)*

### A11 — go-shared's own CI (DN2)

* **`.github/workflows/selftest.yml`**, this repository's first workflow, runs on every push and every pull request. It has no paths filter, because every file here is either a tool or a record that the records check reads.
* `permissions: contents: read`; `concurrency` one run per ref with `cancel-in-progress`.
* One job with a matrix of `ubuntu-24.04`, `macos-15` and `windows-2025`, `fail-fast: false`. Steps:
  * `actions/checkout@3d3c42e5aac5ba805825da76410c181273ba90b1 # v7.0.1` with `persist-credentials: false`;
  * `actions/setup-python@6d4fd22b20465ccc0f7354476588e8df7c9ca0e0 # v7.1.0` with `python-version: "3.12"`, the floor;
  * `actions/setup-go@b7ad1dad31e06c5925ef5d2fc7ad053ef454303e # v7.0.0` with `go-version: "1.27.4"`;
  * then `python scripts/plant.py --self-test`, `python scripts/check_claims.py --self-test`, `python scripts/check_disclosure.py --self-test`, `python scripts/check_libs.py --self-test` and `python scripts/check_records.py --check-all`, each its own step.
* Consumers run none of these: no consumer `check-plant` or claims self-test target, and no go-shared fetch in a consumer's CI for them.
* `docs/architecture.md`'s "No CI workflow" becomes the workflow's description.

### A12 — Rows added and amended

Each row's test is a self-test case of the same id unless it says otherwise. Each plant is that row's own `SELF_PLANTS` entry (A10); W and F rows name theirs.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S3b | a `packages` item starts with `-` | exit 2, names the plant and the item | case S3b | the check removed |
| S5b | `--repo` is a subdirectory of a work tree | exit 2, `--repo is not the top of its work tree: <toplevel>` | case S5b | the check removed |
| S6b | `run-on-host` refuses a baseline (`"ran":false`) | stderr `baseline did not run on <host>: <why>`; that key's plants `FAIL … skipped: host unavailable`; others run; exit 2 | case S6b, with the stub | a refused baseline treated as passing |
| S6c | two plants share a baseline key, a third differs; `--only` names the third | one baseline per key; with `--only`, only the third's key runs | case S6c, counting runs through the seam | a baseline run per plant |
| S15b | the plant breaks the build of another package in a multi-package run while the own test fails | `FAIL …: package <pkg> failed outside any test` | case S15b | other packages' failures dropped |
| S16b | `require_tags` true; the own test logs an untagged `t.Logf` line, then a tagged `Errorf` (I1) | `FAIL …: a failure names no row: <test>: <log line>` | case S16b | the log line skipped |
| S16c | the own test outlives `timeout` | the test named under `running tests:` fails with `panic: test timed out after <d>`; `CAUGHT` with `require_tags` false | case S16c, a 2 s timeout | the `running tests:` reader removed, so it is a package failure |
| S17b | `want` with `test` null, and with a list of two tests of which the second fails | found in the row's failure lines; found in the second test's lines | case S17b | `want` searched in the first named test only |
| S19b | `setup` writes an ignored file a test needs; `setup` exits non-zero | the file reaches each plant clone and the baseline passes; a failing `setup` exits 2, `setup failed: …` | case S19b | `setup` ignored |
| S26b | a command plant's executable is not found | `FAIL …: cannot run <name>: not found`, no traceback | case S26b | `shutil.which` skipped, so `OSError` escapes |
| S27b | a command plant's `want` is in its unplanted output | exit 2, `want <text> already in the unplanted output of <command>` | case S27b | the check removed |
| S27c | the output holds a `forbid` text, the plant otherwise caught | `FAIL …: forbidden text <text> in the output` | case S27c | `forbid` ignored |
| S27d | a command plant outlives its `timeout` | `FAIL …: timed out after <N> s`; the process is killed | case S27d, a 2 s timeout | the timeout not passed |
| S31 (amended, B2) | a `race` plant with `--run-on-host` | the stub's argument list holds `--need linux --race -- env GOWORK=off CGO_ENABLED=1 go test -json -race`; its working directory is the plant's shallow clone | case S31 asserts the argument list, not the stub's environment | the two words passed only through `env=` |
| S31b | a remote plant's clone, shipped as dotfiles 0037 ships it | the stub copies `git ls-files -co --exclude-standard` plus `.git` to a new directory, drops `objects/info/alternates` (its path does not exist on a target), and runs there; a fixture test calling `git rev-parse HEAD` passes | case S31b | the shallow step dropped (a `--shared` clone shipped) |
| S31c | a remote plant's clone, the base holding two commits and a tag | the shipped copy has one commit and no tag; the guide says remote plants cannot read history | case S31c: a fixture test asserting `git rev-list --count HEAD` is `1` and `git tag` is empty | the clone made without `--depth 1` |
| S32b | `run-on-host` exits 75 with no result line, or non-zero with no JSON event | `FAIL …: run-on-host exited <N>` | case S32b, the stub in each mode | either treated as a test failure |
| S32c | `"fallback":true` with `ran_on` equal to the requested host, and with another host | the first is judged as usual; the second is `FAIL …: fell back to <ran_on>; does not count` | case S32c | every fallback rejected |
| S34 | a plant with `edits`: two anchors, each once; one anchor missing; `edits` beside `file` | both applied, judged once; `FAIL …: edit 2: anchor found 0 times`; exit 2 refused | case S34 | only the first edit applied |
| S35 | a plant clone cannot be made | `FAIL …: cannot make the plant's clone: <first line>`; the next plant runs | case S35, a seam that fails the clone | the catch removed |
| S36 | a clone holding a read-only directory is removed | the clone is gone after the plant | case S36 | the `onexc` handler removed (caught on POSIX, where a read-only directory blocks removal; on Windows the case passes either way, said so) |
| C1 | interpreter older than 3.12 | exit 2 | case C1 | the comparison against `(3, 1)` |
| C2 | a record path that is not a file, or unreadable | exit 2, names it | case C2 | the check removed |
| C3 | a record holding both formats; the same with `--format` | exit 2 naming both; with `--format` that format is checked | case C3 | the first format found taken silently |
| C4 | a named record holding neither format | `FAIL <record>: no evidence rows`; exit 1 | case C4 | the no-rows check removed |
| C5 | a marker row whose text is on its line at the marker's revision | passes; counted in the summary | case C5 | the row's revision taken from the working tree |
| C6 | a marker row whose text moved | `FAIL …: line N is '…'; text found at [M]`; exit 1 | case C6 | the text compared with the whole file, not line N |
| C7 | a marker row naming a repository with no checkout, or a name with no revision | `FAIL …: no checkout of <name>` / `no revision for <name>`; exit 1 | case C7 | a missing repository counted as a pass |
| C8 | a malformed marker item, or a location that is not `path:N` | `FAIL …`; exit 1 | case C8 | the shape check removed |
| C9 | an index row at a git revision: anchor on a line of the range; anchor absent; range past the end | pass; `FAIL …: anchor not on line …`; `FAIL …: line <N> past the end` | case C9 | the range check removed |
| C10 | an index `working tree` row | read from the working tree; pass and fail as C9 | case C10 | read at `HEAD` instead |
| C11 | an index fetched row: digest differs; no `--fetched`; the copy missing | each `FAIL` with its reason | case C11 | the digest not compared |
| C12 | a `run` row: each anchor kind; a command other than `git` or `python3`; a `;` in the cell | each decided as A9; `FAIL …: command not allowed`; the `;` is an argument, not a shell separator | case C12 | the allowed-command check removed |
| C13 | an index row not six cells; a duplicate id | `FAIL …: malformed row`; `FAIL …: duplicate id` | case C13 | the duplicate check removed |
| C14 | a record with two false rows | two `FAIL` lines, the check goes on, exit 1 | case C14 | the loop stops at the first failure |
| C15 | `--rev NAME=REV` over a marker | the row is read at `REV` | case C15 | `--rev` ignored |
| C16 | `--changed`: a changed record, an untracked record, a changed record with neither format; then with `--rev` | the first two checked, the third passed over with a line; with `--rev`, all three checked | case C16 | untracked records skipped |
| C17 | `--fixes`: a failing row found on one other line; one found on two | one entry written; none for the second | case C17 | entries written for rows found twice |
| C18 | `--json` | one object with `ok`, `fixes` and per-record `format` and `rows` | case C18 | `format` missing from the object |
| C19 | `--plants`: the record fails unplanted; a caught plant; an uncaught plant; an anchor found twice | exit 2; `caught`; `FAIL`, exit 1; `FAIL`, exit 1; the record's bytes unchanged | case C19 | the unplanted check skipped |
| C20 | the first output line | `check_claims.py: go-shared <rev>`, or `unversioned` | case C20 | the line not printed |
| C21 | `--self-test` without `git` on `PATH` | exit 2 | a subprocess inside the self-test | the `which` check removed |
| W1 | a push or pull request | three jobs, one per operating system, each running the five commands on Python 3.12 and Go 1.27.4; any non-zero exit fails its job | the first workflow run after the owner pushes P4, read with `gh run view` | ~~open: see the hand-back's question on how CI is first seen failing~~ *(2026-11-29: ruled; the throwaway `ci-plant` branch, A16)* |
| W2 | the workflow file | actionlint `v1.7.12` exits 0 | `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/selftest.yml` | a scratch copy with `runs-onn`: exit 1 |
| W3 | every `uses:` in the workflow | pinned to a 40-hex SHA with a `# v` comment; `permissions: contents: read`; `persist-credentials: false` on the checkout | a scratch Python check of the workflow text, printing a `FAIL` line per breach | a scratch copy with `actions/checkout@v7`: one `FAIL` line |
| F1 | every script here on Python 3.12 | `AGENTS.md` names 3.12 as the floor for every script; the three existing scripts pass on it | A2's run on 3.12.15, and W1 on three operating systems | none of its own: W1's jobs run the self-tests on 3.12; said so |

W1's plant is the one case this amendment leaves open; it is put to the owner with three options. *(2026-11-29: ruled the same day; A16. No case is open.)*

*(2026-11-29, Amendment B: S31b and S31c are merged into one row, S31b, tested with `git cat-file -p HEAD^{tree}`; W3 gains `timeout-minutes`; rows S16d, S19c, C3b, C7b, C17b, C19b, T1, T2 and W4 are added; B7.)*

### A13 — Phases, superseding the P column

Each phase is small enough for two review passes: *(2026-11-29, Amendment B: superseded by B9's phases, which add P2c and move rows.)*

* **P1a** — S1 to S6, S3b, S5b, S6c, S18 to S21, S19b, S24, S35, S36: the spec, the clones, `setup`, the baseline, the revision line.
* **P1b** — S7 to S17, S15b, S16b, S16c, S17b, S22, S23, S25, S34: the judgement and the output.
* **P2a** — S26 to S29, S26b, S27b, S27c, S27d: the command runner, `dir`, `forbid`, timeouts.
* **P2b** — S30 to S33, S6b, S31 as amended, S31b, S31c, S32b, S32c: hosts through `run-on-host`, the shallow clone, the guide.
* **P3a** — C1 to C4, C9 to C14, C20, C21: the claims checker's frame and the index format.
* **P3b** — C5 to C8, C15 to C19: the marker format, `--rev`, `--changed`, `--fixes`, `--json`, `--plants`.
* **P4** — W1 to W3, F1: the workflow and the floor.

### A14 — What each consumer changes, amended

**gobble-cli, 0076:**

* Items 1, 2, 3, 5, 6 and 8 stand.
* Item 3 adds: under `require_tags`, every line a `_0076` test prints, `t.Log` included, begins with its row tag (I1); rule "Row tags" is amended to say so.
* Item 4 becomes: no `check-plant` target and no claims self-test target (DN2); `check-claims RECORD=…` runs `python3 "$(GO_SHARED)/scripts/check_claims.py" "$(RECORD)" --placeholder '<gobble>=.' $(CLAIMS_ARGS)`.
* Item 7 becomes: strike `scripts/check_claims.py` from P1 "Files". g10 and "Re-ground first" run go-shared's checker; the "(tool)" Tests row and evidence row E38 point at go-shared's C cases and its self-test line. Claims checks wait for go-shared P3a (the index format).
* Plants wait for P1b; `command` plants for P2a; `race` plants for P2b.

**magic-cli-remote, 0251:**

* Items 1 to 5 stand, with the phases named precisely: Go plants need P1b, the Dart and Python `command` rows P2a, `race` rows P2b.
* It has no claims checker, so it retires nothing. If its records adopt an evidence index, it uses go-shared's.

**go-llmprovider-sdk, its next record:**

* Plant item 1's range is `tools/test_tools.py:488-551`.
* Claims: retire `tools/claims.py`, `TestClaims` (`tools/test_tools.py:1179-1372`), its row at `tools/README.md:28` and the line at `AGENTS.md:222`. The rules at `tools/README.md:35-44` stay, as the SDK's rules for its records, and point at go-shared's checker.
* `tools/gate.py:45` and `:129-137` run `python3 "$GO_SHARED/scripts/check_claims.py" --changed --root <src>` instead of importing `claims.MARKER`; the stub at `tools/test_tools.py:454` follows.
* Differences to carry: a `--plants` record that fails unplanted is exit 2, where it was 1; a plant whose anchor does not match once is exit 1, where it was 2; `--fixes` keeps `{file, old, new}`.

**acp-go-sdk2, its next record:**

* Item 2's multi-edit sentence becomes: a plant with several edits keeps them as D3's `edits` list (A3), not split.
* `want` is now matched against the own test's failure lines (A7), not the whole output; a `want` that matched a log line or the package's `FAIL` line must name text from the own test's failure lines.
* It has no claims checker, so it retires nothing.

### A15 — The Python floor (DN3)

`AGENTS.md` states that every script here is standard-library Python, floor 3.12. The three existing scripts were run on 3.12.15 (A2) and passed. W1 runs all five on 3.12 on three operating systems. 0002-MADR and 0003-MADR are not edited; this record states the floor for their scripts.

### Consequences of Amendment A

* Good, because every self-test plant now proves its own case and only it, which is the program rule applied to the tool.
* Good, because remote plants carry a complete `.git` and their environment explicitly, so a `-race` plant on the Linux machine reads the same tree as a local one.
* Good, because one claims checker reads both repositories' records, so a fix to evidence checking lands once.
* Bad, because the record now builds two tools and a workflow in seven phases, and gobble's claims checks wait for P3a.
* Bad, because a remote plant cannot read git history or tags (B1); such a plant runs locally or not at all.
* Bad, because the self-test's run cache is a seam in the tool itself, and a mistake in its key would hide a mutant's effect. The self-plants of S7, S19, S20 and S31 change what is applied or run, so under a wrong key they would go unreported, which the self-test prints as a `FAIL self-plant` line.

### A16 — W1's plant, ruled (2026-11-29)

The owner's ruling (AskUserQuestion, 2026-11-29), exact: **"you have permissions by my explicit approval to do option 1 yourself"**. Option 1 was the throwaway `ci-plant` branch, with one break in a self-test copy, three red jobs seen, and the branch deleted.

* **Who and when.** The coordinator, not the builder, runs it during P4's build, after the owner has pushed `main` with P3b. The branch then holds exactly one commit beyond `main`: P4's files plus the break.
* **The only push this record authorises** is that branch and its deletion. `main`, and every other push, stay the owner's.
* **The branch:** `ci-plant` on `maccavelli/go-shared`, made in a scratch clone, never in this checkout.
* **The one planted break:** P1b's G-cp change in `scripts/plant.py`, so that S11's check accepts another row's tag.
* **The expected red.** The workflow's one job is named `selftest`. Three jobs fail: `selftest (ubuntu-24.04)`, `selftest (macos-15)` and `selftest (windows-2025)`. Each fails at the step `python scripts/plant.py --self-test`, with `FAIL case S11` in its log. A job that passes, or that fails at another step, is a stop.
* **The deletion:** `git push https://github.com/maccavelli/go-shared.git --delete ci-plant`, confirmed by `gh api repos/maccavelli/go-shared/branches/ci-plant` returning 404. The PLAN's P4 step 8 holds the commands.

Row W1's plant is decided, and no case in this record is open.

## Amendment B — 2026-11-29: record pass 3

The delta check of Amendment A returned NOT YET, with nothing blocking. The owner approved record pass 3 ("Approve pass 3, then bring me the plan (Recommended)") and ruled on the self-test's running time. This amendment records that ruling and the delta check's fixes. Where it contradicts Amendment A or the text above, it governs.

### B1 — The owner's ruling, exact (AskUserQuestion, 2026-11-29)

**"Keep the full matrix; measure it in P1a, budget from that (Recommended)"**. Option text: "Run it as designed, measure in the first phase, set the time budget from the measurement, and add CI time limits."

### B2 — The time budget (supersedes A10's five-minute target)

Each script's self-test keeps A10's full matrix, every case run against every self-plant. Its time budget is measured, not assumed.

* **In P1a, for `plant.py`**, the self-test runs three times on each host: this Mac, the Linux machine (`run-on-host --need linux`) and the Windows laptop (`run-on-host --need windows`). Each run records its wall time `W` and its count of case runs `R`, the cases times (one clean pass plus one per self-plant).
* The per-run cost on a host is `c = W / R`, taking the slowest of the three runs. The budget is `B = 2 × c_max × R_final` seconds, where `c_max` is the slowest host's cost and `R_final = 53 × 54`: 53 cases, each run clean and under 53 self-plants.
* `B` is recorded in the PLAN's execution record and stated in row T1.
* **In P3a, for `check_claims.py`**, the same procedure gives `B_claims`, with `R_final = 25 × 26` (row T2).
* **Every later phase re-measures** on this Mac (and in P2b and P4 on all three hosts). A run above its budget is a stop; the owner sets a new budget. Sampling the matrix is not an option.
* **CI time limits.** Each self-test step in the workflow gets `timeout-minutes: ceil(B / 60)` for its script (`plant.py`: `B`; `check_claims.py`: `B_claims`; each of the three older scripts: 5). The job gets `timeout-minutes` equal to the sum of its steps' limits plus 10. W3's check asserts that every step has its limit and that the limits are those numbers. The two new scripts' steps also pass `--budget B` and `--budget B_claims` (T1, T2), so a slow run fails with its time named rather than at the step's limit.

### B3 — The remote clone's test (S31b and S31c merged)

`git rev-parse HEAD` reads only refs, so it passes in a `--shared` clone whose `objects/info/alternates` was dropped. The case now reads objects. In the stub's shipped copy, the fixture test runs:

* `git cat-file -p HEAD^{tree}`, which must exit 0;
* `git rev-list --count HEAD`, which must print `1`;
* `git tag`, which must print nothing.

S31b and S31c become one row, S31b, with one plant: the shallow step dropped, so a `--shared` clone is shipped. Under that plant the object read fails and the history count exceeds 1, both in this one case. S31c is struck.

### B4 — `setup` outputs reach remote plants

dotfiles 0037 ships tracked files and untracked files git does not ignore, so an ignored file that `setup` writes would not reach the target. After `setup`, the base commits every file `setup` created or changed with `git add -f`, then `git commit-tree`, so the outputs are tracked in the base. Each clone of it, local, shallow or shipped, then holds them. This supersedes A3's copy of `setup`'s files into each clone. A file that was ignored in the consumer's tree before `setup` ran is still not copied (S19).

### B5 — Claims-format detection (amends A9)

The SDK's marker records carry an "Evidence index" heading over their own four-column table: `docs/decisions/0080-MADR-verify-a-kilo-credential-through-its-profile.md:156-160` at `b468122`, whose header row is `| Id | Claim | Location | Text |`. Detection therefore reads the tables, not the heading:

* the **index** format is a table whose header row is exactly `| Id | Claim | Location | Anchor | Revision | Mark |`, under any heading;
* the **marker** format is a `<!-- claims: … -->` line;
* `--heading` remains, only to choose among several six-column tables;
* both together are exit 2 without `--format`.

### B6 — Repository resolution, stated in full (amends A9; for the guide)

Resolution runs in this order: an explicit `--repo NAME=DIR`; then `self`, the top-level of the work tree that holds the record (never this repository's own tree); then a directory `NAME` with a `.git` beside the record's top-level (its parent); then one level up (its grandparent).

The search can pick up a stale sibling checkout. The guide says so and tells the reader to pass `--repo` when a sibling may be behind. A `--plants` copy keeps the original record's `self` and search directories (C19b).

### B7 — Rows added, amended or struck

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S16d | the timeout's `running tests:` lists several tests, one of them not the own test | each listed test gets the timeout failure; the other test's is not the row's, so `FAIL …: a failure is not the row's` | case S16d, two parallel tests | only the first listed test read |
| S19c | a remote plant whose test needs a file `setup` wrote and git ignores | the file is committed into the base (B4); the stub's dotfiles-0037 copy carries it; the test passes | case S19c | the outputs not committed, so the shipped copy lacks the file |
| S31b (amended, B3) | a remote plant's clone, shipped as dotfiles 0037 ships it, the base holding two commits and a tag | in the shipped copy, `git cat-file -p HEAD^{tree}` exits 0, `git rev-list --count HEAD` is `1`, `git tag` is empty | case S31b | the shallow step dropped |
| ~~S31c~~ | merged into S31b (B3) | — | — | — |
| C3b | an SDK-shaped record: a marker, an "Evidence index" heading, a four-column table; no `--format` | read as the marker format; its rows checked; exit 0 | case C3b | detection by the heading, so the record reads as both formats and exits 2 |
| C7b | a marker record in a repository other than go-shared, checked by go-shared's script | `self` is that record's top-level; its `self` rows pass | case C7b, the script run from this repository against a fixture repository elsewhere | `self` taken from the script's own repository |
| C17b | `--fixes` for a failing index row with a `path:N-M` range whose anchor is on exactly one line outside it | the entry moves the range to start at that line, keeping its length | case C17b | the range written as a single line `path:K` |
| C19b | `--plants` on a copy in a temporary directory | the copy's `self` and search directories are the original record's; only the planted row fails | case C19b: the caught line names the planted row and no other | the copy's `self` taken from the temporary directory, so every `self` row fails |
| T1 | `plant.py --self-test`, the full matrix (A10), on each host | under `B` seconds (B2), measured in P1a and re-measured in each phase; the self-test prints `self-test: took <s> s` and, given `--budget SECONDS`, exits 1 with `FAIL self-test: took <s> s, budget <B> s` when over | P1a's three-host measurement; each later phase's run with `--budget B` | `--self-test --budget 1`: exit 1 with that `FAIL` line |
| T2 | `check_claims.py --self-test`, the full matrix | under `B_claims` seconds, with the same `--budget` flag | P3a's three-host measurement; P3b's run with `--budget B_claims` | `--self-test --budget 0.01`: exit 1 with the `FAIL` line |
| W3 (amended) | the workflow | A12's checks, plus `timeout-minutes` on every self-test step and on the job, equal to B2's numbers | the W3 scratch check | a copy with one step's `timeout-minutes` removed: one `FAIL` line |
| W4 | before the owner pushes P4 | all five self-tests (the plant tool, the claims checker and the three older scripts) exit 0 on the Linux machine and the Windows laptop through `run-on-host`, one host at a time | P4's step | none of its own: each self-test's own plants; said so |

Fixture commits in every self-test run as `git -c user.name=fixture -c user.email=fixture@invalid commit …`, because a CI runner has no git identity. The base's overlay commit already sets `GIT_AUTHOR_*` and `GIT_COMMITTER_*` for `git commit-tree`, as the SDK's `scratch_clone` does.

### B8 — URLs

The shallow clone's source is `Path(base).as_uri()`, so a Windows path becomes a valid `file:` URL.

### B9 — Phases (supersede A13)

| Phase | Rows | What it builds |
| :--- | :--- | :--- |
| P1a | S1 to S6, S3b, S5b, S6c, S18 to S21, S19b, S24, S35, S36, T1 (17 cases) | the spec, the clones, `setup`, the baseline, the revision line, the budget |
| P1b | S7 to S17, S15b, S16b, S16c, S16d, S17b, S22, S23, S25, S34 (20 cases) | the judgement and the output, and `tools/check_rows.py` (B10) |
| P2a | S26 to S29, S26b, S27b, S27c, S27d (8 cases) | the command runner, `dir`, `forbid`, timeouts |
| P2b | S30 to S33, S6b, S31, S31b, S32b, S32c, S19c (8 cases; S33 is a gate) | hosts through `run-on-host`, the shallow clone, `setup` outputs committed |
| P2c | none | the plants guide only |
| P3a | C1 to C4, C3b, C9 to C14, C20, C21, T2 (13 cases) | the claims frame and the index format, and the claims budget |
| P3b | C5 to C8, C7b, C15 to C19, C17b, C19b (12 cases) | the marker format and the modes, and the evidence-index guide |
| P4 | W1 to W4, F1 | the workflow, its time limits, the three-host run, the floor |

That is 53 `plant.py` cases and 25 `check_claims.py` cases.

### B10 — The row-coverage check becomes a committed tool

The check that every state-table row has a case and a self-plant (the PLAN's Verification) runs in four phases, so it is committed rather than kept in scratch. It is `tools/check_rows.py`, go-shared's own maintainer tool: `tools/`, not `scripts/`, because no consumer runs it.

* It reads this MADR's state tables (the original table, A12 and B7), skipping struck rows, out-of-scope rows and rows whose test is not a case.
* It reads a self-test's output and prints `FAIL <row>: no case` or `FAIL <row>: no self-plant` for each gap, then exits 1, or 0 when there is none.
* It is standard library, floor 3.12. Its own plant is a copy of the table with one row added: exit 1, one `FAIL` line.
* It is gate G-rows in P1b, P2b, P3b and P4.

### Consequences of Amendment B

* Good, because the matrix's cost is measured on the hosts that run it, and CI fails on a runaway self-test instead of waiting six hours.
* Good, because a remote plant now has the `setup` outputs and a readable object store, both proven by their cases.
* Good, because SDK records are read as SDK records without `--format`.
* Bad, because the budget is fixed from 17 cases' cost, extrapolated to 53; a later phase that costs more per run than P1a is a stop for the owner.

## Amendment C — 2026-11-29: P1a's measurement and its two deviations

P1a's first measurement put the full self-plant matrix at about 95 to 102 s on this Mac and 293 s on the Windows laptop. Extrapolated by B2, that is about 91 minutes on Windows. The same pass found two deviations, recorded in the PLAN. The owner ruled on all three. Where this amendment contradicts Amendments A and B, it governs.

### C1 — The owner's rulings, exact (AskUserQuestion, 2026-11-29)

* **The self-test's time:** "Full matrix in CI only; own case plus neighbours locally (Recommended)". Option text: "Each plant runs its own case and its declared neighbours locally (fast); CI runs the full matrix on three OSes with the measured budget." This amends B1, which the owner ruled before the measurement existed.
* **Deviation 1, S36 on Windows:** "A Windows-only input: a file held open (Recommended)".
* **Deviation 2, the Linux host:** "Wherever 'Linux' lands, host recorded (Recommended)".

### C2 — Own case and declared neighbours locally; the full matrix in CI (amends A10, B1, B2)

* **Neighbours.** Every `SELF_PLANTS` entry declares its neighbours: the cases that run the code its change touches, for example S6c's `["S6", "S20"]`, the other baseline and per-plant cases. The list is explicit, possibly empty, and names only existing cases. An unknown name is a `FAIL self-plant` line.
* **`--self-test`** (local, the pre-add gate). It runs every case clean. Then it runs each self-plant against its own case and its declared neighbours. A plant passes when its own case reports a problem and each neighbour holds.
* **`--self-test --full`** (CI). It runs each self-plant against every case, under A10's rule. A plant that fails any other case is a `FAIL`. When a failing case is not in its declared list, the line names it as an undeclared neighbour.
* **Completeness.** The local run trusts the declared lists; CI's full matrix, on three operating systems, is what checks them. A plant that fails an undeclared case in CI fails the workflow until its list or its change is corrected under a dated PLAN entry.
* **The budget.** B2's budget applies to `--full`. The local mode prints its time and takes `--budget` only when given. CI's steps run `--self-test --full --budget <B>`, with `timeout-minutes` from B, as B2 states.
* B2's `R_final` becomes `54 × 55`: 54 `plant.py` cases with S36b (C3), each run clean and under 54 self-plants.

### C3 — S36 on Windows: a file held open (amends A4's removal and row S36)

On Windows a read-only directory does not block deleting its files, so S36's plant (the parent-directory `chmod` dropped) cannot fail there. A file another process holds open does block deletion on Windows, and that is a real case for the tool: a test binary or a scanner can hold a file in a clone briefly. So:

* the removal handler retries up to 25 times, 0.2 s apart (about 5 s), after making the entry and its directory writable;
* S36's case runs on every system, but its self-plant runs only on POSIX, where a read-only directory blocks removal;
* S36b's case and self-plant run only on Windows, where a held file blocks removal;
* elsewhere each prints `skip … : <family> only`, and the skip is not counted as a check.

Each check is therefore real on the systems where its condition exists.

### C4 — T1's Linux figure (amends T1 and B2)

The Linux figure comes from whichever host `run-on-host --need linux` lands on, named in the execution record: the Linux machine or a WSL distro of the Windows laptop. CI's `ubuntu-24.04` run is the binding Linux figure. P4 re-derives the Linux job's limit from CI's own measured run, and a CI run over its limit is a stop.

### C5 — Rows added and amended

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S36 (amended) | a clone holding a read-only directory is removed | the clone is gone | case S36, on every system | the parent-directory `chmod` dropped; run on POSIX only (C3) |
| S36b | Windows: a file in the tree is held open for 0.6 s while it is removed | `remove_tree` retries until the file is released; the tree is gone; no error | case S36b, Windows only | `REMOVE_TRIES` set to 1, so the held file stops removal; Windows only |
| T1 (amended) | `plant.py --self-test --full` on each host | under `B` seconds, `B = 2 × c_max × 54 × 55`; the Linux figure from wherever `--need linux` lands, host named; CI's Ubuntu run binding | P1a's runs on three hosts; P4's first CI run | `--self-test --full --budget 1`: exit 1 with `FAIL self-test: took …` |
| T3 | under `--full`, a self-plant fails a case outside its declared neighbours | `FAIL self-plant <row>: also fails <cases>; undeclared neighbour(s) <cases>`; exit 1. The same plant under the local mode, with no neighbours declared, is `ok`. | a scratch copy whose S3 entry declares no neighbours and whose change refuses every plants file, run in both modes | a scratch copy of that copy whose `judge_plant` ignores other failing cases: its `--full` run exits 0 |
| W3 (amended) | the workflow's `plant.py` step | runs `--self-test --full --budget <B>`, with `timeout-minutes` from B | the W3 check | a copy without `--full`: one `FAIL` line |

Phase P1a now holds 18 cases (S36b added); B9's total becomes 54 `plant.py` cases.

## Amendment D — 2026-11-29: P1a review findings pulled into P1a (pass 2)

The code review of P1a pass 1 returned PASS WITH NOTES, with no blocker. The owner pulled every finding outside the record's rows into P1a. This amendment records the rulings as rows before any code. Where it contradicts the text above, it governs.

### D1 — The owner's rulings, exact (AskUserQuestion, 2026-11-29)

* **"All three into P1a now (Recommended)".** Option text: "New rows with tests and plants in pass 2; (a) and (b) break the record's own 'no traceback' and 'never the live tree' rules, and (c) blocks P4." (a) is review finding I1, tracebacks: rows S37, S38, S39. (b) is I2, writes through symlinks: row S40. (c) is I3, line endings: row S41.
* **"Both into P1a pass 2 (Recommended)".** Option text: "Each a few lines, with a test; same pass as the others, no extra pass." The two findings are M-a, the parent `chmod` at the tree's root (row S42), and M-b, a force-added ignored file dropped from the base (row S43).
* **"Time limit with a flag, default 600 s (Recommended)".** Option text: "A row: setup past the limit is killed and reported as a FAIL line, exit 1; `--setup-timeout` overrides." Row S44.

### D2 — Decisions the rows need

* **Removal (S37, S38, S42).** `remove_tree` is given the tree's root.
  * The handler skips the parent `chmod` when the failing path is the root, since that parent is the system's temporary directory or the consumer's.
  * It retries only `os.unlink` and `os.rmdir`. Any other function rmtree reports (`os.open`, `os.scandir`, `os.lstat`) is re-raised as the original `OSError`.
  * Waiting retries (C3's 25 × 0.2 s) run on Windows only, where a sharing violation can pass; on POSIX one retry follows the `chmod`.
  * A plant clone that cannot be removed is a `FAIL` line, and the run goes on. A base that cannot be removed is a stderr line and exit 2.
* **Git cannot be run (S39).** `FileNotFoundError` and every other `OSError` from git in `resolve_repo` and `build_base` become a `ToolError`, `cannot run git: …`, exit 2. `ls-files -z` output is decoded with `os.fsdecode`, so a name that is not UTF-8 round-trips instead of raising `UnicodeDecodeError`.
* **Symlinks (S40).** Before reading or writing, each edit's target and the plant's `dir` are resolved. One whose resolved path is not inside the clone's resolved root is refused, and nothing is written. On Windows, git checks a symlink out as a plain file unless symlinks are enabled, so the row's case and plant run on POSIX only.
* **Line endings (S41).**
  * The base stages with `git -c core.autocrlf=input`, so a CRLF working-tree copy is stored as LF, as committed text is in the fleet.
  * Every plant clone is made with `git -c core.autocrlf=false clone`, so its working tree is the committed bytes.
  * A command-line `-c` overrides both the configuration files and `GIT_CONFIG_COUNT`. The case forces `core.autocrlf=true` through `GIT_CONFIG_COUNT`, so it is red on the old code on any system, whatever the host's own configuration.
  * A file with an `eol=crlf` attribute is still checked out with CRLF; that is the attribute's purpose, and it is out of scope.
* **Force-added ignored files (S43).** After `git add -A`, the base runs `git add -f --` over the `--cached` paths that exist in the working tree, so a file staged with `git add -f` and matching `.gitignore` is kept.
* **The setup limit (S44).**
  * `--setup-timeout SECONDS`, default 600.
  * `setup` starts in its own process group (POSIX `start_new_session`, Windows `CREATE_NEW_PROCESS_GROUP`), with its output written to a file, not a pipe.
  * Past the limit, the whole group is killed: `os.killpg` on POSIX, `taskkill /T /F` on Windows. Then the run prints `FAIL setup: timed out after <N> s` and exits 1, and no plant runs.
  * A `setup` that exits non-zero stays exit 2 (S19b).
* **Flags that belong to `--self-test` (S45).** `--full` or `--budget` without `--self-test` is a usage error, exit 2 (D8).
* **The check count.** `--budget` stays one counted check. Amendment B's gate text "N = cases + self-plants" is the one that changes: G-st's N is cases plus self-plants, plus 1 when `--budget` is given. The PLAN's deviation entry records this.

### D3 — Rows

Each row's test is a self-test case of the same id, red on pass 1's code. Each has its own self-plant, caught on a copy, never in the tree.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S37 | removing a plant clone fails; removing the base fails | `FAIL <name> [<row>]: cannot remove <path>: <first line>`, and the next plant runs; for the base, stderr `plant.py: cannot remove the base …` and exit 2; no traceback | case S37: `remove_tree` made to raise for every path | the catch around a plant clone's removal removed |
| S38 | POSIX: a mode-000 directory inside a tree being removed | the `os.open` or `os.scandir` failure is re-raised as `OSError`, never retried, and never a `TypeError` | case S38 | every function retried, as pass 1 did |
| S39 | `git` is not on `PATH` | exit 2, stderr `cannot run git: …`, no traceback | case S39: `PATH` emptied for the run | the `OSError` catch in `resolve_repo` removed |
| S40 | POSIX: an edit's target, or `dir`, resolves outside the clone through a symlink | `FAIL …: <path> resolves outside the clone`; the file outside is unchanged | case S40: ~~an untracked symlink to a file outside the repository~~ *(2026-11-29, Amendment E: a staged symlink to a file outside the repository, and a staged symlink to a directory outside it)* | the containment check removed |
| S41 | git forced to `core.autocrlf=true`; a plant whose anchor holds a newline | the anchor is found exactly once, and the plant runs | case S41: `GIT_CONFIG_COUNT` for the run; the S19 anchor `// uncommitted marker\n` | `-c core.autocrlf=false` dropped from the plant clone |
| S42 | POSIX: the tree's root cannot be removed because its parent is not writable | the parent's mode is unchanged, and `remove_tree` raises `OSError` | case S42: a parent of mode 0555 | the root check removed, so the parent is `chmod`ed |
| S43 | a file that matches `.gitignore`, staged with `git add -f`, not committed | it is in the base and every clone; the baseline that needs it passes | case S43: `gen/data.txt` force-added, the `./gen` plant run | the force-add of the cached paths removed |
| S44 | `setup` runs past `--setup-timeout` | its process group is killed; `FAIL setup: timed out after <N> s`; exit 1; no plant runs | case S44: a 1 s limit, a `setup` whose grandchild records its process id and sleeps; the grandchild is gone afterwards | only the direct child killed |
| S45 | `--full` or `--budget` without `--self-test` | exit 2, `--full and --budget go with --self-test` | case S45 | the check removed |

Platform rows: S38, S40 and S42 run their case and self-plant on POSIX only, under C3's rule. P1a now holds 27 cases, and B9's total becomes 63 `plant.py` cases. B2's `R_final` becomes `63 × 64`.

### D4 — 2026-11-29: S41's forcing method, amended (P1a pass 2)

The owner's ruling (AskUserQuestion, 2026-11-29), exact: **"Use a temporary global config file (Recommended)"**. Option text: "S41's test sets autocrlf through `GIT_CONFIG_GLOBAL`; a wording change in the record; the case and its plant are real on every OS; then the full runs."

**Evidence.** Probes run on 2026-11-29 in temporary directories (`<scratch>/go-shared-0004-p1a/probe-crlf/`):

* On the Windows laptop, **git 2.56.0.windows.1** ignores `core.autocrlf=true` set through `GIT_CONFIG_COUNT` when a clone checks out: `git config` lists `command line: true`, yet the clone's file is `b'line one\nline two\n'`. With `GIT_CONFIG_GLOBAL` naming a file that holds `autocrlf = true`, the same clone checks out `b'line one\r\nline two\r\n'`, and `-c core.autocrlf=false` gives LF.
* On this Mac, **git 2.56.0** gives CRLF with either variable.

**The amended wording.** D2's line-ending bullet and row S41 now read:

> The case forces `core.autocrlf=true` through `GIT_CONFIG_GLOBAL`, a temporary file holding only that setting, so it is red on the old code on every system, whatever the host's own configuration.

The file replaces the host's global configuration for the case's run only, and it is removed when the case ends. This record pins those two git versions as the ones probed. A later git that changes either behaviour is a stop for the phase that meets it. D2's text and row S41 as first written are kept above; this entry governs them.

## Amendment E — 2026-11-29: P1a pass 3, the delta review's four findings

The delta review of pass 2 returned PASS, with no blocker. The owner ruled (AskUserQuestion, 2026-11-29), exact: **"Pass 3: all four (Recommended)"**. Option text: "Each a few lines with a case and a plant; the 3.12 crash and the hang are real on supported setups; delta review, then my gate. Records-only fix of a stale S40 wording goes along." Where this amendment contradicts the text above, it governs.

### E1 — Decisions

* **Paths from git (S46; the rest of I1(c)).** Every path git prints, in `resolve_repo` (`rev-parse --show-toplevel`) and in `revision()`, is read as bytes and decoded with `os.fsdecode` through one helper, `decode_git_path`. Pass 2 read them with `text=True`, the locale's strict decoding. That meant a `UnicodeDecodeError` traceback for a non-UTF-8 `--repo` on Linux, and mojibake under Windows' cp1252 for a UTF-8 path, which made `top != repo` refuse a valid `--repo`.
* **Symlink loops (S47).** `inside()` first takes `os.lstat` of the candidate, which raises `ELOOP` for a loop in an intermediate component. When the candidate is itself a symlink, it then takes `os.stat`, which raises `ELOOP` for a final-component loop; a dangling link (`FileNotFoundError`) is still judged by where it points. Any `OSError`, or the `RuntimeError` that Python 3.12's `Path.resolve()` raises on a loop, makes the candidate refused. The edit is then reported `FAIL <name> [<row>]: <file> resolves outside the clone (or through a symlink loop)`, the same line on every supported Python. The case and its plant are POSIX-only, as S40's are.
* **Killing `setup` (S48).**
  * `kill_tree` kills the process group (`os.killpg` on POSIX; on Windows `taskkill /T /F` through the `TASKKILL` constant, with its exit status checked and a time limit).
  * If that raises `OSError` (`PermissionError` and `ProcessLookupError` included), times out, or exits non-zero, it falls back to `proc.kill()`.
  * It then waits at most `KILL_WAIT` seconds (5).
  * A process still alive after that is reported `FAIL setup: timed out after <N> s and could not be killed (process <pid>)`, exit 1.
* **Flags in self-test mode (S49).** The record defines `--self-test` alone (D2), with `--full` (C2) and `--budget` (B2, T1); `--only` is not defined for it, so it is not honoured there. `--self-test` together with a plants file, `--repo`, `--only`, `--keep`, `--setup-timeout` or `--run-on-host` is a usage error, exit 2: `plant.py: --self-test takes only --full and --budget`. This mirrors S45.
* **A records-only fix.** Row S40's test column (Amendment D, D3) says "an untracked symlink to a file outside the repository". Since pass 2 the symlinks are staged (the PLAN's pass-2 deviation entry), so it now reads: "a staged symlink to a file outside the repository, and a staged symlink to a directory outside it". The row as first written is kept above.

### E2 — Rows

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S46 | a path git prints is not UTF-8 (POSIX), or holds `é` | `decode_git_path` gives `os.fsdecode`'s text: `/x/café` for `/x/caf\xc3\xa9`, and `os.fsdecode(b"/x/r\xff")` on POSIX. A real `--repo` whose name holds `é` runs, with no `not the top` refusal; where the file system allows a non-UTF-8 name, such a `--repo` gives no traceback. | case S46: the helper on both byte strings, then `main` on an `é` repository, then a non-UTF-8 repository where the file system allows one *(2026-11-29: amended by E3: the non-UTF-8 repository is a copy of the fixture, with its commits)* | the helper decodes as cp1252, the Windows bug |
| S47 | POSIX: an edit's target is a symlink loop, or lies under a looping directory | `FAIL <name> [<row>]: <file> resolves outside the clone (or through a symlink loop)` for both; no traceback | case S47: `loop -> loop` and `loopdir/x.go` with `loopdir -> loopdir`, staged. Red on pass 2's logic under Python 3.14 by the reported line (`cannot read …`); under this Mac's Python 3.12 by the traceback. | the loop catch narrowed to `FileNotFoundError` |
| S48 | `setup` times out and killing its group fails (`os.killpg` raises `PermissionError` on POSIX; `TASKKILL` names no program on Windows); and a process that will not die | the fallback `proc.kill()` ends `setup`: `FAIL setup: timed out after 1 s`, exit 1, within 15 s. `kill_tree` on a process that does not die returns false, and the run prints `… could not be killed (process <pid>)` | case S48: the kill failure simulated; `kill_tree` on a stand-in process whose `wait` always times out; `main` with `kill_tree` made to fail | the kill failure not caught |
| S49 | `--self-test` with a plants file, `--repo`, `--only`, `--keep`, `--setup-timeout` or `--run-on-host` | exit 2, `--self-test takes only --full and --budget`; no self-test starts | case S49: each flag in a subprocess, each limited to 20 s | the check removed, so a self-test starts and the subprocess times out |

S47's case and plant run on POSIX only. P1a now holds 31 cases, and B9's total becomes 67 `plant.py` cases, so B2's `R_final` becomes `67 × 68`.

### E3 — 2026-11-29: S46's test, amended (P1a pass 4)

The owner's ruling (AskUserQuestion, 2026-11-29), exact: **"Pass 4: give S46's repo real commits (Recommended)"**. Option text: "A few lines so the base builds and the crash path is still tested on Linux; rerun the full matrix on all three hosts (~25 min of runs), then delta review and my gate."

Row S46's test, in E2, as amended:

> case S46: the helper on both byte strings; then `main` on a copy of the fixture repository, with its commits, whose name holds `é`; then the same copy under a name that is not UTF-8, where the file system allows one, so that its base builds and the run reaches the plant.

It replaces "a non-UTF-8 repository where the file system allows one". That repository was empty, so its base build failed, and S5's plant reached S46 on the Linux machine (the PLAN's pass-3 record). The outcome column is unchanged. E2's text is kept as written; this entry governs it.

## Amendment F — 2026-11-30: P1a pass 5, the pass-3/4 delta review's findings

The delta review of passes 3 and 4 returned BLOCKED. The owner ruled (AskUserQuestion, 2026-11-29), exact:

* **"In-row four plus both out-of-row (Recommended)"**. Option text: "Fix S48 (check the process is really gone), prove S46 on Linux against its own defect, add a revision() case, add the record notes; fix the --repo loop crash and S49's leak. Full matrix on three hosts, delta review."
* **"S7 wins for unreadable paths (Recommended)"**. Option text: "Not-a-directory and permission errors say 'cannot read'; only loops and escapes say 'resolves outside'; a case for each."

Where this amendment contradicts the text above, it governs.

### F1 — Decisions

* **S48 is made real.** With `proc.kill()` in the fallback replaced by `pass`, S48's first part still passed, because "could not be killed" contains the checked text. The first part now also requires that "could not be killed" is absent and that the process `setup` recorded is gone, as S44 checks. S48's self-plant becomes `proc.kill()` → `pass` in the fallback; the case kills any survivor itself.
* **S46's evidence.** S46's red is shown against its own defect: a scratch copy whose `resolve_repo` reads git's output with `text=True`, the decoding helper untouched. It is run on the Linux machine (`run-on-host --need linux --race`, which keeps the run off WSL), and the host it lands on is recorded. The self-plant (the helper decoding as cp1252) is unchanged.
* **`revision()` (S50).** It decodes the top-level git prints through `decode_git_path`. The case runs a copy of the script, committed in a repository whose directory name holds `é`:
  * under `LC_ALL=en_US.ISO8859-1` with `PYTHONUTF8=0`: the locale's encoding is ISO8859-1 where the file system's is UTF-8 (this Mac), or Windows' code page is cp1252;
  * and, where the file system allows one, under a directory name that is not UTF-8 (Linux).

  It must print `plant.py: go-shared <the commit>`.
* **A looping `--repo` (S51).** `resolve_repo` resolves `--repo` and then takes `os.stat` of it, inside one `try`. `FileNotFoundError` is `--repo is not a directory`. Any other `OSError`, or the `RuntimeError` Python 3.12's `Path.resolve()` raises on a loop, is `--repo cannot be resolved (a symlink loop?): <value>`, exit 2. The line is the same on every supported Python.
* **S49's leak.** Each child `--self-test` in S49 runs with `TMPDIR`, `TEMP` and `TMP` pointing under the self-test's own root, in its own process group (session). On a timeout the whole group is killed (`os.killpg`; `taskkill /T /F`) before the case reports. A killed child therefore leaves no `pl-st-*` directory in the system's temporary directory and no orphaned process. S49's row is otherwise unchanged.
* **S7 wins for unreadable paths (S52, S53).** `inside()` refuses only a symlink loop (`ELOOP`, or 3.12's `RuntimeError`) and an escape. When a component of the path is not a directory (`ENOTDIR`), or permission is denied (`EACCES`, `EPERM`), `inside()` answers "inside". `apply` then fails to read the file and reports `cannot read <file>: <error>`, as row S7 decides. E1's S47 wording, "resolves outside the clone (or through a symlink loop)", now applies to loops and escapes only.
* **Record notes.** The superseded budget values in the PLAN (7,895 s and 132; 10,021 s and 168) gain dated notes in place. Row S46's test cell in E2 gains a note pointing to E3.

### F2 — Rows

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S48 (amended) | `setup` times out, the group kill fails, and the fallback must end it | `FAIL setup: timed out after 1 s`, without "could not be killed"; the recorded process is gone; exit 1 | case S48, part 1, with both added checks | the fallback's `proc.kill()` replaced by `pass` |
| S49 (amended) | as before | as before; a killed child leaves nothing in the system's temporary directory and no orphan process | case S49: children run with their temporary directory under the self-test's root, in their own process group | as before |
| S50 | `revision()` reads a top-level path holding `é` under an ISO8859-1 locale or cp1252, or a non-UTF-8 path (Linux) | `plant.py: go-shared <commit>` | case S50 | `revision()` back on `text=True` |
| S51 | POSIX: `--repo` is a symlink loop | exit 2, `--repo cannot be resolved (a symlink loop?)`, no traceback, on every supported Python | case S51 | `resolve_repo` back to a bare `Path(value).resolve()` (red under 3.14 by the line, under 3.12 by the traceback) |
| S52 | an edit's file has a component that is a file, not a directory | `cannot read <file>: …`, not "resolves outside" | case S52: `apply` on a clone where `calc/calc.go/x` is the target | `ENOTDIR` refused as outside (POSIX only: Windows reports a missing path instead) |
| S53 | POSIX: an edit's file lies under a directory without permission | `cannot read <file>: PermissionError` | case S53 | `EACCES` refused as outside |

The case of S52 runs everywhere; its plant runs on POSIX only, under C3's rule. S53's case and plant are POSIX-only. P1a now holds 35 cases, and B9's total becomes 71 `plant.py` cases, so B2's `R_final` becomes `71 × 72`.

### F3 — 2026-11-30: S50's test, amended (P1a pass 6)

The owner's ruling (AskUserQuestion, 2026-11-30), exact: **"Pass 6: pass the path through a file (Recommended)"**. Option text: "S50's probe reads the repo path as bytes from a file instead of `-c`, and sets the Latin-1 locale only where installed; Linux coverage kept; ~25 min of reruns on three hosts, delta review, my gate."

Row S50's test, in F2, as amended:

> case S50: a probe script at an ASCII path reads the repository's path as bytes from a file, loads the script copy committed there, gives it a correct `decode_git_path`, and prints `revision()`. The sub-check under a Latin-1 locale runs only where `locale -a` lists one; elsewhere the self-test prints `skip case S50 (Latin-1 locale): <reason>` once and runs the rest of S50. On Windows the sub-check runs under the system code page. The non-UTF-8 directory sub-check runs wherever the file system allows such a name.

*(2026-11-30, P1a pass 6: on Windows the sub-check sets `PYTHONUTF8=0`, and is skipped with a note when the system code page is UTF-8 (`scripts/plant.py:1510-1516`); the laptop's Python runs in UTF-8 mode by default.)*

It replaces the probe that embedded the path in `python -c` under a forced `LC_ALL=en_US.ISO8859-1` and `PYTHONUTF8=0`. That probe could not decode its own argument on a host without the locale (the PLAN's pass-5 record). F2's text is kept as written; this entry governs it.

## Amendment G — 2026-11-30: P1a closed; P1b's first rows

The delta review of passes 5 and 6 returned PASS WITH NOTES, with no blocker. The owner ruled (AskUserQuestion, 2026-11-30), exact: **"Gate and commit P1a; (a) and (b) into P1b (Recommended)"**. Option text: "P1a lands now (records note both as P1b's first rows); P1b already touches plant.py, so no extra pass here. Avoids a seventh P1a pass on a record that has failed six times."

The two notes become P1b's first rows. P1b builds them before its own.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S54 | case S50 on a host where every sub-check is skipped: no Latin-1 locale, no non-UTF-8 name, and a UTF-8 system code page on Windows (the empty-runs branch, `scripts/plant.py:1530-1531`) | the self-test prints `skip case S50: no live sub-check on this host` once, and S50 counts as skipped, neither passed nor failed. Its self-plant is reported skipped on that host for the same reason, so a Windows host with a UTF-8 system code page is not turned red with a misleading reason. | case S54: S50's sub-check selection run with every host probe stubbed to "absent" | the empty-runs branch returns without the note |
| S55 | POSIX, under S49's own plant: the child self-test S49 kills had started a `setup` process in a session of its own (`run_setup`, `scripts/plant.py:528-529`), which the group kill at `:1455` does not reach | no process the child started outlives S49's case on a fast POSIX host. P1b first verifies whether one does, and records the evidence. If one does, S49 also ends the processes the child recorded (for example, process ids the child writes under its `TMPDIR`), and the record names the mechanism before the code. | case S55: S49's child path with a child whose `setup` sleeps; after the case, no such process is alive | the extra cleanup removed |

S54's outcome is "skip, with a note". The other reading, "fail, with that reason", is not taken: a host's configuration is not a defect of the tool.
