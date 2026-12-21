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

~~**Amendment P (2026-12-16) is proposed, not accepted.**~~ **Amendment P (2026-12-16) is accepted, 2026-12-16.** It records the owner's ruling "Build the checker first" on gobble-cli's gate g10, and the claims checker's contract for that gate. The owner ruled its two
open decisions on 2026-12-16 (DN4, DN5; AP8), and the review's missing cases are decided rows (C35 to C40), so it holds no open row. It stays proposed until the owner accepts it: until then Amendments A to O govern, and nothing in it is built.

**Amendment Q (2026-12-16) is accepted by the owner's ruling "Pull in: P3a pass 2 (Recommended)".** It adds rows C41 to C45 to P3a, from the code review of P3a pass 1: reads kept inside their roots after resolving, repository names `.` and `..` refused, git calls bounded, and the `--placeholder` form. See Amendment Q, at the end.

~~**Amendment R (2026-12-17) is proposed, not accepted.**~~ ~~**Amendment R (2026-12-17) is accepted, 2026-12-17.**~~ ~~**Amendment R (2026-12-17) is proposed again, not accepted: its record pass 3, 2026-12-17 (AR15), a record failure, withdrew pass 2's acceptance under the owner's ruling "Pass 3: apply all five (Recommended)"; the five fixes, with the new row C88, are written in, and a delta check of the five comes before acceptance.**~~ ~~**Amendment R (2026-12-17) is proposed, not accepted: its record pass 4, 2026-12-17 (AR16), the last record pass and a record failure, applies the delta check's three plant fixes (C68, C69, C74) and four follow-ups under the owner's ruling "Fix these, my check, then accept (Recommended)". The coordinator verifies each listed item, then it is accepted, with no further reviewer delta check.**~~ **Amendment R (2026-12-17) is accepted, 2026-12-17, under the owner's ruling "Fix these, my check, then accept (Recommended)": the coordinator checked record pass 4's listed items in the rows (C68's and C69's new plants, C74's `CheckBudget` plant with P3c step 6.2's struck sentence and step 6.3, and the follow-ups in C58b, C78, C80, C84 and C86), confirmed `func CheckBudget` absent at gobble-cli `5cc4f77` and present at `938fd19`, and re-ran the record checks.** Pass 2's text follows, kept as written. It adds two modes to `scripts/check_claims.py` for gobble-cli's 0089 pair, under that pair's rulings MR11, **"In go-shared, a mode of check_claims.py"**, and MR9, **"History at 5cc4f77, new names later (Recommended)"**: a symbol mode, which checks cites pinned by Go symbol, and a Files mode, which derives a phase's Files list from `gopls references`. On its missing-case review the owner ruled, 2026-12-17: DN6 (row C75) **"Next, before P2b (Recommended)"**; DN7 (row C76) **"Required; install v0.23.0 where missing (Recommended)"**; the phase **"Split: P3c symbols, P3d Files (Recommended)"**; and the review's twelve cases **"Apply all recommended fixes (Recommended)"**. Its rows are C46 to C87, C58b, C59b, C61b and C69b, and O9 to O15; none is open. P3c builds the symbol mode and P3d the Files mode, both before P2b. See Amendment R, at the end, and its record pass 2 (AR14).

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

*(2026-11-30, Amendment I: the plants of S7, S10, S12 and S15 moved to other targets, and the cases of S15b, S16b, S16d, S22 and S34 were restored or changed within their rows; see I4.)*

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
  *(2026-12-16, Amendment P, proposed: the cell is split first and each placeholder replaced inside each argument, C27; a placeholder left unreplaced is a `FAIL`, C28; the timeout is a `FAIL` line,
  C29. The index format's Mark values, `read`, `fetched` and `run`, are C25's.)*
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
| C9 | an index row at a git revision: anchor on a line of the range; anchor absent; range past the end | pass; `FAIL …: anchor not on line …`; `FAIL …: line <N> past the end` *(2026-12-16, Amendment Q, AQ2: the line printed is C35's form, `anchor not on <path>:<range> at <name> <rev>` with C24's suffix, and case C9 checks that form)* | case C9 | the range check removed |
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
  *(2026-12-16, Amendment P, proposed: 37 cases, so `37 × 38`; `38 × 39` if DN5 makes C35 a case. Superseded the same day by AP5's Counts: DN5 ruled C35 a case and C36 to C39 are added, so 42 cases and `42 × 43`.)*
  *(2026-12-16, Amendment Q: C41 to C45 are added, so 47 cases and `47 × 48`; AQ5.)*
  ~~*(2026-12-17, Amendment R, accepted: P3c adds 31 case rows and P3d 11, so 89 cases and `89 × 90`; AR13.)*~~
  *(2026-12-17, Amendment R, proposed again by its record pass 3 (AR15): P3c adds 31 case rows and P3d 12, so 90 cases and `90 × 91`; AR13.)*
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

*(2026-11-30, Amendment H: the row column below is superseded by H1's Rows by phase; Amendments C to G added rows to P1a and P1b. The "What it builds" column stands.)*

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

*(2026-11-30, P1b: S55 verified on the Linux machine, where S44's `setup` outlived the killed child as an orphan. The mechanism is prevention: `--self-test` does not run inside S49's child (`PLANT_SELFTEST_S49_CHILD`), exit 2; see the PLAN's entry "S55 verified, and its mechanism named".)*

S54's outcome is "skip, with a note". The other reading, "fail, with that reason", is not taken: a host's configuration is not a defect of the tool.

## Amendment H — 2026-11-30: rows by phase, and the row-coverage tool's contract

The owner ruled (AskUserQuestion, 2026-11-30), exact: **"Add a 'Rows by phase' table first (Recommended)"**. Option text: "A records-only MADR amendment listing every row per phase; `check_rows.py --phase P1b` reads every row table plus that map and checks only rows up to the phase. Also corrects the stale phase ranges."

### H1 — Rows by phase

Every row id in every table of this record whose first column is `Row`: the original table, A12, B7, C5, D3, E2, F2 and G. Each is listed exactly once, under the phase that builds it. A row struck anywhere (S31c, merged into S31b by B3) is not listed.

* **Case rows** have a self-test case of the same id, and a self-plant.
* **Other rows** are checked by a gate, a measurement or a scratch run (S33, T1 to T3, W1 to W4, F1), or are out of scope (O1 to O4).

| Phase | Case rows | Other rows |
| :--- | :--- | :--- |
| P1a | S1, S2, S3, S3b, S4, S5, S5b, S6, S6c, S18, S19, S19b, S20, S21, S24, S35, S36, S36b, S37, S38, S39, S40, S41, S42, S43, S44, S45, S46, S47, S48, S49, S50, S51, S52, S53 | T1, T3 |
| P1b | S7, S8, S9, S10, S11, S12, S13, S14, S15, S15b, S16, S16b, S16c, S16d, S17, S17b, S22, S23, S25, S34, S54, S55, S56, S57, S58, S59, S60, S61, S64 | — |
| P2a | S65, S66, S67, S68, S63, S26, S26b, S27, S27b, S27c, S27d, S28, S29 | — |
| P3a | C1, C2, C3, C3b, C4, C9, C10, C11, C12, C13, C14, C20, C21, C23, C24, C25, C26, C27, C28, C29, C30, C31, C32, C33, C34, C35, C36, C37, C38, C39, C41, C42, C43, C44, C45 | T2, C22, C40 |
| P3c | C46, C47, C48, C49, C50, C51, C52, C53, C54, C55, C56, C57, C58, C59, C60, C61, C61b, C62, C63, C64, C65, C66, C67, C77, C78, C79, C80, C81, C82, C83, C84, C89, C90, C91, C92, C93, C94 | C74, C75 |
| P3d | C58b, C59b, C68, C69, C69b, C70, C71, C72, C85, C86, C87, C88 | C73, C76 |
| P2b | S6b, S19c, S30, S31, S31b, S32, S32b, S32c | S33 |
| P2c | — | — |
| P3b | C5, C6, C7, C7b, C8, C15, C16, C17, C17b, C18, C19, C19b | — |
| P4 | — | W1, W2, W3, W4, F1 |
| out of scope | — | O1, O2, O3, O4, O5, O6, O7, O8, O9, O10, O11, O12, O13, O14, O15 |

Counts: 35 + 22 + 8 + 8 = 73 `plant.py` case rows, 25 `check_claims.py` case rows, and 13 other rows, 111 in all. B2's `R_final` for `plant.py` becomes `73 × 74`; it is applied when P1b re-measures.

*(2026-11-30, Amendment I: S56 to S61 were added to P1b and O5 to the out-of-scope row. The counts above become 79 `plant.py` case rows and 14 other rows, 118 in all, and `R_final` becomes `79 × 80`; see I5 and I7. Amendment J adds S62 to P1b and S63 to P4: 81 `plant.py` case rows, 120 in all, `R_final` `81 × 82`; see J5. Amendment K merges S62 into S64, which H1 lists in its place; the counts stand; see K3. Amendment L adds S65 (FU9) as P2a's first row: 82 `plant.py` case rows, 121 in all, `R_final` `82 × 83`. Amendment M adds S66: 83 and 122, `R_final` `83 × 84`. Amendment N adds S67 and S68: 85 and 124, `R_final` `85 × 86`. Amendment O moves S63 from P4 to P2a; the counts stand.)*

*(2026-12-16, Amendment P, proposed: P3a's case rows gain C23 to C34 and its other rows C22 and C35; the out-of-scope row gains O6 to O8. That is 37 `check_claims.py` case rows and 141 rows in all;
Amendment P's AP5 has the count.)*

*(2026-12-16, Amendment P, DN4 ruled "P3a next, before P2b (Recommended)": the P3a row now stands before P2b's, so the run order is P1a, P1b, P2a, P3a, P2b, P2c, P3b, P4 and `check_rows.py --phase P3a` asks for no case of P2b. The same edit makes C35 a case (DN5) and adds C36 to C39 as P3a's cases and C40 as its other row: 42 `check_claims.py` case rows, 146 rows in all, `R_final` `42 × 43`; AP5's Counts has the arithmetic.)*

*(2026-12-16, Amendment Q, the owner's ruling "Pull in: P3a pass 2 (Recommended)": P3a's case rows gain C41 to C45: 47 `check_claims.py` case rows, 151 rows in all, `R_final` `47 × 48`; AQ5.)*

~~*(2026-12-17, Amendment R, proposed: a P3c row holds the case rows C46 to C72 and the other rows C73 to C76; the out-of-scope row gains O9 to O12. That is 74 `check_claims.py` case rows and 186 rows in all, `R_final` `74 × 75`; AR13. The P3c row stands after P3a's, the position DN6's recommended option gives it; if DN6 is ruled otherwise, the row moves with the ruling.)*~~

~~*(2026-12-17, Amendment R, accepted with its record pass 2 (AR14): the owner's rulings "Next, before P2b (Recommended)" and "Split: P3c symbols, P3d Files (Recommended)" put a P3c row and then a P3d row after P3a's and before P2b's. P3c holds 31 case rows and the other rows C74 and C75; P3d holds 11 case rows and the other rows C73 and C76; the out-of-scope row gains O9 to O15. That is 89 `check_claims.py` case rows (P3a's 35, P3c's 31, P3d's 11 and P3b's 12) and 204 rows in all, `R_final` `89 × 90`; AR13.)*~~

*(2026-12-17, Amendment R, proposed again by its record pass 3 (AR15), a record failure: the P3c and P3d rows stand after P3a's and before P2b's, as pass 2 put them. P3d gains C88, the `GOFLAGS` leg of C84 as a row of its own: P3c holds 31 case rows and the other rows C74 and C75; P3d holds 12 case rows and the other rows C73 and C76; the out-of-scope row holds O9 to O15. That is 90 `check_claims.py` case rows (P3a's 35, P3c's 31, P3d's 12 and P3b's 12) and 205 rows in all, `R_final` `90 × 91`; AR13.)*

*(2026-12-18, Amendment R, P3c build pass 3 (AR17), under the owner's rulings "Pass 3: add 3 rows, fix all (Recommended)" and "Pull in all three": P3c gains
the case rows C89 to C94, so it holds 37 case rows and the other rows C74 and C75. That is 96 `check_claims.py` case rows (P3a's 35, P3c's 37, P3d's 12 and
P3b's 12) and 211 rows in all, `R_final` `96 × 97`; AR13.)*

### H2 — B9's ranges, corrected

B9's table no longer lists every row of P1a and P1b: Amendments C to G added rows to both. H1's table supersedes B9's row column. B9's "What it builds" column stands. B9 gains a dated note pointing here.

### H3 — B10, amended: `tools/check_rows.py`

* It reads every table in this MADR whose header's first cell is `Row`, and the H1 table. A row is struck when its id cell starts with `~~` in any table.
* Consistency, checked on every run:
  * a non-struck row id that is in a table but not in H1 is `FAIL <row>: in a table, not in the phase map`;
  * an id in H1 that is in no table, or only struck, is `FAIL <row>: in the phase map, in no table`;
  * an id listed twice in H1 is `FAIL <row>: listed twice in the phase map`.
* With `--phase PN` and one or more `--output FILE`, each case row of every phase up to PN, in H1's order, must have:
  * a case line (`ok case <row>`, `FAIL case <row>` or `skip case <row>`), else `FAIL <row>: no case`;
  * a self-plant line (`ok self-plant <row>`, `FAIL self-plant <row>` or `skip self-plant <row>`), else `FAIL <row>: no self-plant`.

  A `FAIL case` or `FAIL self-plant` line is the self-test's own failure and is not counted again here.
* Exit 0 when nothing fails, 1 on any `FAIL` line, 2 on a usage error or an unreadable file. Standard library, floor 3.12.
* **Its plants**, run on scratch copies:
  * a copy of this MADR with one case row removed from H1 must print `FAIL <row>: in a table, not in the phase map`;
  * a copy of a self-test output with one case line removed must print `FAIL <row>: no case`.
* Gate G-rows: P1b, P2b, P3b and P4, as before.

## Amendment I — 2026-11-30: P1b pass 2, failures the reader dropped, and three cases restored to their rows

The code review of P1b pass 1 returned FIX REQUIRED. Its blocker: the failure reader dropped failures in two shapes, so a plant that should fail was reported `CAUGHT`. It also found three cases whose inputs or assertions had moved away from their rows. The owner ruled (AskUserQuestion, 2026-11-30), exact:

* **"New row + a case and plant per shape (Recommended)"**. Option text: "Always read Go's `running tests:` list, keep a hung test's printed lines, suppress only the generic package line; ~3 cases; this P1b pass."
* **"Restore each to its row; separate plants another way (Recommended)"**. Option text: "Cases test exactly what their rows say; plants get different targets; possibly re-split neighbours; same pass."

### I1 — Evidence: what `go test -json` prints for each shape

Probed on go1.27.4, this Mac, with `<scratch>/go-shared-plant/probe_shapes.py`. That script runs one throwaway package per shape with `-timeout 2s`.

| Shape | What the events show |
| :--- | :--- |
| a test fails, then another hangs | The first test has a `fail` event. The hanging test has a `run` event and no end event. The timeout's `panic: test timed out after 2s`, `running tests:` and the test's name are output events of the hanging test. The package has a `fail` event. |
| a test prints a `file.go:N:` line, then hangs | The line is an output event of that test, printed before the timeout. That test has no `fail` event. |
| `TestMain` panics after `m.Run`, a test having failed | `panic: after m.Run` is an output event with no `Test`, after the test's `fail` event. |
| `TestMain` calls `os.Exit(1)` after `m.Run`, a test having failed | The output with no `Test` is `FAIL`, the line `TestMain` printed, then `FAIL\t<pkg>`. Nothing marks the exit as `TestMain`'s. |
| a test fails, then another calls `os.Exit(1)` | The second test has a `run` event and no end event. There is no timeout. |
| a test panics | Its panic lines are output events of that test, with its `fail` event. There is no `panic:` line without a `Test`. |
| two parallel tests hang, `TestPairB` declared first | `running tests:` lists `TestPairA`, then `TestPairB`: sorted by name. |

### I2 — How a failed package is read (amends A7; S15, S16c and S16d stand)

For each package with a `fail` or `build-fail` event, in this order:

1. Each failed test's `file.go:N:` lines are its failures. A failed test with none, and no failed subtest, gives its `panic:` line or `<test> failed and printed no failure line`. This is unchanged.
2. Each test the timeout's `running tests:` names is read, whether or not another test of the package failed. Its `file.go:N:` lines are its failures, with their tags, followed by the timeout line `panic: test timed out after <d>`.
3. Each test with a `run` event and no `pass`, `fail` or `skip` event, and not named in item 2, did not finish. Its `file.go:N:` lines are its failures, followed by `<test> did not finish`.
4. Each `panic:` line with no `Test` gives `package <pkg> failed outside any test: <panic line>`, a failure outside any test, unless it is the timeout's.
5. `package <pkg> failed outside any test` is added only when items 1 to 4 found nothing for the package.

### I3 — Rows added

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S56 | one test fails, and another test of the same package is named under `running tests:` | every named test gets the timeout failure as well. A named test that is not the own test gives `FAIL …: a failure is not the row's: <pkg> <test>: panic: test timed out after <d>`. | case S56: the own test fails with a line tagged with the row, then another test hangs past a 2 s timeout | the `running tests:` list read only when no test of the package failed |
| S57 | a test named under `running tests:` printed `file.go:N:` lines before the timeout | those lines are its failures, with their tags, judged like any failed test's lines; `want` is searched in them | case S57: the own test prints a line tagged with the row, then hangs past a 2 s timeout; `want` names text found only in that line; `CAUGHT` | a hung test's printed lines dropped |
| S58 | a `panic:` line with no `Test` that is not the timeout's, such as `TestMain` panicking after `m.Run`, with or without a failed test | `FAIL …: package <pkg> failed outside any test: <panic line>` | case S58: the own test fails with a line tagged with the row, then `TestMain` panics | package-level `panic:` lines ignored |
| S59 | a test that started, did not finish, and is not named under `running tests:`, such as one that called `os.Exit` | counted as that test's failure: `<test> did not finish`. Another test's gives `FAIL …: a failure is not the row's: <pkg> <test>: <test> did not finish`. | case S59: the own test fails with a line tagged with the row, then another test calls `os.Exit(1)` | tests that did not finish ignored |
| O5 | `TestMain` exits non-zero after `m.Run` without a panic, while a test also failed | out of scope. `go test -json` prints nothing that separates that exit from the failed test's (I1), so the plant is judged on its tests' failures. With every test passing, it is S15's package failure, as before. | none | none |

S56 to S59 are P1b's. O5 is out of scope. H1's map lists them under those phases.

### I4 — Cases restored to their rows; plants separated by other targets

Each case below now tests what its row says. Where a neighbour's plant then failed it as well, that plant moved to another target in its own row's code (A10), or the neighbour's case changed its input within its row's condition.

| Case | Restored to | Plant moved, and why |
| :--- | :--- | :--- |
| S34 | a missing second anchor: `FAIL …: edit 2: anchor found 0 times in plain/plain.go, want exactly 1` | S7's plant becomes "the count check changed to `== 0`": a repeated anchor is applied silently. B7's `> 1` also hid S34's missing anchor. |
| S15b | its outcome, as one exact line: `FAIL p [S15b]: package example.com/plantfixture/other failed outside any test` | S15's plant becomes "a lone package failure counted as the row's" (`CAUGHT`). The former plant, which skipped the package-failure check, failed S15b too. |
| S16b | a plant file with no `want` | S12's plant becomes "`require_tags` checked only when some failure carries a tag". The former plant skipped the check when `want` was absent. |
| S16d | asserts the other test's timeout line (`<test>: panic: test timed out`), as its outcome states | With I2's item 3, S16d's plant ("only the first listed test read") leaves the second test as `did not finish`. S16d's assertion now tells the two apart. The duration stays S16c's to assert. |
| S10 and S22 | — | S10's plant becomes "any test's printed failure counted as the row's". `if False` also accepted the timeout and `did not finish` lines that S16d, S56 and S59 assert. S22's uncaught plant becomes a missing anchor, which fits its condition, "a caught and an uncaught plant". A failure in another test is what S10's new plant accepts. |

*(2026-11-30, I6: the S15b and S34 inputs above were moved again, to the plant's row `[S9]` and to `calc/calc_test.go`; I6 is current.)*

### I5 — Counts

H1's P1b row gains S56, S57, S58 and S59: 26 case rows. The out-of-scope row gains O5. The totals are 77 `plant.py` case rows, 25 `check_claims.py` case rows and 14 other rows: 116 in all. B2's `R_final` for `plant.py` becomes `77 × 78 = 6,006`. It is applied when P1b re-measures.

### I6 — 2026-11-30: the full matrix's six collisions, re-split (P1b pass 2)

The first `--full` run of pass 2 on this Mac, `<scratch>/go-shared-0004-p1b/full-mac1.txt`, exited 1 with `120 checks, 114 passed, 6 failed`. Six self-plants also failed cases outside their own. Pass 1's local runs had not run those plants against those cases. Each failing plant is listed below with its fix. Every fix is a same-row plant move (A10), or a case input or assertion change within its row's condition.

| Plant | Also failed | Fix |
| :--- | :--- | :--- |
| S20 (P1a: `apply(base, plant)`) | 21 P1b cases | Under P1a's interim judgement every case accepted "not judged". With the judgement built, a plant that never reaches the clone fails every case that judges. S20's plant becomes its row's "one clone reused for every plant": each plant's clone first receives the earlier plants' edits of the same run. S20's second plant then finds its anchor 0 times. |
| S9 | S15b, S17, S17b, S22, S23, S34 | Those cases used untagged `plain` failures in the own test, which is S9's condition, though their rows do not decide it. Their caught plants now use `calc`, whose failures carry the tag `[S9]` or `[S10]`, with the plant's row set to match. |
| S17b | S34 | S34's two-edit input moves to `calc/calc_test.go`, with one own test (below). |
| S22 | 23 cases | Its break came before the `print`, so every run lost its line. S22's case now runs the caught plant first and the uncaught plant second. Its plant becomes "the loop stops after the first `CAUGHT`", placed after the `print`. Stopping after the first `FAIL` would also fail S7, S20, S35 and S37, whose first plants fail by design. S7's case, three `FAIL` plants that must each print a line, catches that defect. |
| S23 (`return 1`) | S9, S13, S16, S16c, S17b, S34, S57 | Those cases asserted exit 0. Exit status is S23's row (and S22's), not theirs. They now assert their `CAUGHT` line, with exit 0 or 1, as pass 1 did for S18, S20, S21 and S46. |
| S34 (`plant.edits[:1]`) | S15b, S56, S58, S59 | Any plant with two edits needs both. S56 to S59 now flip one switch each: their fixtures' `Mode()` returns `""`, and one edit selects the mode. S15b keeps its two edits, in two packages. S34's plant becomes "a second edit to the same file starts from the file's original text", so the first edit is lost. Its case's two edits are in one file: `calc/calc_test.go`, `got != 5` to `got != 6`, and `want 5"` to `want six"`. With `want: "want six"`, the plant is caught only when both edits apply. The missing-anchor input stays: `edit 2: anchor found 0 times in calc/calc_test.go, want exactly 1`. |

S10's declared neighbours drop S22, whose plants are no longer untagged.

### I7 — 2026-11-30: the delta review's findings (P1b pass 2)

The delta review of pass 2 (`code-reviewer`) returned FIX REQUIRED.

**Critical: I2's item 3 broke S16 and S16c.** A parallel test that `t.Parallel()` paused, and that never resumed because the binary ended, has a `run` and a `pause` event and no end event. Item 3 counted it as "did not finish", so a panic or a timeout of the own test, in any package with a parallel test, gave `FAIL …: a failure is not the row's`. S16 and S16c decide `CAUGHT`. Pass 1 judged these shapes correctly.

**Important: I2's item 4 read only `panic:`.** A runtime `fatal error:` with no `Test`, such as `TestMain` deadlocking after `m.Run`, was dropped when a test had failed: a false `CAUGHT`.

**Evidence.** The same probe (I1) on go1.27.4, this Mac:

| Shape | What the events show |
| :--- | :--- |
| a parallel test paused, then the own test panics | the paused test has `run`, then `pause`, and no end event; the own test has its panic lines and `fail` |
| a parallel test paused, then the own test outlives the timeout | the paused test has `run` and `pause`. `running tests:` names only the own test, because Go drops a paused test from the running list. |
| two parallel tests running; the own test panics after 500 ms | the other test has `run`, `pause`, then `cont`, and no end event; the own test has its panic lines and `fail` |
| `TestMain` deadlocks after `m.Run`, a test having failed | `fatal error: all goroutines are asleep - deadlock!` is output with no `Test` |
| `TestMain` overflows its stack after `m.Run` (`debug.SetMaxStack`), a test having failed | `runtime: goroutine stack exceeds …`, then `fatal error: stack overflow`, are output with no `Test` |

**I2, amended.**

* **Item 3:** a test did not finish only when all three hold:
  * its last `run`, `pause` or `cont` event is `run` or `cont`, so it was running, not paused;
  * the timeout does not name it;
  * no failed test of the package printed a `panic:` line. A panic ends the test binary, so the tests still running are collateral.
* **Item 4:** reads each line with no `Test` that starts with `panic:` (other than the timeout's) or `fatal error:`.

**Rows added and amended.**

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S59 (amended) | a test that was running (its last lifecycle event `run` or `cont`), did not finish, is not named under `running tests:`, in a package where no failed test printed a `panic:` line, such as one that called `os.Exit` | as I3 | case S59 | as I3 |
| S58 (amended) | a line with no `Test` that starts with `fatal error:`, or with `panic:` (not the timeout's) | `FAIL …: package <pkg> failed outside any test: <line>` | case S58, two inputs: `TestMain` panics after `m.Run`; `TestMain` overflows its stack after `m.Run`; a test failed in each | package-level `panic:` and `fatal error:` lines ignored |
| S60 | a test paused by `t.Parallel()` that never resumed, while the own test called `os.Exit` or panicked | not a failure. `CAUGHT <name> [<row>]: <own test> did not finish`, or the own test's panic line. | case S60, two inputs in fixture `parallel`: a paused parallel test while the own test calls `os.Exit(1)`; the same while the own test panics | paused tests counted as not finished |
| S61 | a test still running when another test of its package panicked | not a failure, so the panicking own test is `CAUGHT` with its panic line | case S61: two parallel tests running; the own test panics after 500 ms while the other sleeps | the panic check dropped, so the running test "did not finish" |

**Minor findings, decided.**

* S56's assertion leaves the timeout's duration to S16c, as I4 records for S16d. Asserting `after 2s` in S56 would make S16c's plant, which drops the duration, fail S56 too.
* The reader keeps a set of started tests beside its ordered list, so it stays linear in a package's test count.
* The `plant.py` docstring names Amendments A to I. `docs/architecture.md` says `want` is searched in the own test's lines, or in every failure when `test` is null.
* I4's cells for S15b and S34 name the inputs before I6 moved them: the plant's row `[S9]`, and `calc/calc_test.go`. I6 is current for both.

**Follow-ups, not built:**

* **FU5 (pre-existing):** a subtest's panic lines go to its parent in `go test -json`. A failed subtest with no lines reports `<test> failed and printed no failure line` and not the panic text, so a `want` naming the panic text fails.
* **FU6 (not probed; it needs a run longer than 60 s):** `TestMain` hanging after `m.Run` is killed by `go test` itself (`*** Test killed … ran too long`), with no `panic:` line. With a test failed, it may be dropped, as O5 is.

S60 and S61 are P1b's. H1's map lists them. The totals become 79 `plant.py` case rows and 118 rows in all, and `R_final` becomes `79 × 80 = 6,320`.

### I8 — 2026-11-30: the fix check of I7, and what stays open

The reviewer's check of I7 confirmed that pass 2's critical, important and minor findings are resolved. It found three more problems.

* **S59's plant also failed S60, against A10.** The plant ("tests that did not finish ignored") also hid S60's own test, the one that called `os.Exit`. S59's plant becomes "a test that did not finish is ignored when another test of the package failed" (`… if panicked or testful else …`). S59's case has a failed test and S60's has none.
* **Open: a panic or `fatal error:` that ends the binary without a `fail` event.** Examples are a runtime fatal error in a test, or a panic in a goroutine a test started. The running siblings of that test are then counted as "did not finish". This is a false `FAIL` in the S61 shape. Deciding it needs the attribution of such output under parallel tests probed first, so it goes to the owner.
* **Open: an ancestor of a subtest that ended the binary** (`os.Exit` or `log.Fatal` in `TestP/b`) counts as another test that did not finish. This is a false `FAIL` when the own test is the subtest, the same class as FU2, which also goes to the owner.
* **Open question (not probed):** `panicked` matches the text `panic:` at the start of a line. A failed test that prints such a line without panicking hides a later `os.Exit` in another test. That is a possible false `CAUGHT`.

S61 assumes at least two tests run at once, which needs `GOMAXPROCS` of 2 or more. Every fleet host has 4 or more CPUs.

*(2026-11-30, the final Linux `--full` run: S16's plant, which drops a line-less failed test's failure, also failed S60's panic input and S61, whose own tests only panicked. Both own tests now print a line tagged with their row before they panic, so S60 and S61 test the paused or running sibling, not S16's line-less panic; the `CAUGHT` line is that printed line. No row's condition or outcome changes.)*

### Consequences of Amendment I

* A plant is no longer reported `CAUGHT` when another test of its package hangs, calls `os.Exit`, or when its package panics outside any test. Each is a failure the judgement sees.
* O5 stays a known gap. A consumer whose `TestMain` checks something after `m.Run` reports that check inside a test, or panics, if a plant must see it.

## Amendment J — 2026-11-30: P1b pass 3, the smoke's step, a printed `panic:` line, known limits, and CI shards

The owner ruled (AskUserQuestion, 2026-11-30), exact:

* **"Name both tests in the step (Recommended)"**. Option text: "`test: [\"TestPolicies\",\"TestStreamPolicies\"]`, expecting CAUGHT; that run already printed CAUGHT, exit 0. Records only."
* **"Fix (c) now; record (a), (b) as known false-FAIL gaps (Recommended)"**. Option text: "Only the unsafe direction gets a pass-3 fix (probe, row, case, plant); the safe-direction gaps are documented limits and follow-ups."
* **"Split the full matrix across parallel CI jobs (Recommended)"**. Option text: "Shard cases across several jobs per OS so each stays well under an hour; a records amendment now, built in P4."

### J1 — The consumer smoke's second run

The PLAN's P1b step 6 runs its second plant with `test: ["TestPolicies", "TestStreamPolicies"]` and expects `CAUGHT`, exit 0. The demo plant breaks both tests. `TestStreamPolicies` has been in gobble-cli since `b32942a`. That run printed `CAUGHT strict-utf8 [R1]: jsonx_test.go:100: MarshalStrict accepted invalid UTF-8`, exit 0, on gobble-cli `dc81a8a`, on the final code of pass 2 (`<scratch>/go-shared-0004-p1b/smoke3.txt`). P2b step 7's remote plant uses the same list.

### J2 — A printed `panic:` line that did not end the binary (finding (c))

**Probe** (`<scratch>/go-shared-plant/probe_c.py`, go1.27.4, this Mac, against pass 2's final `plant.py`):

* `TestOne` prints `panic: a child process's output, not a panic` with `fmt.Println`, then `t.Errorf("[R1] …")`.
* `TestTwo` then calls `os.Exit(1)`.
* The events: `TestOne` has the line, then its `fail` event. `TestTwo` has a `run` event and no end event.
* Pass 2's reader returned one failure, `TestOne`'s `[R1]` line. `TestTwo`'s exit was dropped, because I7's item 3 treated any `panic:` line of a failed test as the end of the binary.
* The finding reproduces: a plant with row `R1` and `test: "TestOne"` is a false `CAUGHT`.

**I7's item 3, amended.** A `panic:` line of a failed test ends the binary only when no test of its package has a `run` or `cont` event after that line. A real panic ends the test binary, so nothing starts after it. Only then are the tests still running collateral. *(2026-11-30, J6: the rule does not detect a printed line while other tests are already running; FU8.)*

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| ~~S62~~ | a failed test printed a line starting `panic:`, and a test of its package started after that line, then did not finish | the line did not end the binary. The later test did not finish (S59), so `FAIL …: a failure is not the row's: <pkg> <test>: <test> did not finish`. | case S62, fixture `fakepanic`: the own test prints `panic: …` with `fmt.Println` and fails with a line tagged with the row, then another test calls `os.Exit(1)` | any `panic:` line of a failed test taken as the end of the binary, wherever it falls |

### J3 — Known limits: false `FAIL`s, the conservative direction

These shapes make the tool report `FAIL` for a plant that a reader would call caught. None of them gives a false `CAUGHT`. They are documented limits, not built:

* **L1 (finding (a)):** a panic or a `fatal error:` that ends the binary with no `fail` event, such as a panic in a goroutine a test started, or a runtime fatal error inside a test. The tests still running are counted as "did not finish".
* **L2 (finding (b), with FU2):** a test's ancestors are counted as other tests:
  * a subtest that ends the binary (`os.Exit` or `log.Fatal` in `TestP/b`) leaves its parent "did not finish";
  * a timed-out subtest's parent is named under `running tests:` too.

  With the subtest as the own test, the parent is "a failure that is not the row's".

The workaround for either is to name the tests in the plant's `test` list, or to plant somewhere other than those shapes. They are follow-ups **FU7** (L1) and **FU2** (L2, which now also covers finding (b)). `docs/architecture.md` lists them beside O5.

### J4 — CI: the full matrix in shards (amends B2, A11 and P4; built in P4)

* **The flag** is `--self-test --full --shard i/n`, with `1 ≤ i ≤ n`.
* **Which plants a shard runs:** it runs the clean cases once, then each self-plant whose 0-based index `k` in `SELF_PLANTS` has `k % n == i - 1`, against every case. This is deterministic: the same table and `n` always give the same split.
* **Bad usage:** `--shard` without `--full`, `i` outside `1..n`, or `n < 1` is exit 2. Every shard run, refused or not, prints `self-test: shard i/n` first. *(2026-12-01: except a refusal argparse makes before `main` reads `--shard`, such as `--shard` with no value or an unknown flag beside it.)*
* **When it is built:** ~~in P4, not P1b~~ *(2026-12-01, O1: in P2a)*. CI is P4's, and the flag has no use before it. Row S63 is P4's.
* **G-rows** reads all of an OS's shard outputs with repeated `--output`. The tool takes that already.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S63 | `--self-test --full --shard i/n` | the clean cases, then the self-plants with `k % n == i - 1`; together the `n` shards run every self-plant exactly once; bad usage exits 2 | case S63: a stub table of five plants, shards `1/2` and `2/2`, checked for their plant sets and their union; `0/2`, `3/2` and a shard without `--full` refused | the shard index ignored, so every shard runs shard 1's plants |

**Budget per shard** (B2's rule per shard, at `R` = 81 `plant.py` case rows, including S62 and S63): *(2026-11-30, K3, K5: S64 replaces S62 in that count, which stands.)*

* Each shard runs `R_shard = R × (1 + ceil(R / n))` case runs.
* Its budget is `B_shard = 2 × c_os × R_shard`.
* `n` per OS is the smallest that keeps `B_shard` at or under 3,000 s (50 minutes). That puts each shard's expected run at about 25 minutes, well under an hour.
* `c_os` comes from P1b pass 3's final `--full` runs (`<scratch>/go-shared-plant/shards.py`): the Windows laptop 4,610.6 s / 3,192, this Mac 1,712.0 s / 4,032, the Linux machine 950.4 s / 4,032.

| OS | `c_os` (s per case run) | `n` | Plants per shard (at most) | `R_shard` | Expected | `B_shard` | `timeout-minutes` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Windows | 1.444424 | 8 | 11 | 972 | 1,404 s | 2,808 s | 47 |
| macOS | 0.424603 | 2 | 41 | 3,402 | 1,444 s | 2,889 s | 49 |
| Linux | 0.235714 | 2 | 41 | 3,402 | 802 s | 1,604 s | 27 |

Each job runs `--self-test --full --shard i/n --budget <B_shard>`. *(2026-11-30, P1b pass 4's final runs: Windows 8 shards of 2,990 s, macOS 3 of 2,018 s, Linux 2 of 1,691 s; see the PLAN's pass-4 execution record.)* P4 re-measures `c_os` on its own CI runners and recomputes `n` by the same rule; the table above is the starting point.

This supersedes the single CI job of P1b pass 2: `B = 17,914 s`, `timeout-minutes: 299`. At 81 rows that job would need `B = 2 × 1.444424 × 81 × 82 = 19,188 s` (320 minutes). The PLAN's figures carry dated notes.

### J5 — Counts

* H1's P1b row gains S62, for 29 case rows.
* H1's P4 row gains S63 as its first case row.
* Totals: 81 `plant.py` case rows, 25 `check_claims.py` case rows and 14 other rows, 120 in all.
* `R_final = 81 × 82 = 6,642`.

### J6 — 2026-11-30: pass 3's delta review

The delta `code-reviewer` pass returned FIX REQUIRED. It confirmed the following:

* J2's rule is built as written.
* Case S62 matches its row.
* S62's self-plant, and S61's moved self-plant, each fail only their own case.
* J4's arithmetic is correct.

Its findings:

* **S59's self-plant also failed S62, against A10.** S62's outcome is S59's: another test did not finish. S62's fixture has a failed test, so S59's plant ("ignored when another test failed") also dropped S62's exit. The plant becomes "a test that did not finish is ignored when another test of the package failed and no test printed a `panic:` line" (`… if panicked or (testful and not panic_at) else …`):
  * S59's input has no such line, so S59 fails under the plant;
  * S62's input has one, so S62 holds;
  * S60's input has no failed test.

  This is a same-row plant move (A10).
* **J2 claims too much (records and docs corrected; the code gap is FU8).** J2's rule catches a test that starts after the printed line, which is S62's condition. It does not catch a test that was already running when the line was printed. Two inputs, probed by the reviewer on go1.27.4, still give a false `CAUGHT`, as on pass 2:
  * (a) two parallel tests, where the own test prints a `panic:` line and fails while the other, already running, calls `os.Exit(1)`;
  * (b) a subtest prints the line and fails, then its parent calls `os.Exit(1)`.

  J2's sentence "Only then are the tests still running collateral" is true for a real panic but does not detect a printed line among running tests. The reviewer's proposed discriminator is that a real panic's `panic:` line follows that test's own `--- FAIL:` line, because `testing` reports before it re-panics. A printed line comes before it. Changing the rule needs a ruling, so it is **FU8: unsafe direction, for the owner**.
* **L3 (known limit, a false `FAIL` that does not always occur):** in S61's shape, a running sibling that prints a `===` line between the panicking test's `--- FAIL:` and its `panic:` line takes the panic line in `go test -json`. The panic then does not count, and the sibling "did not finish". The reviewer saw this in 3 of 4 runs with a sibling running subtests in a loop. Pass 2's text check had it too.
* **Wording:**
  * Every shard run prints `self-test: shard i/n` first, refused or not.
  * The `plant.py` docstring names Amendments A to J, and `failures_of`'s docstring cites J2.

## Amendment K — 2026-11-30: P1b pass 4, a printed `panic:` line among running tests (FU8)

The owner ruled (AskUserQuestion, 2026-11-30), exact: **"P1b pass 4 for FU8 only (Recommended)"**. Option text: "Probe, the FAIL-before-panic rule, a row, a case and a plant; full runs on three hosts (~75 min on Windows); delta review; then my gate and commit."

### K1 — Evidence

Probed on go1.27.4, this Mac, against pass 3's final reader, with `<scratch>/go-shared-plant/probe_fu8.py`. The output is in `<scratch>/go-shared-0004-p1b/probe-fu8.txt`.

| Shape | Events | Pass 3's reader |
| :--- | :--- | :--- |
| FU8 (a): parallel `TestOne` and `TestTwo` are both running. `TestOne` prints `panic: …` with `fmt.Println`, then fails. `TestTwo` then calls `os.Exit(1)`. | Both `cont` events come before the line. Without a `t.Log` first, test2json gave the line to `TestTwo`, the test last continued, and the reader gave `FAIL … TestTwo did not finish`. With a `t.Log` in `TestOne` just before it, the line goes to `TestOne` (the pass-3 reviewer's probe). | with the line in `TestOne`: false `CAUGHT` |
| FU8 (b): `TestP/a` prints the line and fails, then the parent `TestP` calls `os.Exit(1)` | the line is at position 5, `TestP/a`'s `--- FAIL:` at 7. `TestP` has `run` and no end event. | false `CAUGHT`: only `TestP/a`'s line |
| a real panic in a sequential test (S16's shape) | `--- FAIL: TestPanic` comes before `panic: …` (probed in pass 2) | `CAUGHT` |
| a real panic in a parallel test while a sibling runs (S61's shape) | `--- FAIL: TestOwn` at 13, `panic:` at 14 | `CAUGHT` |
| a real panic in a subtest `TestP/b` | `--- FAIL: TestP/b` at 5, `--- FAIL: TestP` at 7, and `panic:` at 8, in `TestP`'s output | `TestP/b failed and printed no failure line` (FU5) |
| a real panic in a parallel subtest while a sibling subtest runs | `--- FAIL: TestP/b` at 15, `--- FAIL: TestP` at 17, and `panic:` at 18, in `TestP`'s output | as above |

In every real panic, the test holding the `panic:` line has its own `--- FAIL:` line before it, because `testing` reports up the chain before it panics again. In every printed line, the line comes before that test's `--- FAIL:`. *(2026-11-30, K5: only for a line the failed test printed itself; see K5.)*

### K2 — The rule (amends I7's item 3 and J2)

A failed test's `panic:` line ends the binary, and makes the tests still running collateral, only when both hold:

* it follows that test's own `--- FAIL: <test> (` line. A test with no such line has not panicked.
* no test of its package has a `run` or `cont` event after it (J2).

The check in the second bullet is kept as a guard. No input in the probe reaches it without the first one also deciding, so it has no case of its own (see K4).

### K3 — Row S62 merged into row S64

S62's input and FU8's two shapes are all decided by one rule, so they share one plant: "a `panic:` line taken as the end of the binary, wherever it falls". Under A10, three rows each with its own plant would fail one another's cases. They become one row with one case of three inputs, as B3 merged S31c into S31b. S62 is struck in J2's table, and H1 lists S64 in its place. The counts do not change: 81 `plant.py` case rows and 120 in all, so J4's shards stand.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S64 | a failed test printed a line starting `panic:` before its own `--- FAIL:` line, and another test did not finish. That test either started after the line (S62's input), was already running as a parallel sibling (FU8 a), or is the parent that called `os.Exit` after its subtest printed the line (FU8 b). | the line did not end the binary, so the test that did not finish is a failure (S59): `FAIL …: a failure is not the row's: <pkg> <test>: <test> did not finish` | case S64, fixture `fakepanic`, three inputs (four after K5, adding `fake-fail-par`): `fake-exit`, `fake-par` (a `t.Log` just before the line, so test2json gives it to the printing test) and `fake-sub`; the own test is the printing test each time | any `panic:` line of a failed test taken as the end of the binary |

### K4 — What stays open

* **FU9:** a `panic:` line printed after its test's own `--- FAIL:` line, by a goroutine the test left running, with a later test that then exits. Only K2's guard (J2's check) separates it, and no deterministic input for it was found, so it has no case. *(2026-11-30, K5: superseded; K5 names a deterministic input.)* Without the guard it would be a false `CAUGHT`.
* L1 to L3 stand. The pass-4 probe found no real panic that K2 turns into a false `FAIL`. The real subtest panics stay `CAUGHT` or FU5's line, as before.

### K5 — 2026-11-30: pass 4's delta review

The delta `code-reviewer` pass covered J6 and K and returned FIX REQUIRED. It confirmed several things:

* J6's fixes are sound.
* K2's premise holds in `testing`'s source: `doPanic` prints `--- FAIL:` for the test and each ancestor before it panics again (go1.27.4 `testing.go:2112-2125`).
* S64's plant fails only S64 among the cases that reach the rule.
* No real panic probed becomes a false `FAIL` beyond L1 to L3: nested subtests, `t.Cleanup`, and names with spaces and brackets.

Its findings:

* **S9's plant also failed S64, against A10.** In `fake-par`, the untagged `t.Log` line is a printed failure of the own test, and S9's plant makes it "not the row's". The fixture now tags it `[S64]`. The parallel input's wait also widens from 200 ms against 600 ms to 200 ms against 2 s, so a loaded host still prints the line before the sibling exits.
* **K2's first bullet was built as "the first `--- FAIL:` text".** It should have been the test's own line. A test that prints its own `--- FAIL: <test> (` text, then a `panic:` line, before its real result line passed as a real panic: a false `CAUGHT` inside S64's condition. A test that re-executes itself (`exec.Command(os.Args[0], "-test.run=…")`, with the child's stdout passed through) prints exactly these lines. The reader keeps the **last** `--- FAIL: <test> (` line, because a real panic's own result line is the last one before it. S64 gains a fourth input, `fake-fail-par`: a parallel test prints `--- FAIL: TestOnePar_0004 (0.00s)` and a `panic:` line, then fails, while its running sibling exits. K3's Test column is amended to four inputs.
* **FU9 has a deterministic input, out of the row.** This is the reviewer's probe `mis`, 3 of 3 runs:
  * Parallel `TestMisA` fails at 200 ms.
  * Parallel `TestMisB`, already running, writes `panic: …` to stderr at 600 ms, as a crashing child with inherited stderr would, then calls `os.Exit(1)`.
  * test2json gives the line to `TestMisA`, after its `--- FAIL:` line, and no `run` or `cont` event follows. So K2 counts it as a real panic, and `TestMisB`'s exit is dropped: a false `CAUGHT`.
  * The same happens on pass 2 and pass 3.

  K1's sentence "In every printed line, the line comes before that test's `--- FAIL:`" holds only for a line the failed test printed itself. K4's "no deterministic input for it was found" is superseded. FU9 now names this input, so a later record can give it a case. It goes to the owner.
* **Docs:**
  * `docs/architecture.md` states the guarantee only for a line placed before the test's last `--- FAIL:` line, and names FU9's sibling gap.
  * The `real_panic` docstring says "the last `--- FAIL:` line".
  * The PLAN's S64 host assumption names `-parallel` (default `GOMAXPROCS`) of 2 or more.
  * J4's sentence on `R` = 81 gains a note that S64 replaces S62 in that count.

## Amendment L — 2026-12-01: P1b closed; FU9 becomes P2a's first row

The owner ruled (AskUserQuestion, 2026-12-01), exact: **"Commit P1b now; FU9 is P2a's first row (Recommended)"**. Option text: "Gate and commit what's proven; FU9 is fixed first thing next phase, with its reproducer as the red case. Stops the P1b loop."

P1b is committed as built through pass 4. FU9 stays a known false `CAUGHT` until P2a builds S65, P2a's first row, ahead of S26 to S29.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S65 | a test already running writes a line starting `panic:`, for example a crashing child process's output on inherited stderr, and then exits. `go test -json` gives the line to a failed test, after that test's last `--- FAIL:` line, and no `run` or `cont` event follows. This is FU9, recorded in K4 and K5. | the line did not end the binary, so the test that wrote it and exited did not finish: `FAIL …: a failure is not the row's: <pkg> <test>: <test> did not finish` | case S65. Its fixture is the K5 reproducer: parallel `TestMisA` fails with a line tagged with the row at 200 ms; parallel `TestMisB`, already running, writes `panic: a child process crashed` to stderr at 600 ms, then calls `os.Exit(1)`. It is red on P1b's committed `plant.py` (a false `CAUGHT`). | the check that P2a adds for S65, removed |

**P2a decides the mechanism before its code.** A `panic:` line that is not the failed test's own panic has to be told apart from the real panic that K2 keeps. P2a probes first and records the rule in this record, as K1 did. The rule must not turn a K1 real-panic shape into a false `FAIL`, beyond L1 to L3.

**Counts.**

* H1's P2a row gains S65 first: 9 case rows.
* The totals become 82 `plant.py` case rows and 121 in all.
* `R_final` is `82 × 83 = 6,806`, applied when P2a re-measures.
* J4's shard counts are recomputed then, by the same rule.

## Amendment M — 2026-12-01: P2a's open cases, ruled

P2a's re-ground at `9b49120` stopped on five open or vacuous cases (the PLAN's entry "P2a re-ground"). The owner ruled each on 2026-12-01 (AskUserQuestion), exact:

1. **S65's rule:** "Require the [recovered marker plus a goroutine stack (Recommended)". Option text: "Fixes FU9 and non-Go child crashes; one narrower gap remains (a re-executed Go test child passing its output through), recorded as FU10."
2. **Multi-row tags:** "A tag may list several rows (Recommended)". Option text: "New row S66: `[S1,S1s,S1b,W8]`; a failure belongs to the plant's row if its list contains it; case and plant."
3. **S26b:** "Report it at the baseline (Recommended)". Option text: "`baseline fails: <command>: cannot run <name>: not found`, exit 2, no traceback; the per-plant line is dropped."
4. **A `dir` that is not a directory:** "Refuse the plants file, exit 2 (Recommended)". Option text: "`dir <dir> is not a directory`, checked before anything runs; added to S28's case."
5. **A `forbid` text already in the unplanted output:** "Refuse, exit 2 (Recommended)". Option text: "`forbid <text> already in the unplanted output of <command>`, mirroring S27b; added to its case."

### M1 — The panic rule, completed (amends K2; S65)

A failed test's `panic:` line ends the binary only when all of these hold:

* it follows the test's last `--- FAIL:` line (K2);
* no test starts or continues after it (J2);
* the line carries `testing`'s re-panic marker `[recovered`;
* a `goroutine N [running]:` line follows it in the same test's output.

A real panic in a test always has the last two: `testing` recovers the panic, reports, and panics again, and the runtime prints the stack (I1 and K1 probes, and the P2a re-ground probe). FU9's line, which a running sibling wrote, has neither.

* **FU10 (unsafe direction, a follow-up):** a re-executed Go test child that crashes, with its output passed through, prints the marker and a stack. If `go test -json` places that output after the failed test's last `--- FAIL:` line, it still passes as a real panic.

**S64's inputs.** S64's printed lines now carry the marker and a `goroutine 1 [running]:` line, as a re-executed Go child's output would. Without them, the new rule alone would decide S64, and S64's plant (K2's `--- FAIL:` position) could not be seen. The row's condition and outcome do not change.

### M2 — Rows

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S65 (decided) | as L's S65 | as L's S65 | case S65, fixture `sibpanic`: the K5 reproducer, the sibling writing at 2 s | the marker and stack requirement removed |
| S66 | a failure's tag lists several rows, `[R5,R6]`: the rows separated by commas, no spaces, each a row id | the failure is the row's when the list holds the plant's row. A failure whose list does not hold it names another row (S11). | case S66: a `tagged` test failing with `[R5,R6]`, the plant's row `R6` (the second in the list): `CAUGHT` | only the first row of a list read |
| S26b (amended) | a command plant's executable is not found | the baseline stops the run: exit 2, stderr `baseline fails: <command>: cannot run <name>: not found`, no traceback. The per-plant line is dropped. | case S26b | ~~`shutil.which` skipped, so `OSError` escapes~~ *(2026-12-01, N4: `shutil.which` skipped, so the not-found wording is lost)* |
| S28 (amended) | as S28; also a plant's `dir`, of either kind, that is not a directory once the base and `setup` are ready | as S28; the other is exit 2, `dir <dir> is not a directory`, before any baseline or plant runs | case S28, two inputs | the `go.mod` check removed |
| S27b (amended) | as S27b; also a plant's `forbid` text in its key's unplanted output, for either runner | as S27b; the other is exit 2, `forbid <text> already in the unplanted output of <command>` | case S27b, two inputs | the `want` check removed |

"Before anything runs" (ruling 4) is read as before any baseline or plant runs. `setup` runs first, because it may create the directory (A3).

### M3 — Counts

* H1's P2a row gains S66: S65, S66, and S26 to S29 with S26b, S27b, S27c and S27d, ten case rows.
* The totals are 83 `plant.py` case rows and 122 rows in all.
* `R_final` is `83 × 84 = 6,972`. J4's shards are recomputed by the same rule when P2a re-measures.
* FU10 joins the follow-ups.

## Amendment N — 2026-12-01: P2a pass 2, the review's rulings

P2a pass 1's review returned FIX REQUIRED (the PLAN's pass-1 execution record). The owner ruled on 2026-12-01 (AskUserQuestion), exact:

1. "Widen the rule (Recommended)". Option text: "Marker on the panic line or its continuation lines; accept testing's Goexit message; wider goroutine-header pattern; GOTRACEBACK=none recorded as limit L4 (false FAIL). One case per shape."
2. "Look in `dir` first, then PATH, on every OS (Recommended)". Option text: "Same rule everywhere; a case and plant." This amends A6.
3. "Each baseline in its own clone (Recommended)". Option text: "Baselines see exactly what plants see; costs one clone per baseline key."

### N1 — Evidence

Probed on go1.27.4, this Mac, with `<scratch>/go-shared-plant/p2a/probe_panics.py`. Each shape is in S61's form: a parallel `TestOwn` fails with `[R1]` and then panics while its sibling `TestA` runs.

| Shape | What the own test's output shows | P1b's reader | Pass 1's reader (M1) |
| :--- | :--- | :--- | :--- |
| a plain panic | `panic: … [recovered, repanicked]`, then `goroutine N [running]:` | `CAUGHT` | `CAUGHT` |
| a message with a newline | `panic: first line`, then `\tsecond line [recovered, repanicked]`, then the stack | `CAUGHT` | `FAIL … TestA did not finish` |
| `runtime.Goexit()` | `panic: test executed panic(nil) or runtime.Goexit` (no marker), then the stack | `CAUGHT` | `FAIL` |
| `debug.SetTraceback("system")` | `goroutine N gp=0x… m=2 mp=0x… [running]:` | `CAUGHT` | `FAIL` |
| `runtime.LockOSThread()` | `goroutine N [running, locked to thread]:` | `CAUGHT` | `FAIL` |
| `GOTRACEBACK=none` in the environment | no stack (`debug.SetTraceback("none")` cannot lower the level, so only the environment does this) | — | `FAIL … TestA did not finish` (L4) |
| FU9's reproducer | `panic: a child process crashed`, no marker and no stack | `CAUGHT` (false) | `FAIL`, as S65 decides |

### N2 — The panic rule, widened (amends M1)

A failed test's `panic:` line counts as `testing`'s marked panic when one of these holds:

* it holds `[recovered`;
* one of its continuation lines holds it (the lines that follow it in the same test's output and start with a tab);
* it is `testing`'s own Goexit message, `panic: test executed panic(nil) or runtime.Goexit`.

The stack header is `^goroutine \d+ (?:gp=\S+ m=\S+(?: mp=\S+)? )?\[running[\],]`. K2's and J2's conditions stand.

* **L4 (a known limit, a false `FAIL`, the safe direction):** with `GOTRACEBACK=none` in the environment, a real panic prints no stack, so the tests still running are counted as "did not finish". The workaround is to run plants without `GOTRACEBACK=none`, or to name those tests in `test`.

### N3 — Rows

The four panic shapes each need a running sibling to matter at all. That is S61's condition, and S61's plant
("the panic check dropped") would fail any case built on them, against A10. So they become inputs of S61's case,
one input per shape, as the owner's ruling asks. Each branch of N2 also gets a self-plant of its own for row S61:
the continuation lines, the Goexit message, the `gp= m=` header and the `, locked to thread` header. Each fails
only S61's case, on its own input.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| S61 (amended) | as I7, and the same with the own test panicking with a newline in its message, calling `runtime.Goexit()`, calling `debug.SetTraceback("system")`, or calling `runtime.LockOSThread()` before it panics | as I7: the panic ends the binary; `CAUGHT` with the own test's line | case S61, five inputs: `run-panic` (as before) and fixture `realpanic`'s modes `newline`, `goexit`, `system` and `locked` | as before: the panic check dropped. It also has four plants, one per N2 branch, each removing that branch. |
| S67 | a command plant names a bare executable that is in `dir` and not on `PATH` | found in `dir` first (with `PATHEXT` on Windows), then on each `PATH` directory, and never in the tool's working directory (amends A6); the plant runs | case S67: `pyproj/run_tests` (POSIX, executable) and `pyproj/run_tests.cmd` (Windows), with the command `["run_tests"]`: `CAUGHT` | `dir` not searched |
| S68 | two command plants with different baseline keys; the first one's command writes a file in its `dir` | each baseline runs in its own clone of the base, so the second baseline does not see the file, just as the plants never see it | case S68: the first plant's command writes `warm.txt`, and `pyproj`'s `test_cold` fails when that file exists. The run has no `baseline fails`, the first plant prints `nothing failed`, and the second prints `CAUGHT` | the baselines run in the base itself |

### N4 — The review's in-row findings

* **`docs/architecture.md`.** It now states the panic rule as built:
  * a line hides running siblings only with the marker and a stack;
  * a line a running sibling wrote hides nothing (S65);
  * the sentence on `dir` and `go.mod` is rewritten.
* **S27d's case.** The test starts a child process, and both write their process ids to a file that the case names in the environment (`PLANT_S27D_PIDS`). After the run, neither process is alive, as S44 checks.
* **S66.** Each item of a tag list is a row id: a letter, then letters, digits or `-`. This applies to a single-row tag too, so `[1,2]`, and now also `[1]`, is not a tag.
* **M2's S26b plant text** reads: "`shutil.which` skipped, so the not-found wording is lost". The `OSError` is caught by the runner, and the case sees the operating system's wording.
* **The `plant.py` docstring** names Amendments A to N, and its exit-2 list adds the new refusals.

### N5 — Counts

* H1's P2a row gains S67 and S68, for 12 case rows.
* The totals are 85 `plant.py` case rows and 124 rows in all.
* `R_final` is `85 × 86 = 7,310`.

### N6 — 2026-12-01: pass 2's delta review

The delta review of pass 2 returned FIX REQUIRED. It confirmed several things:

* N2 can only turn a `FAIL` into `CAUGHT`;
* the four extra S61 plants each fail only S61;
* S68's clones are correct;
* seven of pass 1's nine findings are resolved.

Its findings:

* **Three self-plants also failed a second case, against A10.** Each is fixed in-row:
  * **S44's plant** (`kill_tree` reduced to `proc.kill()`) failed S27d, whose grandchild now survives it. S44's plant moves to `setup`'s process group: `run_setup` starts `setup` without a session of its own, so the group kill finds no group and `setup`'s grandchild survives. S44's case checks that grandchild. Bypassing `kill_tree` in `setup`'s timeout path was tried first and also failed S48, which replaces `kill_tree`. On Windows `taskkill /T` ends the tree whatever the group, so S44's plant is POSIX-only (`PLANT_ONLY_ON`). *(2026-12-01, the fix check: S48 does not test the tree there; it tests the fallback. On Windows the tree kill is shared by S44 and S27d through `kill_tree`, so no single-row plant exists. A scratch mutant without `/T`, run once on the Windows laptop, shows both cases failing; see the PLAN's pass-2 record. The owner is told of the gap.)*
  * **S26b's plant** (`exe = argv[0]`) failed S67. It becomes `exe = resolve_executable(argv[0], cwd) or argv[0]`, so the lookup still runs and only the not-found wording is lost.
  * **S26's plant** (the `CAUGHT` line from the first output line) failed S67's assertion of the line. S67's case now asserts only `CAUGHT p [S67]:`. The line is S26's to assert.
* **S67's lookup, in-row.** A relative `PATH` entry, such as `.` or `bin`, was resolved against the tool's own working directory, against S67's "never in the tool's working directory". Only absolute `PATH` entries are searched now, and an unset `PATH` falls back to `os.defpath`. S67's case gains a second input: `.` on `PATH`, with the tool's working directory holding an executable named in the command but `dir` not holding it. That input expects the baseline's `cannot run <name>`, exit 2.
* **FU10 is wider than recorded, out of the rows (unsafe direction).** It is not only a re-executed Go test binary. Any Go child process whose crash went through `recover` and a re-panic, such as a command-line tool a test builds and runs, prints the marker and a stack. If its stderr is passed through and lands after the failed test's last `--- FAIL:` line, it passes as a real panic. FU10 and `docs/architecture.md` say so now. It goes to the owner.
* **Follow-ups, out of the rows:**
  * **FU11:** on a command plant's timeout, `kill_tree` returning `False` (a tree that would not die) is reported as a plain timeout, not with the stuck process named, as `setup` does (S48).
  * **FU12:** a baseline clone that cannot be removed is a stderr line, and the run goes on; `--keep` keeps no baseline clone. Neither is decided.
  * **FU13:** `check_dirs` and `no_go_mod` look at the base, not at a clone, so a `setup` that creates an empty `dir` passes `check_dirs`. Git carries no empty directory, so the command then fails with `cannot run`.
* **The PLAN's pass-2 entry** named the rows S71 and S72. They are S67 and S68.

## Amendment O — 2026-12-01: the shards move to P2a

P2a pass 2's single-job Windows `--full` would run about 3.5 hours (the PLAN's entry "the Windows `--full` run reported hung"). The owner ruled (AskUserQuestion, 2026-12-01), exact: **"Build P4's shards now; run them between other gates (Recommended)"**. Option text: "`--shard i/n` lands in P2a instead of P4 (already designed: 8 Windows shards of ~45 min); other streams' Windows gates run in between instead of waiting 3.5 h."

### O1 — S63 and J4 move from P4 to P2a

* Row S63 and J4's design move from P4 to P2a: the flag, the assignment `k % n == i - 1`, bad usage, and the `self-test: shard i/n` line.
* H1 lists S63 under P2a and no case row under P4.
* P4 keeps only the CI jobs, which use the flag.
* S63's case also checks the real table. For every `n` from 1 to 9, the shards' plant sets are disjoint and their union is every index of `SELF_PLANTS`, so no plant runs twice or never. Every shard runs every case clean, so the case set of each shard is the whole set.
* The refusals are checked with S49's child marker set, so a planted script that skipped the refusal would stop at once ("does not run inside S49's child"), not run a whole self-test.

### O2 — Shard counts, recomputed (supersedes J4's table and its pass-4 note)

* **Inputs:** J4's rule, at `R` = 77 cases (P2a's 76 and S63). Per case run, from P2a pass 2's runs:
  * this Mac: 4,306 s / 6,000;
  * the Linux machine: 2,281.5 s / 6,000;
  * the Windows laptop: about 12,300 s, measured short of its end (the coordinator's estimate, consistent with the run's 10,756 s at S67). Its case runs are taken as 6,000 × 3,192 / 4,032, the Windows-to-POSIX ratio of P1b's final runs.

| OS | `c_os` (s per case run) | `n` | Plants per shard (at most) | `R_shard` | Expected | `B_shard` | `timeout-minutes` |
| :--- | :--- | :--- | :--- | :--- | :--- | :--- | :--- |
| Windows | 2.589474 | 13 | 6 | 539 | 1,396 s | 2,792 s | 47 |
| macOS | 0.717667 | 3 | 26 | 2,079 | 1,492 s | 2,985 s | 50 |
| Linux | 0.380250 | 2 | 39 | 3,080 | 1,171 s | 2,343 s | 40 |

* **Windows needs 13 shards, not 8.** The ruling's "8 Windows shards of ~45 min" came from pass 3's times. With P2a's command cases, 8 shards would each budget about 4,000 s, over J4's 3,000 s rule. The rule is kept and `n` follows it.
* **P2a's runs use these counts.** On Windows, the 13 shards go one at a time: the next is queued only when the previous finishes, so other streams' tickets run in between.
* **The cancelled run.** The coordinator records that the "hung" report on the Windows run was wrong: it was slow. The cancellation cost about 3 hours of runtime.

*(2026-12-01, the shard review: the table above counts cases as plants. The table has 81 self-plants against
77 cases, because S61 has five, so `R_shard = C × (1 + ceil(P / n))` with `C` = 77 and `P` = 81. Recounted:
Windows `n` 14 (at most 6 plants a shard, `B_shard` 2,792 s, 47 minutes), macOS `n` 4 (21; 2,432 s; 41), Linux
`n` 2 (41; 2,460 s; 41). These are the counts for CI. P2a's own runs were already under way with 13 on Windows and
3 on macOS. Any `n` covers every plant once, so their coverage stands. Their budgets keep a margin of about 1.9
over the expected time, by the review's reading.)*

## Amendment P — 2026-12-16: the claims checker first, for gobble-cli's g10 (accepted)

*(2026-12-16: Amendment P accepted by the owner, AskUserQuestion, relayed by the coordinator. The question: "go-shared 0004 Amendment P (the claims checker, `check_claims.py`, for gobble's g10): rows C22 to C40, none open, with your DN4 and DN5 rulings in. The PLAN runs P3a next, before P2b. 0076 P7 also needs a gobble records-and-scripts commit after P3a: the evidence helpers, `reground.py`, and the fetched pages kept outside git. Accept and build?" The answer, quoted exactly with its label: **"Accept; build P3a next (Recommended)"**.)*

~~**Status: proposed.**~~ **Status: accepted, 2026-12-16.** ~~Row C35 is open, and DN4 and DN5 are open decisions.~~ *(2026-12-16, delta check: DN4 and DN5 were ruled the same day, rows C40 and C35, with C39 the retire rule; no row is open.)* Until the owner accepts this amendment and rules them, Amendments A to O govern and nothing here is built. Its sections are
numbered AP1 to AP9, to keep them apart from the PLAN's phases.

### AP1 — The owner's ruling, and its row

The owner ruled on gobble-cli's gate g10 on 2026-12-16 (AskUserQuestion, relayed by the coordinator). The exact label: **"Build the checker first"**. The relay sums the option up as "a go-shared
record and `check_claims.py`, then 0076 P7 runs g10". ~~The option's full text was not in the brief this amendment was written from; the coordinator adds it here before acceptance.~~ *Added by the coordinator, 2026-12-16:* the question put to the owner: "Gate g10 (`python3 scripts/check_claims.py` over the 0076 PLAN) has been named in every 0076 phase since P1. The script does not exist in gobble or go-shared, and P1's promised amendment pointing to go-shared's record was never written (PLAN:1224-1226 still say 'open, pending go-shared'). How should the records handle g10?" The chosen option's full text: "A go-shared record and a check_claims.py, then P7 runs g10. Adds a record, a build and a review before P7." The two options not chosen: "Record it never ran; drop it (Recommended)" and "Build it later, run it back". The question's premise that no go-shared record existed was wrong: this record's A9 and rows C1-C21 had designed the checker since 2026-11-29, so the ruling is carried out by this amendment, not by a new record.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| C22 | the ruling, 2026-12-16, "Build the checker first": gobble-cli's 0076 P7, or any later 0076 phase, reaches its gate g10 | g10 runs go-shared's `scripts/check_claims.py` from the sibling checkout, at or after the commit that implements P3a, with AP7's arguments, as two commands (DN5: g10a pinned, g10b `--rev gobble-cli=HEAD`). The phase's execution record quotes the run's first line, `check_claims.py: go-shared <rev>`, with no `dirty`. 0076 P7 runs no gate before that commit exists. | not a case: the PLAN's P3a step 6b, AP7's command on a scratch clone of gobble-cli at its HEAD, its exit code and `FAIL` lines recorded, each `FAIL` placed as a moved or a gone anchor by C24's text; and P3a's parity step 6 | in that clone, a copy of 0076's PLAN with G1's Location moved by one line and K38's anchor renamed, the plant gobble's P0 used (gobble-cli `docs/decisions/0076-PLAN-minion-sub-agents-on-any-model-over-in-process-acp.md:6197` at `3e16518`): exit 1, and the planted run's `FAIL` lines are the unplanted run's plus exactly two, G1 and K38 |

*(2026-12-16, review minor.)* C22's own plants are those two changes, G1's Location and K38's anchor, made together in one copy; the pass condition is the two added `FAIL` lines. ~~gobble-cli's 0076 R468 carries its own plant, one row, in gobble's record. It is a different plant: it is not C22's, and neither stands for the other.~~ *(2026-12-16, delta check:)* gobble-cli's 0076 R468 has since been aligned to the same two changes, G1 and K38 (its review fix); the two records name one plant, each from its own side.

### AP2 — Why this is an amendment to this record, not a new pair

* This record already decides the claims checker. The owner ruled DN1 "One checker for both formats" (A1). A9 designs the checker, rows C1 to C21 and B7's C3b, C7b, C17b and C19b decide it, and T2
  times its self-test. Phases P3a and P3b build it (B9, H1). A14 gives gobble its change text, g10 included.
* Neither phase is built. HEAD `e4deec5` ends at P2a (the PLAN's "P2a pass 3 execution record"), and `git cat-file -e HEAD:scripts/check_claims.py` exits 128 (2026-12-16).
* gobble's records call that record pending: 0076-PLAN `:1225-1226` and `:5381` ("open, pending go-shared's record") and 0076-MADR R288 (`:1850`), at gobble-cli `3e16518`. Both this record's Amendment
  A and gobble's Amendment 13 are dated 2026-11-29. gobble's records were never amended to cite A9, so "pending" is stale, not true.
* A new pair would decide the same checker a second time, against A9. `python3 scripts/check_records.py --next` prints `0005`; this amendment takes no number.

### AP3 — What a claim is, in gobble's records

All of this is read from gobble-cli's `docs/decisions/0076-PLAN-minion-sub-agents-on-any-model-over-in-process-acp.md` at `3e16518`, abbreviated "0076-PLAN" here.

* **The gate.** g10 is `python3 scripts/check_claims.py docs/decisions/0076-PLAN-minion-sub-agents-on-any-model-over-in-process-acp.md`, run on this macOS machine (0076-PLAN `:187`). Every phase also
  starts with it ("Re-ground first", `:129-131`).
* **What it checks.** Verification (`:5556-5558`): "The evidence index below is checked by `check_claims.py` …, each row's anchor on its pinned line, each spec copy's SHA-256, each run's output". The
  tool's test (`:1225`): "two false rows in a temporary copy, each a `FAIL` line, and exit 1". That is row C14.
* **A claim is one row of the table under the heading "Evidence index"** (`:5790-5792`), whose header is `| Id | Claim | Location | Anchor | Revision | Mark |`. Nothing else in 0076's records is a
  claim for g10. Its row map, test names and tables are checked by other scratch tools: `check_rows.py`, `check_plan_rows.py`, `check_refs.py` and `table_shape.py` (`:6198`).
* **The index at `3e16518`.** It holds 356 rows in one table, with no marker line, no malformed row and no duplicate id. Its ids are G (173), K (39), W (64), E (35), D (20), M (11), V (8) and L (6).
  Each row is one of three Marks:

| Mark | Rows | Location | Revision | The claim holds when |
| :--- | :--- | :--- | :--- | :--- |
| `read` | 249 | `path:N` | `` <name> `<rev>` `` in 246 rows: gobble-cli `c447458` (170), acp-go-sdk2 `v1.38.0` (39), dotfiles `a50536d` (20), magic-cli-remote `5ace3995` (11), go-llmprovider-sdk `v1.35.0` (6); `gobble-cli working tree` in 3 rows (G171 to G173) | line N of the file, read at that revision, holds the Anchor |
| `fetched` | 72 | `<URL>:N` | `` fetched <date>, sha256 `<16 hex>` `` | the fetched copy's SHA-256 begins with those 16 digits, and its line N holds the Anchor |
| `run` | 35 | a command: `git` (30) or `python3 -I` (5), with placeholders `<gobble>` (15 rows), `<scratch>` (5), `<dotfiles>` (3), `<acp-go-sdk2>` (2), `<go-llmprovider-sdk>` (2), `<gomodcache>` (2) and `<magic-cli-remote>` (1) | a host and a date (`this Mac, 2026-11-29`): a note, never read | the Anchor holds of the run: `exit=N` (6 rows), `(empty)` (2), `^prefix` (2) or text in the output (25) |

* **A claim holds at its pinned revision, not at HEAD.** The 170 gobble rows are pinned at `c447458`, the tag `v0.12.0` and P0's base. g10 as written therefore passes on them for as long as that
  commit exists, whatever HEAD's lines hold. Drift at HEAD is "Re-ground first"'s to find, and from P4a on it was found by hand (0076-PLAN `:6533`, `:1906-1907`). C35 and DN5 hold this question.
* **The shapes match A9's index format**: its three Revision kinds and `run`, its four anchor kinds and its two commands. A9 leaves undecided the Mark values `read` and `fetched` (C25), the fetched
  copies' layout (C34), and the inputs AP6 lists.
* **gobble's draft still exists.** It is `<scratch>/g0076/tools-draft/check_claims.py`, under the user's cache directory on this macOS machine, read 2026-12-16; its SHA-256 begins `b07819b0618769e9`,
  as this record's front matter says. So P3a's parity step 6 can run. The 21 fetched pages 0076 cites are in that session's scratch directory too, in the layout C34 decides.

### AP4 — Decisions

Each is a row in AP5. Where the draft does otherwise, its line is cited (`check_claims.py:N` in the draft).

* **Marks and Revisions (C25).** A Mark is `read`, `fetched` or `run`. A `read` row's Revision is `` <name> `<rev>` `` or `<name> working tree`, and a `fetched` row's is `` fetched <YYYY-MM-DD>,
  sha256 `<16 hex>` ``. A `run` row's Revision is a note. An empty Id, Location or Anchor cell makes the row malformed. The draft skips a row with an empty Id as if it were the header (`:117`).
* **A split table (C25).** A six-cell row after a blank line that ends the index, before the next heading, is reported, not dropped.
* **Locations (C26).** A Location path that is absolute, holds a `..` component, or holds `\` is refused before anything is read, as `plant.py` refuses such paths (D3). *(2026-12-16, Amendment Q: this now holds whole; with C41 and C42 a path read from a tree is also refused after resolving, as `plant.py`'s S40 refuses one, AQ2.)*
* **Missing files and revisions (C23).** `git cat-file -e <rev>^{commit}` runs first, so an unknown revision and a missing file give two different lines.
* **Where an anchor went (C24).** C9's line also names the lines at the same revision that hold the anchor, as C6 does for the marker format. That separates a moved line from a gone anchor, which is
  what gobble's re-grounds record (0076-PLAN `:6177-6181`).
* **Run rows (C27 to C29; amends A9).** The cell is split with `shlex.split` first, and each placeholder is then replaced inside each argument. On POSIX, `shlex.split` drops a `\` and splits at a
  space, so A9's order, substitution before the split, breaks every Windows path. That includes each self-test fixture path on A11's `windows-2025` runner. The draft has that order (`:151-153`). A
  `<name>` token left after substitution fails the row unrun. A run past its limit is a `FAIL`, and its process tree is killed as `plant.py`'s `kill_tree` does; the draft passes no timeout (`:158`).
* **Encodings (C31).** A record that is not UTF-8 is exit 2, A9's "unreadable record"; the draft prints `FAIL` and exits 1 (`:232-235`). A file a row reads is decoded with replacement.
* **Lines (C32).** A file is split on `\n` only, with one trailing `\r` dropped, so line N is git's line N. The draft uses `str.splitlines()` (`:139`), which also splits at a form feed, the file,
  group and record separators, NEXT LINE, LINE SEPARATOR (U+2028) and PARAGRAPH SEPARATOR (U+2029).
* **Cells (C33)** and **fetched copies (C34)** keep the draft's reading (`:84-95`, `:130-135`). The 0076 rows G29, G172 and W1 depend on it, and the 21 fetched pages are already laid out that way.

### AP5 — Rows

Each row's test is a self-test case of the same id unless it says otherwise. Each plant is that row's own `SELF_PLANTS` entry (A10), with its declared neighbours (Amendment C's section C2, not row
C2). C22 is AP1's.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| C23 | an index `read` row whose file is absent at its revision or in the working tree; one whose revision the checkout does not hold | `FAIL <record>: <id> (line N): <path> not at <name> <rev>` (or `… not in <name>'s working tree`); `FAIL …: revision <rev> not in <name>`; the next row is checked; exit 1 | case C23, two inputs | the revision probe removed, so an unknown revision reads as a missing file |
| C24 | an index `read` or `fetched` row whose anchor is not on its line or range | C9's line ends `; found at [M, …]`, every line at the same revision that holds the anchor, or `; found nowhere in <path>` | case C24: the anchor one line down gives `found at [3]`; the anchor deleted gives `found nowhere in a.txt` | the search removed, so every miss reads `found nowhere` |
| C25 | an index row with an empty Id, Location or Anchor; a Mark other than `read`, `fetched` or `run`; a `read` or `fetched` row whose Revision is not its Mark's form; a six-cell row after a blank line that splits the table, before the next heading | `FAIL …: malformed row: <which cell, and why>` for each, and `FAIL <record>: line N: row outside the table` for the split-off row; the next row is checked; exit 1 | case C25, five inputs | the empty-Id row skipped, as the draft skips it |
| C26 | an index Location whose path is absolute (`/a.txt:1`, `C:/a.txt:1`), holds a `..` component, or holds `\` | `FAIL …: malformed location <cell>: <why>`; no file or git object is read | case C26, three inputs | the `\` check removed, so `dir\a.txt:1` reaches git and reads as C23's missing file |
| C27 | a `run` row whose placeholder value holds a space or a `\`, such as a Windows path | the cell is split first, then each `<name>` is replaced inside each argument; the value stays one argument, byte for byte | case C27: `python3 <fix>/argv.py <dir>`, where `<dir>` is a directory named `a b\c` on POSIX and the runner's temporary path on Windows, and `argv.py` prints its argument count; anchor `1 arg` | A9's order: the substitution made before the split |
| C28 | a `run` cell that still holds a `<name>` token (letters, digits, `-` or `_` in angle brackets) after substitution | `FAIL …: placeholder <name> not given (--placeholder <name>=PATH)`; the command does not run | case C28: `git -C <nobody> status` | the check removed, so git runs and the line is git's error |
| C29 | a `run` row's command outlives the run limit: A9's 120 s, which the case lowers to 2 s through the self-test's seam | `FAIL …: timed out after <N> s`; the command's process tree is killed; the next row is checked | case C29: `python3 <fix>/sleep.py`, which records its process id and sleeps 30 s, then a passing row; the recorded process is gone afterwards | the limit not passed to the run |
| C30 | an index `read` row naming a repository that no `--repo` gives and B6's search does not find | `FAIL …: no checkout of <name> (pass --repo <name>=DIR)`; the next row is checked | case C30 | a row whose repository is missing counted as a pass |
| C31 | the record is not UTF-8; a file a row reads (at a revision, in a working tree or a fetched copy) is not UTF-8 | the record: exit 2, stderr `check_claims.py: <record>: not UTF-8 at byte <offset>`, no row checked; a read file is decoded with replacement, so an ASCII anchor on its line passes, with no traceback | case C31, two inputs: a record holding a Latin-1 byte; a fixture file with a `0xff` byte on line 1 and the anchor on line 2 | the record read with `errors="replace"`, so it exits 0 or 1, not 2 |
| C32 | a file holding a form feed or a LINE SEPARATOR (U+2028) inside a line; a CRLF file, as a Windows checkout's working tree is | lines split on `\n` only, one trailing `\r` dropped: line N is git's line N, and the CRLF file reads as its LF form | case C32: a form feed and a LINE SEPARATOR inside line 2, the anchor on line 3; the same file with CRLF endings, as a working-tree row | `str.splitlines()`, so the anchor reads as line 5 |
| C33 | an Anchor cell holding an escaped pipe (a backslash, then a pipe); an Anchor in a double-backtick span that holds a backtick | the escaped pipe is a literal pipe; the outer backticks, and one padding space each side, are dropped; both rows pass on files holding that text | case C33: rows shaped as 0076's G29 and W1 | the unescape of the pipe removed |
| C34 | a `fetched` row whose copy is `<fetched>/<slug>/<slug>.md`, the slug being the URL's path with `/` as `__` and no `.md`; the copy's SHA-256 begins with the row's 16 hex digits; its line N holds the anchor | the row passes | case C34: a row shaped as 0076's W1 | the slug keeps `/`, so the copy is not found |
| C35 | an index `read` row checked with `--rev NAME=REV`, REV not its pinned revision, as "Re-ground first" needs at a phase's base *(2026-12-16, DN5 ruled "--rev for index rows (Recommended)")* | `--rev NAME=REV` applies to the index format: each `read` row whose repository is NAME is read at REV, not at its pinned revision. `fetched`, `run` and working-tree rows are not affected. A row whose anchor is on its line at REV passes. A moved line is `FAIL <record>: <id> (line N): anchor not on <path>:<range> at <name> REV; found at [M, …]` (C24's text, the revision named), and a gone anchor or file is C24's `found nowhere in <path>` or C23's `not at <name> REV`. The run exits 1 when any row fails. It is a second command beside g10, not g10 (AP7). | case C35: a fixture repository with two commits, rows pinned at the first, the anchor of one row moved down a line and that of another deleted in the second. Without `--rev`, exit 0. With `--rev self=HEAD`: exit 1, one `found at [<new line>]` line, one `found nowhere` line, and the unmoved row passes. A `run` row and a `fetched` row in the same record pass in both runs. | `--rev` ignored for index rows, so the second run exits 0 |
| C36 | an index Location whose line part is absent (`a.txt`, `a.txt:`), 0 (`a.txt:0`), non-numeric (`a.txt:x`) or a reversed range (`a.txt:9-3`) | `FAIL <record>: <id> (line N): malformed location <cell>: <why>`; nothing is read for that row; the next row is checked; exit 1. C8 is the marker format's, C25 covers empty cells and C26 the path part. | case C36, five inputs | the line-part check removed, so `a.txt:` raises `IndexError` or passes |
| C37 | a `run` row whose output (stdout and stderr) is not UTF-8 | the output is decoded with replacement and the anchor is matched against it, so an ASCII anchor passes; no traceback. C31 covers files that rows read. | case C37: `python3 <fix>/emit.py`, which writes the bytes `ff 6f 6b 0a`; anchor `ok` | a strict decode, giving a traceback |
| C38 | an index `read` row whose path at its revision is a tree or a gitlink (`git cat-file -t` prints `tree` or `commit`), or, for a working-tree row, a directory | `FAIL <record>: <id> (line N): <path> is not a file at <name> <rev>` (`… in <name>'s working tree`); nothing is read; the next row is checked; exit 1. C23 covers only an absent path. | case C38: a directory path at a held revision, a gitlink path, and a directory in a working tree | the type check removed, so the tree's listing is read as a file, or a traceback |
| C39 | the retire rule for index rows gone at HEAD (DN5): a record holds an `Evidence index` table and, under any heading, a second table whose header is not the index header, with the columns Id, Claim, Location, Anchor, Retired and Reason | only a table whose header is exactly the six-column index header is read (B5), so retired rows are never checked. A row gone at REV that is still in the index fails `--rev` runs by C35. The record's owner moves each such row out of the index into the retired table with the date and reason, keeps its Id (never reused), and leaves moved rows to be refreshed in place. | case C39: a fixture record with a gone row in the retired table and none in the index: `--rev self=HEAD` exits 0; the same record with that row back in the index exits 1 | detection widened to any six-cell table, so the retired rows are read and fail |
| C40 | DN4's ruling, 2026-12-16, "P3a next, before P2b (Recommended)": the phase order | the run order is P1a, P1b, P2a, P3a, P2b, P2c, P3b, P4; H1 lists the phases in that order | not a case: G-rows, `tools/check_rows.py --phase P3a` over this MADR, which asks for P1a, P1b, P2a and P3a's cases and for none of P2b's | a scratch copy of the MADR with H1's P2b row before P3a's: the same command prints `FAIL <row>: no case` for P2b's rows, exit 1 |
| O6 | a test name claimed to exist, outside an evidence-index row | out of scope: in 0076 a claim is an index row (AP3), and its row-map tests are checked by its own tools (0076-PLAN `:6198`). Inside the index, a test is a `read` row whose anchor is the test's `func` line. | none | none |
| O7 | a "built at commit" claim | out of scope as a kind of its own: a `run` row states it, `git -C <gobble> merge-base --is-ancestor <commit> HEAD` with `exit=0`, as 0076's E5, E29 and E34 do | none | none |
| O8 | a `run` row whose command needs a helper outside every repository: 0076's E14, E21, E22, E26 and E28 (`<scratch>/fallback_text.py`, `bytes_of.py`, `lines.py`, `<scratch>/empty-hooks`) | out of scope for this tool: it runs the command when `--placeholder '<scratch>=…'` names the directory, and C28 fails the row when not. Whether those helpers are committed is gobble's question (AP9). | none | none |

*(2026-12-16, Amendment Q: rows C41 to C45 are added to P3a; the counts below are updated by AQ5.)*

**Counts.** H1's P3a row gains the case rows C23 to C34 and the other row C22. Its out-of-scope row gains O6 to O8, so H1 mapped 141 rows. *(2026-12-16, rulings and review: DN5 makes C35 a case, C36 to C39 are cases, and C40 is an other row, so H1 maps 146 rows.)* `check_claims.py` now has 42 case rows: P3a's 30 (the 25 above and C35 to C39) and P3b's 12. B2's `R_final` for T2 is the whole tool's matrix, `42 × 43` (it was `37 × 38`). The Consequences' comparison is P3a's own matrix, `30 × 31` against `13 × 14` (A12's P3a): the two numbers measure different things, and T2 uses the first.

### AP6 — The inputs, each to its row

| Input | Row | Status |
| :--- | :--- | :--- |
| a record path that does not exist, or is not a file | C2 | decided (A12) |
| a record with no index rows | C4 | decided (A12) |
| a moved line | C9, C24 | decided; C24 is new |
| a missing symbol: the anchor gone from the file | C9, C24 | decided; C24 is new |
| a missing file; an unknown revision | C23 | new |
| a repository with no checkout | C30 (index), C7 (marker) | new; C7 decided |
| a row with no claim: an empty Id, Location or Anchor | C25 | new |
| a malformed table: a row of other than six cells, a duplicate id | C13 | decided (A12) |
| a malformed table: an unknown Mark or Revision form, a table split by a blank line | C25 | new |
| a record that is not UTF-8; a cited file that is not UTF-8 | C31 | new |
| Windows: a path in a placeholder value | C27 | new |
| Windows: `\` or a drive letter in a Location | C26 | new |
| Windows: a CRLF working tree; a line separator inside a line | C32 | new |
| a fetched copy: wrong digest, missing, no `--fetched` | C11 | decided (A12) |
| a fetched copy: where it is looked for | C34 | new |
| a `run` row: each anchor, a disallowed command, a `;` | C12 | decided (A12) |
| a `run` row: an unmapped placeholder; a hang | C28, C29 | new |
| two false rows: two `FAIL` lines and exit 1, 0076's "(tool)" row | C14 | decided (A12) |
| an escaped pipe; a double-backtick anchor | C33 | new |
| a missing test, outside the index | O6 | out of scope |
| a "built at commit" claim | O7 | out of scope |
| a helper outside every repository | O8 | out of scope |
| a pinned row's line drifting at HEAD | C35 | decided (DN5, 2026-12-16) |
| an index Location with no line part, 0, a non-number or a reversed range | C36 | new |
| a `run` row whose output is not UTF-8 | C37 | new |
| an index path that is a tree, a gitlink or a directory | C38 | new |
| an index row gone at HEAD | C35, C39 | decided (DN5); the retire rule is C39 |
| the phase order | C40 | decided (DN4, 2026-12-16) |
| Python older than 3.12; no `git` | C1, C21 | decided (A12) |

### AP7 — How gobble-cli's g10 runs it

gobble runs go-shared's plant tool today from the sibling checkout, by hand, with no Makefile target. 0076's H4 says "g11 uses go-shared's `scripts/plant.py` from its sibling checkout" (0076-PLAN
`:3129`). Its execution records name the commit each run used, for example "go-shared's `plant.py` at `e4deec5`, `run-heavy` on this Mac, from the working tree" (`:6980`). That is D11's contract,
`GO_SHARED ?= ../go-shared`. g10 follows it. *(2026-12-16, DN5 ruled: g10 is two commands, g10a below, pinned, and g10b, the same command with `--rev gobble-cli=HEAD` added, which re-reads the 170 gobble-cli index rows at HEAD. g10b fails by design wherever a line moved or an anchor is gone (C35), so a phase runs it first to find what to refresh in place and what to retire (C39), and it exits 0 only once that is done. g10a is C22's pass condition at every phase; g10b is run at each phase's base, "Re-ground first".)* From gobble-cli's root:

```text
# g10a
python3 ../go-shared/scripts/check_claims.py docs/decisions/0076-PLAN-minion-sub-agents-on-any-model-over-in-process-acp.md \
  --format index --repo gobble-cli=. --repo dotfiles=<dotfiles> --fetched <fetched> \
  --placeholder '<gobble>=.' --placeholder '<acp-go-sdk2>=<acp-go-sdk2>' \
  --placeholder '<go-llmprovider-sdk>=<go-llmprovider-sdk>' --placeholder '<magic-cli-remote>=<magic-cli-remote>' \
  --placeholder '<dotfiles>=<dotfiles>' --placeholder '<scratch>=<scratch>' --placeholder '<gomodcache>=<gomodcache>'

# g10b: the same arguments, and one more
  --rev gobble-cli=HEAD
```

* Each right-hand `<name>` is that checkout's or directory's path on the host, given by the person running the gate and never written in a record.
* `--repo gobble-cli=.` makes a scratch clone check itself, not the live checkout beside it (B6's stale-sibling warning). `--format index` keeps a marker line pasted into the PLAN from changing what
  is checked (B5).
* On this macOS machine, B6's search from gobble's checkout finds go-llmprovider-sdk and magic-cli-remote beside it and acp-go-sdk2 one level up. dotfiles is in neither, so g10 names it. A scratch
  clone has no siblings, so there every repository is passed with `--repo`.
* Without the `--fetched` and `--placeholder` arguments, the run fails by design: C11 for the fetched rows, C28 for the run rows, C30 for dotfiles.
* The first output line, `check_claims.py: go-shared <rev>`, is quoted in the phase's execution record (A9, D11).
* A14's `check-claims RECORD=…` Makefile target is gobble's option, not this record's requirement.

### AP8 — Decisions, ruled 2026-12-16

The owner ruled both open decisions on 2026-12-16 (AskUserQuestion, relayed by the coordinator). The original options are kept as written under each; the ruling governs, and each is a decided row in AP5.

* **DN4 — Where P3a runs among this record's phases. Ruled: "P3a next, before P2b (Recommended)"; row C40.** The ruling puts the checker before gobble's 0076 P7; the question was where it goes relative to P2b and P2c.
  1. **P3a next, before P2b (Recommended; chosen).** g10 needs only the index format, which P3a builds. P3b (the marker format, `--changed`, `--fixes`, `--plants`) serves the SDK's retirement, and gobble
     needs none of it. Cost: P2b and P2c wait one phase. Meanwhile, `race` and `host` plants stay hand-run on the Linux machine, as gobble already runs them (0076-PLAN `:7070`). P3a's T2 measurement
     on three hosts queues ahead of P2b's. H1's phase rows are put in the new run order, so `check_rows.py --phase P3a` does not ask for P2b's cases (done, H1's note of 2026-12-16).
  2. **P3a and then P3b, both before P2b.** The checker lands whole, with its guide. Cost: P3b's 12 cases and its SDK parity run sit in front of P2b, and gobble needs none of them. Tool-run `race`
     plants wait one phase more. H1 is reordered as under option 1.
  3. **The order as written: P2b, P2c, then P3a.** Cost: g10 waits two phases (P2a alone took three passes). 0076 P7 either waits or runs g10 by hand again, against the ruling's "first".
* **DN5 — Row C35: index rows at another revision. Ruled: "--rev for index rows (Recommended)"; rows C35 and C39.**
  1. **`--rev NAME=REV` applies to index `read` rows too (Recommended; chosen).** Rows of that repository are read at REV, not at their pinned revision. With C24's text, `--rev gobble-cli=HEAD` lists each
     moved line with its new line, and each gone anchor, which is what "Re-ground first" records. C35 becomes a P3a case; C15, the marker half, stays in P3b. Cost: one case and one plant in P3a, and, for
     rows that cannot be refreshed because they are gone at HEAD, the retire rule (C39). A
     `--rev` run fails by design wherever a line moved, so it runs as a second command beside g10, not as g10 (AP7's g10b). gobble refreshes its 170 rows pinned at `c447458` once, at P7's base.
  2. **Index rows only at their pinned revisions, as A9 is written.** C35 becomes out of scope. Cost: g10 passes on those 170 rows for as long as `c447458` exists, whatever HEAD holds. Drift at HEAD
     stays found by hand or by a scratch script, as it has been since 0076's P4a.
  3. **A `--reground BASE` mode** that maps every pinned line to HEAD and reports held, moved, gone or ambiguous. A scratch script of 2026-12-16 does this, and found 25 held, 52 moved and 10 gone
     among 87 of 0076's citations. Cost: a new mode with four verdicts, its own rows, cases and plants, and a second output format; larger than option 1, and its ambiguous verdict needs a rule of its
     own.

**The retire rule (C39), for rows gone at HEAD.** The 2026-12-16 scan found 10 of 87 citations gone. A gone row cannot be refreshed, so it would fail every `--rev` run for good. What the checker reports: C35's `found nowhere in <path>` or C23's `not at <name> REV`, exit 1. What the owner of the record under check does, at the phase whose base the run is made: moves the row out of the Evidence index into a table headed Id, Claim, Location, Anchor, Retired, Reason, under a heading of the record's choosing, with the date and why it is gone; keeps its Id and never reuses it; and amends any sentence in the record that cites the row as live evidence. The checker reads only a table whose header is the index header (B5), so the retired table is never checked and g10b can exit 0. Rows that moved are refreshed in place, not retired.

### AP9 — What gobble-cli's 0076 needs once P3a lands

This is text for gobble's own records; this repository writes nothing there. Lines are at gobble-cli `3e16518`.

1. **R288** (0076-MADR `:1850`; 0076-PLAN `:1226`, `:5381`): a dated note. "go-shared's record" is go-shared `docs/decisions/0004-MADR-house-the-plant-tool.md`: Amendment A, with A9 (the checker) and
   A14 (gobble's change text), both 2026-11-29, and this Amendment P. It was written, not pending. The plant tool is built (`02b9b00`, `9b49120`, `e4deec5`) and gobble has used it since P4a.
2. **P1's promised amendment** (0076-PLAN `:1184`, `:1224-1226`). R96's test is go-shared's `plant.py --self-test`, its cases S7, S8, S9, S11 and S13, at or after `9b49120` (P1b). The "(tool)" row's
   test is go-shared's `check_claims.py --self-test`, case C14, at or after P3a's commit. R288's test is AP7's g10 run with C22's plant. P1 then closes.
3. **g10** (0076-PLAN `:187`): AP7's command replaces `python3 scripts/check_claims.py …`; its host stays this macOS machine.
4. **"Re-ground first"** (0076-PLAN `:129-131`): as DN5 rules (option 1, 2026-12-16). It is g10a plus g10b (AP7), the rows that moved are refreshed in place, and the rows gone at HEAD are retired by C39's rule.
5. **Gate lines.** The "g10 not applicable (no `scripts/check_claims.py`)" lines from P5c on stay as history. P7's Gates line names g10 with go-shared's checker, and P7's execution record quotes its
   first line.
6. **Rows that need scratch helpers** (O8: E14, E21, E22, E26, E28; and E22 and E28's `<gomodcache>`). Either commit their helpers under gobble's `scripts/`, with a dated note per row, or restate each
   as a `read` row. Also name where the 21 fetched pages are kept, for `--fetched`. *(2026-12-16: the owner ruled this for gobble's 0076, "Commit helpers, keep pages (Recommended)": the helpers are committed under gobble's `scripts/` and the fetched pages are kept in a named durable place; gobble's records carry the row.)*
7. **Docs left open in P1** (0076-PLAN `:1229`): `AGENTS.md`, `docs/guides/developing.md` and `docs/architecture.md`'s `scripts/` row point at go-shared's two scripts.

### Consequences of Amendment P

* Good, because g10 has a checker built for it, with every input gobble's index holds decided and tested: 17 new cases (C23 to C39), each with its own plant, and `--rev` finds drift at HEAD that a pinned run cannot.
* Good, because Windows paths and line separators are decided before the three-OS CI (A11) meets them, not after a red run.
* Neutral, because the contract is the draft's wherever the draft is sound; each difference in AP4 comes from a defect the draft shows or an input it leaves undecided.
* Bad, because P3a grows from 13 to 30 cases (DN5 option 1 and C36 to C39 included), and its `--full` matrix grows with the square: 30 × 31 case runs against 13 × 14, about 5.1 times as many. T2's budget is the whole tool's, `42 × 43` (AP5's Counts).
* Bad, because a `--rev` run fails by design, so a phase runs two commands and edits its record's index before g10b passes (C39).
* Bad, under DN4 (ruled option 1), because `race` plants stay hand-run on the Linux machine for one more phase.

## Amendment Q — 2026-12-16: P3a pass 2, reads kept inside their roots, and git calls bounded (accepted)

**Accepted by the ruling below, 2026-12-16.** The owner chose this amendment's content as the option's text, so it is decided as written. Its sections are numbered AQ1 to AQ5. Where it
amends a row of Amendment A or P, the row is kept as written, with a dated note in place.

### AQ1 — The owner's ruling, and what it rules on

The coordinator's code review of P3a pass 1 (`scripts/check_claims.py`, uncommitted, at HEAD `6a3c188`) found reads that can leave their roots, which no row covers. The owner ruled on
2026-12-16 (AskUserQuestion, relayed by the coordinator), the label exact: **"Pull in: P3a pass 2 (Recommended)"**. The question put: reads can escape their roots, which no row
covers: a working-tree row follows a symlink outside the repository (`link -> ../secret.txt` passed); a fetched-page URL path with `..` reads outside the `--fetched` directory; a
repository name of `..` resolves to the parent; also git calls have no timeout (a partial clone can hang g10) and `--placeholder` does not check its `<name>` form. The option chosen,
exact: "A dated 0004 amendment adds rows for all three (paths kept inside their root after resolving, repo names `.`/`..` refused, git-call timeouts, placeholder form), each with a
case and plant; a fresh builder does pass 2 with the reviewer's doc fix; then a delta review."

The review's evidence, in pass 1's script (lines as the review cites them):

* `:511-517`: a working-tree row reads `repo / rel` and follows every symlink in it.
* `:314-320`: a fetched copy's slug, `path.replace("/", "__")`, is not checked for `..`, `\` or a drive letter.
* `:88`, `:491-494`: a repository name matches `[\w.-]+`, so `.` and `..` are accepted, and `Record.repo` builds `base / name`.
* `:433-435` and `toplevel` and `revision`: git runs with no timeout.
* `:181-188`, `:323-326`: a `--placeholder` NAME is not checked for the `<name>` form; `substitute` replaces its text wherever it appears in a command.
* Minor, `docs/architecture.md:226-227`: `(empty)` is described as "exit 0 with no output" and `^text` as "every output line"; the script checks standard output only, and only its
  non-empty lines (`:383`, `:393`; its docstring `:31-32` is right). Fixed in the doc in P3a pass 2; no row, since the script is right.
* Open, C9: its Outcome reads `anchor not on line …`, while the tool prints C35's form. AQ2's last item.

The reviewer's recommendation, followed by AQ2: one path rule, resolved after symlinks and tested with `is_relative_to` against its root, as `plant.py`'s `inside()` already does for its
clone (D2, S40).

### AQ2 — Decisions

* **One path rule (C41, C42).** A read from a directory tree resolves `root / rel` with every symlink, and on Windows every junction, and reads it only when the result
  `is_relative_to` the resolved root. A path that cannot be resolved is refused. This is `plant.py`'s rule (D2, S40), applied to the two trees this tool reads by path: a checkout's
  working tree and `--fetched`. A link that stays inside its root is followed as before. Reads at a revision go through `git cat-file`, which never follows a link, so they need no rule.
* **Working-tree rows (C41).** `FAIL <record>: <id> (line N): <path> resolves outside <name>'s working tree`; nothing is read. The check comes first, so a dangling link that points
  outside is refused too, and C23's and C38's lines are unchanged for paths inside.
* **Fetched copies (C42).** Before the copy is read, the slug is refused when it is `.` or `..`, holds `\`, or starts with a drive letter, on every system alike, as C26 refuses
  Locations; then the copy's path `<slug>/<slug>.md` must resolve inside `--fetched`. A slug holding `..` beside other text, such as `a__..`, is one directory name and is not refused.
  The line is `FAIL …: fetched copy of <URL> refused: <why>`.
* **Repository names (C43).** A Revision's (or a marker row's) repository name must be one directory name: not empty, not `.` or `..`, and holding no path separator.
  `FAIL …: repository name '<name>' refused: a repository is one directory name, not . or ..`, checked before `--repo`, `self` and B6's search. "Resolves outside the search base" is
  read on the name, not through links: a sibling that is itself a symlink to a checkout elsewhere is still found, as B6 has always found checkouts.
* **Git calls (C44).** Every git call the tool makes (the commit probe, `ls-tree`, `cat-file`, the top-level and the revision line) runs through one runner, in a process group of its
  own, with its output in temporary files, limited to `GIT_TIMEOUT` seconds and killed with its process tree, as `run` rows are (C29). The row's line is
  `FAIL …: git <subcommand> timed out after <N> s`. After one timeout in a checkout, git is not run there again: that checkout's later rows fail at once with
  `not run: git <subcommand> timed out after <N> s earlier in this checkout`, so a hung partial clone costs one limit, not one per row. A timeout finding the record's top-level fails
  the rows that read `self` (`…, finding the record's top-level`), and one finding this script's revision makes the first line `check_claims.py: go-shared unknown (<why>)`.
  * **The limit's value, by T2's logic.** T2 (B2) sets a budget at twice the slowest measured cost. Measured on this Mac with pass 1's script, g10a and g10b on a scratch clone of
    gobble-cli each made 173 git calls, the slowest 0.029 s and 0.025 s; the Windows laptop's T2 cost per case run is 2.9 times this Mac's (0.607097 / 0.209032 s, P3a pass 1), so
    about 0.08 s there. Twice that, 0.17 s, would fail a cold cache or a loaded host, and it cannot size the hang the review names: a partial clone fetching a missing object is network
    time that no local run measures. The limit is therefore A9's 120 s, the record's existing limit for one `git` process in a `run` row, over 700 times T2's figure on the slowest host.
    `GIT_TIMEOUT = 120`; case C44 lowers it to 2 s through the self-test's seam, as C29 lowers `RUN_TIMEOUT`.
* **Placeholder names (C45).** Each `--placeholder` NAME must be `<name>`, letters, digits, `-` or `_` in angle brackets (C28's form). Any other NAME is bad usage, exit 2, stderr
  `check_claims.py: --placeholder wants <name>=VALUE, not '<NAME>': …`, and no row is checked. A bare `gobble=.` would otherwise replace the text `gobble` inside `gobble-cli`.
* **C26's "as `plant.py` refuses such paths" now holds.** With C41 and C42, a path this tool reads by path is refused lexically (C26, C42) and after resolving (C41, C42), as `plant.py`
  refuses an edit's file lexically (D3) and after resolving (S40).
* **C9's text (the review's open item).** C9's Outcome, `anchor not on line …`, was written before C24 and C35 fixed the line. The tool prints C35's form,
  `anchor not on <path>:<range> at <name> <rev>`, with C24's suffix, and `… in <name>'s working tree` or `<URL>:<N> in its fetched copy` for the other two kinds (P3a pass 1's deviation
  entry). C9's case checks that form. A dated note at C9 says so; its cell is otherwise kept.

### AQ3 — Rows

Each row's test is a self-test case of the same id, and each plant is that row's own `SELF_PLANTS` entry, with its declared neighbours.

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| C41 | an index working-tree row whose path, resolved through symlinks (and junctions on Windows), leaves its repository: a directory link to a directory outside it; on POSIX also a file symlink `link.txt -> ../outside/secret.txt` | `FAIL <record>: <id> (line N): <path> resolves outside <name>'s working tree`; nothing is read; the next row is checked; exit 1. A link that stays inside is read as before. | case C41: `linkdir/secret.txt:1` through a directory link to a directory outside the fixture (a symlink on POSIX, a junction on Windows, which needs no privilege), and on POSIX `link.txt:1`, each its own record and `FAIL` line. A link that stays inside is case C10's input: its good record gains `inlink/inner.txt:1`, through a link to the fixture's own `dir`, which passes (in C41's case it would fail under C10's plant, which reads at `HEAD`) | the containment check removed, so the file outside is read and its anchor passes |
| C42 | an index `fetched` row whose copy's path leaves `--fetched`: a slug that is `.` or `..` (URL path `..`), holds `\`, or starts with a drive letter (`C:/x.md`), or a copy that resolves outside through a link | ``FAIL …: fetched copy of <URL> refused: its slug `..` is . or ..`` (or `… holds a \`, `… starts with a drive letter`, `its path resolves outside --fetched`); nothing is read; the next row is checked; exit 1 | case C42, four inputs, each its own record: `https://example.com/..`, `https://example.com/a\b.md`, `https://example.com/C:/x.md`, and `https://example.com/out.md` whose slug directory is a link to a directory outside; the pages that `..` and `out.md` would reach outside `--fetched` are laid out with the right digest, so a missed refusal of either passes | the resolved-path check removed, so `out.md`'s copy outside is read and passes |
| C43 | an index (or marker) row whose repository name is `.`, `..`, empty, or holds a path separator, so that `<search dir>/<name>` would leave the search directory | `FAIL …: repository name '<name>' refused: a repository is one directory name, not . or ..`; no checkout is looked for; the next row is checked; exit 1 | case C43: rows naming `..` and `.`, run with `--search <fixture>/records --search <fixture>`, where each join is the fixture's own checkout, so an unrefused row passes | the name check removed, so `..` and `.` resolve to the fixture and both rows pass |
| C44 | a git call that outlives `GIT_TIMEOUT` (120 s, AQ2), as a partial clone fetching a missing object can | the call's process tree is killed; `FAIL …: git <subcommand> timed out after <N> s`; the same checkout's later rows `FAIL …: not run: git <subcommand> timed out after <N> s earlier in this checkout` at once; other rows are checked; exit 1. A timeout finding the top-level fails the rows reading `self`, and the first line names a timed-out revision as `unknown (…)`. | case C44, through the self-test's seam (`GIT` a stand-in that hangs on one subcommand and runs git for the rest; the limit 2 s): `cat-file` hung, two records of one checkout in one run: the first record's read row times out and its `run` row passes, the second record's read row is not run, and the stand-in's process is gone afterwards; `rev-parse` hung: the `self` row fails `…, finding the record's top-level`, and the revision line's function, called directly so that C20's plant does not reach the case, gives `unknown (git rev-parse timed out after 2 s)` | the limit not passed to git calls, so the hung call runs its 10 s and the row fails as an unknown revision |
| C45 | a `--placeholder` NAME not of the form `<name>`: a bare `gobble`, `<a b>` with a space, an empty `<>` | exit 2, stderr `check_claims.py: --placeholder wants <name>=VALUE, not '<NAME>': …`; no row is checked | case C45, three inputs, each its own run: exit 2, the usage line, and no `claims:` line | the form check removed, so the run checks its rows and exits 0 |

C26's Outcome stands. *(2026-12-16, Amendment Q: AP4's "as `plant.py` refuses such paths" now holds, AQ2.)* C9's Outcome is noted in place.

### AQ4 — The inputs, each to its row

| Input | Row | Status |
| :--- | :--- | :--- |
| a working-tree path through a link that leaves the repository | C41 | new |
| a working-tree path through a link that stays inside | C41, C10 | new: it passes, and case C10 tests it |
| a fetched URL whose path is `.` or `..`, holds `\` or starts with a drive letter | C42 | new |
| a fetched copy whose slug directory links outside `--fetched` | C42 | new |
| a repository name `.`, `..`, empty, or holding a separator | C43 | new |
| a sibling checkout that is itself a symlink | C43 | decided: found, as B6 finds it |
| a git call that hangs (a partial clone's fetch, a lock) | C44 | new |
| a `--placeholder` NAME without angle brackets, with a space, or empty | C45 | new |

### AQ5 — Counts

H1's P3a row gains the case rows C41 to C45 (note of 2026-12-16 there), so H1 maps 151 rows. `check_claims.py` has 47 case rows: P3a's 35 and P3b's 12. B2's `R_final` for T2 becomes
`47 × 48` = 2,256 (it was `42 × 43`), and `B_claims` is re-measured on the three hosts in P3a pass 2. P3a's own matrix is `35 × 36`.
*(2026-12-16, P3a pass 2's measurement: `B_claims` = 3,826 s, from the Windows laptop's 1,068.3 s for 1,260 case runs; the PLAN's P3a pass 2 record.)*

### Consequences of Amendment Q

* Good, because no row reads a file outside the root it names: a record cannot make the checker read a file of the host's by a link, a URL or a repository name.
* Good, because a hung git call costs one limit per checkout and is a `FAIL` line, not a gate that never ends.
* Neutral, because every input that passed before and stays inside its root still passes: g10a, g10b, C22's plant and the parity run are unchanged (the PLAN's P3a pass 2 record).
* Bad, because P3a grows to 35 cases, and C44's case waits on fixed limits (three 2 s timeouts, and the stand-in's own start): by P3a pass 1's cost per case run, about 9 s of each of its 36 runs in a `--full` run. This Mac's `--full` run went from 197.6 s to 589.6 s, and `B_claims` from 2,193 s to 3,826 s (the PLAN's P3a pass 2 record).

## Amendment R — 2026-12-17: the symbol mode and the Files mode, for gobble-cli's 0089 (proposed, record pass 4)

~~**Status: proposed, 2026-12-17.** Records only: nothing here is built until the owner accepts this amendment, rules DN6 and DN7 (AR11), and approves the PLAN's
Amendment R. Until then Amendments A to Q govern. Its sections are numbered AR1 to AR13. Every row in AR10 is decided except C75 and C76, which are open; O9 to O12 are
out of scope.~~

**Status: accepted, 2026-12-17,** under the owner's ruling "Fix these, my check, then accept (Recommended)": the coordinator checked record pass 4's listed
items in their rows (C68, C69, C74 and P3c steps 6.2 and 6.3; the follow-ups in C58b, C78, C80, C84 and C86) and the `CheckBudget` evidence at gobble-cli
`5cc4f77` and `938fd19`. The record-pass-4 status below is kept as history.

*(2026-12-18, P3c build pass 3, AR17.)* The code review of P3c pass 2 found a blocker and three open questions. The owner ruled, the labels exact:
**"Pass 3: add 3 rows, fix all (Recommended)"**, **"Ratify both; pass 3 follows the order (Recommended)"** and **"Pull in all three"**. Rows C89 to C94 are
added to P3c, each decided by one of those rulings, with its case and its plant; C65's and C77's tests are tightened; C55 gains a note. The amendment stays
accepted: no row is open. Its sections are numbered AR1 to AR17.

*(2026-12-18, P3c pass 3 follow-up, AR17.)* The code review of pass 3 found C93's real-timeout leg untested and C94 comparing spellings. The owner
ruled **"Fix now; full re-runs (Recommended)"**: C93's Test cell gains a leg where go doc itself times out, and C94 compares file identity, each with a
dated note. No row is added and no count moves. The amendment stays accepted.

**Status: proposed, 2026-12-17, record pass 4 (AR16), the last record pass.** The delta check of pass 3 closed pass 3's five fixes and found three plants that
fail a case other than their own (C74's plant (b), C68's and C69's), with four non-blocking follow-ups. Pass 4 is a record failure too. The owner was told and
ruled, 2026-12-17, the label exact: **"Fix these, my check, then accept (Recommended)"** (AR16, its ruling row). AR16 writes each fix and follow-up into its rows. No
row is open, and no count changes. The coordinator verifies each listed item, and then the amendment is accepted, with no further reviewer delta check. Nothing here
is built until then, and Amendments A to Q govern. A case found during P3c or P3d below these rows is a red-first self-test case and a dated deviation, not a record
pass; a finding that breaks a decided row is a stop (AR16).

~~**Status: proposed again, 2026-12-17, by record pass 3 (AR15).**~~ *(Superseded by record pass 4's status above; pass 3's text follows, kept as written.)* Pass 3 is a record failure: the delta check of pass 2 found five defects in rows pass 2 had
accepted (C69b against AR7, C81, C84, C48 and C80), so pass 2's acceptance below does not stand. The owner was told and ruled, 2026-12-17, the label exact:
**"Pass 3: apply all five (Recommended)"**. Option text: "Set Amendment R back to 'proposed'; apply the checker's fix for each: widen the search to 'var/const A,
NAME' and write the struct across lines; give the two rows phases; a P3d row of its own for GOFLAGS; a new plant or input for C48; an input with an absolute path for
C80. Then a delta check of the five, then accept." AR15 writes the ruling in as a ruling row and each fix into its rows. No row is open; the amendment stays proposed
until the delta check of the five and the owner's acceptance. Nothing here is built until then, and Amendments A to Q govern.

~~**Status: accepted, 2026-12-17.**~~ *(Struck by record pass 3; pass 2's status text follows, kept as written.)* It carries gobble-cli's 0089 rulings MR11, **"In go-shared, a mode of check_claims.py"**, and MR9, **"History at 5cc4f77, new names
later (Recommended)"** (AR1). On the missing-case review of record pass 1, the owner ruled, 2026-12-17, the labels exact:

* DN6, row C75: **"Next, before P2b (Recommended)"**;
* DN7, row C76: **"Required; install v0.23.0 where missing (Recommended)"**. Option text: "go install golang.org/x/tools/gopls@v0.23.0 on any host lacking it (one-time,
  needs network); the tool checks the version and fails clearly on a mismatch; a self-test case for 'no gopls'.";
* the phase: **"Split: P3c symbols, P3d Files (Recommended)"**;
* the review's twelve missing cases: **"Apply all recommended fixes (Recommended)"**.

Record pass 2 (AR14) writes each ruling in as a decided row and corrects five facts. Its sections are numbered AR1 to AR14. Every row in AR10 is decided or out of
scope; none is open. P3c builds the symbol mode and P3d the Files mode, in that order, after P3a and before P2b (the PLAN's Amendment R, ~~approved the same day~~
not approved: record pass 3 set it back with this amendment). Record pass 3 adds AR15; the sections are numbered AR1 to AR15. Record pass 4 adds AR16; the sections are numbered AR1 to AR16.

### AR1 — The rulings it carries, and the problem

All of gobble-cli's text below is read from its uncommitted pair `docs/decisions/0089-MADR-minions-as-in-process-tasks-projected-over-acp.md` and
`docs/decisions/0089-PLAN-minions-as-in-process-tasks-projected-over-acp.md` ("0089-MADR" and "0089-PLAN"), 2026-12-17, SHA-256 beginning `5950258e` and `216a3332`.
Being uncommitted, they are cited by row and section, not by line.

* **The owner's ruling, recorded in gobble-cli as 0089 MR11** (2026-12-17), the label exact: **"In go-shared, a mode of check_claims.py"**, chosen over the recommended
  "In gobble's scripts/, built in P0". Both evidence tools 0089 needs become modes of this repository's `scripts/check_claims.py`: a symbol mode, which checks cites pinned
  by Go symbol with `go doc -u`, and a Files mode, which derives a phase's Files list from the code its changed symbols reach, with `gopls references` or an equivalent.
  Row C73.
* **The owner's ruling on case 8, 0089 MR9** (2026-12-17), the label exact: **"History at 5cc4f77, new names later (Recommended)"**. Cites inside a history region are
  checked at its pinned revision; a name the record builds is checked only after the phase that builds it. 0089's row S7 defines the markers. Row C74; AR9 lists each
  place where this amendment differs from S7 or S2, and why.
* **0076's R288, carried by 0089 as its row N22:** the evidence tools the fleet shares live in this repository.
* **The problem: line pins drift.** 0076 pinned its evidence to lines: a 356-row index of `path:line` rows. Checked at their pinned revisions they held (g10a, 347 of
  356, the nine failures `run` rows and working-tree rows); re-read at gobble-cli's `HEAD` (g10b), they failed 97 of 356: 76 moved, 14 gone and 7 `run`
  rows (the PLAN's "P3a pass 1 execution record"). Every edit above a pinned line moves it. 0089 instead cites by path and symbol (its row S1), which an edit elsewhere
  in the file does not move.
* **The problem: Files lists omitted needed files.** 0076's Files lists were written before any build, and ten of its execution-time items were a file the phase
  needed outside its list (`tool/tool.go`, `update.go`, `agent.go`, `completion.go`, `export_test.go`, `mcp.go`, `minionsession.go`; 0089-MADR, "Diagnosis", C5). The
  files that reference a changed symbol are knowable before the build. 0089's S3 derives each Files list from `gopls references` over the symbols the phase changes.
* **What 0089 asks of this record** (its S2, S7, and its More Information follow-up "go-shared (0004-MADR, a new amendment; MR11)"): the two modes, each with
  self-tests and plants, accepted, built and committed after `2eef2a7`. 0089's P0, and so every 0089 phase, waits for that commit. "A different spelling of the modes
  there changes only this PLAN's g10 line."

### AR2 — Why an amendment here, not a new pair

* The tool is the one A9 decided under DN1 and Amendments P and Q extended: the same script, its self-test frame (A10, Amendment C's section C2), its runner for bounded
  processes (C29, C44) and its repository resolution (B6). The ruling names the script.
* P3a is built and committed (`edded0b`, "feat(claims): add check_claims.py to verify evidence rows"; HEAD `2eef2a7`). P3b's modes are not. The two new modes depend on
  P3a's frame only, so they are a new phase, P3c, not part of P3b. *(2026-12-17, record pass 2: split by the owner's ruling "Split: P3c symbols, P3d Files
  (Recommended)" into P3c, the symbol mode, and P3d, the Files mode; AR14.)*
* `python3 scripts/check_records.py --next` would print `0005`; this amendment takes no number.

### AR3 — Evidence, probed 2026-12-17

On this macOS machine, go1.27.5 and gopls v0.23.0, with `GOWORK=off`, `GOTOOLCHAIN=local`, `GOPROXY=off` and `GOFLAGS=-mod=readonly`: in a scratch Go module
(`<scratch>/gs-probe/mod`, written by `probe_godoc.py` and `probe_more.py`), and on gobble-cli at `5cc4f77`, its live checkout read only (`probe_gobble.py`;
`git status --porcelain` the same before and after). The scripts are throwaway and are not committed.

| Probe | Result |
| :--- | :--- |
| `go doc -u ./p <name>` for `F`, `g` (unexported func), `t` (unexported type), `t.m`, `t.pm` (pointer receiver), `T.f` (unexported field), `T.M`, `G` (`type G[K comparable] struct`), `G.Get` (`func (x G[K]) Get() K`), `Map` (`func Map[V any](v V) V`), `C`, `v`, `I.Do` | exit 0 each, 0.05 to 0.07 s |
| `go doc -u ./p Missing`; `go doc -u ./p T.Missing` | exit 1, `doc: no symbol Missing in package …`; exit 1, `doc: no method or field T.Missing in package …` |
| `go doc -u ./acpserver endruns` on gobble-cli; the same with `-c` | exit 0, printing `func (a *Agent) endRuns(…)`: a lower-case name matches either case. With `-c`: exit 1, `no symbol endruns`. `go doc -u -c ./acpserver endRuns` exits 0: a method is found by its bare name |
| `go doc -u ./p f`, where the package declares `F` and a field `T.f` but no `f` | exit 0: `f` matched `F` |
| a function only in `p_test.go`; a `TestX`; a function of the external test package `p_test` | exit 1, `no symbol …`: go doc reads no test file |
| a function in a file under `//go:build windows`, on this macOS machine; the same with `GOOS=windows`; a function in a `//go:build ignore` file | exit 1; exit 0; exit 1 |
| a package with a type error (`return undefinedName`); a package with a syntax error | exit 0: go doc parses, it does not type-check; exit 1, `doc: <path>/s.go:3:9: expected ')', found '{'` |
| a package of a nested module (its own `go.mod`), from the outer module's root; from the nested module's root | exit 1, `no such package`; exit 0. gobble-cli's `acpext` is such a module |
| a directory holding no Go file; a missing directory | exit 1, `no such package`, each |
| a symbol of a `main` package (gobble-cli `./cmd/gobble` `main`) | exit 0 |
| go doc on gobble-cli with `GOMODCACHE` an empty new directory | exit 0 for `./acpserver` `endRuns` and `./jsonx` `Unmarshal`: go doc needs no dependency. The second printed `go: module lookup disabled by GOPROXY=off` on stderr and still exited 0, so the exit status, not stderr, decides |
| `git clone --shared --no-checkout` of gobble-cli, then `checkout --detach 938fd19`, a commit on a branch only | 0.48 s together. There, `go doc -u -c ./agent runBatch` exits 0; at `5cc4f77` it exits 1. The clone's status is clean after go doc, and the live checkout is unchanged |
| `gopls references <file>:<line>:<col>` at a declaration in gobble-cli (`linkFor`, `endRuns`, `takeMinions`, `refuseMinion`) | exit 0, one `<absolute path>:<line>:<col>-<end>` line per reference, 0.76 to 3.78 s a call, the cache warm. With `-d` the declaration is listed too. A column off the identifier: exit 2, `gopls: no identifier found` |
| gopls with `GOOS=windows`, and with `GOOS=linux`, on this macOS machine | each adds the references in its own system's files (`win.go` under `//go:build windows`; `lin_linux.go`), which the host's own run leaves out |
| gopls in a package with a type error; with a syntax error | exit 0 each, the declaration found |
| `gopls call_hierarchy` on a function; on a type | exit 0: `caller[i]: …`, `identifier: …`, and `callee[i]: ranges … in <file> from/to function <name> in <file>:<line>:<col>-<end>`; exit 2, `gopls: T is not a function` |

**0089's records, read with a stand-in.** A throwaway stand-in of AR5 to AR7 (`<scratch>/gs-probe/standin_symbols.py`) was run over snapshots of the 0089 pair, with
nothing built. 68 cites pass, 29 of them inside history regions at `5cc4f77` and `938fd19`. 3 are skipped as names built in P1 and P6. 14 are `OTHER`, all
acp-go-sdk2's and go-llmprovider-sdk's `.go` files, and none fails. Every one of the 68 is also declared in the file it names (AR7's file check). Two earlier readings of
the stand-in were wrong, and AR5 rules both out:

* reading a comma list after a cite as further names of the same file (`` `a.go` `X`, `Y` ``) gave six false failures. They are on 0089-PLAN's P13 Files line, which
  lists search terms after `` `subagent/tool.go` `check` ``;
* reading `<!-- symbols:` anywhere in a line gave four false "malformed marker" failures. They are where 0089's S7, its rule for step 0 and its follow-up name the
  markers inside code spans.

A Files stand-in (`standin_files.py`), gopls under three GOOS values, found five files for P3's `linkFor`, and four for P4's `takeMinions` and `refuseMinion`. Each
file is in that phase's Files list.

### AR4 — The command line, inputs, outputs and exits

```text
<python> <go-shared>/scripts/check_claims.py --symbols RECORD... [--built P0,P1,...] [--deleted-at REV]
         [--repo NAME=DIR]... [--rev NAME=REV]... [--search DIR]...
<python> <go-shared>/scripts/check_claims.py --files --symbol PATH:SYMBOL... [--against PLAN --phase PN]
         [--repo self=DIR] [--rev self=REV]
```

* **Modes.** `--symbols`, `--files` and the claims check (neither flag) exclude each other. `--self-test` stays as it is (`--full`, `--budget`) and tests all three.
  With `--symbols`, `--format`, `--heading`, `--fetched` and `--placeholder` are refused. `--built` and `--deleted-at` go only with `--symbols`. `--symbol`,
  `--against` and `--phase` go only with `--files`, and `--phase` needs `--against`. A refusal is exit 2, its stderr naming the flag (C65).
* **`--built`** takes one comma-separated list of phases, each `P`, digits and an optional lower-case letter (`P0`, `P13`, `P1a`); `--built ''` and no `--built` both
  mean that no phase is built. **`--deleted-at REV`** is the revision at which a deleted name is read (AR6).
* **The symbol mode's output.** The first line is A9's revision line, `check_claims.py: go-shared <rev>`. Then, in record order, one line per cite that does not pass,
  and nothing for one that passes:
  * `FAIL <record>: <path> <Symbol> (line N): <why>`;
  * `SKIP <record>: <path> <Symbol> (line N): <why>`, a name not checked yet (AR6);
  * `OTHER <record>: <path> <Symbol> (line N): <dir> holds no Go package <where>`, a cite of another repository, checked by reading (AR7).

  Faults of a marker or of the names table are `FAIL <record>: line N: <why>`. Each record ends with `symbols: <record>: P of T pass, S skipped, O other`, T being
  the cites checked. `<where>` is a space and then `in <name>'s working tree` or `at <name> <rev>`, C35's forms.
* **The symbol mode's exits.** 0 when no line is a `FAIL`. 1 on any `FAIL` line, including a named record that holds no cite (`FAIL <record>: no symbol cites`, as C4).
  2 on a refused flag, a `--built` item of another form, a missing `--deleted-at` that a cite needs, a record that is not a file, cannot be read or is not UTF-8 (C2,
  C31), `go` not on `PATH` (`check_claims.py: cannot run go: not on PATH`), or git that cannot be run where a revision is read.
  *(2026-12-17, record pass 2, AR14: also exit 1 on a `--built` item that is no phase heading of the records named, `FAIL --built: <Pn> is no phase heading of the
  records named` (C81); and exit 2 on a record in no git work tree, or records in two work trees, without `--repo self=DIR` (C82), and on a module whose `go` line
  needs a newer go than the host's (C83).)*
  *(2026-12-18, P3c build pass 3, AR17: also exit 2 on a `--repo NAME=DIR` whose DIR is missing, is not a directory, or, for `self`, is not the top level
  of a git work tree, `check_claims.py: --repo NAME=DIR: <why>` (C89), and on a record named twice, `check_claims.py: <record>: named twice (the same file
  as <first>)` (C94), nothing checked in either; and exit 1 on a fenced block still open at the record's end (C92).)*
  *(2026-12-18, P3c pass 3 follow-up, AR17: "the same file" is the same file by identity, its device and inode, so a spelling that the file system folds to
  the same file is refused too (C94's Test note).)*
* **The Files mode's output.** The revision line, then `gopls: <the first line of gopls version>`. Then, sorted and repository-relative with `/`: one `file <path>` line
  per file the scan names, one `callee <path>` line per file holding a callee, and one `outside <path>` line per reference outside the repository. With `--against`, one
  `FAIL <plan>: <PN>: <path> is not in the Files list (from <PATH>:<SYMBOL>)` per scanned file the list lacks. A symbol that cannot be scanned is
  `FAIL --symbol <PATH>:<SYMBOL>: <why>`, and the others are scanned. Last, `files: F files from K symbols`, with `, M not in <PN>'s Files list` under `--against`.
* **The Files mode's exits.** 0 when no line is a `FAIL`. 1 on any `FAIL` line. 2 on a refused flag, a malformed `--symbol` (AR8), a PLAN that cannot be read, a `PN`
  with no heading in it, a section with no Files block, or `go` or `gopls` not on `PATH`. *(2026-12-17, record pass 2, AR14: also exit 2 when `gopls version` names
  another version than the pin, v0.23.0, or prints nothing the tool can read (C87); a references or call-hierarchy line of neither of AR8's forms is a `FAIL` line for
  its symbol (C86).)*

### AR5 — How a cite is read from Markdown

1. The record is read as UTF-8 and split on `\n` alone, one trailing `\r` dropped (C31, C32), so a CRLF record reads as its LF form.
2. **Fences.** A line whose text, after at most three spaces, begins with three or more backticks or tildes opens a fenced block; a line of the same character, at least
   as long, closes it. Every line of a fenced block is skipped: it holds no cite and no marker. An indented code block is not recognised (O9).
   *(2026-12-18, P3c build pass 3, AR17, row C92, under the owner's ruling "Pull in all three".)* The opener follows CommonMark: a backtick fence's info
   string holds no backtick, so a line of three backticks, `x` and three backticks is inline code and opens no fence; the literal rule above read it as an
   opener and dropped every later cite. A fence still open at the record's end is `FAIL <record>: line N: code fence opened here is not closed`, N being its
   opening line, as RD9's unclosed region; its lines are still skipped, as CommonMark renders such a fence to the end.
3. **Markers** are lines whose stripped text is exactly one of AR6's forms. A line whose stripped text begins `<!-- symbols` and is none of them is
   `FAIL <record>: line N: malformed marker`. Text such as `` `<!-- symbols: end -->` `` inside a code span, a table cell or a sentence is prose (AR3).
   *(2026-12-17, record pass 2, row C61b: the test is wider. A line whose stripped text matches `<!--`, any white space, then `symbols`, case ignored, and is not
   exactly one of AR6's forms, is the same `malformed marker` FAIL. So `<!--symbols: end-->` and `<!-- Symbols: at x -->` fail, where the first reading let them pass
   as prose.)*
4. **Units.** A table row is one unit. Any other run of non-blank lines is one unit, ended by a blank line, a heading, a fence, a marker, a table row or the start of a
   list item (`*`, `-`, `+` or `N.` and a space, after any indentation). The lines of a unit are joined with one space, so a cite wrapped across a soft line break is
   read whole (0089-MADR's "What is built" wraps `` `acpserver/agent.go` `` and `` `closeWait` `` across two lines). Each character keeps its line number.
5. **Code spans.** Only single-backtick spans take part: a backtick, text without a backtick, a backtick, neither touching a further backtick. A double-backtick span
   is never part of a cite.
6. **A cite** is a path span, then a symbol span, with only white space between them.
   * The path is relative and `/`-separated, of letters, digits, `_`, `-`, `.` and `/`, and ends in `.go`. A span with a `\`, a `..` component or a leading `/` begins
     no cite (C26's rule). *(2026-12-17, record pass 2: "letters" are the ASCII `A` to `Z` and `a` to `z`; a span with any other character begins no cite. O14.)*
   * The symbol is a Go identifier, or two joined by one `.` (`T.m`, `liveSession.appendMu`). *(2026-12-17, record pass 2: a package-qualified `pkg.Sym` is read as
     `TYPE.NAME` and fails; O15.)*
   * The span after the symbol is never a further name of the same file (AR3).
   * A path span with another extension (`runtime.rs`) or a version (`v1.38.0`) begins no cite: the mode is for Go.
7. A cite's line is its path span's line. The same cite on the same line is checked once.

### AR6 — The markers, the names table and `--built`

**The markers** (0089 S7), each alone on its line:

* `<!-- symbols: at <rev> -->` opens a history region of `self` at `<rev>`.
* `<!-- symbols: at <rev> in <name> -->` opens a region of another repository, `<name>`, at `<rev>`. This form is an addition (AR9, RD14); 0089 does not use it.
* `<!-- symbols: end -->` closes the open region.
* `<!-- symbols: names -->` marks the names table.
* `<rev>` is one token with no white space; `<name>` is one directory name, never `.` or `..` (C43).
* Regions do not nest. An `at` while a region is open closes it and opens the next, as S7's "closed by `<!-- symbols: end -->` or the next region marker" says.
* An `end` with no region open is `FAIL <record>: line N: symbols: end with no region open`.
* A region still open at the end of the record is `FAIL <record>: line N: history region opened here is not closed`, N being its `at` line. Its cites are still read at
  its revision.
* A region whose revision the repository does not hold fails each of its cites with C23's `revision <rev> not in <name>`.

**The names table.**

* It is the first table after the `names` marker, with only blank lines between them, whose header row is exactly `| Symbol | Package | Built in | Deleted in |`.
  Anything else after the marker is `FAIL <record>: line N: no names table after the names marker`.
* A Symbol cell is one or more code spans, each pair separated by a comma and one space. The first text that is not such a separator ends the list, so the spans of a note are not names:
  `` `NewTree`, `Tree.For` (the two-level pools, renamed `Levels` and `NewLevels`) `` lists `NewTree` and `Tree.For`.
* Package is one code span, a directory relative to the repository's root (`subagent`, `acpserver`, `llm`). Built in and Deleted in are each a phase (`--built`'s form)
  or `—`, and not both `—`.
* A malformed row, or one (Package, Symbol) on two rows of the run's records, is `FAIL <record>: line N: names row: <why>`.
* *(2026-12-17, record pass 2, row C81.)* **The table is validated.** A phase in Built in or Deleted in, and each `--built` item, must be a phase heading of a record
  named in the run: a heading whose text begins with that phase and then `.`, `:` or white space, AR8's heading rule (0089-PLAN's `### P0.` to `### P14.`). Package
  must be a directory holding a `.go` file in the tree the row's names are read at ("Which revision a cite is read at", below: the working tree, `--rev self=REV`, or
  `--deleted-at REV`). A row whose names are skipped has its Package unchecked, since a package the record builds does not exist yet. Each miss is a `FAIL`, so a typo
  cannot skip a name forever or send the row's own check to `OTHER`:
  * `FAIL <record>: line N: names row: built in P15, which is no phase heading of the records named` (Deleted in likewise);
  * `FAIL <record>: line N: names row: Package acpservr is not a directory of self holding Go files`;
  * `FAIL --built: P15 is no phase heading of the records named`.

  A run that names a MADR whose phases are headed only in its PLAN must name the PLAN too: 0089's g10 names both.
* The names tables of all the records named in one run form one table: 0089-PLAN cites names that only 0089-MADR's table lists.
* **Each row whose Built-in phase is built, and whose Deleted-in phase is not, is itself checked** at the working tree (or at `--rev self=REV`), cited or not: its
  symbol in its package, by AR7's rules for a cite whose file does not exist, with the declaration search over the package's `_test.go` files when go doc misses it. A
  miss is `FAIL <record>: line N: names row: <Symbol> is built in <Pn>, which is built, but <why>`. This is an addition (AR9, RD8).
  *(2026-12-18, P3c build pass 3, AR17, row C93, under "Pull in all three".)* The `_test.go` search runs only when go doc ran and missed the name. A go doc
  call that timed out, or one not run because go is marked hung in that tree (AR7's bounds), stays `FAIL` with that reason, and no search turns it into a
  pass.

**Which revision a cite is read at.** Inside a region: the region's repository at its revision. Outside every region, a cite of `self` whose (directory, symbol) has a
row, or, for `T.m` with no row of its own, whose (directory, `T`) has one, is:

* a name built in a phase not in `--built`: `SKIP …: built in <Pn>, not built`;
* a name both built and deleted by the record, its deleting phase in `--built`: `SKIP …: built in <Pa> and deleted in <Pb>` (AR9, RD7);
* a name deleted in a phase in `--built`, not built by the record: read at `--deleted-at REV`, which must then be given (else exit 2, `--deleted-at REV is needed:
  names deleted in a built phase are cited`);
* any other name with a row, and every cite without one: read at the working tree, or at `--rev self=REV` (AR7).

### AR7 — How a cite is resolved

* **The repository** is `self`, the top-level of the record's work tree (B6), or a region's `<name>`, found in B6's order: `--repo`, then each search directory. None
  is C30's `no checkout of <name> (pass --repo <name>=DIR)`, and C43 refuses a bad name. *(2026-12-17, record pass 2, row C82: `--symbols` takes `--repo self=DIR`,
  which names `self` for every record of the run, wherever the records are; 0089-PLAN's P0 step 3 runs its S7 plants on a scratch copy outside every tree. Without
  it, a record in no git work tree is exit 2, `check_claims.py: <record> is in no git work tree: pass --repo self=DIR`, and records in two work trees are exit 2,
  `check_claims.py: the records are in two work trees: pass --repo self=DIR`.)*
  *(2026-12-18, P3c build pass 3, AR17, rows C89 and C90, under "Pass 3: add 3 rows, fix all (Recommended)".)* One normaliser takes every repository path
  the symbol mode is given, each `--repo NAME=DIR` and each `--search DIR`, where its options are built. It resolves the path once, against the directory the
  tool was started in, so every later read, the temporary checkouts' `git clone` included, sees an absolute path; the default search, beside `self`, is then
  absolute too (C90). It checks each `--repo` DIR: one that does not exist, or is not a directory, or for `self` is not the top level of a git work tree (its
  own `git rev-parse --show-toplevel`), is exit 2 with one stderr line, `check_claims.py: --repo NAME=DIR: <why>`, the value as given, `<why>` being `no such
  directory`, `not a directory` or `not the top level of a git work tree`, before any cite is read (C89). Pass 2 used `--repo self=DIR` unchecked, so a
  mistyped DIR made every cite `OTHER` and the run exit 0, and a relative DIR broke every temporary checkout (the review's findings 1 and 2).
* **The tree.** The working tree is the checkout itself, read and never written. A revision is a temporary checkout. After C23's commit probe,
  `git clone --shared --no-checkout --quiet <repository> <tmp>` and `git -C <tmp> -c core.autocrlf=false checkout --quiet --detach <the full commit id>`. A `--shared`
  clone reads the source's object store, so any commit the source holds can be checked out, on a branch or on none. There is one checkout per (repository, revision) per
  run, removed when the run ends, with `plant.py`'s read-only-safe removal (A4). Every git call is bounded (C44). Nothing is written in the consumer's `.git` (AR3).
  *(2026-12-17, record pass 2: a run that is killed leaves its `--shared` clones in the system temporary directory, as O2 says of `plant.py`'s copies; out of scope
  under O2. Such a clone writes nothing in the consumer's repository, so nothing there needs pruning.)*
* **`--rev self=REV`** reads at REV, in a temporary checkout, every cite that would otherwise be read at the working tree, and the names rows' own check. Neither an
  uncommitted edit nor an untracked file decides such a cite, and the working tree is not read. History regions and `--deleted-at` keep their revisions: a history region
  states what a past revision held, and re-reading it elsewhere can only fail. **`--rev <name>=REV`** replaces the revision of every `in <name>` region, as C35 replaces
  a pinned revision.
* **The directory.** `<dir>` is the cite's directory, `.` for a file at the root.
  * When `<dir>` exists in the tree and holds a `.go` file, it is a Go package, and the cite is checked.
  * When `<dir>` does not exist and its first path segment is a directory of the tree, the cite is `FAIL …: <dir> is not a directory<where>` (AR9, RD10).
  * Otherwise (the directory holds no `.go` file, or its first segment is not a directory of the tree) the cite is `OTHER`. Inside an `in <name>` region it is
    `FAIL …: <dir> holds no Go package at <name> <rev>` instead, since the region names the repository.
* **The module** is the nearest directory at or above `<dir>`, inside the tree, that holds a `go.mod`. go doc runs there, on `./<dir>` relative to it. None is
  `FAIL …: no go.mod above <dir><where>`.
* **The environment** of every go and gopls call is `GOWORK=off`, `GOTOOLCHAIN=local`, `GOPROXY=off` and `GOFLAGS=-mod=readonly`, so the consumer's `go.mod` and
  `go.sum` are never written and nothing is fetched. go doc needs no module cache (AR3).
  *(2026-12-17, record pass 2, row C84: these four replace the caller's values of the same names, whatever the caller has set; a caller's `GOWORK` naming a `go.work`
  or `GOFLAGS=-tags=integration` changes no result. `CGO_ENABLED` is not set, so the host's value stands: O13.)*
  *(2026-12-17, record pass 3, AR15: each of the four is replaced on its own, so a plant on one leaves the others. go doc reads no `-tags` from `GOFLAGS`, so the
  caller's `GOFLAGS` is seen only by gopls: C84 pins the `GOWORK` leg in the symbol mode, and C88 pins the `GOFLAGS` leg in the Files mode.)*
* *(2026-12-17, record pass 2, row C83.)* **The go version.** Once per run the tool reads `go env GOVERSION`, through the seam and bounded like go doc. Before any cite
  is checked, each module the run's cites reach (in each tree they are read at) is probed once: the `go` line of its `go.mod` is compared with `GOVERSION` in Go's
  version order (`1.N` before `1.NrcK` before `1.N.0` before `1.N.1`). A module that needs a newer go than the host's is exit 2 with one line on stderr,
  `check_claims.py: <module>/go.mod needs go >= <V>; this go is <GOVERSION> (GOTOOLCHAIN=local)`, `<module>` repository-relative, and no cite line is printed.
  Without the probe every cite of such a module fails alike with go's `go.mod requires go >= …` (pass 2's probe, AR14). A `GOVERSION` the order cannot read (a `devel` build) skips the probe.
* **A cite of a `_test.go` file** is checked by the declaration search (below) in that file. When the file does not exist, the search covers the directory's
  `_test.go` files, S7's "checked by its symbol". A miss is `FAIL …: no declaration of <Symbol> in <path><where>`.
* **Any other cite** runs `go doc -u -c ./<dir> <Symbol>`:
  * Exit 0, and the cited file exists: the declaration search must also find the symbol in that file (AR9, RD4). Else the cite is
    `FAIL …: <Symbol> is not declared in <path><where>; declared in <files>`, the files found by searching the directory's `.go` files, or `; go doc finds it in <dir>`
    when the search finds none.
  * Exit 0, and the cited file does not exist: the cite passes, as S7 says of a missing file in a package.
  * go doc's `no symbol` or `no method or field`: when the cited file exists and the declaration search finds the symbol in it, the cite passes. That is a file the
    host's build leaves out: another system's, a build tag's, or `//go:build ignore` (AR3). Otherwise the cite is `FAIL …: no symbol <Symbol> in <dir><where>`, or
    `no method or field <Symbol> in <dir><where>`.
  * Any other failure is `FAIL …: <dir> does not parse<where>: <file>:<line>:<col>: <message>`, the file made relative, when go doc names a position. Without a
    position it is `FAIL …: go doc: <first line>`, with the module path left out, so that no output carries an account name. *(2026-12-17, record pass 2: the
    reason given is wrong. go doc's own messages also name absolute directories, as in `doc: no such package: <absolute dir>` (AR14's probes), and an absolute path
    can carry an account name. Row C80 decides instead: every go and gopls message is made repository-relative before it is printed. Each absolute path under the
    tree read (the checkout, or the temporary checkout) becomes repository-relative, the root `.`; the module path becomes the package's repository-relative
    directory; and any other absolute path becomes `<abs>`.)* *(2026-12-17, record pass 4, AR16, row C80, on Windows: the root has several spellings, and
    each is matched. They are the directory as given (which may hold an 8.3 short name such as `RUNNER~1`, as the system temporary directory often does), git's
    `--show-toplevel` (`C:/…`, forward slashes) and `os.path.realpath` of the directory (`C:\…`, long names), each in both separators. A spelling is matched in a
    message case-insensitively, as `os.path.normcase` compares, and only when a separator or the message's end follows it. The path after it runs to the first white
    space, quote, or `:` followed by a digit. It is printed relative with `/` between its parts, on every system, so `C:\w\gofix\p\p.go:3:6` prints `p/p.go:3:6`.
    On POSIX systems the spellings are the directory as given and its resolved path, compared exactly. C86 pins the resolved spelling and the `/` output on each
    host, the Windows laptop included, where its line holds `C:\…` with `\` throughout. The other spellings have no case of their own; one found missing in P3c or
    P3d is a red-first case and a dated deviation, under AR16's build rule.)*
  * *(2026-12-17, record pass 2, row C80.)* go doc's `no such package` for a directory that holds `.go` files means the host's build leaves out every file of the
    package (only `_windows.go` files, or only files under a tag). It falls back to the declaration search: in the cited file when it exists, else in the directory's
    `.go` files that are not `_test.go` files. A declaration found passes; none is `FAIL …: no symbol <Symbol> in <dir><where> (no package for this system; its files
    searched)`. It is not AR7's "any other failure".
    *(2026-12-17, record pass 3, AR15: go doc gives the same `no such package` for a directory whose `.go` files declare two packages (pass 3's probe: `two/a.go`
    `package a` and `two/b.go` `package b`). The fall-back keys on the message, not on its cause, so such a directory is searched the same way: a declaration found
    passes, as C55's type error does, since the mode checks declarations, not builds. No case of its own: the path is C80's, and C80's case and plant pin it.)*
  * *(2026-12-17, record pass 2, row C79.)* On go doc's `no method or field TYPE.NAME`, when the cited file does not exist or the search in it (above) finds nothing,
    the directory's non-test `.go` files are searched for TYPE's declaration, and:
    * NAME an embedded field of TYPE, in the cited file or, when it does not exist, anywhere TYPE is declared, passes: go doc does not list an embedded field as a
      member (AR14's probes: `T.E` and `T.Q` exit 1);
    * TYPE an alias (`type TYPE = X`, `*` and a package qualifier stripped from X) is `FAIL …: TYPE is an alias of X; cite X.NAME`;
    * NAME a field or method of a type embedded in TYPE, one level down and in the same package, is `FAIL …: NAME is promoted into TYPE from E; cite E.NAME`;
    * anything else is the `no method or field` FAIL above.
  * *(2026-12-18, P3c build pass 3, AR17, row C91, under "Pass 3: add 3 rows, fix all (Recommended)".)* go doc's three forms above, `no symbol`,
    `no method or field` and `no such package`, are matched on any line of its standard error, not its first. go can print other lines before its `doc:`
    line: in a module that requires a dependency absent from the module cache, `go: module lookup disabled by GOPROXY=off` and a `missing go.sum entry`
    line come first, whatever the exit status (AR3; pass 3's probe). The first non-empty line is only the text of "any other failure". Pass 2 read the
    first line alone, so on a host with a cold module cache every C54, C79 and C80 cite in a package of such a module became a false `FAIL` (the review's
    finding 3).
  * A package that parses but would not type-check is checked like any other. The mode checks declarations, not builds.
* **The declaration search** reads a file at the tree, split as AR5's step 1, in gofmt's layout, which the fleet's pre-add checks enforce:
  * `func NAME(` and `func NAME[` at the line's start;
  * `func (RECV) NAME(` and `func (RECV) NAME[`, RECV being an optional name, an optional `*`, a type and an optional type-parameter list; `TYPE.NAME` needs that
    type, and a bare `NAME` matches a method of any type, as go doc does;
  * `type NAME`, `var NAME` and `const NAME` followed by a space, `[`, `,` or `=`, and inside a `type (`, `var (` or `const (` block a line `\tNAME` or
    `\tA, NAME` up to the block's `)`;
  * `TYPE.NAME` inside `type TYPE … struct {` or `interface {` up to the `}` at the line's start: a field line `\tNAME` or `\tA, NAME`, an embedded field whose type's
    last segment is NAME, or an interface method `\tNAME(`.

  A file not in gofmt's layout can hide a declaration. That is a `FAIL`, the safe direction.

  *(2026-12-17, record pass 2.)*
  * **A word boundary (row C78).** On a block line and a field line, NAME must be followed by a space, a tab, `,`, `=`, `(`, `[` or the line's end. So `Lon` does not
    match `\tLong = iota`, nor `T.Nam` the field `\tName  int` (AR14's probe: go doc exits 1 on `Lon`, and the prefix match would have passed it).
  * **Struct shapes (row C79).** A `type (` block's struct or interface is searched one indent deeper: the type's line `\tTYPE … struct {`, its fields `\t\tNAME`,
    up to `\t}` (gobble-cli's `llm/catalog/modelsjson.go` has this shape). An embedded field is matched by its type's last segment after a leading `*` and a package
    qualifier are stripped (`\tE`, `\t*Q`, `\tpkg.R`). Promoted members and members through an alias are AR7's FAILs above.

  *(2026-12-17, record pass 3, AR15, under "Pass 3: apply all five (Recommended)".)*
  * **Several names on a top-level line (rows C69b, C78).** The search also finds `var` or `const` at the line's start, a space, one or more names each followed by
    `, `, then NAME with C78's boundary: `var A2, B2 int` declares `B2`, and `var ä, NonASCII = 1, 2` declares `NonASCII`. A name is a Go identifier, Unicode letters
    included. The block form likewise takes any number of names before NAME (`\tA, B, NAME`). Pass 2's rule found only the first name of a top-level line, so the
    delta check's probe gave `no declaration` for `B2` and `NonASCII`, where go doc exits 0 (RD4's file check would have called them not declared too).
  * **A struct written on one line.** gofmt writes a struct with one short field on one line, `type Pos struct{ Fld int }` (pass 3's probe: gofmt rewrote
    `type Pos struct { Fld int }` so). The field rules above read a struct up to the `}` at the line's start, so a field of a one-line struct is not found: a cite of it
    is `FAIL …: Pos.Fld is not declared in <path>…` when go doc passes it, and the Files mode's `no declaration`. That is the safe direction, as for a file not in
    gofmt's layout; a writer cites such a field by its type. C69b's fixture writes `Pos` across three lines (`type Pos struct {`, `\tFld int`, `}`), which gofmt keeps.

  *(2026-12-17, record pass 4, AR16.)*
  * **One boundary (row C78).** The block rule, the field rule and the top-level name-list rule read C78's word boundary from one shared constant, the set of
    characters that may follow NAME. So C78's plant, which drops that boundary, drops it from all three rules at once, and `Lon`, `T.Nam` and `Tw` pass under it.
* **Bounds.** Each go doc call is limited to `GO_TIMEOUT`, 120 s: A9's limit for one process in a `run` row, against a slowest measured go doc of 0.18 s. A call past
  it has its process tree killed (`run_bounded`, C29) and gives `FAIL …: go doc timed out after <N> s`. Then, as C44 does for git, go is not run again in that tree,
  and its later cites fail at once with `not run: go doc timed out after <N> s earlier in this tree`. *(2026-12-18, P3c build pass 3: the same holds for
  a names row's own check, whose `_test.go` search never turns a timeout into a pass, AR6's C93 note.)*

### AR8 — The Files mode

* **Input.** Each `--symbol PATH:SYMBOL` is split at its last `:`. PATH follows AR5's path rule and SYMBOL AR5's symbol rule; anything else is exit 2. The repository is
  `--repo self=DIR`, or else the top-level of the current directory's work tree. The tree is the working tree, or with `--rev self=REV`, AR7's temporary checkout.
* **The position** of each symbol is its declaration in PATH, found by AR7's declaration search, as a line and a 1-based column counted in UTF-8 bytes. No declaration
  is `FAIL --symbol PATH:SYMBOL: no declaration of SYMBOL in PATH`. *(2026-12-17, record pass 2, row C69b: the column is that of the name itself, for a method, a
  field and a second name on a `var` line alike, counted in bytes on a line holding non-ASCII text; AR14's probe: a column counted in runes is gopls's exit 2,
  `no identifier found`. Every gopls call has AR7's environment, C84.)* *(2026-12-17, record pass 3, AR15: the position is found by AR7's search as pass 3 widens
  it, so a second name on a top-level `var` or `const` line has one; a field of a struct written on one line has none, AR7's one-line note. Pass 3's probe, on C69b's
  fixture: `Pos.M` at 7:12, `Pos.Fld` at 4:2, `B2` at 9:9 and `NonASCII` at 11:9, each exit 0 under `gopls references -d`, listing `p/pos.go` and `use/use.go`;
  `NonASCII` at its rune column, 11:8, exit 2, `no identifier found`. The caller's `GOFLAGS` reaching gopls is C88.)*
* **Callers**, and every other reference: `gopls references -d PATH:LINE:COL`, run three times, with `GOOS` set to `linux`, `darwin` and `windows` (AR3: each adds its
  own system's files). The files of the union are listed, the declaration's file included.
* **Callees**: for a function or a method, `gopls call_hierarchy PATH:LINE:COL` once, with the host's `GOOS`, and the file of each `callee[i]` line's target. They
  are printed as `callee` lines and never compared. A phase that changes a function does not change its callees, unless it lists them as symbols of their own.
* **Reading gopls's lines.** A references line is `<file>:<line>:<col>-<end>`, or `<file>:<line>:<col>-<line>:<col>`, matched from the right, so a Windows drive
  letter's `:` stays in `<file>`. `<file>` is made repository-relative by comparing resolved paths under `os.path.normcase`, so `C:\` and `c:\`, and `\` and `/`, compare
  equal on Windows. A file outside the repository is an `outside` line and is not compared. *(2026-12-17, record pass 2, row C86: a non-blank line of gopls's
  standard output that is neither form, for references, nor a `caller[i]:`, `identifier:` or `callee[i]:` line, for call_hierarchy, is `FAIL --symbol PATH:SYMBOL:
  gopls <subcommand> printed a line the tool cannot read (GOOS=<os>): <the line, made relative>`; the symbol's other lines are still listed. A line is never
  dropped.)* *(2026-12-17, record pass 3, AR15: "made relative" is C80's rule, and C86 pins it: its stand-in's unreadable line holds the fixture's absolute path,
  and the FAIL line must print it repository-relative.)* *(2026-12-17, record pass 4, AR16: gopls v0.23.0 prints the one-line form, `<file>:<line>:<col>-<end>`,
  for every references line and every `caller[i]`, `identifier` and `callee[i]` target, even when the call and the signature span several lines (the delta check's
  probe on pass 3). The `<line>:<col>-<line>:<col>` form is still read, and only C68's synthetic input holds it, so C68's plant is that form not matched (AR16,
  FIX-B). Every well-formed line a stand-in prints, C86's included, uses the one-line form.)*
* **The comparison, `--against PLAN --phase PN`.**
  * The section is from the first heading whose text begins with `PN` and then `.`, `:` or white space, so `P1` never matches `P13.`, up to the next heading of its level
    or higher.
  * Its Files block runs from a line beginning `**Files**` to the next line beginning `**`, or to the section's end.
  * Each code span in the block that holds a `/` or ends in a file extension is an entry. An entry ending in `/` covers every file under it; an entry without a `/` covers
    a file of that base name (0089-PLAN P4 lists `minionentries_0076_test.go` so); any other entry covers its own path.
  * A scanned `file` that no entry covers is a `FAIL`. An entry that no scanned file matches is not: a Files list also names docs, and files a phase only reads.
  * *(2026-12-17, record pass 2, row C85: the entry rule above is narrowed.)* A file entry ends in `.go`, the one suffix a scanned file has (gopls reports Go files),
    so `Tree.Admit` and `a.links` are not entries. A directory entry ends in `/`. A file entry holding `/` is a path entry. A base name (a file entry without `/`)
    covers a file of that name only in a directory the same block names: the directory of one of its path entries, or one of its directory entries (that directory
    itself, not those under it). 0089-PLAN writes base names as shorthand for the directory named before them, and two of its base names are in two directories (P2's `session_test.go`, in `acpserver/` and `session/`; P7's `observation.go`, in
    `acpserver/` and `internal/cli/`), so the first reading would pass a scanned file in the wrong one.
* **The tool, and no fallback.** `gopls` must be on `PATH`, or the run exits 2 with `check_claims.py: cannot run gopls: not on PATH (install
  golang.org/x/tools/gopls)`. *(Pass 2: the message ends `gopls@v0.23.0)`; C58b.)* No textual search stands in for it. `git grep -w <name>` returns a
  superset, every file holding the word, so it would stop phases on files that merely mention a name. gopls is installed where 0089 runs its step 0, on this macOS machine (v0.23.0, AR3), and the second output line names its version.
  *(2026-12-17, record pass 2, row C87, under the owner's DN7 ruling "Required; install v0.23.0 where missing (Recommended)": the version is enforced. The pin is a
  module value, `GOPLS_VERSION = "v0.23.0"`. Before any scan, `gopls version` is run once, through the seam and bounded; its first line must be
  `golang.org/x/tools/gopls v0.23.0`. Another version is exit 2, `check_claims.py: gopls <found> is not the pinned v0.23.0 (go install
  golang.org/x/tools/gopls@v0.23.0)`; output the tool cannot read is exit 2, `check_claims.py: cannot read gopls version: <first line>`. Moving the pin is an amendment of
  this record.)*
* **Bounds.** Each gopls call is limited to `GOPLS_TIMEOUT`, 300 s. The slowest measured call was 3.78 s with a warm cache; a cold gopls type-checks the whole workspace
  first, which no warm run measures, so the limit is about 80 times the figure measured. A call past it has its process tree killed. The symbol then fails with
  `gopls references timed out after <N> s (GOOS=<os>)`, and gopls is not run again in that tree.
* The mode writes nothing in the tree; gopls keeps its cache outside it.

### AR9 — Where this differs from 0089's S2 and S7, and why

Each item is either a reading S7 leaves open, decided here, or a change, with its reason. 0089's records need no change except its g10 line, which gains
`--deleted-at 5cc4f77` (RD6), and, at their writer's choice, a dated note on S7 for RD1, RD2, RD7 and RD10.

* **RD1, the checkout.** S7: "a detached worktree the checker makes and removes". Here: a `--shared` clone checked out in a temporary directory (AR7). Why:
  `git worktree add` writes `.git/worktrees/<id>` in the consumer's repository, and a killed run leaves it registered until `git worktree prune`. A clone writes nothing
  there and is what `plant.py` already does (D4). The probe checked out gobble-cli at `938fd19` in 0.48 s.
* **RD2, `-c`.** S2: `go doc -u ./<dir> <Symbol>`. Here: `go doc -u -c`. Why: without `-c`, a lower-case name matches either case, so a cite of a deleted `endRuns`
  passes while an `EndRuns` exists (AR3).
* **RD3, the module.** S2 runs `./<dir>` from the repository's root; here it runs from the nearest `go.mod`. Why: a nested module's package is `no such package` from the
  outer root (AR3; gobble-cli's `acpext`).
* **RD4, the file.** S2 checks a symbol in its package. Here, when the cited file exists, the symbol must also be declared in it. Why: 0089's own rule is that
  "`acpserver/minionbg.go` `endRuns` is the function `endRuns` in that file", and go doc alone passes a symbol that moved to another file of the package. All 68 of
  0089's passing cites hold under this check (AR3). S7's missing-file rule is kept. *(2026-12-17, record pass 3, AR15: the check uses AR7's declaration search, which
  pass 3 widens to a second name on a top-level `var` or `const` line. Without it, such a cite, which go doc passes, failed as not declared; C78's `Two` pins it.
  The widening only finds more, so the 68 cites still hold. A field of a struct written on one line is still not found, the safe direction, AR7's note.)*
* **RD5, the names table's place.** S7: the marker "stands on the line before the names table". Read here as the first table after it, with only blank lines between,
  because 0089-MADR itself puts a blank line there.
* **RD6, the deletion revision.** S7 reads a deleted name "at `5cc4f77`", which is gobble-cli's base. A shared tool takes it as `--deleted-at REV`. 0089's g10 line gains
  `--deleted-at 5cc4f77`, which its follow-up allows ("changes only this PLAN's g10 line").
* **RD7, names built and deleted by the record.** S7 would read `Levels` and `NewLevels` (built in P1, deleted in P4) at `5cc4f77` once P4 is built, but they never
  existed there, so the check could only fail. Here, they are skipped once their deleting phase is built.
* **RD8, names rows checked themselves.** An addition. A row built in a built phase must exist, cited or not, so that a name the record says was built and never was
  is caught.
* **RD9, marker faults.** S7 does not say what an unclosed region, a stray `end` or a misspelled marker does. Here each is a `FAIL`. An unclosed region would otherwise
  pin every later cite to history, so a drifted cite would pass.
* **RD10, a missing directory.** S7: a cite whose directory "holds no Go package of gobble-cli" is `OTHER`. Here, a missing directory under an existing top-level
  directory is a `FAIL`. Why: a mistyped `acpserver/minon/x.go` would otherwise pass as `OTHER`. None of 0089's 14 `OTHER` cites is affected; their directories are the
  root and `llmprovider/…` (AR3).
* **RD11, the cite's form.** A `.go` path span, then one symbol span, across a soft line break too, and no comma lists (AR3's six false failures). S2's
  "`` `path` `Symbol` ``" is kept.
* **RD12, where markers are.** Alone on a line, outside fences. Code spans that mention them are prose (AR3's four false failures).
* **RD13, one table per run.** The names tables of every record named in a run are merged, because the PLAN cites names that only the MADR's table lists.
* **RD14, other repositories.** An addition: `in <name>` regions and `--rev <name>=REV`. S7's `OTHER` stands for every cite outside such a region.
* **RD15, the output.** The follow-up asks for `SKIP` counts; each `SKIP` and `OTHER` cite is also printed as a line, so step 0's record can quote what was not
  checked. The summary line is AR4's.
* **RD16, the Files mode.** S3 and the follow-up: `gopls references` at each declaration, the sorted files printed. Here, also: three GOOS values (AR3), the
  declaration's own file, callees listed but not compared, and the comparison with a phase's Files list done by the tool, where 0089's step 0 item 3 compares by hand.

*(2026-12-17, record pass 2: three more differences, each from a ruled case. With them, 0089's records change in more than the g10 line: AR13's items 3 and 5 to
7 give the text.)*

* **RD17, the names table validated (C81).** S7 does not check the table's own cells. Here a phase must be a heading of a record named in the run, and a Package a
  directory holding Go files, so a run naming 0089-MADR alone fails every names row; 0089's g10 names both records, and its P0 step 3 plants must too.
* **RD18, `self` given (C82).** S7 assumes the record sits in gobble-cli's tree. Here `--repo self=DIR` names it for a record anywhere, which 0089's P0 step 3 needs
  for its copies outside every tree.
* **RD19, Files entries (C85).** S3 compares "against the PLAN's list". Here a base name covers only a directory its block names, so 0089's shorthand holds only where
  a path entry precedes it.

### AR10 — Rows

Each case row's test is a `--self-test` case of the same id, and its plant is that row's own `SELF_PLANTS` entry, with its declared neighbours (A10; Amendment C's
section C2).

* **Fixtures.** The self-test gains `gofix`, a Go module with no dependency, in a git repository of three commits. Its first commit declares `Old`, its second renames it
  `Mid`, its third `New`. It also holds:
  * the AR3 shapes: unexported, generic, test-only, `_windows.go`, `//go:build integration`, a type error, a syntax error, and a nested module;
  * a `use` package calling `F`, and a `Tree` type with `Admit`, `Stop` and `Wait`;
  * a working-tree edit and an untracked file;
  * a second repository, `other`, and a repository `nomod` holding a `.go` file and no `go.mod`;
  * records with markers and a names table, and a PLAN with Files blocks.

  The trees are written once, before any case, and never changed after.

  *(2026-12-17, record pass 2: the fixtures gain what the new rows need.)*
  * Every fixture `go.mod` has the line `go 1.22`, a floor below every fleet host's go, so no host meets C83's refusal in another case. A host whose go is older than
    1.22 is a stop at the phase's step 0.
  * `shapes/shapes.go`, package `shapes`, for C78 and C79: `T` embedding `E` and `*Q` beside the fields `Name` and `NameX`; `E` with the field `X` and the method
    `Promoted`; `Q` with the method `QM`; `type A = E`; a `type (` block declaring `G struct { Inner int }` and `H int`; and a `const (` block of `Long = iota` and
    `LongerName`.
  * `tagonly/t.go`, package `tagonly`, under `//go:build integration` and holding `W`: a package the host's build leaves out on every system (C80).
  * `p/tag.go`'s `Tagged` calls `F`, so a caller's `GOFLAGS=-tags=integration` would add `p/tag.go` to C69's list if it reached gopls (C84). *(Pass 3: C88's
    list, C88 being the `GOFLAGS` leg's row.)*
  * `p/pos.go`, for C69b: ~~`type Pos struct { Fld int }`~~, `func (Pos) M()`, `var A2, B2 int` and the line `var ä, NonASCII = 1, 2`, each referenced from `use/use.go`.
    *(Pass 3, AR15: `Pos` is written across three lines, `type Pos struct {`, `\tFld int` and `}`, which gofmt keeps; gofmt rewrites the one-line form to
    `type Pos struct{ Fld int }`, whose field AR7 does not find. The file, as gofmt leaves it: `package p`, then `Pos`, `func (Pos) M() {}`, `var A2, B2 int` and
    `var ä, NonASCII = 1, 2`, one blank line between declarations. `use/use.go` refers to `p.Pos{Fld: 1}`, `p.Pos{}.M()`, `p.B2` and `p.NonASCII`.)*
  * *(Pass 3.)* `shapes/shapes.go` gains the top-level line `var One, Two int` (C78).
  * *(Pass 3.)* C86's gopls stand-in is written after the fixture, with the fixture's resolved absolute root in its text (C86, C80). C58b's third input uses a
    directory holding only C87's stand-in that prints `golang.org/x/tools/gopls v0.22.0`.
  * *(Pass 4, AR16.)* C84's `go.work`, naming no module, lies outside every fixture tree and outside each tree's parent directories: the self-test's `Context`
    holds the trees under one directory and the `go.work` under a sibling of it. Under C84's plant the pinned `GOWORK=off` is gone, so a case whose child sets no
    `GOWORK` has go search upward for a `go.work`; one found above `gofix` would fail every case, not C84 alone.
  * *(Pass 4, AR16.)* C86's stand-in builds its unreadable line's path with the host's separator, `os.path.join(<root>, "p", "p.go")`: `C:\…\p\p.go` on Windows,
    `/…/p/p.go` elsewhere, never a mix of the two.
  * A fourth repository, `newgo`: one commit, a `go.mod` whose line is `go 1.999`, `p/p.go` declaring `F`, and a record citing it (C83).
  * Every fixture record that holds a names table also holds the headings `### P1.` and `### P2.` (C81).
  * The case rows' cites that go doc alone must decide name a missing file of their package, `p/gone.go` (C49, C51; AR14).
  * *(P3c build pass 3, AR17.)* A fifth repository, `gdep`: one commit, a `go.mod` (`module example.com/gdep`, `go 1.22`) that requires
    `example.com/dep v1.0.0`, which no module cache holds, and `p/p.go` importing it and declaring `F`, `E` (a field `X`) and `T` embedding `E` (C91).
    C91's go calls run with `GOMODCACHE` an empty directory of the self-test's own and the pinned `GOPROXY=off`, so nothing is fetched and the result is
    the same on every host.
  * *(P3c build pass 3.)* C90 runs with the self-test's process in the directory that holds the trees, so `gofix` and `other` are relative paths there,
    and is put back after.
* **The seam.** Every go and gopls call goes through one function. Within one self-test run, the self-test caches its results by (argument list, working directory,
  `GOOS`), as A10 caches `plant.py`'s go runs. A plant that changes an argument list misses the cache and runs for real. `GO`, `GOPLS`, `GO_TIMEOUT` and
  `GOPLS_TIMEOUT` are module values, as `GIT` and `GIT_TIMEOUT` are, so C59 can put a stand-in that hangs in their place. *(2026-12-17, record pass 2, row C77: the
  key also holds the call's timeout, so a call made with another limit misses the cache. A call that timed out, and any call whose `GO` or `GOPLS` is not the real
  tool found when the self-test started (a stand-in), is never stored. The store rule lives in the seam function, so a self-plant on it is seen by its mutant. Why:
  the context, and so the cache, is shared by every mutant of one run (`self_test`), and a cached timed-out result let C59's plant, the limit not passed, survive.)*
* **What the self-test needs.** `git` (C21, unchanged) and `go`: without `go` it exits 2 with `FAIL self-test: go must be on PATH` (C58). `gopls` is DN7's (C76).
  *(2026-12-17, record pass 2, DN7 ruled "Required; install v0.23.0 where missing (Recommended)": from P3d on, the self-test also needs `gopls` v0.23.0. Without it
  it exits 2 with `FAIL self-test: gopls v0.23.0 must be on PATH (go install golang.org/x/tools/gopls@v0.23.0)`, and with another version with the same line and
  `; found <version>` (C58b). P3c's self-test does not need gopls.)* *(2026-12-17, record pass 3, AR15: `<version>` is the version that `gopls version`'s first
  line names, as `v0.22.0`; C58b's third input pins the `; found` leg.)*

| Row | Condition | Outcome | Test | Plant |
| :--- | :--- | :--- | :--- | :--- |
| C46 | a record's cites in prose, in a table cell, after a list marker, as `T.m`, and one wrapped across a soft line break; non-cites: `` `runtime.rs` `x` ``, `` `v1.38.0` `types_gen.go` ``, a double-backtick span, and the second name of `` `p/p.go` `F`, `Missing` ``; a second record holding no cite; a CRLF copy of the first record (moved here from C68 in pass 2: the reader is P3c's) | the cites, and only they, are checked: the summary's T is the fixture's count, and no line names `Missing`; the second record is `FAIL <record>: no symbol cites`; exit 1; the CRLF copy gives the same cites, lines and output as its LF copy | case C46, two records, then the CRLF copy | units not joined across lines, so the wrapped cite is not read and T is one lower |
| C47 | a cite of a missing symbol and a line `<!-- symbols: at nosuch -->`, each inside a backtick fence and inside a tilde fence with an info string | neither is read: no `FAIL` line, and T counts only the cites outside the fences; exit 0 | case C47 | the fence tracking removed, so the fenced cite fails. *(2026-12-18, P3c build pass 3, AR17: narrowed under A10, the PLAN's P3c step 5, to the tilde fence's tracking removed (the fence pattern matches backticks only), so the tilde-fenced cite and marker are read and C47 fails. With every fence's tracking removed, C92's unclosed backtick fence gives no line either, so the plant failed C92 too.)* |
| C48 | a missing symbol at the working tree: `` `p/p.go` `Missing` `` and `` `p/p.go` `T.Missing` ``; (pass 3) then `` `p/p.go` `F` ``, the record's only other cite | `FAIL <record>: p/p.go Missing (line N): no symbol Missing in p in self's working tree` and `… no method or field T.Missing in p …`; the next cite, `F`, is checked and passes; (pass 3) the summary is `symbols: <record>: 1 of 3 pass, 0 skipped, 0 other`: a missing symbol is not counted as a pass; exit 1 | case C48 | (pass 3, AR15) a failing cite counted as a pass, P taken as T less S and O, so the summary reads `3 of 3 pass` while both `FAIL` lines still print. No other case names P where a cite fails (AR15), so it fails C48 alone. ~~(pass 2) go doc's `no method or field` form read as `no symbol`, so the second line reads `no symbol T.Missing in p …`.~~ (Struck in pass 3: it also fails C78, whose `T.Nam` expects `no method or field`, and C79, whose branch runs only on that form.) The first plant, go doc's exit status not read, does not make both pass (AR7's file check turns each into `not declared in p/p.go`) and also fails C49, C50, C54, C64, C66 and C67; it stays the PLAN's G-cp copy plant, which asks only for a `FAIL case C48` line |
| C49 | a renamed symbol: `Old` inside `<!-- symbols: at <first> -->`; `Old` outside any region; `New` outside; and (pass 2) `` `p/gone.go` `f` ``, a missing file of `p`, which declares `F` and no `f` | the region's `Old` passes; `Old` outside is `FAIL …: no symbol Old in p in self's working tree`; `New` passes; `f` is `FAIL …: no symbol f in p …`, go doc's verdict alone deciding it | case C49 | `-c` dropped, so go doc matches `f` to `F` (AR3) and the missing-file cite passes. (Pass 1 cited `f` in `p/p.go`, where the file check fails it with or without `-c`.) |
| C50 | symbols only in test files: `` `p/p_test.go` `helperOnlyInTest` ``; `` `p/p_test.go` `TestGone` ``, not declared; `` `p/p.go` `helperOnlyInTest` ``; `` `p/gone_test.go` `helperOnlyInTest` ``, a missing test file | the first passes by the declaration search; the second is `FAIL …: no declaration of TestGone in p/p_test.go …`; the third `FAIL …: no symbol helperOnlyInTest in p …`; the fourth passes, found in the package's other `_test.go` file (S7) | case C50 | test files sent to go doc, so the first fails |
| C51 | methods and unexported names: `t`, `t.m`, `t.pm` (pointer receiver), `m` (a method by its bare name), `T.f` (an unexported field), `I.Do` (an interface method), `g`, `v` and `C` (a constant in a block); (pass 2) each cited twice, in `p/p.go` and in `p/gone.go`, a missing file, where go doc's verdict alone decides | each passes, the `p/p.go` cites by go doc and the file check, the `p/gone.go` cites by go doc | case C51 | `-u` dropped, so go doc misses the unexported names and their `p/gone.go` cites fail. (Pass 1's cites were all in `p/p.go`, where the declaration search passes `g` and `t` after go doc's `no symbol`, so the plant could not fail the case.) |
| C52 | generics: `G` (`type G[K comparable] struct`), `G.Get` (`func (x G[K]) Get() K`) and `Map` (`func Map[V any](v V) V`) | each passes, the file check included | case C52 | the receiver pattern without its type-parameter list, so `G.Get` is `not declared in p/p.go` |
| C53 | a symbol in another file of its package: `` `p/p.go` `Helper` ``, `Helper` being in `p/q.go`; and `` `p/gone.go` `F` ``, a missing file of the package | the first is `FAIL …: Helper is not declared in p/p.go in self's working tree; declared in p/q.go`; the second passes, checked by its symbol (S7) | case C53 | the file check removed, so the first passes |
| C54 | files the host's build leaves out: `` `p/w_windows.go` `WinOnly` ``, `` `p/tag.go` `Tagged` `` (`//go:build integration`), and `` `p/w_windows.go` `NotThere` `` | the first two pass on every system: go doc misses them where its build leaves the file out, and the declaration search in the cited file finds them; the third is `FAIL …: no symbol NotThere in p …` | case C54 | the fall-back to the declaration search removed, so `Tagged` fails on every system, and `WinOnly` off Windows |
| C55 | a package that does not build: `` `broken/b.go` `B` `` (a type error) and `` `syntax/s.go` `S` `` (a syntax error) | the first passes, since declarations are checked and not builds; the second is `FAIL …: syntax does not parse in self's working tree: syntax/s.go:3:9: expected ')', found '{'`. *(2026-12-18, P3c build pass 3, AR17: the line is matched as a prefix. go appends ` (and 1 more errors)` after `found '{'` (P3c pass 2's probe, the PLAN's pass-2 step 0), so the case asks for a line that begins with this text; the PLAN's pass-3 deviation entry.)* | case C55 | every go doc failure sent to the declaration search, which finds `func S(`, so `S` passes |
| C56 | modules: `` `nested/n/n.go` `N` ``, `nested` holding its own `go.mod`; and in an `in nomod` region, `` `x/x.go` `X` ``, `nomod` holding no `go.mod`; *(2026-12-17, P3c pass 2, the owner's ruling **"Add a 'Nope' input to C56 (Recommended)"**)* also `` `nested/n/n.go` `Nope` ``, a symbol the nested package does not declare | the first passes, go doc run from `nested/`; the second is `FAIL …: no go.mod above x at nomod <rev>`; *(2026-12-17, P3c pass 2)* `Nope` is `FAIL …: no symbol Nope in nested/n in self's working tree`. Under C56's plant (go doc run from the tree's root) go doc gives `no such package` for `nested/n`, C80's fall-back searches `nested/n/n.go` and finds no `Nope`, and the line becomes `FAIL …: no symbol Nope in nested/n in self's working tree (no package for this system; its files searched)`, so C56 fails. Why the input: C80's fall-back (record pass 2) keys on go doc's message, not its cause, so under the plant it found `func N(` and `N` passed: the plant was hidden, and P3c pass 1 stopped on it (the PLAN's "P3c deviation entry (2026-12-17)"). The ruling's option text: "C56 also cites nested/n/n.go Nope: a clean run prints 'no symbol Nope in nested/n …', while under the plant the line gains C80's '(no package for this system; its files searched)', so C56 fails. The plant stays as written; a dated MADR note on C56." The Plant cell is unchanged, and no other row changes | case C56 | go doc run from the tree's root, so `N` fails |
| C57 | other repositories' files and missing directories: `` `types_gen.go` `SubagentUpdate` `` (the root holds no Go file); `` `vendorx/x.go` `X` `` (no top-level `vendorx`); `` `docs/a.go` `X` `` (a directory with no Go file); `` `p/nosuch/x.go` `X` ``; and in an `in other` region `` `zz/x.go` `X` `` | the first three are `OTHER <record>: <path> <Symbol> (line N): <dir> holds no Go package in self's working tree`, counted and not failing; the fourth is `FAIL …: p/nosuch is not a directory in self's working tree`; the fifth `FAIL …: zz holds no Go package at other <rev>` | case C57 | the missing-directory check removed, so `p/nosuch` is `OTHER` |
| C58 | tools missing, the go legs (pass 2: the gopls leg is C58b, in P3d): `go` not on `PATH` for `--symbols`; `--self-test` with `git` on `PATH` and no `go` | exit 2, `check_claims.py: cannot run go: not on PATH`; exit 2, `FAIL self-test: go must be on PATH`; no traceback and no cite checked | case C58, each input in a child process whose `PATH` holds only what that input keeps. The second runs only where git's directory holds no `go`, and the case's `ok` line says when it was not run. Its child has C21's marker set, so a planted script that skips the check stops at the marker (exit 3) instead of running a whole self-test | the `shutil.which("go")` check removed, so the first input reaches go doc and fails with another line |
| C59 | timeouts, the go leg (pass 2: the gopls leg is C59b, in P3d): a go doc call past `GO_TIMEOUT`, lowered to 2 s through the seam, the command a stand-in that hangs on `doc` (as C44's `hang.py`) and answers `env GOVERSION` with `go1.22.0` (C83's probe) | the call's process tree is killed. `FAIL …: go doc timed out after 2 s`; the next cite of that tree `FAIL …: not run: go doc timed out after 2 s earlier in this tree`; another tree's cite checked. The stand-in's process is gone afterwards | case C59 | the limit not passed to the go doc call, so the stand-in's 10 s run ends and the cite reads as a missing symbol. Caught only because C77 stores no timed-out or stand-in result (the review's case 2) |
| C60 | history regions in sequence: `at <first>` with a cite of `Old`, then `at <second>` with `Mid` (S7: the next region marker closes the first), then `end`, then `New`; and a region at a revision the fixture does not hold | each cite is read at its own region's revision and passes, `New` at the working tree; the unknown revision's cite is `FAIL …: revision <rev> not in self`. After the run the fixture's `.git` holds no `worktrees` entry, its `git status --porcelain` is unchanged, and the run's temporary checkouts are gone | case C60 | the second `at` not closing the first, so `Mid` is read at the first revision and fails |
| C61 | marker faults: an `at` region open at the record's end; an `end` with no region open; `<!-- symbols: at -->`; `<!-- symbols: maybe -->`; `<!-- symbols: at x` with no `-->`; and S7's marker text inside a code span in a sentence | `FAIL <record>: line N: history region opened here is not closed`, its cites still read at its revision; `… symbols: end with no region open`; `… malformed marker` for the next three; the code span is prose, and gives no line; exit 1 | case C61 | the end-of-record check removed, so the open region gives no line |
| C61b | (pass 2; the review's case 7, under C61's condition, as a row of its own because a row holds one self-plant) marker look-alikes, each alone on its line: `<!--symbols: end-->`, `<!-- Symbols: at x -->`, `<!--  symbols: names -->` (two spaces) and `<!-- symbolsx -->`; and `` `<!--symbols: end-->` `` inside a code span in a sentence | `FAIL <record>: line N: malformed marker` for each of the four; the code span is prose and gives no line; exit 1 | case C61b | the look-alike test reduced to pass 1's exact, case-sensitive prefix `<!-- symbols`, so the first two and the third are prose and give no line |
| C62 | the names table: the marker, a blank line, then the table; a Symbol cell `` `Tree.Admit`, `Tree.Stop` (see `NotAName`) ``, Package `p`, built in P1; cites of `Tree.Admit` and of `Tree.Wait`, which has no row while `Tree` has one (built in P1); a cite of `NotAName`; a second record citing `Tree.Stop` with no table of its own | with `--built ''`: `SKIP …: built in P1, not built` for `Tree.Admit`, `Tree.Wait` (it follows `Tree`) and the second record's `Tree.Stop`; `NotAName` is no name, so its cite is checked and fails. With `--built P1`, each is read at the working tree and passes | case C62, both runs | the member rule removed, so `Tree.Wait` is checked under `--built ''` and fails |
| C63 | deleted names: `Gone` deleted in P2 and not built by the record; `Temp` built in P1 and deleted in P2; `--built P1,P2 --deleted-at <first>`; then the same without `--deleted-at` | `Gone` is read at the first commit and passes, though the working tree lacks it; `Temp` is `SKIP …: built in P1 and deleted in P2`; without `--deleted-at`, exit 2, `--deleted-at REV is needed: names deleted in a built phase are cited` | case C63 | deleted names read at the working tree, so `Gone` fails |
| C64 | a names-table entry never built: a row `Never`, package `p`, built in P1, cited nowhere; `--built P1`; `p` has no `Never` | `FAIL <record>: line N: names row: Never is built in P1, which is built, but no symbol Never in p in self's working tree`; exit 1 | case C64 | names rows not checked, so the run exits 0 |
| C65 | usage: `--built P1,phase2`; `--built` without `--symbols`; `--symbols --format index`; `--symbols --placeholder '<a>=b'`; `--symbol` without `--files`; `--phase` without `--against`; `--files` without `--symbol`; `--symbol` values `/abs/p.go:F`, `../p.go:F`, `p\p.go:F` and `p/p.go` | exit 2 for each, stderr naming the flag or the value; nothing is checked | case C65, each its own run. *(2026-12-18, P3c build pass 3, AR17, under the owner's ruling "Pass 3: add 3 rows, fix all (Recommended)", whose text was: "… Tighten C65 to check that the error names its flag …".)* Each input passes only when its stderr names that input's own flag or value: `phase2`, `--built`, `--format` and `--placeholder`; for the inputs argparse refuses in P3c (`--symbol` and its four values, `--phase`, `--files`), a stderr line ending `error: unrecognized arguments: <flag>`, argparse's own message. Pass 2's disjunct `or "--symbol" in err` is gone: every usage line holds `[--symbols]`, so it passed a refusal that named no flag (the review's finding 4, its mutant `mut65.py`) | the `--built` item check removed, so `phase2` is taken and the run exits 0 |
| C66 | `--rev self=REV` on a dirty tree: the working tree adds an uncommitted `Dirty` to `p/p.go` and an untracked `p/new.go` declaring `Fresh`; cites of both | without `--rev`, both pass. With `--rev self=HEAD`, both fail: `no symbol Dirty in p at self HEAD`, and `Fresh` likewise, checked by its symbol since `p/new.go` is not at `HEAD`. The working tree's bytes, `git status --porcelain` and the absence of `.git/worktrees` are the same before and after both runs | case C66 | `--rev` ignored for `self`, so the second run passes |
| C67 | another repository at a pinned commit: an `<!-- symbols: at <c1> in other -->` region in a `gofix` record, `other` passed by `--repo other=DIR`, then found by B6's search; then `--rev other=<c2>`, where `<c2>` renamed one name; and an `in missing` region | the region's cites are read in `other` at `<c1>` and pass in both runs; with `--rev other=<c2>`, the renamed name is `FAIL …: no symbol … at other <c2>`; `in missing` gives C30's `no checkout of missing (pass --repo missing=DIR)`; the names table does not apply inside an `in` region | case C67 | `in <name>` ignored, so the cites are read in `self` and fail |
| C68 | Windows paths, on every system: references lines `C:\w\gofix\p\p.go:4:6-7`, `c:\w\gofix\use\use.go:5:25-26` and `C:\w\gofix\q\q.go:3:1-4:2`, and a `callee[0]` line, read against the root `C:\W\gofix` with Windows' case rule; the same lines in POSIX form against `/w/gofix` (pass 2: the CRLF record moved to C46) | `p/p.go`, `use/use.go` and `q/q.go` from both forms, the drive letter's case and the separators folded | case C68: the parser called directly, with the root and the case rule passed in, so the Windows forms are tested on every host | ~~the location split at its first `:`, so a drive letter's colon ends the path~~ (pass 4, AR16, FIX-B) the `<line>:<col>-<line>:<col>` form not matched, so `q/q.go` is missing from both forms. The first-`:` split stays only as the PLAN's P3d step 4 G-cp copy plant: on Windows it also breaks every real gopls path, so as a self-plant it failed other cases |
| C69 | `--files --symbol p/p.go:F`, `F` being referenced in `p/p_test.go`, `use/use.go`, `p/w_windows.go` and `p/l_linux.go`, and in `p/tag.go` under `//go:build integration`; ~~(pass 2, C84's `GOFLAGS` leg) the same run in a child process whose environment holds `GOFLAGS=-tags=integration`~~ (pass 3: that input moved to its own row, C88) | `file` lines, sorted: `p/l_linux.go`, `p/p.go`, `p/p_test.go`, `p/w_windows.go`, `use/use.go`; exit 0; the same on every host, ~~and the same with the caller's `GOFLAGS`,~~ `p/tag.go` absent (O10) | case C69 | ~~one gopls run with the host's `GOOS`, so the other systems' files are missing~~ (pass 4, AR16, FIX-C) only the last `GOOS` run's files kept, no union: AR8's order ends with `windows`, so `p/l_linux.go` is missing. C59b, C69b, C71, C85, C86 and C88 hold under it (AR16). The struck plant also failed C59b, whose line names `GOOS=linux`, and C86, which expects one `FAIL` line per `GOOS`, on the macOS and Windows hosts |
| C69b | (pass 2; the review's case 12, C69's positions, as a row of its own) `--files` with `--symbol p/pos.go:Pos.M` (a method), `p/pos.go:Pos.Fld` (a field; pass 3: on the line `\tFld int` of `Pos` written across three lines, AR10), `p/pos.go:B2` (the second name of the top-level `var A2, B2 int`) and `p/pos.go:NonASCII` (on the top-level line `var ä, NonASCII = 1, 2`) | (pass 3) each is found by AR7's search as pass 3 widens it, at its name's own column; for each, `file p/pos.go` and `file use/use.go`; no `FAIL` line; exit 0 | case C69b | the column counted in runes, so `NonASCII`'s position falls one byte left of the name and gopls exits 2, `no identifier found` |
| C70 | callees: `F` calls `h` in `q/q.go`; `--symbol p/p.go:T` (a type) | a `callee q/q.go` line, not compared; for `T`, no `callee` line, and `call_hierarchy` is not run | case C70 | the `callee` lines dropped |
| C71 | `--against plan.md --phase P7`, whose `### P7.` section's Files block lists `p/` (a directory), `use/gone.go` (a path entry naming `use/`, matching no scanned file; pass 2, C85), `use.go` (a base name) and `docs/x.md` (~~an extra entry~~ pass 3: a span that is no entry under C85, since a file entry ends in `.go`; a document the phase names), beside a `### P17.` section; then a copy without `use.go` | exit 0, and `docs/x.md` gives no line; for the copy, `FAIL plan.md: P7: use/use.go is not in the Files list (from p/p.go:F)`, exit 1; nothing is read from P17's section | case C71, both runs | directory entries not honoured, so `p/p.go` fails in the first run. *(2026-12-19, P3d build pass 1: swapped under A10, the PLAN's P3d step 5. With directory entries not honoured, C85's `p/` covers nothing either, so its scanned `p/` files each fail and C85 fails too (the PLAN's P3d pass 1 entry). The self-plant is the other change in this row's code that its Outcome names, "nothing is read from P17's section": the section not ended at the next heading of its level, so P7's section runs on into P17's, whose prose names `use/use.go`, and the copy without `use.go` passes. The plan fixture's P7 Files block runs to its section's end, so the plant reaches P17's text.)* |
| C72 | Files faults: `--symbol p/p.go:Nope` with no declaration, beside `p/p.go:F`; `--phase P9` with no heading; a section with no Files block; gopls exiting 2 at a position (a stand-in, which from pass 2 answers `version` with v0.23.0 for C87's check) | `FAIL --symbol p/p.go:Nope: no declaration of Nope in p/p.go`, `F` still scanned, exit 1; exit 2, `--phase P9: no heading for P9 in plan.md`; exit 2, `P8: no Files block in plan.md`; `FAIL --symbol …: gopls references exited 2 (GOOS=<os>): <first line>` | case C72 | a missing declaration read as line 1, column 1, so gopls is run and the line is gopls's `no identifier found` |
| C73 | the owner's ruling, recorded in gobble-cli as 0089 MR11, 2026-12-17, **"In go-shared, a mode of check_claims.py"**: 0089's g10 and step 0 run this repository's modes | g10 is `python3 <go-shared>/scripts/check_claims.py --symbols --built <the built phases> --deleted-at 5cc4f77 <the 0089 MADR> <the 0089 PLAN>`, and step 0's scan is `--files --symbol <path>:<Symbol>… --against <the 0089 PLAN> --phase <Pn>`. 0089's P0 pins the commit that builds P3c, and quotes the run's first line with no `dirty`. *(Pass 2, under "Split: P3c symbols, P3d Files (Recommended)": 0089's P0 pins P3d's commit, the first to hold both modes.)* | not a case: the PLAN's P3c step 6 (the symbol mode) and P3d step 6 (the Files mode), on a scratch clone of gobble-cli with the 0089 pair. `--symbols --built ''` exits 0. The Files mode, for P3's `linkFor` and P4's `takeMinions` and `refuseMinion`, exits 0 against their lists | in that clone, at P3d, a copy of the 0089 PLAN with `acpserver/minionbg.go` taken out of P3's Files list: the Files run exits 1 with one `FAIL` line naming it (0089 S3's plant) |
| C74 | the owner's ruling on case 8, recorded in gobble-cli as 0089 MR9, 2026-12-17, **"History at 5cc4f77, new names later (Recommended)"**, with 0089's S7 as its definition | the markers, the names table and `--built` as AR6 and AR7, with AR9's differences | the case rows C60 to C64, C66 and C67; and the PLAN's P3c step 6 with 0089's own S7 plants | on a scratch copy of the 0089 MADR, with `--built P0` (pass 2: run with the 0089 PLAN beside it, C81, and repeated outside every tree with `--repo self=`, C82): (a) the Defects table's `runBatch` cites moved out of their `938fd19` region give `FAIL` lines; (b) ~~`Tree.Admit` taken out of the names table and cited outside a region gives a `FAIL` line~~ (pass 4, AR16, FIX-A, 0089-PLAN P0 step 3's plant (b)) `CheckBudget` taken out of the names table and cited, with its file `subagent/budget.go`, outside a region gives a `FAIL` line: `func CheckBudget` is in no file at `5cc4f77` and in `subagent/budget.go` at `938fd19`. 0089's names table now has a `Tree` row, built in P1, so `Tree.Admit`, taken out of the table, follows that row and is `SKIP` with `--built P0`, not `FAIL` (0089-PLAN P0 step 3) |
| C58b | (pass 2) tools missing, the gopls legs, under DN7's ruling: `gopls` not on `PATH` for `--files`; `--self-test` with `git` and `go` on `PATH` and no `gopls`; (pass 3, AR15) `--self-test` with `PATH` holding first a directory with only a stand-in `gopls` whose `version` prints `golang.org/x/tools/gopls v0.22.0`, then the directories of `git` and `go` | exit 2, `check_claims.py: cannot run gopls: not on PATH (install golang.org/x/tools/gopls@v0.23.0)`; exit 2, `FAIL self-test: gopls v0.23.0 must be on PATH (go install golang.org/x/tools/gopls@v0.23.0)`; (pass 3) exit 2, the same line ending `; found v0.22.0`; no traceback and no symbol scanned | case C58b, the first two inputs each in a child process whose `PATH` holds only the directories of `git` and `go`. The second runs only where neither directory holds `gopls`, and the case's `ok` line says when it was not run. (Pass 3) The third runs on every host: the stand-in, first on `PATH`, is the `gopls` that `shutil.which` finds (on Windows a `gopls.cmd` that runs the stand-in with the self-test's Python). (Pass 4, AR16) The self-test's version check runs the path `shutil.which("gopls")` returned, as its argument list's first item, never a bare `gopls`: an argument list does not resolve `gopls.cmd` on Windows, so a bare name would not reach the stand-in there. Each `--self-test` child has C21's marker set, as C58's, so a planted script that skips the check stops at the marker (exit 3). *(2026-12-21, P3d build pass 2, the owner's ruling "Scratch PATH with only git and go (Recommended)": the first two inputs no longer take "the directories of `git` and `go`" as their `PATH`. The case writes a link to each of the two tools `shutil.which` finds, `git` and `go`, into a scratch directory of its own (on Windows a `.cmd` shim that runs the tool, as the third input's stand-in does), and those two inputs run with that directory alone on `PATH`, so gopls is absent on every host, including one whose `git`, `go` and `gopls` share a directory (the Linux machine, found at P3d build pass 1, T2). The "not run" note and its skip are gone; the third input and C58's inputs are unchanged. The Outcome cell is unchanged.)* | the `shutil.which("gopls")` check removed, so the first input reaches the gopls call and fails with another line |
| C59b | (pass 2) timeouts, the gopls leg: `--files --symbol p/p.go:F` with `GOPLS_TIMEOUT` lowered to 2 s through the seam, `GOPLS` a stand-in that answers `version` with `golang.org/x/tools/gopls v0.23.0` and hangs on `references` | the call's process tree is killed; `FAIL --symbol p/p.go:F: gopls references timed out after 2 s (GOOS=linux)`; gopls is not run again in that tree; the stand-in's process is gone afterwards; exit 1 | case C59b | the limit not passed to the gopls call, so the stand-in's 10 s run ends and its empty output lists no file |
| C77 | (pass 2; the review's case 2) the seam's cache, in one context: a stand-in `go` that hangs on `doc`, called twice through the seam with the same arguments and a 2 s limit; the real `go`, called with the same arguments and limits of 120 s and 60 s, then 120 s again | the stand-in runs twice, its marker file counting 2: no stand-in or timed-out result is stored. The real go's first two calls both run (the key holds the limit) and the third is served from the cache: after the three calls the cache holds two entries for them | case C77, (pass 3) in a fresh `Context` of its own, not the run's shared one, so its stand-in's calls, and anything a mutant's seam stores, never reach the cache the other cases read. *(2026-12-18, P3c build pass 3, AR17, the owner's ruling "Ratify both; pass 3 follows the order (Recommended)": "Both entries stand as recorded, with your ruling quoted." The fresh `Context` is a fresh cache of the case's own, swapped into the run's `Context` for its calls and put back after (P3c pass 2's entry, ratified). Under "Pass 3: add 3 rows, fix all (Recommended)", whose text was: "… and C77 to check the third call is served from the cache …": the third call must be seen served from the cache: it returns the very tuple the first 120 s call stored (identity, `is`), and the 60 s call a tuple of its own. Pass 2 counted the stored keys only, which three real calls leave the same with the lookup removed (the review's finding 5, its mutant `mut77.py`).)* | the store condition made always true, so the stand-in's timed-out result is stored and its second call does not run (the marker counts 1) |
| C78 | (pass 2; the review's case 3) the declaration search's word boundary, in `shapes/shapes.go`: cites of `Long`, `LongerName` and `Lon` beside the block line `\tLong = iota`; of `T.Name`, `T.NameX` and `T.Nam` beside the field lines `\tName  int` and `\tNameX int`; (pass 3) of `Two` and `Tw` beside the top-level line `var One, Two int` | `Long`, `LongerName`, `T.Name` and `T.NameX` pass; (pass 3) `Two` passes, go doc and AR7's file check both finding it; `Lon` is `FAIL …: no symbol Lon in shapes in self's working tree`; (pass 3) `Tw` is `FAIL …: no symbol Tw in shapes in self's working tree`; `T.Nam` is `FAIL …: no method or field T.Nam in shapes …`; exit 1 | case C78 | the boundary dropped from block, field and (pass 3) top-level name-list lines, so the prefix match passes `Lon`, `Tw` and `T.Nam`. (Pass 4, AR16) The three rules share one boundary constant (AR7's "One boundary"), so the plant is one change, to that constant |
| C79 | (pass 2; the review's case 4) struct shapes in `shapes/shapes.go`: `G.Inner` (a field of a struct in a `type (` block); `H` (a type in that block); `T.E` (an embedded `E`); `T.Q` (an embedded `*Q`); `A` (`type A = E`); `` `shapes/gone.go` `T.E` `` (a missing file); `T.X` (promoted from `E`); `T.Promoted` (a method promoted from `E`); `A.Promoted` (through the alias) | the first six pass; `T.X` is `FAIL …: X is promoted into T from E; cite E.X`; `T.Promoted` is `FAIL …: Promoted is promoted into T from E; cite E.Promoted`; `A.Promoted` is `FAIL …: A is an alias of E; cite E.Promoted`; exit 1 | case C79 | a `type (` block's struct searched at one indent only, so `G.Inner` is `FAIL …: G.Inner is not declared in shapes/shapes.go …` |
| C80 | (pass 2; the review's case 5) a package the host's build leaves out entirely, and messages made relative: `` `tagonly/t.go` `W` ``; `` `tagonly/gone.go` `W` `` (a missing file); `` `tagonly/t.go` `Nope` ``; and C55's syntax-error cite | `W` passes twice, by the declaration search after go doc's `no such package`; `Nope` is `FAIL …: no symbol Nope in tagonly in self's working tree (no package for this system; its files searched)`; the syntax error's line is C55's; no output line holds the fixture's absolute path, the home directory or a module path; exit 1. (Pass 4, AR16) On Windows each spelling of the root is matched and the relative path is printed with `/` (AR7's C80 note) | case C80 | the `no such package` fall-back removed, so `W` is `FAIL …: go doc: doc: no such package: tagonly` |
| C81 | (pass 2; the review's case 6) the names table validated: a row built in `P15`; a row deleted in `P16`; a row whose Package is `pp` (no such directory); a row whose Package is `docs` (no `.go` file); (pass 3) the `pp` and `docs` rows each built in `—` and deleted in `P2`; the records hold `### P1.` and `### P2.` only; the first run gives no `--built`; then a run with `--built P1,P15` | `FAIL <record>: line N: names row: built in P15, which is no phase heading of the records named`; the same for `deleted in P16`; `… names row: Package pp is not a directory of self holding Go files`, and the same for `docs`, (pass 3) in each run: P2 is built in neither, so neither row is skipped and AR6 checks its Package at the working tree; in the second run, also `FAIL --built: P15 is no phase heading of the records named`; exit 1 each | case C81, both runs | the names-row phase check removed, so the `P15` row is taken and its cite is `SKIP …: built in P15, not built` |
| C82 | (pass 2; the review's case 8) records outside a work tree: a copy of a `gofix` record in a directory in no work tree, run with `--repo self=<gofix>` and without it; then a `gofix` record and an `other` record in one run, without `--repo self` | with the flag, the copy's cites are read in `gofix` and give the original's output; without it, exit 2, `check_claims.py: <record> is in no git work tree: pass --repo self=DIR`; the two-tree run, exit 2, `check_claims.py: the records are in two work trees: pass --repo self=DIR` | case C82. It first checks that its directory is in no work tree (`git rev-parse` fails there), and reports that as its problem if it is | `--repo self=` not read by `--symbols`, so the copy exits 2 with the flag given |
| C83 | (pass 2; the review's case 9) a module that needs a newer go: `newgo`'s record, citing `p/p.go` `F` twice | exit 2, one stderr line, `check_claims.py: ./go.mod needs go >= 1.999; this go is <GOVERSION> (GOTOOLCHAIN=local)`; no cite line | case C83 | the version probe removed, so each cite is `FAIL …` with go's `go.mod requires go >= 1.999` and the run exits 1 |
| C84 | (pass 2; the follow-up on GOWORK and GOFLAGS) the caller's environment: in a child process whose environment holds `GOWORK=<a go.work naming no module>` and `GOFLAGS=-tags=integration`, cites of `p/p.go` `F` and `p/gone.go` `Tagged`; (pass 4, AR16) that `go.work` lies outside every fixture tree and each tree's parent directories (AR10), so under the plant a case whose child sets no `GOWORK` finds no `go.work` above its tree | the same output as with neither set (pass 3: the same run in a child whose environment holds neither): `F` passes; `Tagged` is `FAIL …: no symbol Tagged in p …`; exit 1 | case C84. go doc reads no `-tags` from `GOFLAGS` (AR14's probe), so ~~the `GOFLAGS` leg is seen in the Files mode, by C69's input with the same environment, from P3d~~ (pass 3) this case sees the `GOWORK` leg; the `GOFLAGS` leg is C88's, in P3d | (pass 3, AR15) the pinned `GOWORK=off` replaced by the caller's `GOWORK`, so `F` fails with go's `no modules were found in the current workspace`; the other three pinned values stand, so C88, whose children set no `GOWORK`, holds. ~~the caller's values applied over the four pinned ones, so `F` fails with go's `no modules were found in the current workspace`. From P3d it also fails C69, a declared neighbour~~ (struck in pass 3: a declared neighbour must hold, `judge_plant`, and pass 2's plant failed C69's caller-`GOFLAGS` input) |
| C85 | (pass 2; the review's case 10) Files entries: `--against plan.md --phase P5`, whose Files block lists `p/` and `use.go`, with the spans `Tree.Admit` and `a.links`, and no path entry naming `use/` | `FAIL plan.md: P5: use/use.go is not in the Files list (from p/p.go:F)`; `Tree.Admit` and `a.links` cover nothing and give no line; exit 1 | case C85 | a base name made to cover its name in any directory, so `use/use.go` is covered and the run exits 0 |
| C86 | (pass 2; the review's case 11, its first half) gopls output the tool cannot read: `--files --symbol p/p.go:F` with `GOPLS` a stand-in that answers `version` with v0.23.0 and prints, for `references`, one well-formed line and the line ~~`something else`~~ (pass 3, AR15) ~~`something else in <root>/p/p.go`~~ (pass 4, AR16) `something else in <path>`, `<path>` being `os.path.join(<root>, "p", "p.go")` with the host's separator throughout, `<root>` being the fixture's resolved absolute root, written into the stand-in after the fixture; (pass 4) its well-formed line uses gopls's one-line form, `<path>:3:6-7` (AR8's pass-4 note); (pass 3) for `call_hierarchy` it prints nothing and exits 0 | `file p/p.go` listed; (pass 3) no `callee` line; for each GOOS, `FAIL --symbol p/p.go:F: gopls references printed a line the tool cannot read (GOOS=<os>): something else in p/p.go`, the path made repository-relative (C80); no output line holds the fixture's absolute path; exit 1 | case C86. (Pass 3) removing C80's relative messages fails it, which no other case does (the delta check's probe: in a passing run no input makes go or gopls print an absolute path); the PLAN's P3d step 4 sees that on a scratch copy | lines of neither form dropped, so the run exits 0 |
| C87 | (pass 2; the review's case 11, its second half, under DN7's ruling) the gopls version enforced: `--files --symbol p/p.go:F` with `GOPLS` a stand-in whose `version` prints `golang.org/x/tools/gopls v0.22.0`; then one whose `version` prints `gopls: unknown` | exit 2, `check_claims.py: gopls v0.22.0 is not the pinned v0.23.0 (go install golang.org/x/tools/gopls@v0.23.0)`; exit 2, `check_claims.py: cannot read gopls version: gopls: unknown`; no symbol scanned | case C87 | the version check removed, so the scan runs with the stand-in and does not exit 2. (Pass 3: removed where the Files mode calls it. The self-test calls the same check for its own requirement, and that call stands, so C58b's third input holds under this plant.) |
| C88 | (pass 3, AR15; C84's `GOFLAGS` leg, moved from C69 to a row of its own) the caller's `GOFLAGS` in the Files mode: `--files --symbol p/p.go:F` run twice, each in a child process, once with the self-test's environment less `GOFLAGS` and once with `GOFLAGS=-tags=integration` added; `p/tag.go`, under `//go:build integration`, calls `F` | the two runs print the same lines and exit alike; neither prints `file p/tag.go` (O10) | case C88. It compares its two runs with each other, not with C69's list, so a plant on C69's three-`GOOS` rule changes both runs alike and C88 holds | the pinned `GOFLAGS=-mod=readonly` replaced by the caller's `GOFLAGS`, so gopls lists `p/tag.go` under each `GOOS` in the second run (pass 3's probe) and the runs differ. C84 holds under it: go doc reads no `-tags` from `GOFLAGS`, and its `F` and `Tagged` read as before (pass 3's probe) |
| C89 | (P3c build pass 3, 2026-12-18, AR17; the owner's ruling **"Pass 3: add 3 rows, fix all (Recommended)"**, whose text was: "First add three decided rows to Amendment R: check the self directory, resolve relative paths once, read go's whole stderr. …"; the review's finding 1) with `--symbols`, a `--repo NAME=DIR` whose DIR is unusable, each with a `gofix` record citing `p/p.go` `F` and `p/p.go` `Missing`: `--repo self=<a missing directory>`; `--repo self=<a file>`; `--repo self=<gofix>/p` (inside the work tree, not its top level); `--repo self=<a directory in no work tree>`; `--repo other=<a missing directory>`; `--repo other=<a file>` | exit 2 for each, one stderr line `check_claims.py: --repo NAME=DIR: <why>`, the value as given, `<why>` being `no such directory`, `not a directory`, or (for `self`) `not the top level of a git work tree`; nothing is checked: no `FAIL`, `SKIP`, `OTHER` or `symbols:` line | case C89, each input its own run | the check removed from the normaliser (AR7's C89 note), so `--repo self=<a missing directory>` makes both cites `OTHER` and the run exits 0, the review's probe |
| C90 | (P3c build pass 3, AR17; the same ruling: "resolve relative paths once"; the review's finding 2) relative repository paths, from the directory that holds the fixture trees: a `gofix` record with the headings `### P1.` and `### P2.`, a names row `Gone`, Package `p`, deleted in P2; a history region at `<first>` citing `Old`; an `in other` region at `<o1>` citing `Beta`; and the cites `Gone` and `Missing`, all in `p/p.go` but `Beta` in `o/o.go`; run with `--built P1,P2 --deleted-at <first> --rev self=<first>` (one temporary checkout of `gofix` serves the region, `--deleted-at` and `--rev`) and, in turn, `--repo self=gofix --repo other=other`; `--repo self=gofix --search .`; `--repo self=gofix` alone (the default search, beside `self`) | each run prints exactly what the same run with absolute paths (`--repo self=<gofix> --repo other=<other>`) prints, and exits alike, and that run prints the record's summary line. In a clean run that is one line, `FAIL …: p/p.go Missing (line N): no symbol Missing in p at self <first>`, `Old`, `Beta` and `Gone` passing in their temporary checkouts, exit 1. Every repository path is resolved once, against the directory the tool was started in (AR7's C89 note) | case C90, the three runs each compared with the one absolute run. It compares output with output, not with fixed lines, so another row's plant that changes both alike (C63's reads `Gone` at the working tree, C66's ignores `--rev self=`) leaves it holding | the resolution dropped from the normaliser, so the relative `gofix` reaches `git clone`, run from the temporary holder, and every read at a revision, the region's, `in other`'s, `--deleted-at`'s and `--rev`'s, is `FAIL …: cannot check out …`, the review's probe |
| C91 | (P3c build pass 3, AR17; the same ruling: "read go's whole stderr"; the review's finding 3) go doc's other lines: in `gdep` (AR10), whose module requires `example.com/dep`, with `GOMODCACHE` an empty directory, so go doc prints `go: module lookup disabled by GOPROXY=off` and a `missing go.sum entry` line before its `doc:` line, whatever the package (pass 3's probe): cites of `p/p.go` `T.E` (an embedded field, passing by C79's file check after go doc's `no method or field`), `p/p.go` `Missing` (go doc's `no symbol`) and `p/p.go` `T.Nope` (go doc's `no method or field`) | `T.E` passes; `Missing` is `FAIL …: no symbol Missing in p in self's working tree`; `T.Nope` is `FAIL …: no method or field T.Nope in p in self's working tree`; exit 1. The three forms, `no symbol`, `no method or field` and `no such package`, are matched on any stderr line (AR7's C91 note), so C54's, C79's and C80's rules read go doc's verdict under the warning as without it. No network: `GOPROXY=off` is pinned and the cache is empty | case C91. Its inputs reach two of the three forms; all three are read from the one value the plant changes. A cite passing by C54's fall-back (`p/w_windows.go` `WinOnly`) or C80's (`tagonly/t.go` `W`) is not an input: C54's and C80's own plants remove those fall-backs, so either plant would fail C91 too (A10: a plant fails its own case alone). The PLAN's pass-3 record shows those cites under the warning in a run outside the self-test | the forms matched on go doc's first line only, as pass 2 read them, so each of the three cites is `FAIL …: go doc: go: module lookup disabled by GOPROXY=off` |
| C92 | (P3c build pass 3, AR17; the owner's ruling **"Pull in all three"**, whose text was: "Three rows: the unclosed fence is a FAIL; …"; the review's first open question) a fenced block still open at the record's end: a cite `p/p.go` `F`; a line of three backticks, `x` and three backticks (inline code, its info string holding a backtick); a cite `p/p.go` `g`; then a line of three backticks and `go`, a cite `p/p.go` `Missing`, and no closing line | `FAIL <record>: line N: code fence opened here is not closed`, N being the line of three backticks and `go`, as RD9's unclosed region; the open fence's lines are still skipped, so no line names `Missing`; the inline-code line opens no fence (AR5's C92 note), so `g` is read and T is 2; exit 1 | case C92 | the end-of-record fence check removed, so no `FAIL` line prints and the run exits 0. (The opener rule has no plant of its own: C92's case pins it, N and T both changing under the literal rule, which is what pass 2's code shows red) |
| C93 | (P3c build pass 3, AR17; the same ruling: "… a go doc timeout stays a FAIL even when a _test.go search finds the name; …"; the review's second open question) a names row whose go doc times out or whose tree's go is marked hung: a row `helperOnlyInTest`, Package `p`, built in P1 with P1 built, the name declared only in `p/p_test.go`; its own check (AR6) at `gofix`'s working tree, first with that tree's go marked hung by a timeout, `go doc timed out after 2 s`, as AR7's bounds mark it; then the same row at a tree whose go is not marked | the first is `FAIL` with `names row: helperOnlyInTest is built in P1, which is built, but not run: go doc timed out after 2 s earlier in this tree`; a go doc call that itself times out gives the same `FAIL` with `go doc timed out after <N> s`, the same branch (go doc's reason for not answering). The `_test.go` search runs only when go doc ran and missed the name (AR6's C93 note), so the second passes, found in `p/p_test.go` | case C93: the names row's own check called directly, as C68 calls the parser and C77 the seam, with the tree marked as a timeout marks it. ~~A go doc call that really times out needs C59's limit, and C59's plant (the limit not passed) would then fail this case too (A10); both legs leave by the same branch.~~ *(2026-12-18, struck: the third leg below makes go doc time out through a seam stand-in that takes no limit.)* *(2026-12-18, P3c pass 3 follow-up, AR17, under the owner's ruling **"Fix now; full re-runs (Recommended)"**, whose text was: "A short follow-up adds a C93 case where go doc really times out, and makes C94 compare file identity rather than spelling. Each new case must catch a planted break. …"; the pass-3 code review's Important finding 1.)* A third leg, where go doc itself times out: the same row's own check at a tree whose go is not marked, with the seam (`tool_call`) swapped for a stand-in that answers each `doc` call as AR7's bound reports a timeout, `timed out after 2 s`, and put back after. It is `FAIL` with `names row: helperOnlyInTest is built in P1, which is built, but go doc timed out after 2 s`, and the tree is marked `go doc timed out after 2 s` afterwards. The stand-in takes no limit, so C59's plant (the limit not passed) leaves it holding (A10). A guard keyed on the reason text and not on the tree's mark (the review's mutant `m93.py`) passes the first two legs and fails this one | the guard removed, so the `_test.go` search runs after the timeout too, finds `helperOnlyInTest`, and the first check passes |
| C94 | (P3c build pass 3, AR17; the same ruling: "… a duplicate record argument is refused with exit 2."; the review's third open question) one record named twice: `--symbols <rec> <rec>`, the record a `gofix` record with a names table; then `<rec>` and the same file spelled through its directory's parent (`records/../records/<name>.md`) | exit 2 for each, one stderr line `check_claims.py: <second>: named twice (the same file as <first>)`, each spelling as given, ~~the files compared once resolved~~ *(2026-12-18, P3c pass 3 follow-up: the files compared by identity, the Test note)*; nothing is checked: no `FAIL`, `SKIP`, `OTHER` or `symbols:` line | case C94, both runs. *(2026-12-18, P3c pass 3 follow-up, AR17, under the owner's ruling **"Fix now; full re-runs (Recommended)"**, whose text was: "… and makes C94 compare file identity rather than spelling. Each new case must catch a planted break. …"; the pass-3 code review's Minor finding 3.)* The records are compared by file identity, `os.stat`'s device and inode (`st_dev`, `st_ino`), not by their resolved spelling: pass 3 compared `os.path.normcase(os.path.realpath(…))`, which folds no case on macOS, so `--symbols rec.md REC.md` on a case-insensitive file system read the record twice and exited 1 (the review's probe). A third run: `<rec>` and the same file named with its file name in upper case, the same Outcome. It runs only where the file system folds case, probed at run time in the case's own records directory (the upper-case name exists and is the same file as `<rec>`); elsewhere the case's `ok` line says that run was not made. The PLAN's follow-up execution record names the hosts where it ran | the check removed, so the record is read twice, its names row is `FAIL …: names row: … is also on line N of <rec>`, and the run exits 1 |
| C75 | (pass 2: was open, AR11's three options) the owner's DN6 ruling, 2026-12-17, **"Next, before P2b (Recommended)"**, with **"Split: P3c symbols, P3d Files (Recommended)"**: where the new phases run | the run order is P1a, P1b, P2a, P3a (built), P3c, P3d, P2b, P2c, P3b, P4; H1 lists the phases in that order | not a case: G-rows, `tools/check_rows.py --phase P3c` and then `--phase P3d` over this MADR, which ask for no case of P2b | a scratch copy of the MADR with H1's P2b row before P3c's: the same `--phase P3c` command prints `FAIL <row>: no case` for P2b's rows, exit 1 |
| C76 | (pass 2: was open, AR11's three options) the owner's DN7 ruling, 2026-12-17, **"Required; install v0.23.0 where missing (Recommended)"**: `gopls` on the three hosts | gopls v0.23.0 is required where the self-test runs, from P3d: the tool checks the version and fails clearly on a mismatch (C87); the self-test exits 2 without it (C58b); at P3d's step 0, each host lacking it gets `go install golang.org/x/tools/gopls@v0.23.0` through `run-on-host`, which needs network once, recorded as a host change | not a case: P3d's step 0 records `gopls version` on each host, v0.23.0 on all three, after any install | C87's and C58b's self-plants |
| T2 (amended, AR; pass 2; pass 3) | `check_claims.py --self-test --full`, the whole tool's matrix | (pass 2: was "in P3c, … `R_final = 74 × 75` = 5,550") B2's procedure, on the three hosts, in P3c and again in P3d, with ~~`R_final = 89 × 90` = 8,010 (P3a's 35, P3c's 31, P3d's 11 and P3b's 12 case rows)~~ ~~(pass 3) `R_final = 90 × 91` = 8,190 (P3a's 35, P3c's 31, P3d's 12 and P3b's 12 case rows)~~ (P3c build pass 3, 2026-12-18, AR17) `R_final = 96 × 97` = 9,312 (P3a's 35, P3c's 37, P3d's 12 and P3b's 12 case rows); P3d's `B_claims` stands for P2b and P4, and P4's CI limit follows from it | P3c's and P3d's three-host measurements | `--self-test --budget 0.01`: exit 1 with the `FAIL self-test: took …` line |
| O9 | an indented (four-space) code block | out of scope: the fleet's records fence their code; an indented block is read as prose, and a cite in it is checked | none | none |
| O10 | in the Files mode, references in files under a build tag other than `GOOS` (`integration`, `race`) | out of scope: gopls runs under three `GOOS` values only; such a file is not listed, and a phase that changes one names it in its own Files list | none | none |
| O11 | in the Files mode, callers through an interface: a call `x.Do()` on an interface value refers to `I.Do`, not to a concrete method | out of scope: gopls's references follow declarations; a phase that changes a method satisfying an interface lists the interface's method as a symbol too | none | none |
| O12 | a name deleted in a built phase that is still present at the working tree | out of scope: S7 reads a cite of such a name at the deletion revision; that the name is gone is the deleting phase's own tests' claim | none | none |
| O13 | (pass 2) cgo: a file that imports `"C"`, and `CGO_ENABLED` | out of scope: no Go file of gobble-cli at `5cc4f77` imports `"C"` (AR14's probe: 0 of 900), and go-shared holds no Go. The tool does not set `CGO_ENABLED`, so the host's value stands. A cgo file a host leaves out is read like another system's file: a cite of it that exists falls back to the declaration search (AR7); a missing-file cite of a symbol declared only there fails, the safe direction; in the Files mode its references are not listed, as O10's tagged files are not | none | none |
| O14 | (pass 2) a cite path with a non-ASCII letter | out of scope: AR5's letters are ASCII, and such a span begins no cite, so its symbol is neither checked nor counted in T. No tracked path of gobble-cli at `5cc4f77` (900 Go files) or of go-shared holds a non-ASCII character (AR14's probe); a writer who cites one sees the summary's T one lower | none | none |
| O15 | (pass 2) a package-qualified cite, `` `a/x.go` `pkg.Sym` `` | out of scope: AR5 reads `pkg.Sym` as `TYPE.NAME`, and it fails (`no symbol pkg` or `no method or field`), the safe direction. A cite names the file that declares its symbol, so the qualifier is redundant; the stand-in found no such cite failing in 0089's records (AR3) | none | none |

### AR11 — Decisions needed

*(2026-12-17: both ruled. DN6: **"Next, before P2b (Recommended)"**, option 1, with P3c split into P3c and P3d by **"Split: P3c symbols, P3d Files
(Recommended)"**, so the order is P1a, P1b, P2a, P3a, P3c, P3d, P2b, P2c, P3b, P4. DN7: **"Required; install v0.23.0 where missing (Recommended)"**, option 1, its
three missing costs answered: the pin is enforced (C87), the install needs network once, and it runs through `run-on-host` at P3d's step 0. Rows C75 and C76 are
decided. The options are kept below as written.)*

* **DN6, row C75: where P3c runs.** The order is P1a, P1b, P2a and P3a (built), then P2b, P2c, P3b and P4 (Amendment P, C40).
  1. **P3c next, before P2b (Recommended).** The order becomes P1a, P1b, P2a, P3a, P3c, P2b, P2c, P3b, P4, and H1's P3c row stays where it is. Cost: P2b and P2c wait
     one more phase; `race` and `host` plants stay hand-run on the Linux machine, as DN4 left them; P3c's three-host measurement queues ahead of P2b's.
  2. **After P2b and P2c, before P3b.** Cost: 0089's P0, and so all of 0089, waits two more phases. P2a alone took three passes.
  3. **After P3b, before P4.** Cost: 0089 waits three more phases, and P3b's SDK parity work, which 0089 does not need, goes first.
* **DN7, row C76: `gopls` for the self-test on the Linux machine and the Windows laptop.** Whether either host has gopls is not known to this record: AR3 probed this
  macOS machine only. The three-host measurement (T2) runs the Files cases (C59 in part, C69 to C72) on each host.
  1. **Required on every host (Recommended).** `--self-test` exits 2 without `gopls`, as without `go`. At P3c's re-ground, a host that lacks it gets
     `go install golang.org/x/tools/gopls@v0.23.0`, recorded as a host change. P4's workflow installs the same pin. Cost: a write to each such host's Go binary directory
     and module cache, network once, and one more tool every pre-add run of the self-test needs.
  2. **Skipped where absent.** The Files cases print `skip case <row>: gopls not on PATH` and are not counted. P3c's gate takes skips on a host without gopls, and the
     Files cases run on this macOS machine. Cost: the Files mode is unproven on Linux and Windows, Windows paths through gopls included, until P4's CI; a missing gopls
     on a developer host silently narrows the pre-add gate.
  3. **A gopls stand-in for the Files cases on every host,** through the seam, as C44 stands in for git, and one live case against the real gopls on this macOS machine
     only. Cost: the cases test parsing and comparison, not gopls; a change in gopls's output is caught only by the live case, on one host.

### AR12 — The inputs, each to its row

| Input | Row | Status |
| :--- | :--- | :--- |
| a missing symbol | C48 | new |
| a renamed symbol; a name that matches only by case | C49 | new |
| a symbol only in a `_test.go` file | C50 | new |
| a method on an unexported type; unexported names; fields; interface methods | C51 | new |
| a generic type, a method on it, a generic function | C52 | new |
| a symbol in another file than the one cited; a missing file in a package | C53 | new |
| a build-tagged file (another `GOOS`, a custom tag) | C54 | new |
| a package that does not build (a type error; a syntax error) | C55 | new |
| a nested module; no `go.mod` | C56 | new |
| another repository's file; a missing directory | C57 | new |
| `go` missing | C58 | new |
| `gopls` missing, for `--files` and for the self-test | C58b | new (pass 2) |
| a go doc timeout | C59 | new |
| a gopls timeout | C59b | new (pass 2) |
| a cached timed-out or stand-in result; a call with another limit | C77 | new (pass 2) |
| a name that is a prefix of a declared name, on a block line or a field line | C78 | new (pass 2) |
| a grouped `type (` struct; embedded fields, `*` and qualified; an alias; promoted fields and methods | C79 | new (pass 2) |
| a package the host's build leaves out entirely; absolute paths in go's messages | C80 | new (pass 2) |
| a names row's phase, a `--built` item, or a Package that does not exist | C81 | new (pass 2) |
| a record outside every work tree; records in two work trees | C82 | new (pass 2) |
| a module whose `go` line needs a newer go than the host's | C83 | new (pass 2) |
| the caller's `GOWORK` and `GOFLAGS` | C84 (the symbol mode; its plant the `GOWORK` leg), C88 (the `GOFLAGS` leg in the Files mode) | new (pass 2); pass 3 moves the `GOFLAGS` leg from C69 to C88 |
| a second name on a top-level `var` or `const` line; a struct written across lines | C69b, C78 | new (pass 3) |
| a struct written on one line by gofmt | AR7's note | not found, a `FAIL`, the safe direction; no case of its own (pass 3) |
| a directory whose files declare two packages | C80 | decided, C80's path (pass 3) |
| the self-test's gopls requirement with another version | C58b | new input (pass 3) |
| an absolute path in a message | C86 | new input (pass 3) |
| on Windows, a root spelled `C:/…` by git, `C:\…` resolved, or with an 8.3 short name; the relative path's separator | C80's rule (AR7's pass-4 note), C86 | decided (pass 4): every spelling matched, printed with `/`; C86 pins the resolved spelling |
| a `go.work` above the fixture trees under C84's plant | C84's fixture (AR10) | decided (pass 4): the `go.work` lies outside every tree and its parents |
| `gopls.cmd` on Windows for the self-test's version check | C58b | decided (pass 4): the check runs the path `shutil.which` returned |
| a `--repo NAME=DIR` that is missing or a file, or for `self` not a work tree's top level | C89 | new (P3c build pass 3, AR17) |
| a relative repository path, from `--repo`, `--search` or the default search | C90 | new (P3c build pass 3) |
| go's lines before go doc's `doc:` line (a dependency the module cache lacks) | C91 | new (P3c build pass 3) |
| a fenced block open at the record's end; a line of inline code in three backticks | C92 | new (P3c build pass 3) |
| a names row whose go doc timed out, or whose tree's go is marked hung | C93 | new (P3c build pass 3) |
| a record named twice | C94 | new (P3c build pass 3) |
| marker look-alikes (no space, another case) | C61b | new (pass 2) |
| Files positions: a method, a field, a second `var` name, a non-ASCII line | C69b | new (pass 2) |
| a base name in a Files block; spans that are not files | C85 | new (pass 2) |
| a gopls line of neither form | C86 | new (pass 2) |
| another gopls version; unreadable `gopls version` | C87 | new (pass 2) |
| cgo files; `CGO_ENABLED` | O13 | out of scope (pass 2) |
| a cite path with a non-ASCII letter | O14 | out of scope (pass 2) |
| a package-qualified `pkg.Sym` cite | O15 | out of scope (pass 2) |
| a run killed while its `--shared` clones exist | O2 | out of scope (pass 2: O2 applies) |
| a cite inside a code fence | C47 | new |
| a cite wrapped across a line; a non-cite pair; a comma list; a record with no cite; a CRLF record (pass 2, from C68) | C46 | new |
| regions in sequence (the "nested" form); an unknown revision in a region | C60 | new |
| an unterminated marker; a stray `end`; a malformed marker; a marker named in prose | C61 | new |
| the names table: its place, notes in a cell, members, merging across records | C62 | new |
| deleted names; names built and deleted here; `--deleted-at` missing | C63 | new |
| a names-table entry never built | C64 | new |
| bad flags, bad `--built`, bad `--symbol` | C65 | new |
| `--rev` on a dirty tree | C66 | new |
| another repository at a pinned commit | C67 | new |
| Windows paths | C68 | new |
| the Files mode's references, under three systems | C69 | new |
| callees | C70 | new |
| the comparison with a phase's Files list | C71 | new |
| a missing declaration, phase or Files block; gopls failing | C72 | new |
| a record that is not UTF-8, not a file, unreadable | C2, C31 | decided (A12, Amendment P) |
| a repository with no checkout; a bad repository name | C30, C43 | decided (Amendments P, Q) |
| a git call that hangs while a revision is checked out | C44 | decided (Amendment Q) |
| an indented code block | O9 | out of scope |
| build tags other than `GOOS` in the Files mode | O10 | out of scope |
| callers through an interface | O11 | out of scope |
| a deleted name still present | O12 | out of scope |
| where P3c runs | C75 | decided (DN6 ruled, 2026-12-17) |
| `gopls` on the other two hosts | C76 | decided (DN7 ruled, 2026-12-17) |

### AR13 — Counts, the phase, and what gobble-cli changes

* **Counts.** H1 gains a P3c row with the case rows C46 to C72 and the other rows C73 to C76, and the out-of-scope row gains O9 to O12: 35 rows, so H1 maps 186.
  `check_claims.py` has 74 case rows: P3a's 35, P3b's 12 and P3c's 27. B2's `R_final` for T2 becomes `74 × 75` = 5,550 (it was `47 × 48`). P3c's own matrix is
  `27 × 28`. Of the 35 rows, 29 are decided (27 cases, C73, C74), 2 open (C75, C76) and 4 out of scope (O9 to O12); T2 is amended, not added.
* **The phase.** P3c builds both modes in `scripts/check_claims.py`, with its self-test, and the docs (the PLAN's Amendment R). Its commit is the one gobble-cli's 0089
  P0 pins.
* **What gobble-cli's 0089 changes**, as text for its own records; this repository writes nothing there:
  1. g10's line gains `--deleted-at 5cc4f77`.
  2. Step 0's item 3 runs `--files --symbol <path>:<Symbol>… --against docs/decisions/0089-PLAN-minions-as-in-process-tasks-projected-over-acp.md --phase <Pn>`,
     and its `FAIL` lines are the stop that item names.
  3. P0's step 1 pins the P3c commit and records `--self-test`'s exit 0 there. That run needs `git`, `go` and, under DN7's recommended option, `gopls`.
  4. Optionally, a dated note on S7 for AR9's RD1, RD2, RD7 and RD10.

*(2026-12-17, record pass 2. These supersede the Counts, the phase and item 3 above, which are kept as written.)*

* **Counts.** Amendment R's rows are 53: 42 case rows (P3c's 31: C46 to C67, C61b and C77 to C84; P3d's 11: C58b, C59b, C68 to C72, C69b and C85 to C87), 4 other
  rows (C73 to C76) and 7 out of scope (O9 to O15). 46 are decided and 7 out of scope; none is open. T2 is amended, not added. H1 maps 151 + 53 = 204 rows.
  `check_claims.py` has 89 case rows: P3a's 35, P3c's 31, P3d's 11 and P3b's 12, so B2's `R_final` for T2 is `89 × 90` = 8,010. P3c's own matrix is `31 × 32`, and
  P3d's `11 × 12`.
* **The self-test's checks** (G-st; one per case and one per self-plant). Pass 1 wrote "N = 74 cases + 74 self-plants", counting P3b's twelve unbuilt cases; the
  review's correction, 62 + 62 = 124, counted one phase of 27 cases. Recomputed for the split: at P3a's commit, 35 + 35 = 70; after P3c, 66 + 66 = 132, and 133 with
  `--budget`; after P3d, 77 + 77 = 154, and 155 with `--budget`.
* **The phases.** P3c builds the symbol mode, P3d the Files mode, each in `scripts/check_claims.py` with its self-test cases and docs (the PLAN's Amendment R). P3d's
  commit, the first to hold both modes, is the one gobble-cli's 0089 P0 pins.
* **What gobble-cli's 0089 changes**, item 3 replaced and items 5 to 7 added, as text for its own records:
  3. P0's step 1 pins P3d's commit and records `--self-test`'s exit 0 there. That run needs `git`, `go` and `gopls` v0.23.0 (C58b, C87).
  5. Its names table gains a row for the new `Tree`, built in P1. Without it, `` `subagent/tree.go` `Tree` `` passes at P0 against the old two-level `Tree`, since
     the file is missing and the package check finds the old type.
  6. P0 step 3's S7 plants, run on a scratch copy outside every tree, pass `--repo self=<the gobble-cli checkout>` (C82), and each run names the 0089 PLAN beside
     the copy of the MADR: the names rows' phases must be phase headings of a record named in the run (C81), and only the PLAN holds `### P0.` to `### P14.`. A run
     naming the MADR alone fails every names row.
  7. Its Files blocks: a base name covers only a directory its block names (C85). P3d's consumer run shows whether P3's and P4's blocks need a path entry.

*(2026-12-17, record pass 3, AR15. These supersede pass 2's Counts and self-test checks above, which are kept as written.)*

* **Counts.** Amendment R's rows are 54: 43 case rows (P3c's 31: C46 to C67, C61b and C77 to C84; P3d's 12: C58b, C59b, C68 to C72, C69b and C85 to C88), 4 other
  rows (C73 to C76) and 7 out of scope (O9 to O15). 47 are decided and 7 out of scope; none is open. T2 is amended, not added. H1 maps 151 + 54 = 205 rows.
  `check_claims.py` has 90 case rows: P3a's 35, P3c's 31, P3d's 12 and P3b's 12, so B2's `R_final` for T2 is `90 × 91` = 8,190. P3c's own matrix is `31 × 32`,
  and P3d's `12 × 13`.
* **The self-test's checks** (G-st): at P3a's commit, 35 + 35 = 70; after P3c, 66 + 66 = 132, and 133 with `--budget`; after P3d, 78 + 78 = 156, and 157 with
  `--budget`.

*(2026-12-18, P3c build pass 3, AR17. These supersede pass 3's Counts and self-test checks above, which are kept as written.)*

* **Counts.** Amendment R's rows are 60: 49 case rows (P3c's 37: C46 to C67, C61b, C77 to C84 and C89 to C94; P3d's 12: C58b, C59b, C68 to C72, C69b and C85
  to C88), 4 other rows (C73 to C76) and 7 out of scope (O9 to O15). 53 are decided and 7 out of scope; none is open. T2 is amended, not added. H1 maps
  151 + 60 = 211 rows. `check_claims.py` has 96 case rows: P3a's 35, P3c's 37, P3d's 12 and P3b's 12, so B2's `R_final` for T2 is `96 × 97` = 9,312. P3c's own
  matrix is `37 × 38`, and P3d's `12 × 13`.
* **The self-test's checks** (G-st): at P3a's commit, 35 + 35 = 70; after P3c, 72 + 72 = 144, and 145 with `--budget`; after P3d, 84 + 84 = 168, and 169 with
  `--budget`. A `--full` run after P3c is `72 × 73` = 5,256 case runs (pass 2's was `66 × 67` = 4,422).

### AR14 — Record pass 2, 2026-12-17: the owner's rulings on the missing-case review

**The rulings, the labels exact**, each written in as a decided row:

| Ruling | Rows |
| :--- | :--- |
| DN6: **"Next, before P2b (Recommended)"** | C75; H1's P3c and P3d rows stand after P3a's and before P2b's |
| DN7: **"Required; install v0.23.0 where missing (Recommended)"**. Option text: "go install golang.org/x/tools/gopls@v0.23.0 on any host lacking it (one-time, needs network); the tool checks the version and fails clearly on a mismatch; a self-test case for 'no gopls'." | C76; the version enforced, C87; "no gopls", C58b; the install, the PLAN's P3d step 0 |
| **"Split: P3c symbols, P3d Files (Recommended)"** | H1's P3c row (C46 to C67, C61b, C77 to C84, the go legs of C58 and C59; C74, C75) and P3d row (C68 to C72, C69b, C85 to C87, the gopls legs C58b and C59b; C73, C76); 0089's P0 pins P3d's commit (C73) |
| **"Apply all recommended fixes (Recommended)"**: option (a) of each of the review's twelve missing cases | case 1: C49 and C51 amended; 2: C77; 3: C78; 4: C79; 5: C80; 6: C81; 7: C61b; 8: C82; 9: C83; 10: C85; 11: C86 and C87; 12: C69b |

Each new or amended case row has its own self-test case and a self-plant that its own case catches. Two of the review's cases name an existing row ("in C61", "to
C69"); each is a row of its own, C61b and C69b, because a row holds one self-plant (A10; Amendment C, section C2) and C61 and C69 already have theirs.

**Evidence, probed 2026-12-17 for this pass**, on this macOS machine with go1.27.5 and gopls v0.23.0, in scratch modules only (the review's probes and this pass's;
throwaway, not committed); gobble-cli read only:

| Probe | Result |
| :--- | :--- |
| go doc on struct shapes: `T.E` (embedded `E`), `T.Q` (embedded `*Q`), `T.X` (promoted field), `T.Promoted`, `A.Promoted` (`type A = E`) | exit 1 each, `doc: no method or field …` |
| go doc on `G.Inner` (a field of a struct in a `type (` block), on `H` (a type there), on `A` | exit 0 each |
| `go doc -u -c ./p Lon`, beside `Long = iota` and `LongerName` in a `const (` block | exit 1, `no symbol Lon`; `LongerName` exit 0 |
| go doc on a directory whose only file is `w_windows.go`, on this macOS machine; one whose only file is under `//go:build integration` | exit 1 each, `doc: no such package: <absolute dir>` |
| go doc in a module whose `go` line is `go 1.99` (`GOTOOLCHAIN=local`) | exit 1, `go: go.mod requires go >= 1.99 (running go 1.27.5; GOTOOLCHAIN=local)` |
| go doc with a caller's `GOWORK` naming a `go.work` that lists no module | exit 1, `no modules were found in the current workspace` |
| go doc with `GOFLAGS=-tags=integration`, on a symbol only in a tagged file | exit 1, `no symbol`: go doc reads no `-tags` from `GOFLAGS` (and `go doc -tags` is not a flag) |
| gopls references at a byte column and at a rune column on a line holding `ä` | exit 0 at the byte column; exit 2, `gopls: no identifier found`, at the rune column |
| `gopls version` | `golang.org/x/tools/gopls v0.23.0`, exit 0 |
| `git grep -c 'import "C"' 5cc4f77 -- '*.go'` on gobble-cli; its tracked Go paths with a non-ASCII character | exit 1, no file; 0 of 900 |
| `git cat-file -e 938fd19` in gobble-cli's checkout | exit 0: a local clone of it holds the commit |

**Rows changed** (the draft was not committed; its pass-1 text is replaced in place, and each change is listed here):

| Changed | What | Why |
| :--- | :--- | :--- |
| C46 | gains the CRLF record from C68 | the reader is P3c's; C68 is P3d's |
| C48 | its plant becomes "`no method or field` read as `no symbol`"; the first plant stays G-cp's copy plant | wrong fact: the first plant does not make both pass (AR7's file check makes them `not declared`) and fails six undeclared neighbours |
| C49 | `f` is cited in `p/gone.go`, a missing file | review case 1, and the wrong fact that `f` passes under its plant: in `p/p.go` the file check fails it with or without `-c` |
| C51 | each name is also cited in `p/gone.go` | review case 1, and the wrong fact: the `-u` plant could not fail a cite of an existing file |
| C58, C59 | split; the gopls legs become C58b and C59b | the phase split |
| C68 | loses the CRLF record | moved to C46 |
| C69 | gains `p/tag.go` calling `F` and a run under the caller's `GOFLAGS` | C84's `GOFLAGS` leg, seen only through gopls |
| C71 | its Files block gains the path entry `use/gone.go` | C85: a base name covers only a directory its block names |
| C73 | 0089's P0 pins P3d's commit; the Files runs and the plant move to P3d | the phase split |
| C75, C76 | open, now decided | DN6, DN7 |
| T2 | `R_final` `89 × 90`, measured in P3c and in P3d | the new rows and the split |
| AR4, AR5, AR6, AR7, AR8, AR10, AR11, AR12, AR13 | dated notes, each naming its row | the rulings and the facts below |
| AR9 | gains RD17 to RD19 | C81, C82 and C85 change what 0089 passes to the tool and how its Files blocks read |

**Facts corrected:**

* **G-st's count.** Pass 1's "N = 74 cases + 74 self-plants" counted P3b's unbuilt cases. Recomputed in AR13: 132 checks after P3c (133 with `--budget`), 154 after
  P3d (155).
* **C48's plant** did not make both cites pass, and failed C49, C50, C54, C64, C66 and C67 too. Swapped (above).
* **C49's plant:** "`f` passes" was wrong, since the file check failed `f` in `p/p.go` whatever go doc said. Fixed by the missing-file cite.
* **C51's plant** could not fail its case. Fixed by the missing-file cites.
* **AR7's account-name claim.** Leaving out the module path did not keep account names out of the output: go doc prints absolute directories. C80 makes every go and
  gopls message repository-relative.

**Follow-ups taken:**

* AR7 now points to O2 for the `--shared` clones a killed run leaves in the system temporary directory.
* The PLAN's consumer runs clone gobble-cli locally with every branch, and check that `938fd19` is in the clone before reading its region.
* `CGO_ENABLED` and cgo files: out of scope, O13. Non-ASCII path letters: out of scope, O14. Package-qualified `pkg.Sym` cites: out of scope, O15. `GOWORK` and
  `GOFLAGS`: decided, C84, with C69's input.

**For gobble-cli's 0089, a consumer follow-up** (not edited here; the coordinator carries it): its names table needs a row for the new `Tree`, built in P1, and its P0
now pins P3d's commit, not P3c's. AR13's items 3 and 5 to 7 give the text. 0089's pair was read again for this pass, SHA-256 beginning `915b7c7a` (MADR) and
`4d2a8043` (PLAN): its g10 line already carries `--deleted-at 5cc4f77`, its phases are headed `### P0.` to `### P14.` (C81's rule holds), and its names-table header and
markers are as AR6 needs.

### AR15 — Record pass 3, 2026-12-17: a record failure, and the owner's ruling on the delta check

**A record failure.** Pass 3 is a third pass on this amendment's records. The delta check of pass 2 found five defects in rows that pass 2 had written as accepted:
a fixture its own declaration search could not read (C69b against AR7), a case whose expected lines could not print (C81), a self-plant that failed a declared
neighbour (C84), a self-plant that failed two other cases (C48), and a rule no case could see fail (C80). Pass 2's acceptance is struck, not deleted, and the
amendment is proposed again.

**The ruling, the label exact:**

| Ruling | Rows |
| :--- | :--- |
| **"Pass 3: apply all five (Recommended)"**, 2026-12-17. Option text: "Set Amendment R back to 'proposed'; apply the checker's fix for each: widen the search to 'var/const A, NAME' and write the struct across lines; give the two rows phases; a P3d row of its own for GOFLAGS; a new plant or input for C48; an input with an absolute path for C80. Then a delta check of the five, then accept." | FIX-1: AR7, AR8, RD4, AR10's `p/pos.go` and `shapes/shapes.go`, C69b, C78. FIX-2: C81. FIX-3: C84, C69, new C88, H1's P3d row. FIX-4: C48. FIX-5: C86, AR8's C86 note, AR7's C80 note. Status: Amendment R proposed; the PLAN's Amendment R not approved |

**Evidence, probed 2026-12-17 for this pass**, on this macOS machine with go1.27.5 and gopls v0.23.0, `GOWORK=off`, `GOTOOLCHAIN=local`, `GOPROXY=off` and
`GOFLAGS=-mod=readonly` unless named, in a scratch module only (throwaway, not committed), beside the delta check's own probes:

| Probe | Result |
| :--- | :--- |
| `gofmt -l` on `p/pos.go` with `Pos` across three lines, `shapes/shapes.go` with `var One, Two int`, and `use/use.go` | no file listed: gofmt keeps the layout. The delta check's probe: gofmt rewrites `type Pos struct { Fld int }` to `type Pos struct{ Fld int }` |
| `go doc -u -c ./p` on `B2`, `NonASCII`, `Pos.Fld`, `Pos.M`; on `B`. `go doc -u -c ./shapes` on `Two`; on `Tw` | exit 0 each; exit 1, `no symbol B`. Exit 0; exit 1, `no symbol Tw` |
| AR7's widened search, written as a throwaway stand-in, on `p/pos.go` and `shapes/shapes.go` | `Pos.Fld` 4:2, `Pos.M` 7:12, `B2` 9:9, `NonASCII` 11:9 (byte columns), `Two` 8:10; `B` and `Tw` not found |
| `gopls references -d` at each of those four `p/pos.go` positions | exit 0 each, the files `p/pos.go` and `use/use.go` |
| `gopls references -d` at `NonASCII`'s rune column, 11:8 | exit 2, `gopls: no identifier found` |
| `gopls references -d p/p.go:3:6` (`F`) under `GOOS` `linux`, `darwin` and `windows`, with the pinned `GOFLAGS`; with `GOFLAGS=-tags=integration` | exit 0 each; `p/tag.go` not listed with the pinned value, listed under each `GOOS` with the caller's |
| `go doc -u -c ./p Tagged` with `GOFLAGS=-tags=integration` | exit 1, `no symbol Tagged`: go doc reads no `-tags` from `GOFLAGS` |
| `go doc -u -c ./two A`, `two/a.go` declaring `package a` and `two/b.go` `package b` | exit 1, `doc: no such package: <absolute dir>`, the message C80's fall-back keys on |

**The five fixes:**

* **FIX-1, C69b against AR7.** AR7's search finds `var` and `const` followed by several names, NAME last, at the line's start, with C78's boundary; the block
  form takes several names too. `Pos` is written across three lines. AR8 and RD4 gain notes. C78 gains `Two` (passes, by go doc and the file check) and `Tw` (fails),
  so the widened form and its boundary are seen in P3c, the symbol mode, before C69b sees the positions in P3d. A struct gofmt writes on one line is not searched:
  AR7's note, the safe direction.
* **FIX-2, C81.** The `pp` and `docs` rows are built in `—` and deleted in `P2`. Chosen over giving the first run a `--built`: with Built in `—` and P2 built in
  neither run, neither row is skipped in either run, so AR6 checks each Package and the two `FAIL` lines print in both runs. A `--built` that built those rows would
  also start AR6's own check of each row (RD8), adding a second `FAIL` per row in a package that does not exist, and would tie the Package lines to one run.
* **FIX-3, C84.** C84 keeps its input and becomes the `GOWORK` leg: its plant replaces only the pinned `GOWORK`. The `GOFLAGS` leg is the new P3d row C88, with
  its own plant, replacing only the pinned `GOFLAGS`. C69 loses its caller-`GOFLAGS` input. C88 compares two runs of its own, so C69's plant leaves it, and C84
  holds under C88's plant, since go doc reads no `-tags` from `GOFLAGS`. AR7's environment note says each pinned value is replaced on its own.
* **FIX-4, C48, under C2 (`judge_plant`, `scripts/check_claims.py:1563-1575`).** A self-plant holds only when its own case fails and no other case does: any other
  failing case, declared neighbour or not, gives `FAIL self-plant <row>: also fails …`. Pass 2's plant, `no method or field` read as `no symbol`, also failed C78
  (`T.Nam` expects `no method or field`) and C79 (its branch runs only on that form). The new plant counts a failing cite as a pass (P taken as T less S and O). C48
  gains a passing cite, `F`, and expects the summary `1 of 3 pass`; under the plant it reads `3 of 3 pass`. A case whose cites all pass sees no change, since P is
  then T less S and O either way. Of the cases with a failing cite, C46 and C47 name T, C57 names O, and the others ask for their `FAIL` lines and the exit; none
  names P. So the plant fails C48 alone. The PLAN's P3c step 2 writes the cases so: a case reads only the summary count its row names.
* **FIX-5, C80.** C86's stand-in prints the fixture's resolved absolute path in its unreadable line, and C86 expects it printed repository-relative, so removing
  C80's relative messages fails C86. In P3c no case sees that rule fail (no input makes go print an absolute path in a passing run); it is first seen failing in P3d,
  through C86 and the PLAN's P3d step 4. A directory whose files declare two packages gives go doc's same `no such package` (AR7's C80 note).

**The non-blocking follow-ups, taken:** C71's `docs/x.md` is a span that is no entry under C85, not "an extra entry". C86's stand-in prints nothing for
`call_hierarchy`, so no `callee` line. The self-test's `; found <version>` leg is C58b's third input, with a stand-in `gopls` first on `PATH`; C87's plant removes
only the Files mode's call of the version check, so it holds. C77 runs in a fresh `Context`.

**Rows changed in pass 3:** C48, C58b, C69, C69b, C71, C77, C78, C81, C84, C86, C87 (its plant's note), T2; new C88; H1's P3d row; AR7, AR8, AR9's RD4, AR10's
fixtures and self-test needs, AR12, AR13. **Counts:** AR13's pass-3 block.

### AR16 — Record pass 4, 2026-12-17: the last record pass, and the owner's ruling on the delta check of pass 3

**A record failure.** Pass 4 is a fourth pass on this amendment's records. The delta check of pass 3 closed FIX-1 to FIX-5, each plant caught by its own case
alone, and its counts and strikes held. It found three plants that fail a case other than their own: C74's plant (b), whose `Tree.Admit` is now `SKIP` under
0089's new `Tree` row; C68's, which on Windows breaks every real gopls path; and C69's, which also fails C59b and C86. Under `judge_plant` (C2,
`scripts/check_claims.py:1563-1575`) any other failing case is `FAIL self-plant <row>: also fails …`. It also gave four non-blocking follow-ups.

**The ruling, the label exact:**

| Ruling | Rows |
| :--- | :--- |
| **"Fix these, my check, then accept (Recommended)"**, 2026-12-17. Option text: "One last pass on each: 0089 pass 5 (the 6 items plus follow-ups) and go-shared pass 4 (the 3 plant fixes). I verify each listed item myself, then accept both, with no further reviewer delta check. Anything finer is caught by the phases' red-first race tests (-race -count=50) and recorded as a dated deviation. Gets to building soonest." | FIX-A: C74, the PLAN's P3c steps 6.2 and 6.3. FIX-B: C68, C86, AR8's reading note. FIX-C: C69. Follow-ups: C80 and AR7's C80 note, C86; C84 and AR10; C58b; C78 and AR7's "One boundary". The build rule below, in the PLAN's P3c and P3d. Status: Amendment R proposed until the coordinator's check of these items, then accepted; no further reviewer delta check |

**The build rule, under this ruling.** For this repository, "red-first race tests" are P3c's and P3d's red-first `--self-test` cases, each with its own
self-plant (the tool is Python and has no `-race`). A case found during the build that lies below the rules these rows state is written as a red-first self-test
case with its own self-plant, and recorded as a dated deviation entry in the PLAN. It is not a new record pass. A finding that breaks a decided row (its outcome, its
test or its plant) is still a stop: the builder stops and prompts.

**Evidence, probed 2026-12-17 for this pass**, on this macOS machine with gopls v0.23.0 and the pinned environment, beside the delta check's probes (all throwaway,
not committed):

| Probe | Result |
| :--- | :--- |
| gobble-cli: `git grep 'func CheckBudget' 5cc4f77`; the same at `938fd19` | exit 1; exit 0, `subagent/budget.go` |
| gobble-cli's 0089 MADR, the names table | a `Tree` row, Package `subagent`, built in P1; `Tree.Admit` and `CheckBudget` both in the next row, Package `subagent`, built in P1. 0089-PLAN P0 step 3's plant (b) is `CheckBudget` taken out of the names table and cited, with its file `subagent/budget.go`, outside a region: a bare name with no type row to follow |
| (the delta check's) `gopls references -d` and `gopls call_hierarchy` on `F`, whose call of `q.H` and `H`'s signature each span several lines | every references line and every `caller[0]`, `identifier` and `callee[0]` target in the one-line form, `<file>:<line>:<col>-<end>` |
| (the delta check's) a location split at its first `:` | a POSIX path kept; `C:\w\…` cut to `C` |
| `gopls references -d p/p.go:4:6` (`F`) under `GOOS` `linux`, `darwin`, `windows`, in that order; `F` referenced in `p/p_test.go`, `p/l_linux.go`, `p/w_windows.go` and `use/use.go` | exit 0 each. `linux` lists `p/l_linux.go`, `p/p.go`, `p/p_test.go`, `use/use.go`; `darwin` the last three; `windows` `p/p.go`, `p/p_test.go`, `p/w_windows.go`, `use/use.go`. The union is C69's five files; the last run alone lacks `p/l_linux.go` |

**The three plant fixes:**

* **FIX-A, C74's plant (b).** The plant becomes 0089-PLAN P0 step 3's own plant (b): `CheckBudget` taken out of the names table and cited, with its file
  `subagent/budget.go`, outside a region. With `--built P0`, the cite is read at the working tree of gobble-cli at `5cc4f77`, where no file declares
  `CheckBudget`, so it fails. `Tree.Admit` with no row of its own follows 0089's new `Tree` row (AR6) and is `SKIP`, so it was no plant. The PLAN's P3c step 6.2
  drops its sentence on the missing `Tree` row, since that row now exists.
* **FIX-B, C68's plant.** The plant becomes the `<line>:<col>-<line>:<col>` form not matched, so `q/q.go`, whose synthetic line holds that form, is missing from
  both the Windows and the POSIX form. No real gopls output holds the range form (the probe above), so no other case sees the plant. The first-`:` split stays as
  the PLAN's P3d step 4 G-cp copy plant, which allows other `FAIL case` lines, as P3c's C48 copy plant does. C86's well-formed line is written in the one-line
  form, so C86 holds under C68's plant.
* **FIX-C, C69's plant.** The plant becomes only the last `GOOS` run's files kept, with no union. The last run is `windows`, so `p/l_linux.go` is missing and C69
  fails (the probe above). The other Files cases hold: C59b times out on the first run, `linux`, before any union, and its line still names `GOOS=linux`; C86
  prints one `FAIL` line per `GOOS` as it reads each run, and lists `p/p.go`, which every run holds; C88 compares its own two runs, which the plant changes alike;
  C69b's files, `p/pos.go` and `use/use.go`, are in every run; C71 and C85 give the same lines and exits, since the one file the `windows` run lacks,
  `p/l_linux.go`, is under `p/`, which both Files blocks cover, and `use/use.go`, whose line they expect, is in every run.
  C58b and C87 exit before any gopls references run, C68 calls the parser directly, and C70's callees come from one `call_hierarchy` run.

**The follow-ups, taken:**

* **C80 on Windows.** AR7's pass-4 note: the root is matched in each spelling (as given, possibly with 8.3 short names; git's `C:/…`; resolved `C:\…`), each in
  both separators and without regard to case; the relative path prints with `/`. C86's line is built with the host's separator, so it no longer mixes `/` and `\`.
* **C84's `go.work`** lies outside every fixture tree and its parents (AR10), so C84's plant does not fail other cases through go's upward search.
* **C58b's version check** runs the path `shutil.which("gopls")` returned, which is `gopls.cmd` on Windows.
* **C78's boundary** is one constant shared by the block, field and name-list rules (AR7's "One boundary").

**Not taken here.** The delta check's fifth follow-up, gobble-cli's 0089 still calling Amendment R accepted, is gobble-cli's record: the coordinator carries it.

**Rows changed in pass 4:** C58b, C68, C69, C74, C78, C80, C84, C86; AR7 (the C80 note and "One boundary"), AR8 (the reading note), AR10's fixtures, AR12.
**Counts:** unchanged from AR13's pass-3 block: 54 Amendment R rows (43 case rows, P3c 31 and P3d 12; 4 other; 7 out of scope), H1 maps 205, `R_final = 90 × 91`
= 8,190, G-st 132 (133) after P3c and 156 (157) after P3d.

### AR17 — P3c build pass 3, 2026-12-18: the owner's rulings on P3c pass 2's code review

**What the review found.** The coordinator's code review of P3c pass 2 (uncommitted, on `313ca28`) gave a blocker and four other findings, three open
questions, and two process findings; the coordinator re-read the cited lines and confirmed findings 1 to 4. Finding 1: `--repo self=DIR` was never checked, so
a missing or wrong DIR made every working-tree cite `OTHER` and the run exit 0. Finding 2: a relative repository path broke every temporary checkout, the
clone being run from the temporary holder. Finding 3: only go doc's first stderr line was read, so a go warning before the `doc:` line hid the three forms.
Findings 4 and 5: C65's and C77's cases passed a wrong implementation (the review's mutants `mut65.py` and `mut77.py`). Finding 6: two of pass 2's entries
filed below the record changed a decided item. The open questions: an unclosed fence, a go doc timeout in a names row's own check, and a record named twice.

**The rulings, the labels exact**, each written in as decided rows:

| Ruling | Rows |
| :--- | :--- |
| **"Pass 3: add 3 rows, fix all (Recommended)"**, 2026-12-18. Option text: "First add three decided rows to Amendment R: check the self directory, resolve relative paths once, read go's whole stderr. Each row gets a case and a plant. Tighten C65 to check that the error names its flag, and C77 to check the third call is served from the cache. Fix the PLAN entry wording. Then re-run the self-test, the full matrix and three runs on each machine." | C89, C90 and C91; C65's and C77's Test notes; the PLAN's `allow_abbrev=False` entry; AR4's, AR7's and AR10's notes |
| **"Ratify both; pass 3 follows the order (Recommended)"**, 2026-12-18. Option text: "Both entries stand as recorded, with your ruling quoted. Pass 3 runs the self-test after each build item and shows red before the fix for its new rows." | C77's note (its fresh `Context` is a fresh cache, ratified); the PLAN's pass-2 entries on C77 and on the order of the work, marked ratified; pass 3's order of work |
| **"Pull in all three"**, 2026-12-18. Option text: "Three rows: the unclosed fence is a FAIL; a go doc timeout stays a FAIL even when a _test.go search finds the name; a duplicate record argument is refused with exit 2." | C92, C93 and C94; AR4's, AR5's and AR6's notes |

**Evidence, probed 2026-12-18 for this pass**, on this macOS machine with go1.27.5, in scratch directories only (throwaway, not committed):

| Probe | Result |
| :--- | :--- |
| go doc under the pinned environment in a module whose `go.mod` requires `example.com/dep v1.0.0`, with `GOMODCACHE` an empty directory: `F`, `WinOnly` (a `_windows.go` file), `Missing`, `T.E` (embedded), `T.Nope`, `T.Name` in `./p`, which imports the dependency; `N` and `Missing` in `./nodep`, which does not; `W` in `./tagonly`; `S` in a package with a syntax error | on every call, stderr begins `go: module lookup disabled by GOPROXY=off`, then `go: example.com/dep@v1.0.0: missing go.sum entry for go.mod file; to add it:` and an indented `go mod download` line; then, on a failure, go doc's `doc:` line: `no symbol WinOnly`, `no symbol Missing`, `no method or field T.E`, `no method or field T.Nope`, `no such package: <dir>`, `<dir>/syntax/s.go:5:9: expected ')', found '{' (and 1 more errors)`. Exit status as without the dependency (0 for `F`, `T.Name`, `N`). The empty cache holds nothing afterwards |
| `check_claims.py` (pass 2) with each of C65's argparse inputs | `check_claims.py: error: unrecognized arguments: --symbol` for `--symbol` and each of its four values (the value read as a record), `… --phase`, `… --files`; the custom refusals name `phase2`, `--built`, `--format` and `--placeholder` |
| `check_claims.py` at `313ca28` and with pass 2's `allow_abbrev=False`: a claims run with `--rep x=y`, `--plac x=y` and `--form x=y` | at `313ca28` each prefix is taken as `--repo`, `--placeholder` and `--format` (exit 1, exit 2 naming `--placeholder`, exit 2 naming `--format`); with pass 2's script each is exit 2, `unrecognized arguments` |

**Rows.** C89 to C94 are added to AR10's table and to H1's P3c row; each has its case and its own self-plant (A10). Read on paper against every P3c case
before any code, three designs avoid a plant that would also fail another case, and one plant is narrowed:

* C90 compares each relative run with its absolute twin, so C63's and C66's plants, which change both alike, leave it holding.
* C91's inputs reach the `no symbol` and `no method or field` forms with no cite that passes by C54's or C80's fall-back: those rows' plants remove them.
* C93 calls a names row's own check directly with the tree marked hung, as a timeout marks it: a real timeout needs C59's limit, whose plant would fail C93.
  *(2026-12-18, P3c pass 3 follow-up: a third leg has go doc itself time out through a stand-in seam that takes no limit, so C59's plant still leaves C93
  holding; C93's Test note.)*
* C47's plant is narrowed under A10 to the tilde fence alone: with every fence untracked, C92's unclosed backtick fence gives no line either.

**Tests tightened.** C65: each input names its own flag or value. C77: the third call is seen served from the cache, by identity. Each has a dated note on its
Test cell.

**Notes.** C55: its Outcome's line is matched as a prefix, since go appends ` (and 1 more errors)`; a dated note on its Outcome, and a dated deviation entry in
the PLAN.

**Follow-ups, outside the record and not built** (the review's minor findings, and one this pass found):

* `ABS_PATH_RE` (`scripts/check_claims.py`, the symbol mode's constants) turns a bare `/` in a go message into `<abs>`: `found '/'` prints `found '<abs>'`.
  Cosmetic; a fix requires a path character after the slash.
* `SYMBOL_RE` accepts `util.go` as `TYPE.NAME`, so prose naming two root files, `` `main.go` `util.go` ``, reads as a cite and fails (the safe direction).
* An unparsed go doc failure prints go doc's first stderr line (C91's rule), so a syntax error in a module whose dependency the cache lacks prints `go doc: go:
  module lookup disabled by GOPROXY=off` rather than C55's position. It fails, the safe direction, with a misleading reason (pass 3's probe).

**Counts:** AR13's P3c-build-pass-3 block: 60 Amendment R rows (49 case rows, P3c 37 and P3d 12; 4 other; 7 out of scope), H1 maps 211,
`R_final = 96 × 97` = 9,312, G-st 144 (145) after P3c and 168 (169) after P3d.

**Follow-up, 2026-12-18: the owner's ruling on the pass-3 code review**, the label exact: **"Fix now; full re-runs (Recommended)"**. Option text: "A
short follow-up adds a C93 case where go doc really times out, and makes C94 compare file identity rather than spelling. Each new case must catch a planted
break. Then the full planted-break run, three self-test runs on each machine, and the gobble 0089 records run again. … P3c then commits with every row
tested." Written in as dated notes on C93's and C94's Test cells, C94's Outcome and AR4's exits. Both legs are new legs of existing cases, so no row, case or
plant is added: the counts above stand (G-st 144 (145) after P3c). The review's other findings are follow-ups in the PLAN's follow-up entry.

### Consequences of Amendment R

* Good, because 0089's evidence is checked by symbol: an edit above a cite no longer fails it, and a cite that names a gone, renamed or moved symbol does.
* Good, because a phase's Files list is compared with gopls's references before any code, the cause behind ten of 0076's stops.
* Good, because the mode never writes the consumer's tree or `.git`, and every go, gopls and git call is bounded.
* Neutral, because 0089 changes one gate line; every other difference (AR9) is a reading of S7, or a check S7 does not ask for, in the safe direction.
* Bad, because the self-test now needs `go`, and under DN7's recommended option `gopls`, on every host that runs it.
* Bad, because the self-test's matrix more than doubles, `74 × 75` against `47 × 48`, and gopls costs about a second a call. `B_claims`, 3,826 s at P3a, grows. The seam's
  cache bounds the gopls cost, but a mistake in its key would hide a plant, as A10's consequence says of `plant.py`'s. *(Pass 2: `89 × 90` against `47 × 48`. The
  review found such a mistake, the timeout missing from the key; C77 adds it and stores no timed-out or stand-in result.)* *(Pass 3: `90 × 91`.)* *(P3c build
  pass 3: `96 × 97`.)*
* Bad, because the Files mode misses references under build tags other than three `GOOS` values, and calls through interfaces (O10, O11); a phase still reads its
  callers.
* Bad, because (pass 2) every host that runs the self-test needs gopls at exactly v0.23.0 from P3d on, and moving the pin is an amendment here; a newer gopls on a
  developer host stops the pre-add gate with exit 2 until it is pinned back.
* Bad, because (pass 2) the split costs one more review and one more commit, and two three-host measurements instead of one.
* Good, because (pass 2) go doc now decides the cites only it can decide (missing-file cites), so the `-c` and `-u` plants are real; the names table cannot hide a
  typo; and look-alike markers, prefix names and the struct shapes of gobble-cli's own code fail or pass by rule, not by accident.
