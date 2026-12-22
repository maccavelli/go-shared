---
status: in-progress
date: 2026-12-17
associated-madr: "0004-MADR-house-the-plant-tool.md"
---

# Implement housing the plant tool in go-shared

Associated MADR: [0004-MADR-house-the-plant-tool.md](0004-MADR-house-the-plant-tool.md)

Nothing here runs until the owner accepts the MADR, rules DN1 to DN3, and approves this plan. This plan assumes each DN's recommended option; a different ruling amends the plan before P1 starts.

**Approved 2026-11-29.** The owner, 2026-11-29 (AskUserQuestion), exact: **"Approve and build now (Recommended)"**. Option text: "It unblocks gobble 0076 P1's open rows and magic-cli-remote 0251's P0." The build starts with P1a only; each later phase waits for its own go.

**Amended 2026-11-29 (Amendment A, record pass 2).** The owner ruled DN1 to DN3 and the review's open findings (MADR Amendment A). This plan's Goal, Scope, phases P1 and P2, Verification and Docs rows are superseded where Amendment A, at the end, says so; they are kept as written. The Rules stand, amended by A's "Rules, amended".

~~**Amendment P (2026-12-16) is proposed.**~~ **Amendment P (2026-12-16) is approved, 2026-12-16.** It amends P3a, and DN4 (ruled 2026-12-16) puts P3a before P2b: the run order becomes P1a, P1b, P2a, P3a, P2b, P2c, P3b, P4; see Amendment P, at the end. Until the owner approves it, the phases above stand as written, in the order written.

~~**Amendment R (2026-12-17) is proposed.** It adds phase P3c, the symbol mode and the Files mode of `scripts/check_claims.py` for gobble-cli's 0089 pair (MADR Amendment R), and, under DN6's recommended option, runs it after P3a and before P2b. Nothing in it runs until the owner accepts MADR Amendment R, rules DN6 and DN7, and approves this amendment. See Amendment R, at the end.~~

~~**Amendment R (2026-12-17) is not approved: its record pass 3, 2026-12-17, a record failure, set it back under the owner's ruling "Pass 3: apply all five (Recommended)", with MADR Amendment R proposed again (MADR AR15). P3c and P3d do not run until the delta check of the five, the MADR's acceptance and this amendment's approval.**~~ ~~**Amendment R (2026-12-17) is not approved: its record pass 4, 2026-12-17, the last record pass and a record failure, applies the delta check's three plant fixes and four follow-ups under the owner's ruling "Fix these, my check, then accept (Recommended)" (MADR AR16). The coordinator verifies each listed item; then the MADR's Amendment R is accepted and this amendment approved, with no further reviewer delta check. P3c and P3d do not run until then.**~~ **Amendment R (2026-12-17) is approved, 2026-12-17, under the owner's ruling "Fix these, my check, then accept (Recommended)", with the MADR's Amendment R accepted the same day after the coordinator's check of record pass 4's items. P3c runs next, then P3d, each on its own go.** ~~**Amendment R (2026-12-17) is approved, 2026-12-17.**~~ Pass 2's text follows, kept as written. It adds two phases for gobble-cli's 0089 pair (MADR Amendment R, accepted the same day): P3c, the symbol mode of `scripts/check_claims.py`, and P3d, its Files mode, run in that order after P3a and before P2b, so the run order is P1a, P1b, P2a, P3a, P3c, P3d, P2b, P2c, P3b, P4. The rulings, the labels exact: gobble-cli's 0089 MR11 **"In go-shared, a mode of check_claims.py"** and MR9 **"History at 5cc4f77, new names later (Recommended)"**; the owner's DN6 **"Next, before P2b (Recommended)"**; DN7 **"Required; install v0.23.0 where missing (Recommended)"**; **"Split: P3c symbols, P3d Files (Recommended)"**; and **"Apply all recommended fixes (Recommended)"**. Each phase still waits for its own go. See Amendment R, at the end.

## Goal

`scripts/plant.py` runs a consumer's plants on scratch clones and judges each one by the MADR's D7, and `--self-test` covers every decided row of the MADR's state table, S1 to S33, each with a plant of the tool itself. *(2026-11-29, Amendment A: superseded by A's Goal.)*

## Scope

The phases may create or change only:

* `scripts/plant.py` (new);
* `AGENTS.md`: one pre-add sentence for the script's self-test, and one sentence for the Python floor (DN3);
* `docs/architecture.md`: the tree line and a Tools subsection, written once the file exists;
* `docs/guides/writing-a-plants-file.md` (new, P2; the first guide, so `docs/guides/` is created);
* `docs/README.md` and `README.md`: the index rows, status text and "I want to…" rows;
* this pair, for the execution record and any dated amendment.

Nothing is written to a consuming repository. The consumers' changes are text in the MADR's "What each consumer changes", for their own records. The claims checker is not built here (D9, DN1). No Makefile and no workflow are added. *(2026-11-29, Amendment A: superseded by A's Scope; DN1 and DN2 add the claims checker and a workflow.)*

## Rules for both phases

* **Re-ground first.** Re-read each `path:line` the MADR cites in this repository and in the gobble draft at the phase's base: `<scratch>/g0076/tools-draft/plant.py`, SHA-256 starting `7042b0b4a5b415f9`. A moved line or a changed hash is recorded as a dated note in the execution record. A missing draft is a stop.
* **Red first.** The tool is new, so each row's red is its plant: every `SELF_PLANTS` entry is written before the code it breaks passes, and is seen to make its case fail.
* **Plants.** Each row's plant is one entry in `SELF_PLANTS`: one change to a temporary copy of `plant.py`, loaded as a module, after which that row's case, and only it, must report a problem. Each entry's anchor is split in the table (`"if f.tag " + "!= want:"`) so the table does not hold its own anchor. `--self-test` prints `ok self-plant <name>: case <row> reports it (<first problem>)`; the execution record quotes that line for each plant.
* **One tool change at a time on a copy.** The extra planted break of each phase (step "plant the gate" below) is made on a scratch copy of the script outside this tree, never here.
* **Commands.** Every gate's output goes to a file under `<scratch>/go-shared-0004-pN/`, and its exit code is captured before anything reads the output. No pipeline sits between a gate and its exit code.
* **Stops**, each with evidence and three resolutions: a row that cannot be met as written; an existing file outside Scope needing a change; the same step failing twice; a third build or review pass of one phase.
* **Exit criterion of each phase:** no blocker; every row of the phase tested; every plant caught; the gates below passed with host and exit code recorded; docs rows returned as `path:line — fixed` or `path:line — open: <reason>`, then `docs: searched <paths>`; `code-reviewer` on the diff with no open blocker. The coordinator stages; the owner commits with `git commit --no-edit`.

## Implementation Steps

*(2026-11-29, Amendment A: P1 and P2 below are superseded by Amendment A's P1a to P4; their steps are kept as the record of pass 1.)*

### P1 — The core: spec, clone, baseline, Go runner, judgement, output (S1 to S25)

1. Re-ground (Rules). Confirm `python3 scripts/check_records.py --next` printed `0004` before this pair existed, and that no `scripts/plant.py` exists here: `git cat-file -e HEAD:scripts/plant.py` exits 128.
2. Write `scripts/plant.py`'s skeleton: the docstring naming this record and the three sources (MADR D1), `main` with D2's flags, the interpreter check (S1), and `--self-test` with the fixture writer and the `SELF_PLANTS` runner taken from the gobble draft (`plant.py:263-372`). The fixture module is extended so each P1 row has its input: a test that fails unplanted (S6, written to its own fixture), a test that panics on a planted input (S16), a file that does not compile when planted (S15), a `.gitignore`d file and a test that asserts it is absent (S19).
3. Write the P1 cases and their `SELF_PLANTS` entries, S1 to S25, one per row, each case named by its row id. Run `--self-test`: every case whose code does not yet exist fails, and the run exits 1. Record the count.
4. Build, in this order, re-running `--self-test` after each: loading and refusing the plants file (S2, S3, S4; D3); the base clone and the per-plant clones (S5, S18, S19, S20, S21; D4); the baseline (S6; D5); the Go runner with `GOWORK=off` and no `-run` filter (D6); the failure reader taken from the draft's `failures_of` (`plant.py:162-189`); the judgement (S7 to S17; D7); the output and exit codes (S22, S23, S24; D8); the missing-tool check (S25; D10).
5. Plant the gate: on a scratch copy of the finished script outside this tree, make the S11 check accept another row's tag. `python3 <copy> --self-test` must exit 1 and print a `FAIL case S11` line. Record the line.
6. Consumer smoke, read-only: make a scratch clone of gobble-cli at its HEAD, outside every tree. Run the tool with `--repo` at that clone and a plants file holding the draft's demo plant (`strict-utf8` on `jsonx/jsonx.go`, row `R1`, `packages: ["./jsonx"]`, `test: null`, `require_tags: true`). It must print `FAIL strict-utf8 [R1]: a failure names no row:` as the draft's run did, and `git status --porcelain` of gobble-cli must be unchanged. Then the same plant with `require_tags: false` and `test: "TestPolicies"`: `CAUGHT`.
7. Docs: `docs/architecture.md` gains the tree line `scripts/plant.py` and a Tools subsection (invocation from a sibling checkout, the plants file in brief, the judgement, exit codes, the revision line, a link to the MADR); `AGENTS.md` gains "Before every commit that touches `scripts/plant.py`, run `python3 scripts/plant.py --self-test` (needs `go` and `git`; offline; 0004-MADR D10)." and "A tool decided from 0004-MADR on is written for Python 3.12 or later, standard library only."; `docs/README.md` and `README.md` gain the rows in "Docs rows" below.

**P1 tests.** One `--self-test` case per row S1 to S25, named by the row; S25's is the subprocess check inside the self-test.

**P1 gates.**

| # | Command | Where | Passes on |
| :--- | :--- | :--- | :--- |
| a | `python3 scripts/plant.py --self-test` | this Mac | exit 0; last line `self-test: N checks, N passed, 0 failed`, N = 25 cases + 25 self-plants |
| b | the planted copy of step 5: `python3 <copy> --self-test` | this Mac, scratch | exit 1; a `FAIL case S11` line |
| c | step 6's two runs against the gobble-cli scratch clone | this Mac, scratch | exit 1 then exit 0, the lines named in step 6; gobble-cli's status unchanged |
| d | `python3 scripts/check_records.py --check-all` | this Mac | exit 0 |
| e | `npx --yes markdownlint-cli2@0.23.2` | this Mac | exit 0 |
| f | `python3 scripts/check_disclosure.py --repo <scratch clone>`, the clone holding this phase's files with new files intent-to-add there | this Mac, scratch | exit 0 |
| g | `python3 ~/.global-git-hooks/github-disclosure.py redact`, without `--apply`, in that scratch clone | this Mac, scratch | exit 0, "would edit 0 file(s)" |
| h | `code-reviewer` on the diff | this Mac | no open blocker, at most two passes |

Gates d to g are each first seen failing on a scratch copy: a broken relative link (d), a 201-character line in `docs/architecture.md` (e), a home path in the new script (f, g).

### P2 — Runners: command, nested module, hosts; the guide (S26 to S33)

1. Re-ground (Rules), and re-read `run-on-host`'s docstring lines 24-29 and 60-83 at the phase's base. A changed result-line format is a stop.
2. Extend the fixture: a Python `unittest` file for the command runner (S26, S27), a nested module with its own `go.mod` and a directory without one (S28, S29), and a stub `run-on-host`, a Python script the self-test writes, that records its arguments and working directory to a file and, by a mode file beside it, runs the command, exits 75 with a `"ran":false` result line, or runs it and prints a `"fallback":true` line (S30 to S32).
3. Write the cases and `SELF_PLANTS` entries S26 to S32; `--self-test` exits 1 on each new case. Record the count.
4. Build: the `command` runner (D6, D7's command clause); `dir` (D3); `race` and `host` through `--run-on-host`, run as `[sys.executable, PATH, "--need", host, ("--race"), "--", …]` with the plant's clone as the working directory; the result-line reader (S32).
5. Plant the gate: on a scratch copy, drop `--race` from the `run-on-host` arguments. `--self-test` must exit 1 with a `FAIL case S31` line.
6. S33: run `--self-test` on each host, one at a time, from this repository's root: `~/.agents/skills/available-dev-hosts/scripts/run-on-host --need linux -- python3 scripts/plant.py --self-test`, then `--need windows -- python scripts/plant.py --self-test` (the Windows laptop names Python `python`), then `--need darwin -- python3 scripts/plant.py --self-test`. A result line with `"ran":false` or `"fallback":true` is not a pass for that host.
7. Docs: `docs/guides/writing-a-plants-file.md`, a guide that walks through a plants file for a Go row, a tagged row, a wire-only row, a `command` row in a subdirectory, and a `race` row, with the consumer's Makefile lines (MADR D11); `docs/README.md`'s guides line no longer says none exists; `docs/architecture.md`'s Tools subsection gains the command runner, `dir`, `--run-on-host`, and the tree line for `docs/guides/`.

**P2 tests.** Cases S26 to S32, named by row; S33 is gate c.

**P2 gates.**

| # | Command | Where | Passes on |
| :--- | :--- | :--- | :--- |
| a | `python3 scripts/plant.py --self-test` | this Mac | exit 0; N = 32 cases + 32 self-plants |
| b | the planted copy of step 5 | this Mac, scratch | exit 1; a `FAIL case S31` line |
| c | step 6's three runs | the Linux machine, the Windows laptop, this Mac | exit 0 on each; no `"ran":false` or `"fallback":true` line |
| d to h | as P1's d to h | as P1 | as P1, each first seen failing on its scratch plant |

## Verification

*(2026-11-29, Amendment A: extended by A's Verification; the rows are S1 to S36, C1 to C21, W1 to W3 and F1.)*

* P1 and P2 gates as listed, each with host and exit code in the execution record.
* Every row S1 to S32 has a case whose name is its row id, and every case has its `SELF_PLANTS` entry, checked by a scratch script that reads the MADR's state table and the self-test's output and prints a FAIL line for any row without both; that script is first seen failing on a copy of the table with one row added.
* `git status --porcelain` in each consumer named in step P1.6 is unchanged by any run.
* No path, host name or account name in the changed files: the scan of gates f and g, and a search of the changed files for the local account name and the host name, described, not quoted.

## Rollout and Rollback

Rollout is the owner's `git commit --no-edit` at the end of each phase, then a push when the owner asks. gobble-cli 0076 P1's tool step may start once P1's commit is pushed; magic-cli-remote 0251 P0 once P2's is. Each consumer names the commit in its own record.

Rollback before any consumer names a commit: delete `scripts/plant.py` and the guide, and restore `AGENTS.md`, `docs/architecture.md`, `docs/README.md` and `README.md`. After a consumer names one, rollback is a new commit here plus that consumer's own record; history is not rewritten.

## Docs rows

*(2026-11-29, Amendment A: superseded by A's Docs rows.)*

* `README.md` "I want to…": `| prove a test catches a planted break, on a scratch clone | [0004-MADR-house-the-plant-tool.md](docs/decisions/0004-MADR-house-the-plant-tool.md) |` — P1.
* `docs/README.md` Records: the 0004 MADR and PLAN rows, `proposed` until the owner accepts — written with this pair; status updated at each acceptance.
* `docs/README.md` "I want to…": the same row as `README.md`, and in P2 `| write a plants file | [guides/writing-a-plants-file.md](guides/writing-a-plants-file.md) |`.
* `docs/architecture.md`: tree line and Tools subsection (P1), extended in P2.
* `AGENTS.md`: the pre-add sentence and the floor sentence (P1).

## Execution record

Not started. P1 waits for the MADR's acceptance, the rulings on DN1 to DN3, and the owner's approval of this plan.

## Amendment A — 2026-11-29: record pass 2

*(2026-11-29, Amendment B: parts of this amendment are superseded by Amendment B, at the end: the phases, G-st's time limit, and the gates it names.)*

The MADR's Amendment A records the owner's rulings: B1, I1, I2 and I6, DN1 "One checker for both formats", DN2 "go-shared's own CI on three OSes (Recommended)" and DN3 "3.12 for every script now (Recommended)". It also adds rows S3b to S36, C1 to C21, W1 to W3 and F1. This amendment replaces the phases. Nothing runs until the owner accepts the MADR and approves this plan; W1's plant (the hand-back's open question) is answered first. *(2026-11-29: answered; MADR A16, P4 step 8.)*

### Goal

`scripts/plant.py` and `scripts/check_claims.py` exist, and each one's `--self-test` covers every decided row of its part of the state table, each row with its own plant that fails its case and no other (MADR A10). go-shared's CI runs every script's self-test on Python 3.12 on three operating systems, and `AGENTS.md` states the floor.

### Scope

The phases may create or change only:

* `scripts/plant.py` (new, P1a to P2b);
* `scripts/check_claims.py` (new, P3a, P3b);
* `.github/workflows/selftest.yml` (new, P4);
* `AGENTS.md`: the pre-add sentences for the two new self-tests (P1a, P3a), and the floor and CI sentences (P4);
* `docs/architecture.md`: the tree lines, a Tools subsection per new script, and the CI paragraph replacing "No CI workflow";
* `docs/guides/writing-a-plants-file.md` (new, P2b) and `docs/guides/writing-an-evidence-index.md` (new, P3b);
* `docs/README.md` and `README.md`: index rows, status text and "I want to…" rows;
* this pair, for the execution record and any dated amendment.

`check_libs.py`, `check_disclosure.py` and `check_records.py` are not edited; P4 runs them on 3.12. Nothing is written to a consuming repository.

### Rules, amended

* **Re-ground first** also re-reads gobble's claims draft (`<scratch>/g0076/tools-draft/check_claims.py`, SHA-256 starting `b07819b0618769e9`) for P3a and P3b, and the SDK's `tools/claims.py` at `b468122` for P3b.
* **Plants (A10).** Each self-plant runs every case of its script. It passes when its own case reports a problem and every other case holds. A self-plant that breaks a second case is a stop for that plant only: it is replaced by another change for the same row, and the swap is recorded in the execution record.
* **The floor.** Every phase's self-test runs under `python3` and under this Mac's Homebrew `python3.12`.
* **Gates named once.** Each phase lists which of these it runs; each is seen failing on its scratch plant in the same phase.

| Name | Command | Where | Passes on | Its plant |
| :--- | :--- | :--- | :--- | :--- |
| G-st | `python3 scripts/<script> --self-test`, then the same under `python3.12` | this Mac | exit 0 both; last line `self-test: N checks, N passed, 0 failed`, N as the phase states; `plant.py`'s run under five minutes, time recorded | G-cp |
| G-cp | a scratch copy of the script with the phase's named break, `--self-test` | this Mac, scratch | exit 1; a `FAIL case <row>` line naming the phase's row | — |
| G-rec | `python3 scripts/check_records.py --check-all` | this Mac | exit 0 | a broken relative link in a copy: exit 1 |
| G-lint | `npx --yes markdownlint-cli2@0.23.2` | this Mac | exit 0, `Linting: N files`, N as the phase states (5 today; MADR and PLAN files are outside the globs) | a 210-character line in a copy: exit 1 |
| G-disc | `python3 scripts/check_disclosure.py --repo <clone>`, a scratch clone with the phase's files, new ones intent-to-add there | this Mac, scratch | exit 0 | a home path in a copy: exit 1 |
| G-red | `python3 ~/.global-git-hooks/github-disclosure.py redact`, no `--apply`, in that clone | this Mac, scratch | `would edit 0 file(s)` | a home path in a copy: `would edit 1 file(s)` |
| G-rev | `code-reviewer` on the diff | this Mac | no open blocker, at most two passes | — |

### P1a — The spec, the clones, `setup`, the baseline, the revision line

Rows S1 to S6, S3b, S5b, S6c, S18 to S21, S19b, S24, S35, S36 (17 rows).

1. Re-ground. Confirm no `scripts/plant.py` here: `git cat-file -e HEAD:scripts/plant.py` exits 128.
2. Write the skeleton: the docstring (MADR D1, A9's sources for `plant.py`), D2's flags, the interpreter check, and the self-test frame from gobble's draft (`plant.py:263-372`), with the go-run seam and its cache keyed by (tree digest, argument list, environment the tool sets) (A10). Add the fixture inputs this phase's rows name: a test that fails unplanted (S6), a `.gitignore`d file written by `setup` and a test that needs it (S19b), a read-only directory (S36), two commits and a tag in the fixture's history (for S31c in P2b).
3. Write the 17 cases and their self-plants. `--self-test` exits 1; record the count of failing cases.
4. Build: loading and refusing the file (S2, S3, S3b, S4); `--repo` checks (S5, S5b); the base clone, the overlay commit, `setup` and the copy of its files (S19, S19b); per-plant clones, their failure path and removal (S18, S20, S21, S35, S36); the baseline with its key and `--only` (S6, S6c); the revision line (S24); the interpreter check (S1). Run `--self-test` after each.
5. G-cp: break S6c, so that a baseline runs per plant. Expect `FAIL case S6c`.
6. Docs: `docs/architecture.md` gains the tree line and the `plant.py` subsection (invocation, the plants file, the scratch clone, `setup`, the baseline, the revision line, exits); `AGENTS.md` gains "Before every commit that touches `scripts/plant.py`, run `python3 scripts/plant.py --self-test` (needs `go` and `git`; offline; 0004-MADR D10)."; `README.md` and `docs/README.md` gain the "I want to…" row.

Gates: G-st (N = 17 cases + 17 self-plants), G-cp, G-rec, G-lint (5 files), G-disc, G-red, G-rev.

### P1b — The judgement and the output

Rows S7 to S17, S15b, S16b, S16c, S17b, S22, S23, S25, S34 (19 rows).

1. Re-ground; re-run the timeout and log-line probe (`<scratch>/go-shared-plant/probe_timeout.py`). Output differing from MADR A2 is a stop.
2. Fixture: a test that panics on a planted input (S16), one that sleeps past a 2 s timeout (S16c), a second package whose build a plant breaks (S15b), a test that logs untagged then fails tagged (S16b), two tests for the `want` list (S17b), two anchors for `edits` (S34).
3. Write the 19 cases and self-plants; `--self-test` exits 1 on each new case.
4. Build: anchors and `edits` (S7, S34); the failure reader from the draft (`plant.py:162-189`) plus the `running tests:` reader (S16c); the judgement (S8 to S17, S15b, S16b, S17b); output and exits (S22, S23); the missing-tool check (S25).
5. G-cp: make S11 accept another row's tag. Expect `FAIL case S11`.
6. Consumer smoke, read-only: a scratch clone of gobble-cli at its HEAD, outside every tree. With `require_tags: true`, `test: null`, the draft's demo plant (`strict-utf8` on `jsonx/jsonx.go`, row `R1`, `packages: ["./jsonx"]`) prints `FAIL strict-utf8 [R1]: a failure names no row:`, exit 1. With `require_tags: false` and `test: "TestPolicies"` it prints `CAUGHT`, exit 0. gobble-cli's `git status --porcelain` is unchanged.
   *(2026-11-30, MADR J1: the second run names both tests the plant breaks, `test: ["TestPolicies", "TestStreamPolicies"]`, and expects `CAUGHT`, exit 0; run in P1b pass 2, `<scratch>/go-shared-0004-p1b/smoke3.txt`.)*
7. Docs: `docs/architecture.md`'s `plant.py` subsection gains the judgement.

Gates: G-st (N = 36 cases + 36 self-plants), G-cp, the smoke's two runs, G-rec, G-lint (5), G-disc, G-red, G-rev.

### P2a — The command runner, `dir`, `forbid`, timeouts

*(2026-12-01, MADR L: P2a opens with row S65, FU9. It probes and records S65's rule first, then writes case S65 from K5's reproducer, red on P1b's committed `plant.py`, and its plant, before rows S26 to S29.)*

Rows S26 to S29, S26b, S27b, S27c, S27d (8 rows).

1. Re-ground.
2. Fixture: a Python `unittest` file (S26, S27, S27b, S27c), a command that sleeps (S27d), a missing executable (S26b), a nested module and a directory without `go.mod` (S28, S29).
3. Write the 8 cases and self-plants; `--self-test` exits 1 on each.
4. Build: the command runner with `shutil.which` and its timeout; `dir`; `forbid`; the unplanted-`want` check on the command baseline.
5. G-cp: drop the `forbid` check. Expect `FAIL case S27c`.
6. Docs: `docs/architecture.md` gains the command runner, `dir`, `forbid` and timeouts.

Gates: G-st (N = 44 + 44), G-cp, G-rec, G-lint (5), G-disc, G-red, G-rev.

### P2b — Hosts through `run-on-host`, the shallow clone, the guide

Rows S30 to S33, S6b, S31 (amended), S31b, S31c, S32b, S32c (9 rows).

1. Re-ground; re-read `run-on-host`'s docstring lines 24-29 and 60-83 and `:1146-1156`. A changed result-line format or remote invocation is a stop.
2. Fixture: the stub `run-on-host`, a Python script the self-test writes. It records its argument list and working directory. It ships its working directory as dotfiles 0037 does: `git ls-files -co --exclude-standard` plus `.git`, into a new directory, with `objects/info/alternates` dropped. It then runs, refuses (`"ran":false`, exit 75), exits 75 bare, or falls back to a named host, by a mode file beside it. Add a fixture test calling `git rev-parse HEAD` (S31b) and one asserting one commit and no tag (S31c).
3. Write the 8 cases (S33 is a gate, not a case) and their 8 self-plants; `--self-test` exits 1 on each new case.
4. Build: the `--run-on-host` path with `env GOWORK=off [CGO_ENABLED=1]` in the argument list (B2); the shallow clone (B1); the result-line reader (S32, S32b, S32c); a refused baseline (S6b).
5. G-cp: pass `GOWORK` and `CGO_ENABLED` through `env=` only. Expect `FAIL case S31`.
6. S33, one host at a time from this repository's root: `~/.agents/skills/available-dev-hosts/scripts/run-on-host --need linux -- python3 scripts/plant.py --self-test`, then `--need windows -- python scripts/plant.py --self-test`, then `--need darwin -- python3 scripts/plant.py --self-test`. A `"ran":false` line, or a fallback to another host, is not a pass.
7. One real remote plant: on a scratch clone of gobble-cli, a `race: true` plant on `jsonx/jsonx.go` with `--run-on-host ~/.agents/skills/available-dev-hosts/scripts/run-on-host`. Expect the same verdict as P1b's smoke for its `require_tags` setting. The result line must show the Linux machine, not a fallback.
8. Docs: `docs/guides/writing-a-plants-file.md`, covering:
   * a Go row, a tagged row and a wire-only row;
   * the rule that a tagged test tags every line it prints (I1);
   * a `command` row in a subdirectory, with `forbid`, and an `edits` row;
   * `setup`;
   * a `race` row and why remote plants cannot read history (B1);
   * the consumer's Makefile lines and missing-sibling guard (D11);
   * running the tool as `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- python3 "$(GO_SHARED)/scripts/plant.py" --repo . <plants.json>`, since every plant runs a test suite (I5).

   `docs/README.md`'s guides line no longer says none exists; `docs/architecture.md` gains hosts and the `docs/guides/` tree line.

Gates: G-st (N = 52 cases + 52 self-plants), G-cp, S33's three runs, step 7's run, G-rec, G-lint (6 files, the guide added), G-disc, G-red, G-rev.

### P3a — The claims checker's frame and the index format

Rows C1 to C4, C9 to C14, C20, C21 (12 rows).

1. Re-ground; confirm no `scripts/check_claims.py` here (`git cat-file -e HEAD:scripts/check_claims.py` exits 128).
2. Write the skeleton (MADR A9), the format detection, repository resolution, and the self-test frame with A10's rule. The fixture is a git repository holding a file at two commits, a fetched copy, and records in each format. The marker record is used only by C3's detection case in this phase.
3. Write the 12 cases and self-plants; `--self-test` exits 1 on each.
4. Build: detection (C3, C4); index rows at a revision, in the working tree, fetched and run (C9 to C12); malformed and duplicate rows (C13); reporting every failure (C14); the revision line (C20); the interpreter and `git` checks (C1, C21); unreadable records (C2).
5. G-cp: let a duplicate id pass. Expect `FAIL case C13`.
6. Parity, read-only: on a scratch clone of gobble-cli with its working tree laid over it, run go-shared's checker and the draft (`tools-draft/check_claims.py`) on `docs/decisions/0076-PLAN-minion-sub-agents-on-any-model-over-in-process-acp.md`. Use the same `--repo`, `--fetched` and `--placeholder` arguments, the other repositories' checkouts read-only. The two runs must give the same set of failing ids and the same exit code. A difference is a stop.
7. Docs: `docs/architecture.md` gains the tree line and the `check_claims.py` subsection; `AGENTS.md` gains "Before every commit that touches `scripts/check_claims.py`, run `python3 scripts/check_claims.py --self-test` (needs `git`; offline; 0004-MADR A9)."

Gates: G-st (N = 12 + 12), G-cp, step 6's two runs, G-rec, G-lint (6), G-disc, G-red, G-rev.

### P3b — The marker format and the modes

Rows C5 to C8, C15 to C19 (9 rows).

1. Re-ground.
2. Fixture: marker rows that pass, moved text, a missing repository and revision, a malformed item; a changed, an untracked and a format-less record for `--changed`; a plants spec for `--plants`.
3. Write the 9 cases and self-plants; `--self-test` exits 1 on each.
4. Build: marker rows (C5 to C8), `--rev` (C15), `--changed` (C16), `--fixes` (C17), `--json` (C18), `--plants` (C19).
5. G-cp: make `--changed` skip untracked records. Expect `FAIL case C16`.
6. Parity, read-only: on a scratch clone of go-llmprovider-sdk at its HEAD, run go-shared's checker and `tools/claims.py` on three records that hold a marker, chosen at the phase's base. They must give the same failing ids. Exit codes may differ only as MADR A14 lists. A difference is a stop.
7. Docs: `docs/guides/writing-an-evidence-index.md` covers both formats, the repository rules, run rows, `--changed` and `--plants`. `docs/README.md` and `README.md` gain "check a record's evidence index", and `docs/architecture.md` gains the modes.

Gates: G-st (N = 21 + 21), G-cp, step 6's runs, G-rec, G-lint (7 files), G-disc, G-red, G-rev.

### P4 — go-shared's CI and the floor

Rows W1 to W3, F1 (4 rows).

1. Re-ground: the action SHAs in MADR A2 and A11 are still the fleet's (`actions/checkout`, `actions/setup-go`), and `actions/setup-python`'s `v7.1.0` still resolves to `6d4fd22b20465ccc0f7354476588e8df7c9ca0e0`. A difference is a stop.
2. Write `.github/workflows/selftest.yml` as MADR A11 states.
3. W2: `go run github.com/rhysd/actionlint/cmd/actionlint@v1.7.12 .github/workflows/selftest.yml`, exit 0; on a scratch copy with `runs-onn`, exit 1.
4. W3: a scratch Python check of the workflow text: each `uses:` pinned to 40 hex digits with a `# v` comment, `permissions: contents: read`, and `persist-credentials: false` on the checkout. It prints a `FAIL` line per breach and exits 0 on this file. On a scratch copy with `actions/checkout@v7` it exits 1 with one `FAIL` line.
5. F1: `AGENTS.md` states "Every script here is standard-library Python, floor 3.12." Re-run the three existing scripts under `python3.12`, as in MADR A2: exit 0 each.
6. Docs: `docs/architecture.md` replaces "No CI workflow" with the workflow's description and adds the floor; `AGENTS.md` names the workflow beside the pre-add list.
7. W1, after the owner commits and pushes P4: `gh run list --workflow selftest.yml --limit 1`, then `gh run view <id>` shows three successful jobs. Its plant follows the owner's answer to the hand-back's question. *(2026-11-29: answered; the plant is step 8, MADR A16.)*
8. W1's plant (MADR A16), done by the coordinator, not the builder, during P4's build and after the owner has pushed `main` with P3b:
   1. `git clone <go-shared> <scratch>/ci-plant`; copy in P4's working-tree files; in that clone's `scripts/plant.py`, make P1b's G-cp change (S11 accepts another row's tag); then `git -C <scratch>/ci-plant switch -c ci-plant`, `git -C <scratch>/ci-plant add -A` and `git -C <scratch>/ci-plant commit --no-edit` (the global hook writes the message). The branch holds exactly one commit beyond the owner's pushed `main`.
   2. `git -C <scratch>/ci-plant push https://github.com/maccavelli/go-shared.git ci-plant:refs/heads/ci-plant`, through the global pre-push guard.
   3. `gh run list --repo maccavelli/go-shared --branch ci-plant --workflow selftest.yml --limit 1`, then `gh run view <id> --repo maccavelli/go-shared --log-failed`. It passes when exactly three jobs, `selftest (ubuntu-24.04)`, `selftest (macos-15)` and `selftest (windows-2025)`, each fail at the step `python scripts/plant.py --self-test`, and each log holds `FAIL case S11`. Record the run id, the three conclusions and each `FAIL case S11` line.
   4. `git push https://github.com/maccavelli/go-shared.git --delete ci-plant`, then `gh api repos/maccavelli/go-shared/branches/ci-plant` exits non-zero (404). Remove `<scratch>/ci-plant`.
   5. Then step 7 runs on the owner's push of `main`.

Gates: W2, W3, the F1 runs, G-rec, G-lint (7), G-disc, G-red, G-rev; W1 after the push.

### Verification

* Every row S1 to S36 except S33 has a `plant.py` case named by its id, and every C row a `check_claims.py` case. Each case has its own self-plant that fails it alone. A scratch script reads the MADR's two state tables and the self-tests' output and prints a `FAIL` line for any row lacking either; it is first seen failing on a copy of the table with one row added.
* Every phase's gates are recorded with host and exit code, each with its plant seen failing.
* `git status --porcelain` of every consumer clone or checkout read in P1b, P2b, P3a and P3b is unchanged by any run.
* No path, host name or account name in the changed files (G-disc, G-red, and a search for the local account name and the host name, described, not quoted).

### Rollout and Rollback, amended

The owner commits each phase with `git commit --no-edit` and pushes when asked. Consumers take the commit that their phase needs:

| Consumer step | Needs |
| :--- | :--- |
| gobble's plants | P1b |
| gobble's claims checks | P3a |
| magic-cli-remote's Go plants | P1b |
| magic-cli-remote's command rows | P2a |
| any `race` row | P2b |
| the SDK's claims retirement | P3b |

Rollback before a consumer names a commit: delete the phase's new files and restore the docs it changed. Afterwards: a new commit here and the consumer's own record.

### Docs rows

* `README.md` and `docs/README.md` "I want to…":
  * "prove a test catches a planted break, on a scratch clone" (P1a);
  * "write a plants file" (P2b);
  * "check a record's evidence index" (P3b).
* `docs/README.md` Records: the 0004 rows, `proposed` until accepted (already written).
* `docs/architecture.md`: `plant.py` (P1a, extended in P1b to P2b); `check_claims.py` (P3a, P3b); the guides tree line (P2b); CI and the floor (P4).
* `AGENTS.md`: the two pre-add sentences (P1a, P3a); the floor and CI (P4).
* `docs/guides/writing-a-plants-file.md` (P2b); `docs/guides/writing-an-evidence-index.md` (P3b).

## Amendment B — 2026-11-29: record pass 3

The MADR's Amendment B records the owner's ruling "Keep the full matrix; measure it in P1a, budget from that (Recommended)" and the delta check's fixes. The owner approved pass 3: "Approve pass 3, then bring me the plan (Recommended)". This amendment changes Amendment A's phases as follows; whatever it does not name stands.

### Gates, amended

* **G-st** drops Amendment A's five-minute limit. From P1a's measurement on, it runs `--self-test --budget <B>` for `plant.py` (`--budget <B_claims>` for `check_claims.py`), and records the `self-test: took <s> s` line.
* **G-rows** (new): `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md --output <the self-test's output file>`, exit 0. Its plant is a copy of the MADR with one row added to B7's table: exit 1, one `FAIL` line naming that row. It runs in P1b, P2b, P3b and P4.
* **G-lint's file count** becomes 6 after P2c and 7 after P3b (the two guides).
* **Fixture commits** in both self-tests use `git -c user.name=fixture -c user.email=fixture@invalid`.

### Scope, amended

Add `tools/check_rows.py` (new, P1b; go-shared's own maintainer tool, MADR B10).

### P1a, amended

* Step 2's fixture gives the base two commits and a tag, for S31b in P2b.
* Step 4 adds `--budget` and the `took` line (T1).
* New step 5a, after the build: run `python3 scripts/plant.py --self-test` three times on this Mac, then three times each through `~/.agents/skills/available-dev-hosts/scripts/run-on-host --need linux -- python3 scripts/plant.py --self-test` and `--need windows -- python scripts/plant.py --self-test`, one host at a time.
  * Record each run's wall time `W` and case-run count `R` (the self-test prints both).
  * Compute `B = 2 × c_max × 53 × 54` (MADR B2), and record it in the execution record as T1's budget.
  * A `"ran":false` or fallback line is not a measurement for that host.
* G-cp stays S6c; T1's plant is `--self-test --budget 1`, which exits 1.

### P1b, amended

* It adds S16d: a fixture with two parallel tests, one of them the own test, outliving the timeout.
* It writes `tools/check_rows.py` (MADR B10) before the cases. That tool's plant is in G-rows.
* Gates: G-st (N = 37 cases + 37 self-plants), G-cp, the smoke, G-rows, G-rec, G-lint (5), G-disc, G-red, G-rev.

### P2a

*(2026-12-01, MADR L: S65 comes first, and G-st's N grows by one.)*

Unchanged, but G-st's N is 45 + 45.

### P2b, amended

* Rows S30 to S33, S6b, S31, S31b (merged, MADR B3), S32b, S32c, S19c: 8 cases, with S33 a gate.
* Step 2's stub ships as dotfiles 0037 does and drops `objects/info/alternates`. The fixture test for S31b runs `git cat-file -p HEAD^{tree}`, `git rev-list --count HEAD` and `git tag`.
* For S19c, a `setup` writes an ignored file that the remote test reads.
* Step 4 commits `setup`'s outputs into the base with `git add -f` (MADR B4), and clones with `Path(base).as_uri()` (B8).
* Step 8, the guide, moves to P2c.
* S33 also re-measures T1 on the three hosts, with `--budget B`.
* Gates: G-st (N = 53 + 53), G-cp (S31), S33's three runs, step 7's real remote plant, G-rows, G-rec, G-lint (5), G-disc, G-red, G-rev.

### P2c — The plants guide (new; docs only)

1. Write `docs/guides/writing-a-plants-file.md` with Amendment A's P2b step 8 contents. Add `setup`'s outputs and why they are committed (MADR B4), and the remote clone's single commit (B1, B3).
2. `docs/README.md`'s guides line, and "write a plants file" in both "I want to…" tables.
3. Gates: G-rec, G-lint (6), G-disc, G-red, G-rev (docs review).

### P3a, amended

* It adds C3b, with an SDK-shaped fixture: a marker, an "Evidence index" heading and a four-column table. Detection reads the header row (MADR B5).
* It adds T2. The P1a measurement procedure runs here for `check_claims.py`, giving `B_claims = 2 × c_max × 25 × 26`.
* Gates: G-st (N = 13 + 13), G-cp (C13), the parity run, G-rec, G-lint (6), G-disc, G-red, G-rev.

### P3b, amended

* It adds C7b: a fixture repository outside this one, with the script run from here. It adds C17b, an index row with a `path:N-M` range. It adds C19b: `self` kept in a `--plants` copy.
* The evidence-index guide states the resolution order (explicit `--repo`, then `self`, then the parent, then the grandparent). It also warns that the search can pick a stale sibling checkout, and says to pass `--repo` then (MADR B6).
* Gates: G-st (N = 25 + 25, `--budget B_claims`), G-cp (C16), the SDK parity run, G-rows, G-rec, G-lint (7), G-disc, G-red, G-rev.

### P4, amended

* Step 2's workflow carries `timeout-minutes` on each self-test step, `ceil(B / 60)` and `ceil(B_claims / 60)`, and 5 for each older script. The job's limit is the sum plus 10. The two new scripts' steps pass `--budget` (MADR B2).
* Step 4's W3 check also asserts those limits; its plant removes one step's `timeout-minutes`.
* New step 6a, W4, before the owner pushes: `run-on-host --need linux -- <each of the five commands>`, then the same with `--need windows`, using `python` there. One host at a time, each exit 0, no `"ran":false` or fallback line.
* Gates: W2, W3, W4, F1's runs, G-rows, G-rec, G-lint (7), G-disc, G-red, G-rev; then W1's plant (step 8) and W1 after the push.

### Status

The execution record is not started. P1a waits for the MADR's acceptance and the owner's approval of this plan.

### P1a execution record — pass 1 (2026-11-29), stopped on two deviations

**Approval.** The owner, 2026-11-29, exact: "Approve and build now (Recommended)". The MADR is `accepted`; this plan is `in-progress`; P1a only.

**Re-ground.** `git cat-file -e HEAD:scripts/plant.py` exited 128 before the build, and `check_records.py --next` had given `0004`. The gobble draft at `<scratch>/g0076/tools-draft/plant.py` still hashes to `7042b0b4a5b415f9…`.

**What P1a built.** `scripts/plant.py`:

* the plants file and its refusals (D3, A3);
* `--repo` checks;
* the base, built by `git clone --shared --no-checkout`, `git read-tree HEAD`, the working-tree overlay and `git commit-tree`, on branch `plant-base`;
* `setup`, with its outputs committed by `git add -A --force` (MADR B4; built here, not in P2b, because B4 supersedes A3's copy, so the copy was never built);
* the baseline per key, and `--only`;
* per-plant `git clone --shared --branch plant-base`;
* removal with an `onexc` handler;
* the revision line, `--budget`, and the self-test frame from gobble's draft, with the cached go-run seam (A10).

P1a's interim behaviour, as Amendment A's phases imply:

* a plant that runs is reported `FAIL <name> [<row>]: not judged until P1b (go test exited N)`, and the run exits 1;
* command plants are reported as built in P2a, and race and host plants as built in P2b, without running.

**Red, then green** (this Mac):

| Run | Script | Result |
| :--- | :--- | :--- |
| red | a scratch copy with the production section stubbed (`<scratch>/go-shared-0004-p1a/red/plant.py`) | exit 1: all 17 cases `FAIL` (e.g. `FAIL case S6: exit 0, want 2 'baseline fails' and no plant run`), all 17 self-plants `anchor found 0 times`; `34 checks, 0 passed, 34 failed` |
| green, pass 1 | `scripts/plant.py`, through `run-heavy` | exit 0: 17 `ok case`, 17 `ok self-plant`, each failing only its own case; `self-test: took 102.1 s`, `306 case runs`, `34 checks, 34 passed, 0 failed` |

**Plants.** Each self-plant's quoted line, from the green run:

* S1: `check_python gave None and None`.
* S2: `empty: exit 0, want 2 naming plants.json`.
* S3: `unknown key: exit 1, want 2 naming plant 1`.
* S3b: `exit 1, want 2 naming -run=X`.
* S4: `exit 0, want 2 'no plant named'`.
* S5: `no commit: exit None, want 2 with a message and no traceback`, with a traceback on stderr.
* S5b: `exit 2, want 2 'not the top'`.
* S6: `exit 1, want 2 'baseline fails' and no plant run`.
* S6c: `baselines ['300s', '300s', '200s']`.
* S18: `status or calc.go changed: True`.
* S19: `0 of 2 runs saw the working tree as decided`.
* S19b: `with setup: exit 2 … baseline fails`.
* S20: `0 runs saw the plant in their own clone, want 2`.
* S21: `--keep: … the kept clone missing`.
* S24: `first lines [(2, ''), (2, '')]`.
* S35: `exit None`, with a traceback.
* S36: `remove_tree raised OSError`.

**G-cp.** A scratch copy with S6c's break (`<scratch>/go-shared-0004-p1a/cp/plant.py`), self-tested through `run-heavy`, exited 1. Its one `FAIL case` line is `FAIL case S6c: baselines ['300s', '300s', '200s'] and, with --only c, ['200s']; want ['300s', '200s'] and ['200s']`.

**Timing (T1, MADR B2).** The `run-on-host` in use is the HEAD version: dotfiles 0037 is in review, so a remote run copies the whole tree (118 files here). That does not change P1a's results.

| Host | Run | Wall time | Case runs | Exit |
| :--- | :--- | :--- | :--- | :--- |
| this Mac, `run-heavy` | 1 | 102.1 s | 306 | 0 |
| this Mac, `run-heavy` | 2 | 98.1 s | 306 | 0 |
| this Mac, `run-heavy` | 3 | 95.1 s | 306 | 0 |
| `run-on-host --need linux` | 1 | 18.0 s | 306 | 0 — ran in the Windows laptop's WSL `Ubuntu-24.04`, not on the Linux machine (deviation 2) |
| `run-on-host --need windows` | 1 | 293.3 s | 306 | 1 — `FAIL self-plant S36: failing cases [], want only S36` (deviation 1) |

The measurement stopped there; the remaining runs (Windows 2 and 3, the Linux machine 1 to 3) wait for the rulings. On the runs so far, `c_max` is Windows' 293.3 / 306 = 0.958 s per case run. That gives a provisional `B = 2 × 0.958 × 53 × 54 ≈ 5,486 s`. **B is not set**: B2 takes the slowest of three runs per host, and two hosts are incomplete.

**Deviation 1 (2026-11-29): S36's self-plant cannot be caught on Windows.**

* The plant drops the parent-directory `chmod` from `_onexc`. On Windows a read-only directory does not block deleting its file, so the case passes under the plant, and the Windows self-test exits 1. MADR A12's row S36 foresaw the case passing there ("on Windows the case passes either way, said so"). The tool does not yet implement that "said so", so the self-test fails on Windows, and so would P4's CI.
* Not pre-existing; found in this pass.

**Deviation 2 (2026-11-29): `run-on-host --need linux` chose WSL.**

* `pick-host` scored the Linux machine 0.8872 and the Windows laptop's WSL `Ubuntu-24.04` 0.5200, and claimed the distro, the lower score (`time-linux-1.txt`).
* `run-on-host` has no option that pins the Linux machine; only `--race` keeps a run out of WSL (`run-on-host:1350-1351`; the hosts skill, line 85). The plan and the coordinator's brief name the Linux machine.

**Gates** (this Mac, on scratch clones with P1a's files, new ones intent-to-add; output in `<scratch>/go-shared-0004-p1a/gates2/`):

| Gate | Clean | Its plant |
| :--- | :--- | :--- |
| G-rec | exit 0 | a broken link in `docs/architecture.md`: exit 1, `1 broken relative link(s)` |
| G-lint | exit 0, `Linting: 5 files`, `0 issues` | a 255-character line of words in `docs/architecture.md`: exit 1, `1 issue in 1 file`. The first plant, a run of `x` with no space after column 200, was not caught: MD013's non-strict mode allows it. The plant was replaced; the gate was not changed. |
| the records, linted explicitly | exit 1, MD004 286 and MD013 165 only, the profile 0003's records have | — |
| G-disc | exit 0, 27 files, 0 findings | a home path in `scripts/plant.py`: exit 1, 1 finding |
| G-red | `would edit 0 file(s)` | `would edit 1 file(s)` |
| G-rev | not run: P1a stops before review | — |

**Docs rows:**

* `docs/architecture.md:25` — fixed (tree line); `docs/architecture.md:70-94` — fixed (the `scripts/plant.py` subsection, P1a's behaviour);
* `AGENTS.md:113` — fixed (pre-add sentence);
* `README.md:17` and `docs/README.md:36` — fixed ("I want to…" row);
* `docs/README.md:24-25` — fixed (status `accepted` and `in-progress`).

docs: searched `README.md`, `AGENTS.md`, `docs/README.md`, `docs/architecture.md`.

**Porcelain:** `M AGENTS.md`, `M README.md`, `M docs/README.md`, `M docs/architecture.md`, `?? docs/decisions/0004-MADR-…`, `?? docs/decisions/0004-PLAN-…`, `?? scripts/plant.py`. Nothing staged.

**Pass count:** P1a build pass 1.

### P1a deviation entries (2026-11-29), and pass 1 continued

**The owner's rulings** (AskUserQuestion, 2026-11-29), exact. They are recorded in the MADR's Amendment C.

* Measurement: "Full matrix in CI only; own case plus neighbours locally (Recommended)". Option text: "Each plant runs its own case and its declared neighbours locally (fast); CI runs the full matrix on three OSes with the measured budget."
* Deviation 1: "A Windows-only input: a file held open (Recommended)".
* Deviation 2: "Wherever 'Linux' lands, host recorded (Recommended)".

**Deviation 1, resolved.** Files added to P1a's work, inside its Scope (`scripts/plant.py`):

* the removal handler retries 25 times, 0.2 s apart (MADR C3);
* row S36b's case and self-plant;
* `CASE_ONLY_ON` and `PLANT_ONLY_ON`: S36's plant runs on POSIX only, S36b on Windows only, with `skip` lines elsewhere.

P1a now holds 18 cases.

**Deviation 2, resolved.** T1's Linux figure comes from wherever `--need linux` lands, with the host named. All three Linux runs below landed on the Windows laptop's WSL `Ubuntu-24.04`. CI's `ubuntu-24.04` run is binding (MADR C4), at P4.

**The measurement ruling.** Every `SELF_PLANTS` entry now declares its neighbours, and `--self-test` runs each plant against its own case and those neighbours. `--self-test --full` runs the full matrix, with `judge_plant` naming undeclared neighbours (MADR C2). Gate G-st below means the local mode; T1's measurement is `--full`.

**The runs after the change:**

| Run | Host | Result |
| :--- | :--- | :--- |
| local mode | this Mac, `run-heavy` | exit 0; `skip case S36b: windows only`, `skip self-plant S36b: windows only`; 17 cases and 17 self-plants ok; `took 42.0 s`, `61 case runs`, `34 checks, 34 passed, 0 failed` |
| T3, the broad copy (S3's plant refuses every file; no neighbours), local | this Mac | exit 0, `ok self-plant S3 … 0 other case(s) hold`: the local mode cannot see it, as T3 expects |
| T3, the broad copy, `--full` | this Mac | exit 1: `FAIL self-plant S3: also fails S3b, S4, S5b, S6, S6c, S18, S19, S19b, S20, S21, S35; undeclared neighbour(s) S3b, S4, S5b, S6, S6c, S18, S19, S19b, S20, S21, S35` |
| T3's plant, the blind copy (`judge_plant` ignores other failures), `--full` | this Mac | exit 0, `ok self-plant S3`: without the check the broad plant passes, so the check is what catches it |

**Timing (T1), `--self-test --full`, three runs per host:**

| Host | Runs (wall time) | Case runs | Exit |
| :--- | :--- | :--- | :--- |
| this Mac, `run-heavy` | 137.5 s, 138.6 s, 138.4 s | 306 each (17 cases; S36b skipped) | 0, 0, 0 |
| `--need linux`, landed on the Windows laptop's WSL `Ubuntu-24.04` each time | 21.8 s, 22.2 s, 22.8 s | 306 each | 0, 0, 0 |
| `--need windows`, the Windows laptop | 302.0 s, 299.4 s, 316.1 s | 324 each (18 cases; S36 skipped) | 0, 0, 0; `ok self-plant S36b: case S36b reports it (remove_tree raised PermissionError while a file was held for 0.6 s); 17 other case(s) hold` |

The Mac's full runs took about 138 s, against 95 to 102 s before the change. This Mac's run-heavy queue was running other sessions' jobs between and around these runs (their `queued` lines are in the logs). The figure is recorded as measured.

**The budget, set.** The slowest per-run cost is Windows' third run: 316.1 / 324 = 0.9756 s per case run. So `B = 2 × 0.9756 × 54 × 55 = 5,795.2 s`, set at **5,796 s**. CI's `plant.py` step therefore gets `timeout-minutes: 97`, `ceil(5,796 / 60)`, and passes `--full --budget 5796` (P4). *(2026-11-29: superseded. B is 7,895 s at Amendment D's final case count; see "B at the final case count" below.)*

**Docs rows, added:**

* `docs/architecture.md:86-88` — fixed (removal retries for a held file);
* `docs/architecture.md:91-96` — fixed (local mode, `--full`, `skip` rows).

**T1's plant.** `--self-test --full --budget 1` on this Mac exited 1, with `FAIL self-test: took 136.7 s, budget 1 s`.

**G-st under the floor.** The local mode under this Mac's Homebrew `python3.12` exited 0: `took 49.6 s`, `61 case runs`, `34 checks, 34 passed, 0 failed`.

**G-cp, re-run with the new driver.** The S6c-broken copy (`<scratch>/go-shared-0004-p1a/cp2/plant.py`) in local mode exited 1, with `FAIL case S6c: baselines ['300s', '300s', '200s'] …`. Its self-plant lines also fail, as a broken copy's must: S4's and S6's neighbour S6c fails, and S6c's own anchor is gone.

**Pass count.** P1a build pass 1, finished after the rulings. No second build pass.

### P1a deviation entry (2026-11-29): the review's findings, pulled into pass 2

The code review of pass 1 returned PASS WITH NOTES, with no blocker. The owner ruled (AskUserQuestion, 2026-11-29), exact:

* "All three into P1a now (Recommended)" — option text: "New rows with tests and plants in pass 2; (a) and (b) break the record's own 'no traceback' and 'never the live tree' rules, and (c) blocks P4."
* "Both into P1a pass 2 (Recommended)" — option text: "Each a few lines, with a test; same pass as the others, no extra pass."
* "Time limit with a flag, default 600 s (Recommended)" — option text: "A row: setup past the limit is killed and reported as a FAIL line, exit 1; `--setup-timeout` overrides."

The MADR's Amendment D records them as rows S37 to S45 (and the reviewer's in-row notes) before any code.

**Files.** P1a's Scope is unchanged: `scripts/plant.py`, `docs/architecture.md`, this pair.

**The in-row fixes, in the same pass:**

* `docs/architecture.md`'s `plant.py` section gains `--only`, `--budget`, `--setup-timeout`, the summary line, and how a maintainer declares a plant's neighbours.
* The docstring cites Amendments C and D.
* `--full` and `--budget` without `--self-test` are refused (S45).

**What changes in the record.** Amendment B's gate text G-st, "N = cases + self-plants", now reads "N = cases + self-plants, plus 1 when `--budget` is given". The code's count of the budget as one check is kept.

**Budget.** B is recomputed only if the per-case-run cost moves more than 10% on a host. The count changes regardless: `R_final` is now `63 × 64`.

This is P1a pass 2; a third pass needs the owner.

### P1a pass 2 execution record (2026-11-29) — stopped on an unexpected state

**Red.** Pass 2's nine cases ran first against pass 1's production code, through `run-heavy` on this Mac; the run exited 1:

* `FAIL case S37: exit None … Traceback`;
* `FAIL case S38: remove_tree raised TypeError: open() missing required argument 'flags' (pos 2)`;
* `FAIL case S39: exit None … Traceback`;
* `FAIL case S40: edit through a symlink: exit 1`;
* `FAIL case S41: exit 1`;
* `FAIL case S42: the parent's mode became 0o700; raised None`;
* `FAIL case S43: exit 1; data.txt in 1 of 2 runs`;
* `FAIL case S44: exit 2 … usage`;
* `FAIL case S45: --full: exit 1, want 2`.

**Green, local** (this Mac, `run-heavy`). Exit 0: 26 cases and 26 self-plants, `took 56.4 s`, `95 case runs`, `52 checks, 52 passed, 0 failed`. Each new self-plant was caught by its own case, its neighbours holding. For example, `ok self-plant S44: case S44 reports it (setup's child 43607 survived the timeout)` and `ok self-plant S38: … TypeError …`.

**`--full`, first run on each of two hosts:**

| Host | Result |
| :--- | :--- |
| this Mac | exit 1, `took 267.1 s`, `702 case runs`. Two undeclared neighbours: `FAIL self-plant S19: also fails S40` and `FAIL self-plant S19b: also fails S44`. |
| the Windows laptop | exit 1, `took 573.8 s`, `576 case runs`. The same S19b/S44 failure, and `FAIL self-plant S41: case S41 still holds`. |

**Deviation, resolved within the rows (2026-11-29).** C2's check did its job: it found two cases that depended on another row's plant.

* S40's symlinks are now staged in its fixture (`git add`), so S19's plant, which drops untracked files, no longer reaches S40. S40 was added to S19's neighbours.
* S19b's self-plant was swapped, as Amendment A's rule for plants allows: it was "`setup` ignored" and is now "`setup`'s outputs not committed" (the `add -A --force` line replaced by `pass`), so S44's `setup` still runs. S44 was added to S19b's neighbours.
* The local self-test after the swap exited 0: `52 checks, 52 passed, 0 failed`, `took 57.3 s`. The S19 and S19b self-plants were caught by their own cases.

**Unexpected state (2026-11-29): the S41 self-plant cannot be caught on Windows, so the task stops here.**

Probes (`<scratch>/go-shared-0004-p1a/probe-crlf/`, read-only, in temporary directories):

* On the Windows laptop, git `2.56.0.windows.1` with `core.autocrlf=true` set through `GIT_CONFIG_COUNT` (git config shows `command line: true`): a plain `git clone --shared` still checks out LF (`b'line one\nline two\n'`). With `GIT_CONFIG_GLOBAL` pointing at a file holding `autocrlf = true`, the same clone checks out CRLF (`b'line one\r\nline two\r\n'`), and `-c core.autocrlf=false` gives LF.
* On this Mac (git 2.56.0), both `GIT_CONFIG_COUNT` and `GIT_CONFIG_GLOBAL` give CRLF.

So S41's case, which forces autocrlf through `GIT_CONFIG_COUNT` as Amendment D states, is not red on Windows. The plant there is unobservable. Not pre-existing: found in this pass's first Windows `--full` run.

**Not yet done:**

* the post-swap `--full` runs on the three hosts (the Linux run was never started);
* the timing comparison. On the runs above, this Mac's per-case-run cost is 267.1 / 702 = 0.380 s, against 0.453 s in pass 1 (−16%), and Windows' is 573.8 / 576 = 0.996 s, against 0.976 s (+2%). B is unchanged pending the post-swap runs;
* the docs gates on a scratch clone;
* G-cp for pass 2.

**Seen in passing, outside the rows:** on this Mac each `git clone` runs the global hooks path's post-checkout hook, which printed `Valid: …` lines during the probe. The tool's base and plant clones run it too. It is a follow-up, not built.

**Pass count:** P1a pass 2, stopped.

### P1a deviation entry (2026-11-29): S41's forcing method, the S19b swap and the S40 fixture (pass 2, continued)

* **S41.** The owner, exact: "Use a temporary global config file (Recommended)". Option text: "S41's test sets autocrlf through `GIT_CONFIG_GLOBAL`; a wording change in the record; the case and its plant are real on every OS; then the full runs."
  * The MADR's Amendment D, entry D4, amends D2 and row S41, with the probe evidence: git 2.56.0.windows.1 ignores `GIT_CONFIG_COUNT` for the checkout's autocrlf, and `GIT_CONFIG_GLOBAL` works.
  * `case_s41` writes a temporary file holding `[core] autocrlf = true` and points `GIT_CONFIG_GLOBAL` at it for the run, which keeps the host's real global configuration out. It restores the variable and removes the file in `finally`.
* **S19b's self-plant, swapped** (recorded in pass 2's execution record and repeated here as the deviation). It was "`setup` ignored"; it is now "`setup`'s outputs not committed". The old plant also failed S44, whose `setup` then never ran. S44 joined S19b's declared neighbours.
* **S40's fixture.** Its symlinks are now staged (`git add escape.txt linkdir`), so S19's plant (untracked files dropped) no longer removes S40's input. S40 joined S19's declared neighbours.
* **Files:** `scripts/plant.py` only, inside P1a's Scope. This is still pass 2.

### P1a pass 2, finished (2026-11-29)

After D4's change to S41 (`GIT_CONFIG_GLOBAL`, a temporary file, removed in `finally`):

| Run | Host | Result |
| :--- | :--- | :--- |
| local `--self-test` | this Mac, `run-heavy` | exit 0; `took 64.5 s`, `97 case runs`, `52 checks, 52 passed, 0 failed`; `ok self-plant S41: case S41 reports it (exit 1 …)` |
| `--full` | this Mac, `run-heavy` | exit 0; `took 290.0 s`, `702 case runs`, `52 checks, 52 passed, 0 failed` |
| `--full` | `--need linux`, landed on the Linux machine | exit 0; `took 115.8 s`, `702 case runs`, `52 checks, 52 passed, 0 failed` |
| `--full` | `--need windows`, the Windows laptop | exit 0; `took 563.9 s`, `576 case runs`, `47 checks, 47 passed, 0 failed`; `ok self-plant S41: case S41 reports it (exit 1 …); 23 other case(s) hold`; `ok self-plant S36b: … PermissionError while a file was held for 0.6 s` |
| plant gate: S40's break, local | this Mac, `run-heavy` | exit 1, with one `FAIL case S40: edit through a symlink: exit 1` line |

**Timings and B.**

| Host | Per case run, now | Pass 1 | Change |
| :--- | :--- | :--- | :--- |
| this Mac | 290.0 / 702 = 0.413 s | 0.453 s | −8.8% |
| the Windows laptop | 563.9 / 576 = 0.979 s | 0.976 s | +0.3% |
| Linux | 0.165 s on the Linux machine | 0.0745 s on WSL | another host, so not a like-for-like change |

No host moved by more than 10%, so B stays at **5,796 s** and CI's `timeout-minutes` at 97, as the coordinator's brief directs. B2's formula with Amendment D's `R_final = 63 × 64` would give `2 × 0.979 × 4,032 ≈ 7,894 s`. That figure is recorded here for the owner's decision; it is not applied. *(2026-11-29: applied, by the record's own B2 formula; see "B at the final case count" below.)*

**Gates** (scratch clones; `<scratch>/go-shared-0004-p1a/gates6/`):

| Gate | Clean | Plant |
| :--- | :--- | :--- |
| records check | exit 0 | broken link: exit 1 |
| markdownlint | exit 0, `Linting: 5 files`, 0 issues | 255-character line: exit 1 |
| the records, linted explicitly | MD004 397, MD013 206 only (records are outside the globs) | — |
| `check_disclosure.py` | exit 0, 27 files | home path: exit 1 |
| redact dry run | `would edit 0 file(s)` | `would edit 1 file(s)` |

**Docs rows:**

* `docs/architecture.md:79-115` — fixed (`--only`, `--setup-timeout`, autocrlf, force-added files, symlink refusal, removal reporting, the summary line, neighbour declaration, `--budget`, the usage error, exits);
* `scripts/plant.py:4` and `:38-41` — fixed (cites Amendments A to D, and the exits).

docs: searched `AGENTS.md`, `README.md`, `docs/README.md`, `docs/architecture.md` and the docstring.

**Pass count:** P1a pass 2, finished. No third pass.

### B at the final case count (2026-11-29)

The coordinator directed that B be applied by B2's own formula at Amendment D's final case count. This is a mechanical application, not a new ruling.

* `c_max` is the Windows laptop's pass-2 `--full` run: 563.9 s / 576 case runs = 0.978993 s per case run. That is the slowest host. This Mac was 0.413 s and the Linux machine 0.165 s.
* `R_final = 63 × 64 = 4,032`: 63 `plant.py` cases, each run once clean and once under each of 63 self-plants (MADR Amendment D, D3).
* `B = 2 × c_max × R_final = 2 × 0.978993 × 4,032 = 7,894.6 s`. Rounded up, as pass 1 rounded 5,795.2 to 5,796, **B = 7,895 s**. The coordinator's brief gave ≈ 7,894. Rounding up keeps the budget at or above the formula's value.
* CI's `plant.py` step: `timeout-minutes: ceil(7,895 / 60) = ceil(131.58) = 132`, and it runs `--self-test --full --budget 7895`. *(2026-11-30: superseded by pass 4's B, 9,954 s and `timeout-minutes: 166`; P1a pass 4's execution record.)* *(2026-11-30: pass 6's B, 10,855 s and `timeout-minutes: 181`, is current; P1a pass 6's execution record.)*

This supersedes the 5,796 s and 97 minutes stated in pass 1's record and in pass 2's finished record; both carry a dated note. P4 builds the workflow with these values.

### P1a deviation entry (2026-11-29): pass 3, the delta review's four findings

The pass-2 delta review returned PASS, with no blocker. The owner ruled, exact: "Pass 3: all four (Recommended)". Option text: "Each a few lines with a case and a plant; the 3.12 crash and the hang are real on supported setups; delta review, then my gate. Records-only fix of a stale S40 wording goes along."

The MADR's Amendment E records them as rows S46 to S49, written before any code.

* **Finding 4, the choice.** The record defines self-test mode as `--self-test` (MADR D2's usage block), with `--full` (C2) and `--budget` (B2, T1). `--only` is not defined for it, so it is refused, not honoured, along with a plants file, `--repo`, `--keep`, `--setup-timeout` and `--run-on-host` (row S49). Evidence: MADR D2's usage line `python3 <go-shared>/scripts/plant.py --self-test`, and the script's usage line `--self-test [--full] [--budget SECONDS]`.
* **The S40 wording.** Amendment D's row S40 says "an untracked symlink"; Amendment E corrects it to staged symlinks.
* **Files:** `scripts/plant.py` and `docs/architecture.md`, inside P1a's Scope.
* **Budget:** B is recomputed only if a host's per-case cost moves more than 10%. `R_final` is now `67 × 68`.

This is P1a pass 3, the last without the owner.

### P1a pass 3 execution record (2026-11-29) — stopped: the full matrix failed a second time

**Red** (pass 2's production code with pass 3's cases, through `run-heavy` on this Mac):

* Python 3.14, exit 1:
  * `FAIL case S46: no decode_git_path …`;
  * `FAIL case S47: exit 1` (pass 2's line, `cannot read …`, not the decided one);
  * `FAIL case S48: the group kill failing: exit None after 1.3 s … Traceback`;
  * `FAIL case S49: --self-test absent.json: a self-test started`.
* Python 3.12 (this Mac's Homebrew `python3.12`), exit 1: `FAIL case S47: exit None … Traceback`, the `RuntimeError` from `Path.resolve()`. That is how S47's red is shown on 3.12. WSL's `Ubuntu-24.04` also has `/usr/bin/python3.12`.

**Green, local.**

* Python 3.14: exit 0, `60 checks, 60 passed, 0 failed`, `took 84.4 s`.
* Python 3.12: exit 0, `60 checks, 60 passed, 0 failed`, `took 85.5 s`.
* The new self-plants' lines:
  * `ok self-plant S46: … '/x/cafÃ©', want '/x/café'`;
  * `ok self-plant S47: … Traceback`;
  * `ok self-plant S48: … Traceback`;
  * `ok self-plant S49: … a self-test started`.

**`--full`:**

| Run | Host | Result |
| :--- | :--- | :--- |
| 1 | the Windows laptop | exit 1, `took 910.6 s`, `729 case runs`: `FAIL self-plant S37: also fails S48; undeclared neighbour(s) S48`. S48's third part left `setup` alive while the base was removed; on Windows a live process holds the base open, so removal failed, and S37's plant made that a traceback. Fixed inside the case: its stand-in `kill_tree` now ends the process before reporting it unkilled. The local self-test then exited 0 (`took 84.9 s`). |
| 1 | this Mac | exit 0, `took 893.6 s`, `930 case runs` (before S48's fix) |
| 2 | the Windows laptop | exit 0, `took 801.7 s`, `729 case runs`, `53 checks, 53 passed` |
| 2 | this Mac | exit 0, `took 463.8 s`, `930 case runs`, `60 checks, 60 passed` |
| 1 | `--need linux`, landed on the Linux machine | **exit 1**, `took 251.3 s`, `930 case runs`: `FAIL self-plant S5: also fails S46; undeclared neighbour(s) S46` |

**The stop.** On the Linux machine the file system allows a name that is not UTF-8, so S46's last part runs there (APFS refuses the name on this Mac). That part used an empty repository, so the base build fails with a `CalledProcessError`. S5's plant removes that catch, which turns the failure into a traceback. This is the full matrix's second failure in pass 3, after Windows' first run, so the stop rule ends the task.

The proposed fix, not applied: give S46's non-UTF-8 repository the fixture's commits (copy the template there), so its base builds and S5's catch is never reached.

**Plant gate.** A copy with S46's break (`<scratch>/go-shared-0004-p1a/cp4/plant.py`), run locally, exited 1 with `FAIL case S46: decode_git_path(b'/x/caf\xc3\xa9\n') = '/x/cafÃ©', want '/x/café'`.

**Timings.** Per case run, against pass 2:

* this Mac: 463.8 / 930 = 0.499 s, against 0.413 s (+21%);
* the Windows laptop: 801.7 / 729 = 1.0997 s, against 0.979 s (+12%);
* the Linux machine: 251.3 / 930 = 0.270 s, against 0.165 s (+64%).

Each moved by more than 10%, so B is recomputed by B2 at Amendment E's count: `B = 2 × 1.0997 × 67 × 68 = 2 × 1.0997 × 4,556 = 10,020.7 s`, rounded up to **10,021 s**, giving `timeout-minutes: ceil(10,021 / 60) = 168`. This is provisional: the Linux run is not yet green, and S46's fix would change its cost slightly. *(2026-11-30: superseded by pass 4's B, 9,954 s and `timeout-minutes: 166`; P1a pass 4's execution record.)* *(2026-11-30: pass 6's B, 10,855 s and `timeout-minutes: 181`, is current; P1a pass 6's execution record.)*

**Gates** (scratch clones; `<scratch>/go-shared-0004-p1a/gates9/`):

| Gate | Clean | Plant |
| :--- | :--- | :--- |
| records check | exit 0 | broken link: exit 1 |
| markdownlint | exit 0, `Linting: 5 files`, 0 issues | exit 1 |
| the records, linted explicitly | MD004 416, MD013 216 only | — |
| `check_disclosure.py` | exit 0 | exit 1 |
| redact dry run | `would edit 0 file(s)` | `would edit 1 file(s)` |

**Docs rows:**

* `docs/architecture.md:86-90` — fixed (path decoding, the kill fallback and its line);
* `docs/architecture.md:94-95` — fixed (symlink loops);
* `docs/architecture.md:111-112` — fixed (`--self-test` refuses other flags);
* `scripts/plant.py:4` and `:38-40` — fixed (cites Amendment E; the exits).

**Pass count:** P1a pass 3, stopped. A next pass needs the owner.

### P1a deviation entry (2026-11-29): pass 4, S46's repository gets real commits

The owner, exact: "Pass 4: give S46's repo real commits (Recommended)". Option text: "A few lines so the base builds and the crash path is still tested on Linux; rerun the full matrix on all three hosts (~25 min of runs), then delta review and my gate."

* **What changes.** Case S46's non-UTF-8 part copies the fixture repository, with its commits, to the non-UTF-8 name instead of running `git init` there. The base then builds, the run reaches the plant (`not judged`, exit 1), and S5's plant no longer reaches S46. The MADR's Amendment E, entry E3, amends S46's test text.
* **Red on pass 2's decoding, on the Linux machine.** A scratch copy whose `decode_git_path` decodes strictly with the locale's encoding, as pass 2's `text=True` did, is self-tested there through `run-on-host --need linux`. S46 must fail.
* **Files:** `scripts/plant.py`, the case only.
* **Then:** the local self-test on 3.14 and 3.12, `--full` once on each host, B recomputed from pass 4's timings, and the gates.

This is P1a pass 4; a fifth pass needs the owner.

### P1a pass 4 execution record (2026-11-29), finished

**S46 still red on pass 2's decoding.** A scratch copy whose `decode_git_path` decodes strictly with the locale's encoding, as pass 2's `text=True` did (`<scratch>/go-shared-0004-p1a/pass2decode/plant.py`), was self-tested through `run-on-host --need linux`. The run landed on the Windows laptop's WSL `Ubuntu-24.04`, which C4 allows with the host named. It exited 1 with `FAIL case S46: raised UnicodeDecodeError: 'utf-8' codec can't decode byte 0xff in position 4: invalid start byte`.

**Runs on the final code:**

| Run | Host | Result |
| :--- | :--- | :--- |
| local `--self-test`, Python 3.14 | this Mac, `run-heavy` | exit 0, `took 94.8 s`, `112 case runs`, `60 checks, 60 passed, 0 failed` |
| local `--self-test`, Python 3.12 | this Mac, `run-heavy` | exit 0, `took 80.4 s`, `112 case runs`, `60 checks, 60 passed, 0 failed` |
| `--full` | `--need linux`, landed on the Linux machine | exit 0, `took 257.2 s`, `930 case runs`, `60 checks, 60 passed`; `ok self-plant S46: case S46 reports it (… '/x/cafÃ©' …); 29 other case(s) hold` (S46's non-UTF-8 part runs on this host) |
| `--full` | this Mac, `run-heavy` | exit 0, `took 446.7 s`, `930 case runs`, `60 checks, 60 passed` |
| `--full` | `--need windows`, the Windows laptop | exit 0, `took 796.3 s`, `729 case runs`, `53 checks, 53 passed` |

**B, recomputed from pass 4's timings** (B2 at Amendment E's count):

* Per case run: the Windows laptop 796.3 / 729 = 1.092318 s, the slowest host; this Mac 446.7 / 930 = 0.480 s; the Linux machine 257.2 / 930 = 0.277 s.
* `R_final = 67 × 68 = 4,556`.
* `B = 2 × 1.092318 × 4,556 = 9,953.2 s`, rounded up to **9,954 s**.
* CI's `plant.py` step: `timeout-minutes: ceil(9,954 / 60) = ceil(165.9) = 166`, running `--self-test --full --budget 9954`. *(2026-11-30: superseded by pass 6's B, 10,855 s and 181)*

This supersedes pass 3's provisional 10,021 s and 168 minutes, and the earlier 7,895 s and 132 minutes. P4 builds the workflow with these values.

**Gates** (scratch clones; `<scratch>/go-shared-0004-p1a/gates12/`):

| Gate | Clean | Plant |
| :--- | :--- | :--- |
| records check | exit 0 | broken link: exit 1 |
| markdownlint | exit 0, `Linting: 5 files`, 0 issues | exit 1 |
| the records, linted explicitly | MD004 440, MD013 225 only | — |
| `check_disclosure.py` | exit 0 | exit 1 |
| redact dry run | `would edit 0 file(s)` | `would edit 1 file(s)` |

**Docs rows:** none changed this pass. Only case S46's fixture changed, and no doc describes the self-test's fixtures. docs: searched `docs/architecture.md` (the `plant.py` section) and the `plant.py` docstring.

**Pass count:** P1a pass 4, finished.

### P1a deviation entry (2026-11-30): pass 5, the pass-3/4 delta review

The delta review of passes 3 and 4 returned BLOCKED. The owner, exact:

* "In-row four plus both out-of-row (Recommended)". Option text: "Fix S48 (check the process is really gone), prove S46 on Linux against its own defect, add a revision() case, add the record notes; fix the --repo loop crash and S49's leak. Full matrix on three hosts, delta review."
* "S7 wins for unreadable paths (Recommended)". Option text: "Not-a-directory and permission errors say 'cannot read'; only loops and escapes say 'resolves outside'; a case for each."

The MADR's Amendment F records rows S48 (amended), S49 (amended) and S50 to S53, and the notes, before any code.

* **Swaps.**
  * S48's self-plant becomes "the fallback's `proc.kill()` → `pass`".
  * S47's self-plant is re-anchored to `inside()`'s new shape: the loop's `return False` becomes `raise`, so a loop is not refused.
* **The S46 proof on Linux** runs through `run-on-host --need linux --race`. `--race` is used only to keep the run off WSL, as the coordinator's host note directs; the run has no `-race` in it.
* **Files:** `scripts/plant.py`, `docs/architecture.md`, and the dated notes in this pair.

This is P1a pass 5; a sixth pass needs the owner.

### P1a pass 5 execution record (2026-11-30) — stopped: the full matrix failed a second time

**Records first.** The MADR's Amendment F, the pass-5 deviation entry, and the dated notes: PLAN lines 666-667 (7,895 / 132) and 727 (10,021 / 168), and the MADR's S46 test cell pointing to E3. All were written before any code.

**Red** (pass 4's production code with pass 5's cases, this Mac, Python 3.14), exit 1:

* `FAIL case S51: exit 2 … --repo is not a directory: …/loop`;
* `FAIL case S52: apply gave 'calc/calc.go/x.go resolves outside the clone (or through a symlink loop)'`;
* `FAIL case S53: apply gave 'locked/f.go resolves outside the clone …'`.

S48, S49 and S50 test behaviour pass 4 already had right, so their red comes from their self-plants.

**S46's proof against its own defect.** A scratch copy whose `resolve_repo` reads git's output with `text=True`, the helper untouched, was run with `run-on-host --need linux --race` and landed on the Linux machine. It exited 1 with `FAIL case S46: a non-UTF-8 --repo: exit None … Traceback`.

**Local.**

* First Python 3.14 run: exit 1. A traceback at the end: the self-test's temporary directory was "not empty". Under S49's plant, the child self-test's own S49 case spawned grandchild self-tests in sessions of their own, which outlived the group kill.
* Fixed: S49's children carry `PLANT_SELFTEST_S49_CHILD`, and S49 inside such a child spawns nothing. The leftover `pl-st-75u2e658`, this run's own, was removed.
* Re-run: exit 0, `68 checks, 68 passed`, `took 93.4 s`. The system temporary directory's `pl-st-*` count was 14 before and after; no `plant_mutant` process was left.
* The 14 older `pl-st-*` directories were left alone: they are probably earlier passes' S49 leaks.
* Python 3.12: exit 0, `68 checks, 68 passed`.

**`--full`, round 1:**

| Host | Result |
| :--- | :--- |
| this Mac | exit 1, `took 490.0 s`, `1190 case runs`: `FAIL self-plant S24: also fails S50` and `FAIL self-plant S46: also fails S50` |
| the Windows laptop | exit 1, `took 858.5 s`, `812 case runs`: the same two |

Fixed inside S50: it now loads the script copy in a subprocess, gives it a correct `decode_git_path`, and prints `revision()` directly. S50 joined S24's and S46's declared neighbours. The local self-test then exited 0 on 3.14 (`took 93.3 s`) and on 3.12 (`took 94.7 s`).

**`--full`, round 2:**

| Host | Result |
| :--- | :--- |
| this Mac | exit 0, `took 483.7 s`, `1190 case runs`, `68 checks, 68 passed`; `pl-st-*` 14 before and after; no leftover process |
| the Windows laptop | exit 0, `took 855.1 s`, `812 case runs`, `56 checks, 56 passed` |
| `--need linux`, landed on the Windows laptop's WSL `Ubuntu-24.04` | **exit 1**, `took 178.8 s`, `1190 case runs`. `FAIL case S50: … revision() gave '', want '40ec032'; stderr 'Unable to decode the command from the command line:'`, so every self-plant also lists S50. |

**The stop.** S50 runs its probe as `python -c`, with the repository's path (holding `é`) embedded, under `LC_ALL=en_US.ISO8859-1` and `PYTHONUTF8=0`. On that host the locale is not installed, so Python falls back to ASCII and cannot decode its own `-c` argument. This is the full matrix's second failure in pass 5, so the stop rule ends the task. No fix is applied.

**Plant gate.** A copy with S53's break, run locally, exited 1 with `FAIL case S53: apply gave 'locked/f.go resolves outside the clone …'`.

**Timings so far** (per case run; round 2's runs): this Mac 483.7 / 1,190 = 0.406 s; the Windows laptop 855.1 / 812 = 1.053 s. The Linux figure from WSL is not usable, because the run failed. B is not recomputed while the Linux run is red. On these two hosts, B2 would give `2 × 1.053 × 71 × 72 ≈ 10,766 s`.

**Gates** (scratch clones; `<scratch>/go-shared-0004-p1a/gates14/`):

| Gate | Clean | Plant |
| :--- | :--- | :--- |
| records check | exit 0 | broken link: exit 1 |
| markdownlint | exit 0, `Linting: 5 files`, 0 issues | exit 1 |
| the records, linted explicitly | MD004 462, MD013 236 only | — |
| `check_disclosure.py` | exit 0 | exit 1 |
| redact dry run | `would edit 0 file(s)` | `would edit 1 file(s)` |

**Docs rows:**

* `docs/architecture.md:83-84` — fixed (a looping `--repo` is one refusal line);
* `docs/architecture.md:95-97` — fixed (a non-directory component or denied permission is `cannot read`).

**Pass count:** P1a pass 5, stopped. A sixth pass needs the owner.

### P1a deviation entry (2026-11-30): pass 6, S50's probe reads the path from a file

The owner, exact: "Pass 6: pass the path through a file (Recommended)". Option text: "S50's probe reads the repo path as bytes from a file instead of `-c`, and sets the Latin-1 locale only where installed; Linux coverage kept; ~25 min of reruns on three hosts, delta review, my gate."

* **A record failure, counted as such by the coordinator.** The cases keep assuming host details: S50 assumed every host had a Latin-1 locale, S46 that every file system allows a non-UTF-8 name, S48 that a killed process releases its files. Each assumption failed on a host the case had not been run on. From this pass on, a sub-check that depends on a host detail first probes for it, and prints a `skip` line where it is absent.
* **What changes.** S50's probe is a script at an ASCII path. It reads the repository's path as bytes from a file; the Latin-1 sub-check runs only where `locale -a` lists such a locale; the self-test prints a skip note once otherwise. The MADR's Amendment F, entry F3, amends S50's test text. `Context` gains `notes`, printed once after the cases.
* **Red against S50's plant:** a scratch copy with S50's self-plant applied, run on the Linux machine (`--need linux --race`) and on WSL (`--need linux --distro Ubuntu-24.04`).
* **Cleanup, recorded.** The system temporary directory on this Mac held 14 `pl-st-*` directories, created 2026-11-29 21:13 to 2026-11-30 08:35, during passes 3 to 5.
  * Thirteen carried this tool's fixture (`template/calc/calc.go` beginning `// Package calc is plant.py's self-test fixture.`). They were removed by `<scratch>/go-shared-plant/clean_plst.py --remove`: `pl-st-2oeurn5q`, `pl-st-3wral40c`, `pl-st-4gfdkcxu`, `pl-st-5i1jp1aq`, `pl-st-_yrtoqbm`, `pl-st-b6gmulzp`, `pl-st-crrptfbb`, `pl-st-ep1p8gt9`, `pl-st-iedin5yw`, `pl-st-m9o5lyio`, `pl-st-rje4ncap`, `pl-st-v_o9ei47`, `pl-st-wcj0f76q`.
  * The fourteenth, `pl-st-sy7xnc17`, had lost its `template` directory. Its case directories (`0087-rev-accent`, `0090-s51`) exist only in this tool's self-test, and pass 5's red run names it four times, so it was removed too.
  * Afterwards, `pl-st-*` count: 0.
* **Files:** `scripts/plant.py` (case S50 and `Context`), and this pair.

This is P1a pass 6; a seventh pass needs the owner.

### P1a pass 6 execution record (2026-11-30), finished

**Records first.** The MADR's F3 and the pass-6 deviation entry, with the coordinator's count of a record failure and the removal of 14 `pl-st-*` directories, were written before any code.

**S50, rewritten.**

* A probe script at an ASCII path reads the repository's path as bytes from a file. It gives the script copy a correct `decode_git_path`, and prints `revision()`.
* The Latin-1 sub-check runs only where `locale -a` lists such a locale.
* The non-UTF-8 sub-check runs only where the file system allows such a name.
* `Context.notes` prints each skip once, after the cases.

**S50 red against its own plant** (a scratch copy with S50's self-plant, `<scratch>/go-shared-0004-p1a/cp6/plant.py`):

| Host | Result |
| :--- | :--- |
| `--need linux --race`, landed on the Linux machine | exit 1, `FAIL case S50: '…/0088-rev-bytes/gs-r\udcff': revision() gave '', want '2c5dce0'; stderr 'Traceback …'`, and `skip case S50 (Latin-1 locale): \`locale -a\` lists none on this host` |
| `--need linux --distro Ubuntu-24.04`, WSL | exit 1, the same `FAIL case S50` line and the same skip |

**`--full`, round 1:**

| Host | Result |
| :--- | :--- |
| this Mac | exit 0, `took 491.9 s`, `1190 case runs`, `68 checks, 68 passed`, with no `pl-st-*` or process left |
| `--need linux`, the Linux machine | exit 0, `took 310.8 s`, `68 checks, 68 passed`; the Latin-1 skip printed |
| the Windows laptop | **exit 1**, `took 852.8 s`: `FAIL self-plant S50: case S50 still holds` |

**Deviation, resolved inside the row (2026-11-30).** S50 was written in this same pass and is covered by F3. The laptop's Python 3.14.10 runs in UTF-8 mode: `sys.flags.utf8_mode` is 1, and the preferred encoding is UTF-8, probed through `run-on-host --need windows`. So `text=True`, the plant, decoded UTF-8, and the plant was invisible. Following this pass's own rule, a host detail is probed first: on Windows the sub-check sets `PYTHONUTF8=0`, and runs only when a child then reports a preferred encoding other than UTF-8. Otherwise it prints `skip case S50 (code page): …`.

**Final code, every run:**

| Run | Host | Result |
| :--- | :--- | :--- |
| local, Python 3.14 | this Mac, `run-heavy` | exit 0, `took 95.0 s`, `132 case runs`, `68 checks, 68 passed` |
| local, Python 3.12 | this Mac, `run-heavy` | exit 0, `took 92.8 s`, `132 case runs`, `68 checks, 68 passed` |
| `--full` | the Windows laptop | exit 0, `took 862.1 s`, `812 case runs`, `56 checks, 56 passed`; `ok self-plant S50: case S50 reports it (… revision() gave 'unversioned' …); 28 other case(s) hold` |
| `--full` | `--need linux`, landed on WSL `Ubuntu-24.04` | exit 0, `took 179.1 s`, `1190 case runs`, `68 checks, 68 passed` |
| `--full` | this Mac, `run-heavy` | exit 0, `took 481.6 s`, `1190 case runs`, `68 checks, 68 passed`; `pl-st-*` 0, no `plant_mutant` process |

**B, recomputed from the final runs** (B2 at Amendment F's count):

* Per case run: the Windows laptop 862.1 / 812 = 1.061700 s, the slowest host; this Mac 481.6 / 1,190 = 0.405 s; WSL 179.1 / 1,190 = 0.151 s.
* `R_final = 71 × 72 = 5,112`.
* `B = 2 × 1.061700 × 5,112 = 10,854.8 s`, rounded up to **10,855 s**.
* CI's `plant.py` step: `timeout-minutes: ceil(10,855 / 60) = ceil(180.9) = 181`, running `--self-test --full --budget 10855`.

This supersedes pass 4's 9,954 s and 166 minutes.

**Gates** (scratch clones; `<scratch>/go-shared-0004-p1a/gates16/`):

| Gate | Clean | Plant |
| :--- | :--- | :--- |
| records check | exit 0 | broken link: exit 1 |
| markdownlint | exit 0, `Linting: 5 files`, 0 issues | exit 1 |
| the records, linted explicitly | MD004 and MD013 only | — |
| `check_disclosure.py` | exit 0 | exit 1 |
| redact dry run | `would edit 0 file(s)` | `would edit 1 file(s)` |

**Docs rows:** none changed this pass. Only case S50 and `Context` changed, and no doc describes the self-test's cases. docs: searched `docs/architecture.md` (the `plant.py` section) and the `plant.py` docstring.

**Pass count:** P1a pass 6, finished.

### P1a closed, and P1b's first rows (2026-11-30)

**State.** P1a is **built, awaiting commit**: six build passes. The pass-5/6 delta review returned PASS WITH NOTES, with no blocker. The owner ruled, exact: "Gate and commit P1a; (a) and (b) into P1b (Recommended)". Option text: "P1a lands now (records note both as P1b's first rows); P1b already touches plant.py, so no extra pass here. Avoids a seventh P1a pass on a record that has failed six times." The coordinator gates, and the owner commits with `git commit --no-edit`. This plan's frontmatter stays `in-progress`, because P1b to P4 remain.

**P1b's first rows.** The MADR's Amendment G adds S54 (S50 with every sub-check skipped prints `skip case S50: no live sub-check on this host`) and S55 (under S49's plant, no process the killed child started outlives the case). P1b builds them before its own rows, red first, each with its own self-plant. For S55 P1b first verifies, on this Mac and the Linux machine, whether a `setup` started in its own session by the killed child survives. It records the evidence before choosing the mechanism.

**Follow-up FU1 (the reviewer's out-of-row question, not built).** `inside()` (`scripts/plant.py:244-247`) answers "inside" for `ENOTDIR` and `EACCES`. So an escape through a symlink whose next component is a file, or a denied directory, is reported `cannot read <file>`, not "resolves outside the clone". Nothing is written in either case. Whether such an escape should say "resolves outside" is a question for a later record.

**Budget.** Pass 6's B, 10,855 s with `timeout-minutes: 181`, is current. The earlier figures carry dated notes in place.

### P1a committed (2026-11-30)

The owner committed and pushed P1a as go-shared `02b9b00` (`02b9b003703e2cf29c9a7aaddc6a65d217a5cca8`, "feat(plant): add plant tool for planted-break checks") on `main`. The coordinator's gate ran on a clean clone first: the records check, markdownlint, the disclosure self-test, denyscan and `plant.py --self-test`, each exit 0. P1b's re-ground starts from this commit.

### P1b re-ground (2026-11-30, at `02b9b00`) — stopped on an open decision

* **The timeout and log-line probe**, re-run (`<scratch>/go-shared-0004-p1b-probe.txt`), matches MADR A2: a timed-out test gets no `fail` event; `running tests:` names it; `t.Logf` prints in the `file.go:N:` form.
* **P1b's rows,** checked one by one. S7 to S17, S15b, S16b, S16c, S16d, S17b, S22, S23, S25, S34 (B9) and S54, S55 (G) each have a condition, an outcome, a test and a plant. A7's `forbid` belongs to row S27c, which is P2a's, so `forbid` is built in P2a for both runners and not in P1b.
* **Open: B10's row-coverage tool cannot gate P1b as recorded.**
  * B10 has `tools/check_rows.py` read "the original table, A12 and B7" and print `FAIL <row>: no case` for every row the self-test lacks.
  * At P1b the self-test has no cases for P2a's and later rows (S26 onward), by design, so the gate would fail on them.
  * It would also miss the rows Amendments C, D, E, F and G added (S34 to S55), which sit in other tables.
  * The record has no phase map for the tool to read, and B9's ranges stopped being complete when Amendments C to G added rows to P1a and P1b.
  * P1b's cases are not started. The decision goes to the owner.

### P1b deviation entry (2026-11-30): rows by phase, before P1b's code

The owner, exact: "Add a 'Rows by phase' table first (Recommended)". Option text: "A records-only MADR amendment listing every row per phase; `check_rows.py --phase P1b` reads every row table plus that map and checks only rows up to the phase. Also corrects the stale phase ranges."

* The MADR's Amendment H adds H1's phase map: 111 rows (73 `plant.py` case rows, 25 `check_claims.py` case rows, 13 other rows), taken from every `| Row |` table by `<scratch>/go-shared-plant/list_rows.py`. B9 gains a dated note. H3 amends B10's contract for `tools/check_rows.py`.
* P1b now holds 22 case rows: S54 and S55 were added by Amendment G. G-st's N for P1b is 35 + 22 = 57 cases on a host where every row runs. Per-system skips reduce the count: on POSIX S36b, and on Windows the POSIX-only rows.
* `tools/check_rows.py` is P1b's first file. Its two plants are H3's.

### P1b before its cases (2026-11-30): host assumptions, and P1a's interim assertions

**Host assumptions of P1b's cases.** P1a's record failed six times on host details its cases assumed. Each assumption below says how the case behaves where it does not hold.

| Case(s) | Assumes | Where that fails |
| :--- | :--- | :--- |
| every P1b case except S25, S54 | `go` and `git` on `PATH`, and a local Go new enough for the fixture's `go 1.22`, with `GOTOOLCHAIN=local` and `GOPROXY=off` (no network) | S25's check fails the whole self-test first, exit 2, `FAIL self-test: go and git must be on PATH`; an older Go fails each case with its build error shown, never hidden |
| S8 to S17, S15b, S16, S16b | `go test -json` events with `Action`, `Package`, `Test` and `Output` (stable since Go 1.14); a failed test's messages in the `file.go:N: message` form | a host whose Go prints otherwise fails these cases, with the line seen, because the tool would misjudge plants there too |
| S16c, S16d | the timeout's form, `panic: test timed out after <d>` then `running tests:` and one indented test per line, with no `fail` event for the test (probed on go1.27.4, the fleet's pin, MADR A2 and this phase's re-ground); a 2 s `go test -timeout`, which counts the test binary's run time only, not its build | a host with another Go form fails S16c and S16d with the output shown; a slow host gains nothing from the build, which the timeout does not count; the hanging tests sleep 30 s, far past the limit |
| S16d | `t.Parallel()` running both hanging tests at once, so `running tests:` names both | if only one is named, S16d fails, saying which |
| S25 | an empty directory as `PATH` hides `go` and `git` | on Windows, `CreateProcess` also searches the system directories; `go` and `git` are not installed there in the fleet's setup. If a host has either there, S25 fails, saying it still ran |
| S54 | none: every host probe is stubbed | — |
| S55 | POSIX sessions (`start_new_session`, `os.killpg`) and `os.kill(pid, 0)` for liveness | Windows: the case and its plant are POSIX-only (its row says POSIX), and print `skip` there |
| all | Python 3.12 or later; a writable temporary directory; ASCII-only file names and text in P1b's fixtures, so no locale or file-system encoding matters; files written with `newline=""` | — |

**P1a's interim assertions.** Four P1a cases assert P1a's interim line, `FAIL … not judged until P1b`: S35 (`p2`), S41, S43 and S46. P1a's execution record named that line as standing "until P1b". With the judgement built, each asserts instead that the plant ran and was judged: a `FAIL <name> [<row>]:` line that is not an anchor, clone or read failure. No row changes.

### P1b: S55 verified, and its mechanism named (2026-11-30)

**Evidence.** `<scratch>/go-shared-plant/verify_s55.py` runs case S49 of a copy of `plant.py` at `02b9b00` with S49's self-plant applied. It then lists the processes whose command line holds the setups' `time.sleep(30)`.

* This Mac, through `run-heavy`: the case reported `a self-test started` after 20.0 s, and no such process was alive at +0 s or +2 s. The killed child had not reached S44's or S48's `setup` in 20 s.
* The Linux machine, through `run-on-host --need linux --race`: the same report after 20.0 s. S44's `setup` (pid 405635, parent 1) and its child (405636) were still alive at +0 s and +2 s. They are orphans, because `run_setup` started them in a session of their own, which the child's group kill does not reach.

**The mechanism (S55), named before the code.** Inside a child that S49 started (`PLANT_SELFTEST_S49_CHILD` set), `--self-test` does not run. It prints `plant.py: --self-test does not run inside S49's child` and exits 2. Under S49's plant the child therefore exits at once: no case runs, no `setup` starts, and nothing can outlive the case. S49 still reports its plant, through the message, and no longer through a 20 s timeout. This replaces G's example mechanism (ending processes the child recorded) with prevention.

* **S55's test:** run `--self-test` with the marker set; it must exit 2 within 10 s with that message, and leave no process.
* **Its plant:** the refusal removed, so the child runs its cases until the case kills it.
* S55's case and plant are POSIX-only, as its row's condition is.

### P1b deviation entry (2026-11-30): four more P1a assertions bound to P1a's interim result

The plant gate (G-cp: S11's break, a copy at `<scratch>/go-shared-0004-p1b/cp/plant.py`) exited 1 with `FAIL case S11`. It also failed four P1a cases: S18, S20, S21 and S46.

Their plants change `calc`, whose tests carry the tag `[S9]`, and they asserted exit 1. Under P1a that meant "not judged"; under P1b it comes from "a failure names another row". With S11's tag check broken, those plants are CAUGHT and exit 0. A `--full` run would have reported them as S11's undeclared neighbours.

Their exit code is not what they test: the consumer's tree, the per-plant clones, `--keep`, an `é` repository. So they now accept exit 0 or 1, the same correction as the entry "P1b before its cases" made for the interim line. No row changes.

The same pass also separated seven self-plants that failed a neighbour on the first local run (S7/S34, S8/S22, S9/S16, S12/S16b, S13/S17b, S15/S15b, S16c/S16d). Each was a same-row plant swap under A10, or a case-input or assertion change:

* S9's plant now drops printed own-test failures only (`Failure.printed`);
* S12's plant skips the `require_tags` check when no `want` is given, and S16b's plant file gives `want: "mode is wild"`;
* S13's plant requires a null test to fail unless `want` is given;
* S16c's plant drops the timeout's duration from the line;
* S15b asserts the other package's failure in its `FAIL` line, without S15's prefix;
* S22's uncaught plant is a failure in another test;
* S34's second-anchor check is a repeated anchor.

### P1b pass 1, the code review, and the stop (2026-11-30)

**Built so far.**

* `tools/check_rows.py`. Its plants were run on scratch copies: S7 removed from the map printed `FAIL S7: in a table, not in the phase map`, exit 1; `ok case S20` removed from an output printed `FAIL S20: no case`, exit 1. At P1b, before P1b's cases, it printed 44 `FAIL` lines.
* P1b's 22 cases and self-plants, red first: every P1b case except S7 failed on P1a's code, and S7's red comes from its plant.
* The reader and the judgement, S25's check, S55's refusal, `Skip`, and S50's injectable probes.

**Runs** (this Mac, `run-heavy`):

* local self-test on Python 3.14: `112 checks, 112 passed, 0 failed`, `took 130.2 s`; on Python 3.12 (before the review fixes): 112 of 112;
* G-rows `--phase P1b`: `check_rows: 111 rows in the tables, 111 in the map, 57 case rows up to P1b checked, 0 failed`;
* G-cp (S11's break), after the fixes: exit 1, one `FAIL case S11`;
* docs gates on a scratch clone: records check 0, markdownlint 0 (5 files), disclosure 0, redact 0, each plant caught.

The `--full` runs, the consumer smoke and B's recomputation were not done, because of the stop below.

**The code review** (`code-reviewer`, one pass): FIX REQUIRED.

* **Fixed in-row:**
  * `judged()` also rejects `resolves outside` and `cannot remove`;
  * a test build's `ImportPath` (`p [p.test]`) is read as package `p`, so a build failure is reported once;
  * S13's plant is swapped to `own = plant.test or ([plant.name] if plant.want is None else None)`, which fails S13 on the row's own defect, "its own test … not among the failures", not by a crash;
  * the driver's skip handling moved into `split_skips`, which S54 now tests, and a neighbour the plant newly turns into a skip counts as failing;
  * `check_rows.py` prints `FAIL '<cell>': not a row id` for a malformed id, and exits 2 on a file that is not UTF-8. Shown on scratch inputs: `FAIL 's56': not a row id`, exit 1; `not UTF-8 …`, exit 2.
* **Blocker, outside every row:** `failures_of` drops failures in two shapes, so a plant that should fail is reported CAUGHT.
  * a test that fails, and another that then hangs, in one package: the timeout's `running tests:` list is never read;
  * a test that prints a failure line and then hangs: only the untagged timeout line is kept.

  The reviewer showed both with synthetic events. An open question in the same class: a package that fails again outside any test after a test failed (`TestMain` after `m.Run`, `os.Exit(1)`).
* **Important:** three of this pass's own changes go beyond A10's same-row plant swap.
  * S34's case uses a repeated anchor where its row decides a missing one.
  * S15b's assertion is looser than its row's outcome line.
  * S16b's plant file gains a `want` its row does not name.

  These need the owner.
* **Follow-ups, not built:**
  * **FU2:** a timed-out subtest whose parent `running tests:` also lists. go1.27.4 keeps the parent in the running list (`testing.go:2265-2266`), so `test: "TestX/sub"` always reads the parent's timeout as another test's. The record should decide whether a listed ancestor counts as the own test.
  * **FU3:** `want` is matched only on the `file.go:N:` line, not on a multi-line message's continuation lines. The guide should say so.

**Pass count:** P1b pass 1, stopped on the review's blocker and its important finding.

### P1b deviation entry (2026-11-30): pass 2, failures the reader dropped, and three cases restored

The owner, exact:

* "New row + a case and plant per shape (Recommended)". Option text: "Always read Go's `running tests:` list, keep a hung test's printed lines, suppress only the generic package line; ~3 cases; this P1b pass."
* "Restore each to its row; separate plants another way (Recommended)". Option text: "Cases test exactly what their rows say; plants get different targets; possibly re-split neighbours; same pass."

**Records.** The MADR's Amendment I:

* I1 holds the probe's evidence, `<scratch>/go-shared-plant/probe_shapes.py` on go1.27.4.
* I2 sets the reading order for a failed package.
* I3 adds the rows: S56 (another test hangs after a failure), S57 (a hung test's printed lines), S58 (a package-level panic, `TestMain` after `m.Run`) and S59 (a test that did not finish, `os.Exit`). It also adds O5, `TestMain`'s `os.Exit` after `m.Run` while a test failed, out of scope because nothing separates it.
* I4 records the restored cases and the moved plants.
* I5 has the counts.

H1's map lists the new rows. Four shapes, not "~3": the probe found `os.Exit` inside a test (S59) in the same class, and the coordinator asked for `TestMain` and `os.Exit` to be decided.

**This pass's steps:**

1. Fixtures: packages `hang` (a test that fails, and a test that prints, then sleeps), `mainpanic` (a `TestMain` that panics after `m.Run`) and `exittest` (a test that calls `os.Exit`). Each has `func` switches a plant flips.
2. Cases S56 to S59, red first on pass 1's code. The restored S34, S15b and S16b, the tighter S16d and the new S22 input are written in the same step.
3. Build I2's reader, with a helper for a test's printed lines that failed and hung tests share. Self-plants: new ones for S56 to S59, and moved ones for S7, S10, S12 and S15. The anchors of S15b, S16, S16b and S16c follow the new code.
4. Local self-test, 3.14 and 3.12. Then `--full` once on each host: this Mac through `run-heavy`, then `--need linux --race`, then `--need windows`. Recompute B at `R_final = 77 × 78`.
5. G-cp, G-rows `--phase P1b`, the gobble consumer smoke as P1b step 6 states it, the docs gates on a scratch clone, the docs rows, and one delta `code-reviewer` pass.

G-st's N for P1b is 35 + 26 = 61 cases on a host where every row runs.

**Host assumptions of the new cases**, in addition to the table in "P1b before its cases":

| Case(s) | Assumes | Where that fails |
| :--- | :--- | :--- |
| S56, S57 | S16c's timeout form (that table). `go test -json` runs the binary with `-test.v=test2json`, which streams a test's `t.Errorf` line before the test ends (Go 1.14 onward; probed on go1.27.4). Tests run in source order. | Without streaming, S57 fails with its `FAIL … want … not in the failures` line shown. A host that reorders tests fails S56 with its line shown. |
| S56 | the hanging test sleeps 30 s against a 2 s timeout | a host too slow to reach the failed test's line in 2 s fails S56. The failed test does no work. |
| S58 | `TestMain`'s panic after `m.Run` is output with no `Test` (probed on go1.27.4) | a Go that attributes it to a test fails S58 with its line shown |
| S59 | `os.Exit(1)` in a test leaves a `run` event with no end event (probed on go1.27.4), on every operating system | a Go that reports such a test as failed gives a `fail` event; S59 then fails with its line shown, and the reader would count the test through item 1 |
| S16d | `running tests:` sorted by name (probed: `TestPairA` before `TestPairB`) | under S16d's plant the other test is read first; its timeout line would hide the plant, and S16d's self-plant would fail, saying so |

### P1b deviation entry (2026-11-30): pass 2's first full matrix, six collisions re-split

* **Local run** (this Mac, `run-heavy`, Python 3.14): exit 0, `120 checks, 120 passed`, `took 153.4 s`.
* **The new cases, red first** (`<scratch>/go-shared-plant/run_only.py`, pass 2's cases against pass 1's `plant.py`):
  * S56, S58 and S59 exited 0: the false `CAUGHT` the review reported.
  * S57 exited 1: `want` was not seen in the hung test's line.
  * The restored S34, S15b, S16b and S16d, and the new S22 input, held on pass 1's code, as expected: their production code did not change.
* **`--full`, round 1, this Mac:** exit 1, `took 1561.5 s`, `3660 case runs`, `120 checks, 114 passed, 6 failed`. The plants of S20, S9, S17b, S22, S23 and S34 also failed other cases. The MADR's I6 records each fix. They are applied before round 2, and no row's condition or outcome changes.
* **Consumer smoke** (`<scratch>/go-shared-plant/smoke_gobble.py`, a scratch clone of gobble-cli at `dc81a8a`):
  * `require_tags: true` and `test: null` printed `FAIL strict-utf8 [R1]: a failure names no row: … TestPolicies: jsonx_test.go:100: MarshalStrict accepted invalid UTF-8`, exit 1, as step 6 expects.
  * `require_tags: false` and `test: "TestPolicies"` printed `FAIL strict-utf8 [R1]: a failure is not the row's: … TestStreamPolicies: jsonx_test.go:144: …`, exit 1, **not** step 6's `CAUGHT`. The plant also breaks `TestStreamPolicies`, which has been in gobble-cli since `b32942a` (2026-11-01), so the tool's verdict is correct under S10.
  * With `test: ["TestPolicies", "TestStreamPolicies"]` it printed `CAUGHT`, exit 0.
  * gobble-cli's `git status --porcelain` did not change.

  Step 6's expectation is not met as written, and this goes to the owner.

### P1b deviation entry (2026-11-30): pass 2's delta review, its findings pulled in

The delta `code-reviewer` pass returned FIX REQUIRED.

* **Critical:** a paused parallel test counted as "did not finish", which broke S16 and S16c.
* **Important:** a `fatal error:` with no `Test` was not read.
* **Minors:** S56's duration, a quadratic membership test, the docstring's amendment range, `want`'s wording in `docs/architecture.md`, and I4's cells.
* **Open questions:** the `go test` kill, and S20's plant fidelity.

The MADR's I7 decides each one:

* S60 (a paused test) and S61 (a running test when another panicked) are new rows.
* S58 now covers `fatal error:`, and S59's condition is narrowed.
* FU5 and FU6 are follow-ups.

The probe evidence for the new shapes is in I7. G-st's N for P1b becomes 35 + 28 = 63.

**Host assumptions,** in addition to this pass's first table:

| Case(s) | Assumes | Where that fails |
| :--- | :--- | :--- |
| S56, S57, S59, S60 | Tests run in source order. `go test` does this unless `-shuffle` is set; the self-test sets `GOFLAGS=-mod=mod`, replacing any inherited `-shuffle`. | a host that reorders tests fails the case, with its line shown |
| S60, S61 | `go test -json` emits `pause` and `cont` events for `t.Parallel()` (probed on go1.27.4) | a Go without them leaves a paused test's last event as `run`; S60 then fails, with its line shown |
| S61 | the other parallel test is running 500 ms after both start | a host that has not started it by then leaves it paused, and S61's input is then S60's: still `CAUGHT`, and its plant may not be seen. The self-plant reports `case S61 still holds` on that host. |
| S58 (stack input) | `debug.SetMaxStack(1 << 16)` and unbounded recursion in `TestMain` give `fatal error: stack overflow` with no `Test`, on every operating system (probed on go1.27.4). A deadlock was not used, because its detection depends on no other goroutine staying alive. | a Go that reports it otherwise fails S58, with its line shown |

### P1b deviation entry (2026-11-30): the fix check of I7

The reviewer's check of the I7 fixes: every pass-2 finding resolved; S59's self-plant also failed S60 (A10), so it moved (MADR I8) before the final runs; two false-`FAIL` shapes (a binary-ending panic without a `fail` event; a subtest's ancestor) and one unprobed false-`CAUGHT` question go to the owner (I8). The Linux and Windows `--full` runs started on the I7 code were cancelled through `run-on-host` (`run-heavy --cancel`, exit 0) and rerun on the final code. S61 assumes `GOMAXPROCS` of 2 or more; every fleet host has 4 or more CPUs.

### P1b pass 2 execution record (2026-11-30)

**Red first.** Every new case was run against the code before its fix (`<scratch>/go-shared-plant/run_only.py`):

* S56, S58 and S59 exited 0, a false `CAUGHT`, and S57 exited 1. The code under test was pass 1's.
* S58's stack input exited 0, S60's exit input gave `TestA_0004 did not finish`, and S61 failed. The code under test was I6's, before I7.
* Each case passes on the final code.
* Under the S16 and S59 mutants (`make_cp.py`), only the row's own case failed. S60 and S61 held.

**Final code, every run:**

| Run | Host | Result |
| :--- | :--- | :--- |
| local, Python 3.12.15 | this Mac, `run-heavy` | exit 0, `took 163.4 s`, `237 case runs`, `124 checks, 124 passed` |
| `--full`, Python 3.14 | this Mac, `run-heavy` | exit 0, `took 1711.9 s`, `3906 case runs`, `124 checks, 124 passed`; no `pl-st-*` left by it |
| `--full` | `--need linux --race`, the Linux machine | exit 0, `took 942.3 s`, `3906 case runs`, `124 checks, 124 passed` |
| `--full` | `--need windows`, the Windows laptop | exit 0, `took 4365.1 s`, `3080 case runs`, `110 checks, 110 passed`; the POSIX-only rows print `skip` |
| G-cp (S11's break, `<scratch>/go-shared-0004-p1b/cp3/plant.py`) | this Mac | exit 1; among the cases only `FAIL case S11`; `FAIL self-plant S11: anchor found 0 times` and `FAIL self-plant S13: also fails S11` follow from the break |
| G-rows `--phase P1b` on the Mac `--full` output | this Mac | exit 0, `118 rows in the tables, 118 in the map, 63 case rows up to P1b checked, 0 failed` |

Earlier rounds in this pass:

* `--full` round 1 failed 6 plants, and I6 recorded the fixes.
* Round 2, on I6's code, passed 120 of 120 on this Mac and the Linux machine.
* The Linux run on I7's code failed `self-plant S16` against S60 and S61. The fix is in I8's note.
* Three runs on superseded code were cancelled through `run-heavy --cancel`. The one `pl-st-*` directory a cancelled run left on this Mac was removed.

**B, recomputed** (B2 at I7's count):

* Per case run: the Windows laptop 4365.1 / 3080 = 1.417240 s, the slowest host; this Mac 1711.9 / 3906 = 0.438274 s; the Linux machine 942.3 / 3906 = 0.241244 s.
* `R_final = 79 × 80 = 6,320`.
* `B = 2 × 1.417240 × 6,320 = 17,913.9 s`, rounded up to **17,914 s**.
* CI's `plant.py` step: `timeout-minutes: ceil(17,914 / 60) = 299`, running `--self-test --full --budget 17914`.

This supersedes pass 6's 10,855 s and 181 minutes.

*(2026-11-30, MADR J4: CI runs the full matrix in shards, built in P4, so this single-job figure is superseded: Windows 8 shards of 2,808 s, macOS 2 of 2,889 s, Linux 2 of 1,604 s, from pass 3's final runs.)*

**Consumer smoke** (final code, `<scratch>/go-shared-0004-p1b/smoke3.txt`) gives the same three results as the entry "pass 2's first full matrix". The `require_tags: false`, `test: "TestPolicies"` run prints `FAIL … a failure is not the row's: … TestStreamPolicies`, so step 6's expected `CAUGHT` is not met. That goes to the owner. gobble-cli's `git status --porcelain` did not change.

**Docs rows:**

* `docs/architecture.md`, the `plant.py` judgement list: the timeout list is read even when another test failed; a test that did not finish (a paused test is not counted, nor any test once another has panicked); a `panic:` or `fatal error:` outside any test; O5's gap; and `want` with a null `test`.
* The `plant.py` docstring names Amendments A to I.

**Pass count:** P1b pass 2.

### P1b deviation entry (2026-11-30): pass 3, the owner's three rulings

The owner's rulings, exact, are in the MADR's Amendment J.

* **J1** amends step 6: its second run names both tests, and smoke3 is its run.
* **J2** probes finding (c). It reproduces: pass 2's reader gave a false `CAUGHT`. J2 adds row S62 and amends I7's item 3: a `panic:` line ends the binary only when no test of its package starts or continues after it.
* **J3** records findings (a) and (b), and FU2, as known false-`FAIL` limits L1 and L2.
* **J4** shards CI's full matrix:
  * Windows runs 8 shards, macOS 2 and Linux 2, each with a budget of 3,000 s or less (pass 3's final runs; 7 from pass 2's).
  * The single 17,914 s, 299-minute job is superseded.
  * `--shard i/n` and its row S63 are P4's. They are not built in P1b.

**This pass's steps:**

1. Fixture `fakepanic`, whose `Mode()` switch selects the shape, and case S62. Red first, on pass 2's final `plant.py` (`<scratch>/go-shared-0004-p1b/pass2-final-plant.py`).
2. Build J2's rule in `failures_of`, and add S62's self-plant. S61's self-plant anchor follows the new `panicked` line.
3. Run the local self-test on Python 3.12 and 3.14. Then run `--full` once on each host: this Mac through `run-heavy`, `--need linux --race`, and `--need windows`. G-cp and G-rows follow.
4. One delta `code-reviewer` pass. Then the gates on a scratch clone and the docs rows: `docs/architecture.md` gains J2's rule and J3's limits.

G-st's N for P1b becomes 35 + 29 = 64.

**Host assumptions of S62:**

* Output a test writes with `fmt.Println` is attributed to that test by `go test -json`. This was probed on go1.27.4.
* Tests run in source order (see "the delta review, its findings pulled in").

A Go that attributes the line elsewhere makes S62 fail, with its line shown.

### P1b pass 3 execution record (2026-11-30)

**Records:** the MADR's Amendment J (J1 to J6) and this pass's deviation entry were written before the code. J6 records the delta review.

**(c), red first:**

* `probe_c.py` reproduced the false `CAUGHT` on pass 2's final reader.
* Case S62, run against that reader (`pass2-final-plant.py`), exited 0. That is the false `CAUGHT`.
* On the final code, S62 passes.
* Under each of the S59, S61 and S62 mutants (`make_cp.py`), only that row's own case failed:
  * S62's plant failed S62, while S59 and S61 held;
  * S61's plant failed S61, while S62 held;
  * S59's moved plant (J6) failed S59, while S60 and S62 held.

**Final code, every run:**

| Run | Host | Result |
| :--- | :--- | :--- |
| local, Python 3.14 | this Mac, `run-heavy` | exit 0, `took 162.9 s`, `243 case runs`, `126 checks, 126 passed` |
| local, Python 3.12.15 | this Mac, `run-heavy` | exit 0, `took 166.0 s`, `243 case runs`, `126 checks, 126 passed` |
| `--full` | this Mac, `run-heavy` | exit 0, `took 1712.0 s`, `4032 case runs`, `126 checks, 126 passed` |
| `--full` | `--need linux --race`, the Linux machine | exit 0, `took 950.4 s`, `4032 case runs`, `126 checks, 126 passed` |
| `--full` | `--need windows`, the Windows laptop | exit 0, `took 4610.6 s`, `3192 case runs`, `112 checks, 112 passed` |
| G-cp (S11's break) | this Mac | exit 1; among the cases only `FAIL case S11` |
| G-rows `--phase P1b` (the Mac `--full` output) | this Mac | exit 0, `120 rows in the tables, 120 in the map, 64 case rows up to P1b checked, 0 failed` |

**Cancelled runs.** The delta review found S59's plant failing S62 while the first `--full` runs of this pass were under way. Those runs were cancelled through `run-heavy --cancel` and rerun on the final code. The cancelled Mac run left one `pl-st-*` directory, which was removed.

**B.** CI shards (J4), with the table re-based on this pass's final runs:

| Host | Shards | Seconds per shard |
| :--- | :--- | :--- |
| Windows | 8 | 2,808 |
| macOS | 2 | 2,889 |
| Linux | 2 | 1,604 |

A single job at 81 rows would need 19,188 s. `--shard` is P4's.

**Consumer smoke:** J1 records smoke3 as step 6's run. The two-test run printed `CAUGHT`, exit 0, and gobble-cli's porcelain did not change.

**Docs rows:**

* `docs/architecture.md`:
  * J2's rule;
  * what it does not detect (FU8);
  * the known limits L1 to L3;
  * the local run's time;
  * CI in shards from P4.
* The `plant.py` docstring now says "Amendments A to J", and `failures_of` cites J2.

**Gates** on a scratch clone (`<scratch>/go-shared-0004-p1b/gates6/`): records 0, markdownlint 0, disclosure 0, redact 0. Each plant was caught.

**Pass count:** P1b pass 3, the last authorised pass, is finished.

### P1b deviation entry (2026-11-30): pass 4, FU8

The owner, exact: "P1b pass 4 for FU8 only (Recommended)". Option text: "Probe, the FAIL-before-panic rule, a row, a case and a plant; full runs on three hosts (~75 min on Windows); delta review; then my gate and commit."

* **The MADR's Amendment K.** K1 is the probe: both FU8 shapes are a false `CAUGHT` on pass 3's reader, and every real panic probed has its test's `--- FAIL:` line before its `panic:` line. K2 is the rule. K3 merges S62 into the new row S64. K4 records FU9 and confirms L1 to L3.
* **The deviation, and why.** The coordinator asked for one case per shape, each with its own plant. The owner's option text names "a row, a case and a plant". The three shapes are decided by one rule, so each plant would fail the other shapes' cases, against A10. They become one row, S64, with one case of three inputs and one plant. S62 is struck, as S31c was.
* **Steps:**
  1. `fakepanic` gains the modes `fake-par` and `fake-sub`.
  2. Case S64 replaces S62, red first on pass 3's code.
  3. K2 goes into `failures_of`.
  4. Self-plants: S64's is new, and S62's is removed. S61's anchor follows the new line, and the neighbour lists of S59 and S61 name S64.
  5. Local runs on 3.12 and 3.14. `--full` on this Mac, `--need linux --race` and `--need windows`, then G-cp and G-rows.
  6. Gates on a scratch clone, and the docs rows: `docs/architecture.md`, K2's rule.
  7. One delta `code-reviewer` pass, covering J6 and K.
* **Host assumptions of S64,** in addition to S62's:
  * In `fake-par`, a `t.Log` line just before the printed line makes test2json give that line to the printing test. This was probed on go1.27.4.
  * Both parallel tests run at once, which needs `-parallel` (default `GOMAXPROCS`) of 2 or more, as S61 does (wording corrected 2026-11-30, K5).

  Where the line lands on another test, the input stays a `FAIL`, and S64's self-plant may not be seen. The self-plant then reports `case S64 still holds`.

### P1b pass 4 execution record (2026-11-30)

**Records:** the MADR's Amendment K, K1 to K5, and this pass's deviation entry were written before the code. K5 records the delta review, and was written before its fixes.

**Red first.** On pass 3's code, S64's `fake-par` and `fake-sub` inputs each gave a false `CAUGHT` (`<scratch>/go-shared-0004-p1b/red6.txt`). On the first-match code, before K5, the `fake-fail-par` input gave a false `CAUGHT` (`red7.txt`). All four inputs pass on the final code.

**Plants.**

* Under the S64, S9, S61, S59, S16, S10 and S12 mutants (`make_cp.py`), only each row's own case failed, and S64 held.
* The reviewer's fix check judged the events of all four S64 inputs with every one of the 64 self-plants. Only S64's plant was `CAUGHT`.
* The probe events of the real panics, judged again (`rejudge-p4.txt`), gave the panic line or FU5's line, and never a sibling's "did not finish". These cover sequential, parallel, paused, subtest and parallel-subtest panics.

**Final code, every run:**

| Run | Host | Result |
| :--- | :--- | :--- |
| local, Python 3.14 | this Mac, `run-heavy` | exit 0, `took 173.2 s`, `243 case runs`, `126 checks, 126 passed` |
| local, Python 3.12.15 | this Mac, `run-heavy` | exit 0, `took 174.8 s`, `243 case runs`, `126 checks, 126 passed` |
| `--full` | this Mac, `run-heavy` | exit 0, `took 1793.5 s`, `4032 case runs`, `126 checks, 126 passed` |
| `--full` | `--need linux --race`, the Linux machine | exit 0, `took 1001.8 s`, `4032 case runs`, `126 checks, 126 passed` |
| `--full` | `--need windows`, the Windows laptop | exit 0, `took 4908.3 s`, `3192 case runs`, `112 checks, 112 passed` |
| G-cp (S11's break) | this Mac | exit 1; among the cases only `FAIL case S11` |
| G-rows `--phase P1b` (the Mac `--full` output) | this Mac | exit 0, `120 rows in the tables, 120 in the map, 64 case rows up to P1b checked, 0 failed` |

**Cancelled runs.** The first `--full` runs of this pass were cancelled through `run-heavy --cancel` when the review found S9's plant failing S64. They were then rerun on the final code. The one `pl-st-*` directory the cancelled Mac run left was removed.

**Shards, re-measured** (J4's rule, `shards.py`):

| OS | Shards | Seconds per shard | `timeout-minutes` |
| :--- | :--- | :--- | :--- |
| Windows | 8 | 2,990 | 50 |
| macOS | 3 | 2,018 | 34 |
| Linux | 2 | 1,691 | 29 |

macOS moved from 2 shards to 3, because this Mac's runs were slower than in pass 3. P4 re-measures on its CI runners.

**Docs rows:**

* `docs/architecture.md`'s `plant.py` list now carries K2's rule, its guarantee for the failed test's own lines, and FU9's sibling gap.
* The `plant.py` docstrings say "A to K", and `real_panic` cites K5.

**Pass count:** P1b pass 4, FU8 only, finished.

### P1b state (2026-12-01): built, awaiting commit

The owner ruled, exact: "Commit P1b now; FU9 is P2a's first row (Recommended)". Option text: "Gate and commit what's proven; FU9 is fixed first thing next phase, with its reproducer as the red case. Stops the P1b loop."

**State:** P1b is **built, awaiting commit**. The coordinator gates it, and the owner commits with `git commit --no-edit`. This plan's frontmatter stays `in-progress`, because P2a to P4 remain.

**Passes:** four build passes. Each counts as one record failure, because a review found a case or rule the record had not decided.

| Pass | Built | Record failure, and what it added |
| :--- | :--- | :--- |
| 1 | the judgement, `tools/check_rows.py` (H), and S7 to S17, S15b, S16b to S16d, S17b, S22, S23, S25, S34, S54, S55 | the review's blocker: the reader dropped failures in two shapes. It also found three cases that had drifted from their rows. Amendment I followed. |
| 2 | I: S56 to S61, the cases restored to their rows, and six full-matrix collisions re-split (I6) | the review's critical finding: paused parallel tests counted as "did not finish". A `fatal error:` was not read. Two plant collisions followed (I7, I8). |
| 3 | J: the step 6 smoke, S62 (a printed `panic:` line), limits L1 to L3, CI shards (P4) | the review found S59's plant failing S62, and J2 claiming too much. FU8 was left open (J6). |
| 4 | K: FU8, with S62 merged into S64 and K2's last-`--- FAIL:` rule | the review found S9's plant failing S64, and the first-match `fail_at`. FU9 got a deterministic input (K5). |

**Final evidence:** pass 4's execution record.

* Local runs: 126/126 on Python 3.12 and on 3.14.
* `--full`: 126/126 on this Mac and on the Linux machine, and 112/112 on the Windows laptop.
* G-cp, G-rows (64 case rows) and the docs gates all passed.

**Follow-ups, not built:**

* **FU1:** `inside()` escapes are reported as "cannot read".
* **FU2 (L2):** a subtest's ancestors count as other tests.
* **FU3:** `want` is matched only on `file.go:N:` lines.
* **FU5:** a subtest's panic text is attributed to its parent.
* **FU6:** the `go test` kill when `TestMain` hangs after `m.Run`.
* **FU7 (L1):** a binary-ending panic with no `fail` event.

FU9 moved to P2a as row S65 (MADR L).

### P2a re-ground (2026-12-01, at `9b49120`): stopped on open decisions

P1b was committed as `9b49120`. P2a's rows were read one by one: S65, S26, S26b, S27, S27b, S27c, S27d, S28 and S29, with D3, D5 to D7, A3, A5 to A7 and L.

**Probe for S65** (`<scratch>/go-shared-plant/probe_fu9.py`, go1.27.4, this Mac, 3 runs each):

* **The FU9 reproducer.** The line `panic: a child process crashed` lands in `TestMisA` at position 15, after `--- FAIL: TestMisA` at 14. `TestMisA`'s `fail` event comes at once (16). No stack follows, and the line has no `[recovered` marker.
* **A real parallel panic.** `panic: … [recovered, repanicked]` comes at 15, after `--- FAIL:` at 14. Fifteen stack lines follow, starting `goroutine N [running]:` with `testing.tRunner` frames, before the `fail` event at 30.

**Open or vacuous cases. No code is written until they are ruled.**

1. **S65's rule.** L left it for P2a to decide. A real panic and FU9's line differ only in the panic's text: the `[recovered` marker, and a `goroutine N [running]:` stack in the same test's output. A child Go test binary that crashes, re-executed with its output passed through, prints both.
2. **Multi-row tags** (the coordinator's item). magic-cli-remote 0251's tests cover several rows each. No P2a row lets one failure name several rows, so such tests must stay untagged.
3. **S26b is vacuous as written.** The baseline (D5) runs each command before any plant. A missing executable fails the baseline first, as exit 2, so no plant reaches "`FAIL …: cannot run <name>: not found`". A plant cannot remove an executable, because it only edits text.
4. **A command plant whose `dir` does not exist** is not decided. S28 decides only a `packages` plant without `go.mod`. Without a decision, this case would raise a traceback, against D8.
5. **A `forbid` text already in the unplanted output** is not decided. A plant with such a text could never be caught, the same reasoning as S27b's `want`.

**Host assumptions of P2a's cases,** to be confirmed in the build:

* S26, S27, S27b, S27c: the fixture's command is `sys.executable` with an absolute path, never `python3`, which the Windows laptop does not have.
* S26b: `shutil.which` with `PATHEXT` on Windows, for a name that is absent on every host.
* S27d: S44's `kill_tree` ends the command's process tree on POSIX and on Windows. The command sleeps 30 s against a 2 s timeout.
* Command output is decoded as UTF-8 with `errors="replace"`, with `\r\n` normalised, so that `want` and `forbid` match the same way on Windows.
* S28, S29: a nested module, offline.
* S65: test2json gives a sibling's stderr line to the test whose output it last framed (probed, 3 of 3).

### P2a pass 1 begins (2026-12-01): the rulings, recorded

The owner's five rulings, exact, are in the MADR's Amendment M, along with the rows they decide: S65's rule, S66, and the amended S26b, S28 and S27b. P2a now holds 10 case rows. G-st's N for P2a is 64 + 10 = 74 cases on a host where every row runs.

**Steps:**

1. Fixtures:
   * `pyproj`, a Python `unittest` project run with the absolute path of `sys.executable`;
   * `nested`, a nested Go module;
   * `sibpanic`, S65's reproducer;
   * a `[R5,R6]` test in `tagged`;
   * S64's printed lines with the marker and a stack line (M1).
2. Cases for every P2a row, red first on `9b49120`.
3. Build:
   * the command runner (`shutil.which`, its own process group, merged output, a timeout that kills the process tree);
   * the command judgement (`forbid`, the timeout, the exit status, `want`);
   * `forbid` for `packages` plants;
   * the baselines of both runners with the `want` and `forbid` checks;
   * `dir` (not a directory, no `go.mod`, nested modules);
   * M1's panic rule;
   * S66's tags.
4. Self-plants for each row, caught alone.
5. Runs: `check_rows --phase P2a`, the local self-test on 3.12 and 3.14, `--full` once per host as one single run each (sharding is P4's), G-cp, the gates on a scratch clone, the docs rows, and one `code-reviewer` pass.

**Host assumptions** (the re-ground's list, unchanged):

* the absolute `sys.executable`;
* `PATHEXT` on Windows;
* `kill_tree` for S27d;
* UTF-8 output with `errors="replace"` and `\r\n` normalised;
* the nested module offline;
* S65's stderr framing.

Two more:

* S27d's command sleeps 30 s against a 2 s timeout;
* S65's sibling writes at 2 s against the own test's 200 ms.

### P2a pass 1 execution record (2026-12-01): built; stopped on the review's M1 finding

**Red first.** On `9b49120`, every P2a case failed except S29. S29's `dir` was built in P1a, and S29's self-plant shows that the case sees it. S64, with its new printed lines, passes on both codes (`<scratch>/go-shared-0004-p2a/red1.txt`).

**Runs on pass 1's code** (`<scratch>/go-shared-0004-p2a/pass1-plant.py`):

* local, Python 3.14 (this Mac, `run-heavy`): `146 checks, 145 passed`. S26's mutant did not load: its plant text dropped a parenthesis. That was fixed, and the mutant now loads and fails S26 alone.
* local, Python 3.12.15: exit 0, `took 248.2 s`, `278 case runs`, `146 checks, 146 passed`.
* `--full`, `--need linux --race`, the Linux machine: exit 0, `took 1826.2 s`, `5402 case runs`, `146 checks, 146 passed`.
* G-rows `--phase P2a`: exit 0, `122 rows in the tables, 122 in the map, 74 case rows up to P2a checked, 0 failed`.
* The `--full` runs on Windows and this Mac, and G-cp, were cancelled through `run-heavy --cancel` once the review stopped the pass. Pass 2 changes the code they would have measured.
* Three checks have no self-plant of their own: the `is_dir` refusal, the forbid check at the baseline, and the `packages` runner's forbid. Each, removed on a scratch copy (`<scratch>/go-shared-plant/p2a/unplanted_mutants.py`), fails its case: S28 (`not a directory: exit 2 … baseline fails`), S27b (`forbid, command: exit 1`) and S27c (`packages: exit 0`).

**The review** (`code-reviewer`, one pass): FIX REQUIRED. It found no blocker and no new false `CAUGHT`.

* **Important 1 (M1; needs a ruling).** M1's premise, that a real test panic always carries the marker and a stack, is false. Five real-panic shapes in S61's shape now judge `FAIL`; all were `CAUGHT` on `9b49120`:
  * a panic message with a newline (the marker is on the continuation line);
  * `runtime.Goexit()` (`panic: test executed panic(nil) or runtime.Goexit`, no marker);
  * `GOTRACEBACK=system` or `crash` (`goroutine N gp=… m=… [running]:`);
  * `runtime.LockOSThread` (`[running, locked to thread]:`);
  * `GOTRACEBACK=none` (no stack).

  L forbids this beyond L1 to L3.
* **Important 2 (docs, in-row):** `docs/architecture.md` states M1 backwards.
* **Important 3 (S27d, in-row):** the case does not show that the process tree is killed. It needs a grandchild, and pids checked as S44 does.
* **Important 4 (out of the rows; needs a ruling):** on Windows, `shutil.which` looks for a bare name in the tool's own working directory, the live tree, not in `dir`.
* **Minors:**
  * TAG_RE's list items are not checked as row ids, so `[1,2]` is now a tag (in-row: S66 says "each a row id");
  * the three unplanted checks above (shown);
  * S26's plant swap needs its PLAN record, and S26b's plant text in M2 needs correcting;
  * command baselines run one after another in one base tree, so later baselines see earlier outputs but the plants do not (out of the rows; needs a ruling);
  * the docstring's amendment range and exit-2 list, and an architecture.md sentence that does not parse.

**Plant swap, recorded (A10):** S26's plant is "the CAUGHT line taken from the first output line, not the line holding `want`". The row's "exit-status check removed" fails S27, not S26.

**Pass count:** P2a pass 1 of 3, stopped for the owner on Important 1, Important 4 and the baseline minor. The in-row fixes wait for pass 2.

### P2a deviation entry (2026-12-01): pass 2, the review's rulings

The owner's three rulings, exact, are in the MADR's Amendment N: the panic rule widened (N2, with L4), bare command names looked up in `dir` first (S67, amending A6), and each baseline run in its own clone (S68). Rows S67 (the `dir` lookup) and S68 (baselines in clones) are added, and S61 gains the four panic shapes as inputs, with one self-plant per N2 branch (N3, rewritten before any code: as rows of their own, S61's plant would fail them all). G-st's N for P2a becomes 64 + 12 = 76. The review's in-row findings are N4. Steps: fixtures `realpanic` (S61's inputs, modes `newline`, `goexit`, `system`, `locked`), `pyproj/run_tests` and `run_tests.cmd` (written at fixture time with this interpreter's path; `run_tests` executable on POSIX), `test_cold` in `pyproj`; cases S61's new inputs, S67 and S68 red first on pass 1's code; then N2, S67's lookup, S68's clones and N4; then local 3.12 and 3.14, `--full` on all three hosts, G-cp, G-rows, gates, docs rows and a delta review. Host assumptions added: S61's system and locked inputs rely on `debug.SetTraceback("system")` and `runtime.LockOSThread()` shaping the header as probed (N1); S67 relies on POSIX honouring the executable bit and Windows' `PATHEXT` holding `.CMD`; S68's command writes into its own `dir`.

### P2a pass 2 (2026-12-01): the Windows `--full` run reported hung, cancelled

**Cancellation.** The coordinator reported pass 2's Windows `--full` run (ticket `…-23e7`) as hung after 10,756 s, with the process nearly idle and no children. The ticket and the two queued probe tickets (`…-7984`, `…-4462`) were cancelled through `run-on-host` (`run-heavy --cancel`, exit 0 each). The self-test process outlived its cancelled ticket and was ended with `taskkill /T /F`. The laptop's queue then held only other streams' tickets. The self-test's leftover temp directories on the laptop were removed with `<scratch>/go-shared-plant/p2a/clean_laptop_tmp.py`:

* every `pl-st-*` directory;
* every `pl-*` directory that holds the fixture module;
* the emptied work directories that timed-out `setup` cases left holding `setup.log`.

**Diagnosis: it was not hung; it was slow.** The run's scratch directory numbers each case's directories in order (`Context.scratch`). It grew steadily from 12:53 until the kill:

* about 760 new entries every ten minutes;
* 13,832 entries in all;
* the last ones written at 15:53:52.

The streamed output had reached the self-plants after S29 (S67 and S68 remained). So every case was ending; none was waiting without end.

**Cause of the length.** P2a's command cases add Python start-ups, S27d's 2 s timeout, S27d's 30 s under its own plant, S61's four new inputs and S68's clones to every mutant's pass. This Mac's `--full` went from 1,712 s (P1b) to 4,306 s (pass 2), 2.5 times as long. Scaling the Windows laptop's 4,908 s by that factor gives about 12,300 s, which matches the 10,756 s already spent at S67.

**Effect.** The single-job Windows `--full` now runs about three and a half hours, holding the laptop's queue for that time. J4's shards would split it, but they are P4's. This is a scheduling problem, not a defect in a row. No Windows `--full` runs until the owner decides.

### P2a deviation entry (2026-12-01): pass 3, the shards

The coordinator's correction, recorded: the "hung" call on pass 2's Windows `--full` run was wrong; it was slow, as the steady growth of its scratch directory showed, and the cancellation cost about 3 hours of runtime. The owner's ruling, exact, and the move of S63 and J4 from P4 to P2a are the MADR's Amendment O, with the shard counts recomputed: Windows 13, macOS 3, Linux 2. Steps: `--shard i/n` and `shard_plants` as J4 specifies; S63's case (the stub table, the real table's union and disjointness for n = 1 to 9, the refusals under S49's marker) and plant, red first; then local 3.12 and 3.14; `--full` as shards: Linux 2 and this Mac 3 through their queues, Windows 13 one at a time; the two one-off Windows probes; G-cp, G-rows over each host's shard outputs, the gates and a delta review of the shard code. G-st's N for P2a becomes 64 + 13 = 77.

### P2a pass 3 execution record (2026-12-01): built, every host green

**Code.**

* `--self-test --full --shard I/N`, with `shard_plants` and `parse_shard`, as J4 specifies.
* Case S63 checks a stub table, the real table's union and disjointness for n = 1 to 9, and four refusals under S49's marker. Its plant is `k % n == 0`.
* Red first: S63 raised `AttributeError` on pass 2's code. Its mutant fails S63 alone; S24, S45 and S49 hold.

**Runs, on the final code** (`<scratch>/go-shared-0004-p2a/pass3-plant.py`, byte-identical to `scripts/plant.py`):

| Run | Host | Result |
| :--- | :--- | :--- |
| local, Python 3.14 | this Mac | exit 0, `took 334.8 s`, `156 checks, 156 passed` |
| local, Python 3.12.15 | this Mac | exit 0, `took 327.3 s`, `156 checks, 156 passed` |
| `--full`, shards 1/2 and 2/2 | the Linux machine | 117 and 115 checks, all passed; 1,130.3 s and 1,054.6 s |
| `--full`, shards 1/3 to 3/3 | this Mac | 103, 103 and 102 checks, all passed; 1,485.7, 1,493.2 and 1,397.2 s |
| `--full`, shards 1/13 to 13/13, queued one at a time | the Windows laptop | every shard exit 0, 0 `FAIL` lines; 14,546.3 s and 5,880 case runs in all |
| G-rows `--phase P2a`, each host's shard outputs merged | all three | exit 0, `77 case rows up to P2a checked, 0 failed`; 81 self-plant lines on each host, each plant once |
| G-cp (S11's break) | this Mac | exit 1; among the cases only `FAIL case S11`. S66's plant shares S11's anchor, so it reports `anchor found 0 times` too. |

**The two one-off Windows probes** (a scratch copy each, `<scratch>/go-shared-plant/p2a/win_mutants.py`):

* **`taskkill` without `/T`:** `FAIL case S44: setup's child … survived the timeout` and `FAIL case S27d: … still alive [27196]`; S67 held. The Windows tree kill is seen to fail by both cases, as N6's note records.
* **Relative `PATH` entries searched again:** `FAIL case S67: from the tool's working directory: exit 2; … '.\run_here.CMD' is not recognized …`. S67's second input is red on Windows.

**Clean-up.** The surviving sleeper from the first probe was ended. The probes' temp directories on the laptop, and two old self-test leftovers on this Mac, were removed. The laptop's queue is empty.

**Review.** The delta review of the shard code returned PASS WITH NOTES. Its findings are fixed in the records:

* O2 counted cases as plants: 81 plants against 77 cases. The note under O2 recounts the CI counts as 14, 4 and 2. P2a's own runs, at 13 and 3, cover every plant once whatever `n` is.
* J4 carries dated notes: built in P2a, and argparse's own refusals print no shard line.
* `docs/architecture.md`'s `--self-test` sentence now says it takes only `--full`, `--budget` and `--shard`, and refuses a plants file.

**Gates** on a scratch clone (`gates3`): records, markdownlint (5 files), disclosure and redact, each exit 0, each plant caught.

**Docs rows:**

* `docs/architecture.md`: the shards, how they are assigned and refused, and the corrected `--self-test` sentence;
* the `plant.py` docstring: the usage line and `--full --shard`.

**Pass count:** P2a pass 3 of 3, finished.

## Amendment P — 2026-12-16: the claims checker first (approved)

*(2026-12-16: Amendment P approved by the owner, quoted exactly with its label: **"Accept; build P3a next (Recommended)"**. P3a builds next, before P2b, a fresh builder.)*

The MADR's Amendment P records the owner's ruling "Build the checker first" (2026-12-16) as row C22, and adds rows C23 to C40 and O6 to O8. This amendment changes P3a and where it runs. Whatever it
does not name stands. ~~**Status: proposed.**~~ **Status: approved, 2026-12-16.** Nothing here runs until the owner accepts MADR Amendment P and approves this amendment; the two open decisions were ruled on 2026-12-16 and no row is open. Records only: no script is written by it.

### Where P3a runs

DN4, ruled 2026-12-16, the owner's label exact: **"P3a next, before P2b (Recommended)"** (MADR row C40). The run order is P1a, P1b, P2a (done), then **P3a, P2b, P2c, P3b, P4**. Phase numbers do not change; only the order does, and P2b and P2c wait one phase. `race` and `host` plants stay hand-run on the Linux machine meanwhile, as gobble already runs them. P3a's T2 measurement on three hosts queues ahead of P2b's.

The MADR's H1 map lists its phase rows in that order (done in the same edit as the ruling), so `tools/check_rows.py --phase P3a` checks P1a, P1b, P2a and P3a and asks for none of P2b's cases, which are not built. P2b's own steps and gates are unchanged except that its G-rows run is `--phase P2b`, which now includes P3a's rows.

### P3a, amended by Amendment P

Rows:

* **Cases (30):** C1, C2, C3, C3b, C4, C9 to C14, C20, C21, and C23 to C39 (C35 by DN5; C36 to C38 the review's missing cases; C39 the retire rule).
  *(2026-12-16, MADR Amendment Q: **Cases (35)**, adding C41 to C45; see "P3a deviation entry (2026-12-16): pass 2" below.)*
* **Other rows:** T2, C22 and C40.

Steps. Amendment A's and B's P3a steps stand, with these changes:

* **Re-ground first** (a new step, before step 1). Each result goes to `<scratch>/go-shared-0004-p3a/`, with its exit code captured before anything reads it.
   1. Every `path:line` MADR Amendment P cites is re-read by a script at the phase's base: the line at its cited revision, then at the base, reported as held, moved or gone. That covers gobble-cli's
      0076 MADR and PLAN (cited at `3e16518`), the draft (`<scratch>/g0076/tools-draft/check_claims.py`), and this repository's files. A moved line is a dated note in the execution record. A gone
      line, or a draft whose SHA-256 no longer begins `b07819b0618769e9`, is a stop.
   2. 0076's evidence index is re-counted at gobble's HEAD with the same script: rows, Marks, Revision forms, anchor kinds and placeholders (MADR AP3: 356 rows; 249 `read`, 72 `fetched`, 35 `run`;
      seven placeholders). A changed count is a dated note. A Mark, Revision form, anchor kind or placeholder AP3 does not list is a stop, because no row decides it.
   3. `git cat-file -e HEAD:scripts/check_claims.py` exits 128.
* **Step 2's fixture** gains the inputs of C23 to C34: a revision the fixture does not hold, and a file absent at a held one; a moved and a deleted anchor; the five malformed rows of C25; the three
   refused Locations of C26; `argv.py` under a directory named `a b\c` (POSIX); `sleep.py`; a record holding a Latin-1 byte, and a file holding a `0xff` byte; a file with a form feed and a LINE
   SEPARATOR inside one line, and its CRLF copy; rows shaped as 0076's G29 and W1; a fetched copy in C34's layout. C35 to C39 add: a two-commit fixture repository with an anchor moved and one deleted in the second commit, for `--rev`; the five Locations of C36 (`a.txt`, `a.txt:`, `a.txt:0`, `a.txt:x`, `a.txt:9-3`); `emit.py`, which writes the bytes `ff 6f 6b 0a`; a directory path, a gitlink path and a working-tree directory (C38); a record with a retired table (C39).
* **Step 3** writes 30 cases and 30 self-plants, each self-plant with its declared neighbours (MADR Amendment C, section C2). `--self-test` exits 1 on each new case.
* **Step 4** also builds the revision probe (C23), the found-at search (C24), the row and cell checks (C25), the Location refusal (C26), the run path (C27 to C29), the missing-checkout line (C30), the
   decoding (C31), the line split (C32), the cell reading (C33) and the fetched layout (C34); and `--rev` for index rows (C35), the line-part check (C36), the lenient `run` decode (C37), the file-type check (C38) and the index table's exact-header detection (C39).
* **Step 6, the parity run,** is amended. Go-shared's checker and the draft may differ only where an Amendment P row decides an outcome other than the draft's: C24's suffix, C25's rows,
  C27's substitution, C31's exit 2 and C32's lines. Each such difference is named in the execution record; any other difference is a stop.
* **Step 6b (new; row C22).** Make a scratch clone of gobble-cli at its HEAD, outside every tree. Run MADR AP7's g10 command there, with every repository passed by `--repo`, since a scratch clone has
  no siblings, and every placeholder given.
  * Record the exit code, the first line and each `FAIL` line, each `FAIL` placed as moved or gone by C24's text.
  * Then C22's plant: in that clone, move G1's Location by one line and rename K38's anchor. The run must exit 1, and its `FAIL` lines must be the unplanted run's plus exactly two, G1 and K38.
  * gobble-cli's `git status --porcelain` is unchanged by both runs.
  * **Then g10b (C35, DN5), the same command with `--rev gobble-cli=HEAD`.** Record its exit code and each `FAIL` line, each placed as moved (`found at [M]`) or gone (`found nowhere` or `not at`). It is expected to exit 1 on the 2026-12-16 scan's moved and gone rows. Writing the refreshes and retirements into gobble's 0076 is gobble's phase, not this one's: this step only reports them, and C39's rule is what that phase follows. gobble-cli's tree is unchanged by this run too.
* **Step 7's docs** stand: the `check_claims.py` subsection in `docs/architecture.md` (now with AP7's invocation and C25's three Marks) and the `AGENTS.md` pre-add sentence.

Gates:

* G-st, with N = 30 cases + 30 self-plants, plus 1 when `--budget` is given. *(2026-12-16, Amendment Q: N = 35 + 35.)*
* G-cp (C13, as before).
* Step 6's parity run and step 6b's three runs (g10a, C22's planted run, g10b).
* G-rows, `--phase P3a` (new to P3a, since Amendment P adds rows to the phase map). C40's plant: a scratch copy of the MADR with H1's P2b row before P3a's, on which the same command exits 1 with `FAIL <row>: no case` for P2b's rows.
* G-rec, G-lint, G-disc, G-red and G-rev.
* T2's measurement on three hosts (B2), with `R_final = 42 × 43`: the whole tool's 42 cases (P3a's 30 and P3b's 12) each run clean and under 42 self-plants. P3a's own matrix is `30 × 31`; the MADR's Consequences compare that figure, T2 uses the first. *(2026-12-16, Amendment Q: `R_final = 47 × 48` = 2,256, the 47 cases being P3a's 35 and P3b's 12; P3a's own matrix `35 × 36`.)*

**Exit.** No blocker. Every row of the phase is tested: each case row's case and its own self-plant, C22 by step 6b and its plant, and C40 by G-rows and its plant. Every plant is caught, each failing its own case and holding its
declared neighbours. The gates are recorded with host and exit code. The docs rows are returned. The coordinator stages; the owner commits with `git commit --no-edit`.

### Rollout, amended

The consumer table's "gobble's claims checks: P3a" stands. Once P3a is committed and pushed, gobble's 0076 P7 runs g10 against that commit (C22). The text gobble's own records need is MADR AP9; this
repository writes nothing in gobble-cli.

### What this amendment does not do

It builds nothing and runs no gate. It does not touch P2b, P2c, P3b or P4, except to move them after P3a under DN4. It writes nothing to any consuming repository.

### P3a pass 1 execution record (2026-12-16)

**P3a's steps as amended, and its exit, quoted verbatim.**

Amendment A, "P3a — The claims checker's frame and the index format":

> Rows C1 to C4, C9 to C14, C20, C21 (12 rows).
>
> 1. Re-ground; confirm no `scripts/check_claims.py` here (`git cat-file -e HEAD:scripts/check_claims.py` exits 128).
> 2. Write the skeleton (MADR A9), the format detection, repository resolution, and the self-test frame with A10's rule. The fixture is a git repository holding a file at two commits, a fetched copy, and records in each format. The marker record is used only by C3's detection case in this phase.
> 3. Write the 12 cases and self-plants; `--self-test` exits 1 on each.
> 4. Build: detection (C3, C4); index rows at a revision, in the working tree, fetched and run (C9 to C12); malformed and duplicate rows (C13); reporting every failure (C14); the revision line (C20); the interpreter and `git` checks (C1, C21); unreadable records (C2).
> 5. G-cp: let a duplicate id pass. Expect `FAIL case C13`.
> 6. Parity, read-only: on a scratch clone of gobble-cli with its working tree laid over it, run go-shared's checker and the draft (`tools-draft/check_claims.py`) on `docs/decisions/0076-PLAN-minion-sub-agents-on-any-model-over-in-process-acp.md`. Use the same `--repo`, `--fetched` and `--placeholder` arguments, the other repositories' checkouts read-only. The two runs must give the same set of failing ids and the same exit code. A difference is a stop.
> 7. Docs: `docs/architecture.md` gains the tree line and the `check_claims.py` subsection; `AGENTS.md` gains "Before every commit that touches `scripts/check_claims.py`, run `python3 scripts/check_claims.py --self-test` (needs `git`; offline; 0004-MADR A9)."
>
> Gates: G-st (N = 12 + 12), G-cp, step 6's two runs, G-rec, G-lint (6), G-disc, G-red, G-rev.

Amendment B, "P3a, amended":

> * It adds C3b, with an SDK-shaped fixture: a marker, an "Evidence index" heading and a four-column table. Detection reads the header row (MADR B5).
> * It adds T2. The P1a measurement procedure runs here for `check_claims.py`, giving `B_claims = 2 × c_max × 25 × 26`.
> * Gates: G-st (N = 13 + 13), G-cp (C13), the parity run, G-rec, G-lint (6), G-disc, G-red, G-rev.

Amendment P, "P3a, amended by Amendment P" (its steps, gates and exit):

> Rows:
>
> * **Cases (30):** C1, C2, C3, C3b, C4, C9 to C14, C20, C21, and C23 to C39 (C35 by DN5; C36 to C38 the review's missing cases; C39 the retire rule).
> * **Other rows:** T2, C22 and C40.
>
> Steps. Amendment A's and B's P3a steps stand, with these changes:
>
> * **Re-ground first** (a new step, before step 1). Each result goes to `<scratch>/go-shared-0004-p3a/`, with its exit code captured before anything reads it.
>    1. Every `path:line` MADR Amendment P cites is re-read by a script at the phase's base: the line at its cited revision, then at the base, reported as held, moved or gone. That covers gobble-cli's
>       0076 MADR and PLAN (cited at `3e16518`), the draft (`<scratch>/g0076/tools-draft/check_claims.py`), and this repository's files. A moved line is a dated note in the execution record. A gone
>       line, or a draft whose SHA-256 no longer begins `b07819b0618769e9`, is a stop.
>    2. 0076's evidence index is re-counted at gobble's HEAD with the same script: rows, Marks, Revision forms, anchor kinds and placeholders (MADR AP3: 356 rows; 249 `read`, 72 `fetched`, 35 `run`;
>       seven placeholders). A changed count is a dated note. A Mark, Revision form, anchor kind or placeholder AP3 does not list is a stop, because no row decides it.
>    3. `git cat-file -e HEAD:scripts/check_claims.py` exits 128.
> * **Step 2's fixture** gains the inputs of C23 to C34: a revision the fixture does not hold, and a file absent at a held one; a moved and a deleted anchor; the five malformed rows of C25; the three
>    refused Locations of C26; `argv.py` under a directory named `a b\c` (POSIX); `sleep.py`; a record holding a Latin-1 byte, and a file holding a `0xff` byte; a file with a form feed and a LINE
>    SEPARATOR inside one line, and its CRLF copy; rows shaped as 0076's G29 and W1; a fetched copy in C34's layout. C35 to C39 add: a two-commit fixture repository with an anchor moved and one deleted in the second commit, for `--rev`; the five Locations of C36 (`a.txt`, `a.txt:`, `a.txt:0`, `a.txt:x`, `a.txt:9-3`); `emit.py`, which writes the bytes `ff 6f 6b 0a`; a directory path, a gitlink path and a working-tree directory (C38); a record with a retired table (C39).
> * **Step 3** writes 30 cases and 30 self-plants, each self-plant with its declared neighbours (MADR Amendment C, section C2). `--self-test` exits 1 on each new case.
> * **Step 4** also builds the revision probe (C23), the found-at search (C24), the row and cell checks (C25), the Location refusal (C26), the run path (C27 to C29), the missing-checkout line (C30), the
>    decoding (C31), the line split (C32), the cell reading (C33) and the fetched layout (C34); and `--rev` for index rows (C35), the line-part check (C36), the lenient `run` decode (C37), the file-type check (C38) and the index table's exact-header detection (C39).
> * **Step 6, the parity run,** is amended. Go-shared's checker and the draft may differ only where an Amendment P row decides an outcome other than the draft's: C24's suffix, C25's rows,
>   C27's substitution, C31's exit 2 and C32's lines. Each such difference is named in the execution record; any other difference is a stop.
> * **Step 6b (new; row C22).** Make a scratch clone of gobble-cli at its HEAD, outside every tree. Run MADR AP7's g10 command there, with every repository passed by `--repo`, since a scratch clone has
>   no siblings, and every placeholder given.
>   * Record the exit code, the first line and each `FAIL` line, each `FAIL` placed as moved or gone by C24's text.
>   * Then C22's plant: in that clone, move G1's Location by one line and rename K38's anchor. The run must exit 1, and its `FAIL` lines must be the unplanted run's plus exactly two, G1 and K38.
>   * gobble-cli's `git status --porcelain` is unchanged by both runs.
>   * **Then g10b (C35, DN5), the same command with `--rev gobble-cli=HEAD`.** Record its exit code and each `FAIL` line, each placed as moved (`found at [M]`) or gone (`found nowhere` or `not at`). It is expected to exit 1 on the 2026-12-16 scan's moved and gone rows. Writing the refreshes and retirements into gobble's 0076 is gobble's phase, not this one's: this step only reports them, and C39's rule is what that phase follows. gobble-cli's tree is unchanged by this run too.
> * **Step 7's docs** stand: the `check_claims.py` subsection in `docs/architecture.md` (now with AP7's invocation and C25's three Marks) and the `AGENTS.md` pre-add sentence.
>
> Gates:
>
> * G-st, with N = 30 cases + 30 self-plants, plus 1 when `--budget` is given.
> * G-cp (C13, as before).
> * Step 6's parity run and step 6b's three runs (g10a, C22's planted run, g10b).
> * G-rows, `--phase P3a` (new to P3a, since Amendment P adds rows to the phase map). C40's plant: a scratch copy of the MADR with H1's P2b row before P3a's, on which the same command exits 1 with `FAIL <row>: no case` for P2b's rows.
> * G-rec, G-lint, G-disc, G-red and G-rev.
> * T2's measurement on three hosts (B2), with `R_final = 42 × 43`: the whole tool's 42 cases (P3a's 30 and P3b's 12) each run clean and under 42 self-plants. P3a's own matrix is `30 × 31`; the MADR's Consequences compare that figure, T2 uses the first.
>
> **Exit.** No blocker. Every row of the phase is tested: each case row's case and its own self-plant, C22 by step 6b and its plant, and C40 by G-rows and its plant. Every plant is caught, each failing its own case and holding its
> declared neighbours. The gates are recorded with host and exit code. The docs rows are returned. The coordinator stages; the owner commits with `git commit --no-edit`.

**Approval.** The owner, 2026-12-16 (AskUserQuestion, relayed by the coordinator), exact: **"Accept; build P3a next (Recommended)"**: MADR Amendment P accepted, this plan's Amendment P approved, DN4 putting P3a before P2b. P3a only, pass 1, a fresh builder. Every output named below is under `<scratch>/gs-p3a/`, this session's scratch directory, each with its exit code captured before anything read it.

**Re-ground** (`reground.py`, at go-shared `6a3c188` and gobble-cli `ab46c97`; `reground.txt`, exit 0):

* Amendment P's 0076 cites, read at `3e16518` and found at gobble-cli `ab46c97`: none gone. Every line moved by gobble's later commits, for example PLAN `:187` (g10) to `:200`, `:129-131` ("Re-ground first") to `:142-144`, `:5790-5792` (the index heading) to `:6093-6095`, `:6197` (C22's plant row) to `:6500`, `:6198` to `:6501`, `:6533` to `:6840`, `:6177-6181` to `:6480-6484`, `:3129` to `:3149`, `:6980` to `:7299`, `:7070` to `:7390`, `:1184` to `:1198`, `:1229` to `:1243`, `:1906-1907` to `:1920-1921`, `:5556-5558` to `:5833-5835`; MADR `:1850` (R288) to `:1861`.
* Four cites are the same table rows with a dated note added in place by gobble's MADR Amendment 42 (2026-12-16): PLAN `:1224`, `:1225` and `:1226` (R96, the "(tool)" row, R288) at `:1238-1240`, and `:5381` (R288's row-map line) at `:5645`. An exact-text match first reported them gone; the script was widened to accept a row whose old text is its prefix, or equals it once a `*(2026-12-…)*` note is removed, and then reported them held. No cited line is gone.
* The draft at `<old-scratch>/g0076/tools-draft/check_claims.py` still hashes to `b07819b0618769e9…`, so its cites (`:84-95`, `:117`, `:130-135`, `:139`, `:151-153`, `:158`, `:232-235`) hold.
* 0076's index at gobble-cli `ab46c97`: one table (line 6095), 356 rows, none malformed, no duplicate id; ids G 173, K 39, W 64, E 35, D 20, M 11, V 8, L 6; Marks `read` 249, `fetched` 72, `run` 35; Revisions ``<name> `<rev>` `` 246 (gobble-cli `c447458` 170, acp-go-sdk2 `v1.38.0` 39, dotfiles `a50536d` 20, magic-cli-remote `5ace3995` 11, go-llmprovider-sdk `v1.35.0` 6), `gobble-cli working tree` 3, fetched 72, run notes 35; run anchors text 25, `exit=N` 6, `(empty)` 2, `^prefix` 2; commands `git` 30, `python3 -I` 5; placeholders `<gobble>` 15, `<scratch>` 5, `<dotfiles>` 3, `<acp-go-sdk2>` 2, `<go-llmprovider-sdk>` 2, `<gomodcache>` 2, `<magic-cli-remote>` 1. Every count is AP3's; no Mark, Revision form, anchor kind or placeholder AP3 does not list.
* `git cat-file -e HEAD:scripts/check_claims.py` exited 128 (`catfile.txt`).

**What P3a built.** `scripts/check_claims.py` (new, standard library, floor 3.12), and its `--self-test`:

* The frame (A9): the command line (`RECORD...`, `--format`, `--repo`, `--rev`, `--search`, `--fetched`, `--placeholder`, `--heading`, `--self-test`, `--full`, `--budget`); the interpreter check (C1); the revision line (C20); a record that is not a file, cannot be read or is not UTF-8, exit 2 (C2, C31); format detection by the tables, a record holding both exit 2 without `--format` (C3, C3b); `FAIL <record>: no evidence rows` (C4); every failing row reported and the check going on (C14); repositories in B6's order (`--repo`, `self`, the record's top-level's parent and grandparent, or `--search`), `no checkout of <name> (pass --repo <name>=DIR)` (C30).
* The index format: only tables under the exact six-column header (B5, C39); malformed rows, a wrong cell count, a duplicate id and a row split off by a blank line (C13, C25); Locations refused when absolute, holding `..` or `\`, or with a missing, zero, non-numeric or reversed line part (C26, C36); `read` rows at a revision, with `--rev NAME=REV` applying to them (C9, C35), a commit probe, `git ls-tree` for the path's type and `git cat-file blob` (C23, C38), and in a working tree (C10); the found-at search (C24); `fetched` rows, their digest and their `<slug>/<slug>.md` layout (C11, C34); `run` rows split first, then substituted per argument, a placeholder left a `FAIL`, `git` and `python3` only, a 120 s limit with the process tree killed, output decoded leniently (C12, C27, C28, C29, C37); files decoded with replacement and split on `\n` only (C31, C32); the draft's cell reading (C33).
* The marker format's passing path, which C3 and C3b need ("its rows checked; exit 0"): the marker line, the SDK's row shape and the text on line N at the marker's revision. Its failure lines exist but have no case until P3b (C5 to C8).
* Not built, as P3b's: `--changed`, `--json`, `--fixes`, `--plants`, and the evidence-index guide.

**Red first.** The cases and the 30 `SELF_PLANTS` entries were written first, against a skeleton whose checker did nothing (`red1.txt`): exit 1, `60 checks, 2 passed, 58 failed`. 29 of the 30 cases failed; every self-plant but C21's failed `anchor found 0 times`. C21's case held on the skeleton because the code it tests, the self-test's `git` check, is the self-test frame itself; its plant was seen to fail it there: `ok self-plant C21: case C21 reports it (exit 3; want 2 and the PATH line …)`.

**Green, and the full matrix** (this Mac, Python 3.14.10):

* `build1.txt`, the first build, local mode: every case `ok`; exit 1 on one line, `FAIL self-plant C24: also fails C35`.
* `full1.txt`, `--self-test --full`: exit 1, `FAIL self-plant C14: also fails C29, C35; undeclared neighbour(s) C29, C35` and `FAIL self-plant C24: also fails C35`. Both plants were swapped (the deviation entry below).
* `full2.txt`, `--self-test --full` after the swaps: exit 0, `took 197.6 s`, `930 case runs`, `60 checks, 60 passed, 0 failed`: 30 cases, each run clean and under each of the 30 self-plants (30 × 31).

**Each self-plant's verdict** (`full2.txt`; every plant ran against all 30 cases; temporary paths shown as `<tmp>`):

* `ok self-plant C1: case C1 reports it (check_python gave None and None); 29 other case(s) hold`
* `ok self-plant C2: case C2 reports it (no-such-record.md: exit 2; want 2 and '<record>: not a file' on stderr); 29 other case(s) hold`
* `ok self-plant C3: case C3 reports it (no --format: exit 0; want 2 naming both formats); 29 other case(s) hold`
* `ok self-plant C3b: case C3b reports it (exit 2; want 0 and 2 of 2 pass, read as the marker format); 29 other case(s) hold`
* `ok self-plant C4: case C4 reports it (exit 0; want 1 and no evidence rows); 29 other case(s) hold`
* `ok self-plant C9: case C9 reports it (exit None; want 1 with one FAIL line per record holding ['anchor not on a.txt:1 at self 91c33a4774c4a81b7590c8cfe5de41dc4de2ebc6', 'line 9 past the en…); 29 other case(s) hold`
* `ok self-plant C10: case C10 reports it (the working tree's line: exit 1; want 0); 29 other case(s) hold`
* `ok self-plant C11: case C11 reports it (exit 1; want 1 with one FAIL line per record holding ['sha256', 'no fetched copy of https://example.com/gone.md']); 29 other case(s) hold`
* `ok self-plant C12: case C12 reports it (exit 0; want 1, X6 alone failing as not allowed, 5 of 6 pass); 29 other case(s) hold`
* `ok self-plant C13: case C13 reports it (exit 1; want 1 with one FAIL line per record holding ['malformed row: 5 cells, want 6', 'duplicate id']); 29 other case(s) hold`
* `ok self-plant C14: case C14 reports it (exit 1; want 1, T1 and T2 failing, 1 of 3 pass); 29 other case(s) hold`
* `ok self-plant C20: case C20 reports it (first lines [(2, ''), (2, '')], want [(2, 'check_claims.py: go-shared unversioned'), (2, 'check_claims.py: go-shared 5d0436e')]); 29 other case(s) hold`
* `ok self-plant C21: case C21 reports it (exit 3; want 2 and the PATH line); 29 other case(s) hold`
* `ok self-plant C23: case C23 reports it (exit 1; want 1 with one FAIL line per record holding ['absent.txt not at self 91c33a4774c4a81b7590c8cfe5de41dc4de2ebc6', 'revision 0123456789abcdef012…); 29 other case(s) hold`
* `ok self-plant C24: case C24 reports it (exit 1; want 1 with one FAIL line per record holding ['; found at [3]', '; found nowhere in a.txt', '; found at [1, 3]']); 29 other case(s) hold`
* `ok self-plant C25: case C25 reports it (exit 1; want 1 with one FAIL line per record holding ['(no id) (line 7): malformed row: the Id cell is empty', 'malformed row: the Location cell is em…); 29 other case(s) hold`
* `ok self-plant C26: case C26 reports it (exit 1; want 1 with one FAIL line per record holding ['malformed location '/a.txt:1': the path is absolute', 'malformed location 'C:/a.txt:1': the pat…); 29 other case(s) hold`
* `ok self-plant C27: case C27 reports it (exit 1, argv ['<tmp>/0134-c27/a', 'bc']; want 0 and ['<tmp>/0134-c27/a b\\c']); 29 other case(s) hold`
* `ok self-plant C28: case C28 reports it (exit 1; want 1 with one FAIL line per record holding ['placeholder <nobody> not given (--placeholder <nobody>=PATH)']); 29 other case(s) hold`
* `ok self-plant C29: case C29 reports it (exit 0; want 1, S1 timed out, 1 of 2 pass); 29 other case(s) hold`
* `ok self-plant C30: case C30 reports it (exit 0; want 1 with one FAIL line per record holding ['no checkout of no-such-repo-c30 (pass --repo no-such-repo-c30=DIR)']); 29 other case(s) hold`
* `ok self-plant C31: case C31 reports it (a Latin-1 record: exit 1; want 2 and 'check_claims.py: <tmp>/fix/records/c31-latin1.md: not UTF-8 at byte 10'); 29 other case(s) hold`
* `ok self-plant C32: case C32 reports it (exit 1; want 0, 2 of 2 pass); 29 other case(s) hold`
* `ok self-plant C33: case C33 reports it (exit 1; want 0, 3 of 3 pass); 29 other case(s) hold`
* `ok self-plant C34: case C34 reports it (exit 1; want 0, 1 of 1 pass); 29 other case(s) hold`
* `ok self-plant C35: case C35 reports it (exit 0; want 1 with one FAIL line per record holding ['R1 (line 7): anchor not on r.txt:2 at self HEAD; found at [3]', 'R2 (line 7): anchor not on r.t…); 29 other case(s) hold`
* `ok self-plant C36: case C36 reports it (exit None; want 1 with one FAIL line per record holding ['malformed location 'a.txt': no line part', 'malformed location 'a.txt:': no line number', 'm…); 29 other case(s) hold`
* `ok self-plant C37: case C37 reports it (exit None; want 0, 1 of 1 pass); 29 other case(s) hold`
* `ok self-plant C38: case C38 reports it (exit 1; want 1 with one FAIL line per record holding ['dir is not a file at self 91c33a4774c4a81b7590c8cfe5de41dc4de2ebc6', 'sub is not a file at self…); 29 other case(s) hold`
* `ok self-plant C39: case C39 reports it (the row retired: exit 1; want 0); 29 other case(s) hold`

**Gates.**

| Gate | Command | Host | Result |
| :--- | :--- | :--- | :--- |
| G-st | `python3 scripts/check_claims.py --self-test` | this Mac, Python 3.14.10 | exit 0, `took 48.8 s`, `112 case runs`, `60 checks, 60 passed, 0 failed` (`gst-314.txt`) |
| G-st | `python3.12 scripts/check_claims.py --self-test` | this Mac, Homebrew Python 3.12.15 | exit 0, `took 48.7 s`, `112 case runs`, `60 checks, 60 passed, 0 failed` (`gst-312.txt`) |
| G-st with `--budget` | `python3 scripts/check_claims.py --self-test --budget 2193` | this Mac | exit 0, `took 48.6 s`, `61 checks, 61 passed, 0 failed` (the budget is one more check; `gst-budget.txt`) |
| G-cp (C13) | `plant.py --repo <scratch clone of go-shared with the phase's files> gcp-plants.json`: one `command` plant, `if problem is None and ident in seen:` made `if False:` in `scripts/check_claims.py`, `command` `python3 scripts/check_claims.py --self-test`, `want` `FAIL case C13` | this Mac, scratch | exit 0, `CAUGHT duplicate-id-passes [C13]: FAIL case C13: exit 1; want 1 with one FAIL line per record holding ['malformed row: 5 cells, want 6', 'duplicate id']; …`, `plants: 1 run, 1 caught, 0 not caught`; plant.py's unplanted baseline of the same command passed first; the clone's status unchanged (`gcp.txt`) |
| G-rows | `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md --phase P3a --output <plant.py's P2a pass 3 local output> --output full2.txt` | this Mac | exit 0, `check_rows: 146 rows in the tables, 146 in the map, 107 case rows up to P3a checked, 0 failed` (`grows.txt`). `plant.py` is byte-identical to P2a pass 3's final copy (SHA-256 `f7502a9d…` both), so that run's output stands for its 77 rows |
| G-rows' plant | the same command on a scratch copy of the MADR with a row `C99` added to B7's table | this Mac, scratch | exit 1, one line, `FAIL C99: in a table, not in the phase map` (`grows-own-plant.txt`) |
| C40's plant | the same command on a scratch copy of the MADR with H1's P2b row before P3a's | this Mac, scratch | exit 1, `FAIL <row>: no case` and `no self-plant` for each of P2b's eight case rows (S6b, S19c, S30, S31, S31b, S32, S32b, S32c), `115 case rows up to P3a checked, 16 failed` (`grows-c40-plant.txt`) |
| G-rec | `python3 scripts/check_records.py --check-all` | this Mac | exit 0, no output (`gates/gate-rec.txt`); its plant, a broken relative link appended to a scratch clone's `docs/README.md`: exit 1, `broken relative link: docs/README.md:38: no-such-file.md` |
| G-lint | `npx --yes markdownlint-cli2@0.23.2` | this Mac | exit 0, `Linting: 5 files`, `0 issues` (5, not Amendment A's 6: the plants guide is P2c's, which now runs after P3a); its plant, a 213-character line with spaces past column 200 in a scratch clone's `docs/architecture.md`: exit 1, `MD013/line-length Line length [Expected: 200; Actual: 213]`. A first plant of 210 `x` characters passed, because MD013 allows a long line with no space past the limit; the plant was given spaces |
| G-disc | `python3 scripts/check_disclosure.py --repo <scratch clone with the phase's files, the new one intent-to-add>` | this Mac, scratch | exit 0, `disclosure: 29 files scanned, 0 finding(s), 0 unreadable`; its plant, a home path appended to the clone's `scripts/check_claims.py`: exit 1, `scripts/check_claims.py:1412: macOS home path` |
| G-red | `python3 ~/.global-git-hooks/github-disclosure.py redact`, no `--apply`, in that clone | this Mac, scratch | `redact: would edit 0 file(s)`; its plant, this host's own home path in the copy (the deny list names the local account, so a made-up account first gave 0): `would edit 1 file(s)` |
| G-rev | `code-reviewer` on the diff | — | not run by the builder: the coordinator's step |

**T2, `B_claims`** (B2's procedure, Amendment C's `--full`; `measure.py`, `t2/`): `check_claims.py --self-test --full`, three runs on each host, one host's runs at a time; every run exit 0 with `60 checks, 60 passed, 0 failed` and `930 case runs`.

| Host | Runs (`took`) | `R` | slowest `c = W / R` |
| :--- | :--- | :--- | :--- |
| this Mac (Python 3.14.10, local) | 194.2, 194.4, 194.3 s | 930 | 0.209032 s |
| the Linux machine (`run-on-host --need linux --no-wsl`; landed on the Linux machine, not WSL) | 123.6, 125.7, 125.1 s | 930 | 0.135161 s |
| the Windows laptop (`run-on-host --need windows`, `python`) | 564.6, 564.0, 564.2 s | 930 | 0.607097 s |

`c_max` is the Windows laptop's, 564.6 s / 930 = 0.607097 s. `B_claims = 2 × c_max × 42 × 43 = 2 × 0.607097 × 1,806 = 2,192.8 s`, taken as **2,193 s** (T2's budget; P4's CI step limit would be `ceil(2,193 / 60) = 37` minutes). Every run on every host was green, so the 30 cases and plants hold on Windows too (C27's Windows input, C29's `taskkill`, C21's empty `PATH`). T2's plant: `--self-test --budget 0.01`, exit 1, `FAIL self-test: took 48.9 s, budget 0.01 s`, `61 checks, 60 passed, 1 failed` (`t2-plant.txt`).

**Step 6, the parity run, and step 6b, g10** (`run_g10.py`, `g10/`). A scratch `git clone --shared` of gobble-cli at `ab46c97`, outside every tree; gobble-cli's working tree was clean but for one modified file of another stream's, so the clone is its working tree. Every repository passed by `--repo` (gobble-cli `.`, and the live checkouts of dotfiles, acp-go-sdk2, go-llmprovider-sdk and magic-cli-remote, read-only) and every placeholder given: `<gobble>=.`, each repository's checkout, `<gomodcache>` the Go module cache, `<scratch>` and `--fetched` the directories of the earlier session that wrote 0076's evidence (`<old-scratch>/minionplan` for the O8 helpers, `<old-scratch>/minionplan-fetch` for the 21 fetched pages, AP3's layout). Those inputs exist on this Mac and were read in place, unchanged; none was written for this run. The tool's first line in every run was `check_claims.py: go-shared 6a3c188-dirty`: this phase is not committed yet, so C22's "no `dirty`" applies to gobble's P7 run against P3a's commit, not to this one.

* **g10a** (AP7's command): exit 1, `347 of 356 pass`, nine `FAIL` lines. Seven are `run` rows whose output drifted at the other repositories' current heads, each the anchor against the output: E1 (`'v1.38.0-2-gf263ee7' not in the output ('v1.38.0-5-g629b869')`), E3 (`'v1.35.1' … ('v1.35.2-8-g3f75581')`), E4 (`'v1.35.1' … ('v1.35.2')`), E11 (`exit 0, output 'acpext/v0.7.0'; want none`), E13 (`'5ace3995' … ('9e26d284')`), E17 (`'a50536d' … ('520473c')`), E35 (`'3817 bytes, OK' not in the output`; the output names a file of `<dotfiles>` at 3978 bytes). Two are working-tree rows, each a moved line by C24's text: G172 `anchor not on docs/architecture.md:203 in gobble-cli's working tree; found at [217]`, G173 `anchor not on README.md:458 in gobble-cli's working tree; found at [493]`. No gone anchor. Every `read` row pinned at a revision and every `fetched` row passed, and so did the five O8 rows with the earlier session's helpers.
* **Parity** (step 6, the draft on the same clone with the same `--repo`, `--fetched` and `--placeholder` arguments): exit 1, the same nine failing ids, `claims: 356 checked, 347 passed, 9 failed`. Same set, same exit code. The texts differ only where Amendment P decides: G172's and G173's lines carry C24's suffix where the draft prints `line N is '…'`.
* **C22's plant**: in the clone's copy of the PLAN, G1's Location `acpserver/agent.go:763` made `:764` and K38's anchor `Error *Error` made `Failure *Error`. Exit 1, `345 of 356 pass`; the failing ids are the unplanted run's nine plus exactly G1 and K38 (planted minus unplanted `['G1', 'K38']`, unplanted minus planted `[]`): `G1 (line 6097): anchor not on acpserver/agent.go:764 at gobble-cli c447458; found at [763]` (moved) and `K38 (line 6304): anchor not on types_gen.go:17710 at acp-go-sdk2 v1.38.0; found nowhere in types_gen.go` (gone). The clone's PLAN was restored with `git checkout` in the clone.
* **g10b** (`--rev gobble-cli=HEAD` added): exit 1, `259 of 356 pass`, 97 `FAIL` lines: the same seven `run` rows; 76 moved, `found at [M]` (74 gobble-cli rows read at `HEAD`, and G172 and G173); 14 gone, `found nowhere in <path>`: G3, G5, G6, G21, G25, G29, G30 (`acpserver/agent.go`), G36 (`acpserver/prompt.go`), G39 (`acpserver/commands.go`), G44 (`acpserver/rules.go`), G102, G103, G119 (`go.mod`) and G124 (`docs/architecture.md`); none `not at`. Refreshing the 76 and retiring the 14 by C39's rule is gobble's 0076 phase, not this one's.
* **AP7's by-design run, without `--fetched`, `<scratch>` and `<gomodcache>`** (`g10a-no-inputs.txt`, added to show how missing inputs read): exit 1, `270 of 356 pass`: the nine above, the 72 fetched rows (V1 to V8, W1 to W64) as `a fetched row needs --fetched DIR` (C11), and the five O8 rows (E14, E21, E22, E26, E28) as `placeholder <scratch> not given (--placeholder <scratch>=PATH)` (C28).
* gobble-cli's `git status --porcelain` was the same before and after every run (one modified 0087 PLAN of another stream's, untouched).

**Docs rows:**

* `docs/architecture.md:26` — fixed: the tree line `scripts/check_claims.py`.
* `docs/architecture.md:194` (to `:245`), the new `scripts/check_claims.py` subsection — fixed: AP7's invocation, `--rev`, both formats, C25's three Marks, the rows a malformed row covers, repository resolution and B6's stale-sibling warning, the output and exits, `--self-test`, and the P3b modes named as not yet built.
* `AGENTS.md:114` — fixed: "Before every commit that touches `scripts/check_claims.py`, run `python3 scripts/check_claims.py --self-test` (needs `git`; offline; 0004-MADR A9)."
* `docs/README.md:25` — fixed: the 0004 PLAN row's status names P3a pass 1 built.
* `README.md` and `docs/README.md` "I want to…": "check a record's evidence index" — open: P3b's row (Amendment A's Docs rows), with its guide.
* docs: searched `README.md`, `AGENTS.md`, `docs/README.md`, `docs/architecture.md`.

### P3a deviation entries (2026-12-16), pass 1

* **Two self-plants swapped under MADR A10.** The full matrix (`full1.txt`) showed two rows' plants, as their Plant cells name them, failing a second case:
  * C14's "the loop stops at the first failure" also failed C29 (its outcome "the next row is checked" is the same property) and C35. It became "only a record's first failing row is printed": the `FAIL` line under `if failed == 1:`. C14's two false rows then give one line, and C29's and C35's cases hold.
  * C24's "the search removed, so every miss reads found nowhere" also failed C35, whose outcome holds C24's `found at [3]`. It became "only the first line holding the anchor is listed" (`[:1]`), and C24's case gained a third input, `a.txt:2` with the anchor `line`, whose outcome is `found at [1, 3]`; the row's outcome names every such line.
  * After the swaps `full2.txt` passed with every plant failing its own case alone. A10 records a swap here; the MADR's Plant cells for C14 and C24 are not edited, and the script's `SELF_PLANTS` comment names both.
* **How the cases are laid out, so that one plant fails one case.** Each case whose row names several failing inputs runs them as several records in one command, each record holding one failing row (C9, C11, C13, C23, C24, C25, C26, C36, C38), so C14's plant is not met by them. C35's rows are in two records of the same two-commit repository, checked in one command: the moved row with the unmoved row, the run row and the fetched row; the gone row with a second unmoved row. C39's row "back in the index" is pinned at `HEAD`, so it fails at its own revision and C35's plant (`--rev` ignored) does not hide it. C29's and C37's commands name their helpers relative to the record's top-level, not by placeholder, so C27's plant (substitution before the split) does not break them on Windows. C11's and C35's fetched pages have one-segment URLs, so C34's plant (`/` kept in the slug) does not reach them; C34's own page is W1's URL.
* **C9's text read through C35's.** C9 (A12) says `FAIL …: anchor not on line …`; C35 (Amendment P) fixes the line as `anchor not on <path>:<range> at <name> REV; found at [M, …]`. The tool prints C35's form for every miss at a revision, and `anchor not on <path>:<range> in <name>'s working tree` or `<URL>:<N> in its fetched copy` for the other two kinds, each with C24's suffix. The record may want C9's cell to say so; it is not edited here.
* **The brief's premise on g10's inputs.** The brief said the 72 fetched pages and the five O8 helpers did not exist yet. Both are on this Mac in the earlier session's scratch directory that AP3 names, so step 6b ran with them, read-only; the run without them is reported beside it, as AP7 says it fails.

**Pass count:** P3a pass 1 of at most 2. Built; awaiting the coordinator's code review (G-rev), staging, and the owner's commit.

### P3a deviation entry (2026-12-16): pass 2, the code review's finding pulled in

**Found.** The coordinator's code review of pass 1 (G-rev) found reads that can leave their roots, which no row covers: a working-tree row follows a symlink outside the repository; a
fetched page's URL path `..` reads outside `--fetched`; a repository name `..` resolves to the search directory's parent. Also, git calls have no timeout, and `--placeholder` does not
check its `<name>` form. A minor doc error (`docs/architecture.md`'s `(empty)` and `^text`) and an open note on C9's text came with it. The review's evidence is MADR AQ1.

**The ruling.** The owner, 2026-12-16 (AskUserQuestion, relayed by the coordinator), the label exact: **"Pull in: P3a pass 2 (Recommended)"**. The option's text, exact: "A dated 0004
amendment adds rows for all three (paths kept inside their root after resolving, repo names `.`/`..` refused, git-call timeouts, placeholder form), each with a case and plant; a fresh
builder does pass 2 with the reviewer's doc fix; then a delta review."

**What changes.** MADR Amendment Q adds rows C41 to C45 to P3a, each a case with its own self-plant. P3a's cases become 35 (G-st N = 35 + 35), H1 maps 151 rows, and T2's
`R_final` becomes `47 × 48`, so `B_claims` is re-measured on the three hosts (B2). P3a's steps, gates and exit are otherwise unchanged; pass 2 adds no file to the phase: it changes
`scripts/check_claims.py`, `docs/architecture.md`, `docs/README.md` and the two records. This is P3a's last pass: a third is a deviation.

### P3a pass 2 execution record (2026-12-16)

**P3a's steps, gates and exit as they stand, quoted verbatim.** Amendment A's and B's are quoted in the pass 1 record above and are unchanged. Amendment P, "P3a, amended by Amendment P", with its dated notes of Amendment Q:

> Rows:
>
> * **Cases (30):** C1, C2, C3, C3b, C4, C9 to C14, C20, C21, and C23 to C39 (C35 by DN5; C36 to C38 the review's missing cases; C39 the retire rule).
>   *(2026-12-16, MADR Amendment Q: **Cases (35)**, adding C41 to C45; see "P3a deviation entry (2026-12-16): pass 2" below.)*
> * **Other rows:** T2, C22 and C40.
>
> Steps. Amendment A's and B's P3a steps stand, with these changes:
>
> * **Re-ground first** (a new step, before step 1). Each result goes to `<scratch>/go-shared-0004-p3a/`, with its exit code captured before anything reads it.
>    1. Every `path:line` MADR Amendment P cites is re-read by a script at the phase's base: the line at its cited revision, then at the base, reported as held, moved or gone. That covers gobble-cli's
>       0076 MADR and PLAN (cited at `3e16518`), the draft (`<scratch>/g0076/tools-draft/check_claims.py`), and this repository's files. A moved line is a dated note in the execution record. A gone
>       line, or a draft whose SHA-256 no longer begins `b07819b0618769e9`, is a stop.
>    2. 0076's evidence index is re-counted at gobble's HEAD with the same script: rows, Marks, Revision forms, anchor kinds and placeholders (MADR AP3: 356 rows; 249 `read`, 72 `fetched`, 35 `run`;
>       seven placeholders). A changed count is a dated note. A Mark, Revision form, anchor kind or placeholder AP3 does not list is a stop, because no row decides it.
>    3. `git cat-file -e HEAD:scripts/check_claims.py` exits 128.
> * **Step 2's fixture** gains the inputs of C23 to C34: a revision the fixture does not hold, and a file absent at a held one; a moved and a deleted anchor; the five malformed rows of C25; the three
>    refused Locations of C26; `argv.py` under a directory named `a b\c` (POSIX); `sleep.py`; a record holding a Latin-1 byte, and a file holding a `0xff` byte; a file with a form feed and a LINE
>    SEPARATOR inside one line, and its CRLF copy; rows shaped as 0076's G29 and W1; a fetched copy in C34's layout. C35 to C39 add: a two-commit fixture repository with an anchor moved and one deleted in the second commit, for `--rev`; the five Locations of C36 (`a.txt`, `a.txt:`, `a.txt:0`, `a.txt:x`, `a.txt:9-3`); `emit.py`, which writes the bytes `ff 6f 6b 0a`; a directory path, a gitlink path and a working-tree directory (C38); a record with a retired table (C39).
> * **Step 3** writes 30 cases and 30 self-plants, each self-plant with its declared neighbours (MADR Amendment C, section C2). `--self-test` exits 1 on each new case.
> * **Step 4** also builds the revision probe (C23), the found-at search (C24), the row and cell checks (C25), the Location refusal (C26), the run path (C27 to C29), the missing-checkout line (C30), the
>    decoding (C31), the line split (C32), the cell reading (C33) and the fetched layout (C34); and `--rev` for index rows (C35), the line-part check (C36), the lenient `run` decode (C37), the file-type check (C38) and the index table's exact-header detection (C39).
> * **Step 6, the parity run,** is amended. Go-shared's checker and the draft may differ only where an Amendment P row decides an outcome other than the draft's: C24's suffix, C25's rows,
>   C27's substitution, C31's exit 2 and C32's lines. Each such difference is named in the execution record; any other difference is a stop.
> * **Step 6b (new; row C22).** Make a scratch clone of gobble-cli at its HEAD, outside every tree. Run MADR AP7's g10 command there, with every repository passed by `--repo`, since a scratch clone has
>   no siblings, and every placeholder given.
>   * Record the exit code, the first line and each `FAIL` line, each `FAIL` placed as moved or gone by C24's text.
>   * Then C22's plant: in that clone, move G1's Location by one line and rename K38's anchor. The run must exit 1, and its `FAIL` lines must be the unplanted run's plus exactly two, G1 and K38.
>   * gobble-cli's `git status --porcelain` is unchanged by both runs.
>   * **Then g10b (C35, DN5), the same command with `--rev gobble-cli=HEAD`.** Record its exit code and each `FAIL` line, each placed as moved (`found at [M]`) or gone (`found nowhere` or `not at`). It is expected to exit 1 on the 2026-12-16 scan's moved and gone rows. Writing the refreshes and retirements into gobble's 0076 is gobble's phase, not this one's: this step only reports them, and C39's rule is what that phase follows. gobble-cli's tree is unchanged by this run too.
> * **Step 7's docs** stand: the `check_claims.py` subsection in `docs/architecture.md` (now with AP7's invocation and C25's three Marks) and the `AGENTS.md` pre-add sentence.
>
> Gates:
>
> * G-st, with N = 30 cases + 30 self-plants, plus 1 when `--budget` is given. *(2026-12-16, Amendment Q: N = 35 + 35.)*
> * G-cp (C13, as before).
> * Step 6's parity run and step 6b's three runs (g10a, C22's planted run, g10b).
> * G-rows, `--phase P3a` (new to P3a, since Amendment P adds rows to the phase map). C40's plant: a scratch copy of the MADR with H1's P2b row before P3a's, on which the same command exits 1 with `FAIL <row>: no case` for P2b's rows.
> * G-rec, G-lint, G-disc, G-red and G-rev.
> * T2's measurement on three hosts (B2), with `R_final = 42 × 43`: the whole tool's 42 cases (P3a's 30 and P3b's 12) each run clean and under 42 self-plants. P3a's own matrix is `30 × 31`; the MADR's Consequences compare that figure, T2 uses the first. *(2026-12-16, Amendment Q: `R_final = 47 × 48` = 2,256, the 47 cases being P3a's 35 and P3b's 12; P3a's own matrix `35 × 36`.)*
>
> **Exit.** No blocker. Every row of the phase is tested: each case row's case and its own self-plant, C22 by step 6b and its plant, and C40 by G-rows and its plant. Every plant is caught, each failing its own case and holding its
> declared neighbours. The gates are recorded with host and exit code. The docs rows are returned. The coordinator stages; the owner commits with `git commit --no-edit`.

**Approval.** The owner, 2026-12-16 (AskUserQuestion, relayed by the coordinator), exact: **"Pull in: P3a pass 2 (Recommended)"** (the deviation entry above). P3a pass 2, a fresh builder,
pass 1's work kept and built on. Every output named below is under `<scratch>/gs-p3a2/`, this session's scratch directory, each with its exit code captured before anything read it.
The base is go-shared `6a3c188` with pass 1's changes uncommitted; `.gitignore`'s change is another stream's and was not touched.

**What pass 2 changed.**

* `scripts/check_claims.py`:
  * `inside(root, rel)`, the one path rule (AQ2): `(root / rel).resolve()` must be `is_relative_to(root.resolve())`; a path that cannot be resolved is refused. A working-tree read
    checks it first (C41); `fetched_path` refuses a slug that is `.` or `..`, holds `\` or starts with a drive letter, and then checks the copy's path with it (C42).
  * `repo_name_problem(name)`: a name that is empty, `.`, `..`, or not one path component is refused before `--repo`, `self` or the search, for index and marker rows (C43).
  * `run_bounded`, one runner for `run` rows and git (a process group of its own, output in temporary files, the tree killed at the limit); `git_call` and `GitTimeout`: every git
    call (`Git.run`, `toplevel`, `revision`) is limited to `GIT_TIMEOUT` = 120 s; `Git` remembers a checkout whose call timed out and runs no more git there; `guarded` turns the
    timeout into the row's `FAIL` reason; a timed-out top-level fails the rows reading `self`, and a timed-out revision line reads `unknown (…)` (C44). The seams `GIT` and
    `GIT_TIMEOUT` are module values, as `RUN_TIMEOUT` is.
  * `main` refuses a `--placeholder` NAME that is not `<name>`, exit 2 (C45).
  * The docstring names the five rows. Cases C41 to C45, the helpers `dir_link` (a symlink on POSIX, a junction made with `mklink /J` on Windows) and `hang.py` (C44's stand-in),
    and five `SELF_PLANTS` entries. C29's plant anchor moved with the code it plants (the limit is now passed to `run_bounded`); its Plant cell, "the limit not passed to the run",
    is unchanged.
* `docs/architecture.md`: the review's minor fix (`(empty)` is exit 0 and nothing on standard output; `^text` needs a non-empty line of standard output and every one to start with
  it; other text is matched against standard output and standard error together), and the four new refusals and the git limit.
* `docs/README.md`: the 0004 rows' status. The MADR: Amendment Q (AQ1 to AQ5), H1's P3a row, dated notes at C9, AP4's Locations, AP5's Counts and B2. This PLAN: the notes on
  P3a's rows, G-st and T2 above, the deviation entry, and this record. `AGENTS.md`: unchanged by pass 2 (pass 1's sentence stands).

**Red first** (`red.txt`). The five cases and five self-plants were written first, against pass 1's production code: exit 1, `70 checks, 60 passed, 10 failed`. Every one of pass
1's 30 cases and plants held. The five new cases failed, each on pass 1's behaviour: C41 `exit 0` (the file outside read through `linkdir` and `link.txt`, both rows passing);
C42 exit 1 with only J1 (`a\b`) and J2 (`C:__x`) failing as `no fetched copy`, J0 (`..`) and J3 (`out.md` through a link) read from outside `--fetched` and passing; C43 `exit 0`
(`..` and `.` resolving to the fixture's checkout); C44 `exit 0` (no stand-in, no limit); C45 `--placeholder gobble=.: exit 0`. Each new self-plant failed `anchor found 0 times`.

**Green, and the full matrix** (this Mac, Python 3.14.10):

* `build1.txt`, local mode: every case `ok`; exit 1 on one line, `FAIL self-plant C45: anchor found 0 times` (the anchor ended in a newline where the line carries a comment); the
  anchor was shortened. `build2.txt`: exit 0, `70 checks, 70 passed, 0 failed`.
* `full1.txt`, `--self-test --full` under `run-heavy`: exit 1, `took 508.6 s`, three lines: `FAIL self-plant C10: also fails C41`, `FAIL self-plant C14: also fails C44`,
  `FAIL self-plant C20: also fails C44`. Each was a case laid out so that another row's plant reached it (the deviation entry below); no plant was swapped.
* `build3.txt`, local, after the re-layout: exit 0, `took 75.4 s`, `133 case runs`, `70 checks, 70 passed, 0 failed`. Then T2's nine `--full` runs below, every one exit 0 with
  `1260 case runs` and `70 checks, 70 passed, 0 failed`: 35 cases, each run clean and under each of the 35 self-plants (35 × 36). The script's SHA-256 was the same before and after
  them (`c8585f79…`, `t2/sha-at-start.txt`).

**The new self-plants' verdicts** (`t2/t2-mac-1.txt`, `--full`; temporary paths shown as `<tmp>`; each ran against all 35 cases):

* `ok self-plant C41: case C41 reports it (exit 0; want 1 with one FAIL line per record holding ["E1 (line 7): linkdir/secret.txt resolves outside self's working tree", "E2 (line 7): link.txt resolves outside self's working tree"]; …); 34 other case(s) hold`
* ``ok self-plant C42: case C42 reports it (exit 1; …; FAIL lines [… J0 …: its slug `..` is . or .., … J1 …: its slug `a\\b` holds a \\, … J2 …: its slug starts with a drive letter]; …); 34 other case(s) hold``: the lexical refusals held, and J3 (`out.md` through the link) passed, read from outside.
* `ok self-plant C43: case C43 reports it (exit 0; want 1 with one FAIL line per record holding ["N2 (line 7): repository name '..' refused", "N3 (line 7): repository name '.' refused"]; …); 34 other case(s) hold`
* `ok self-plant C44: case C44 reports it (a hung git cat-file: exit 1; want 1, H1 timed out, H2 not run, H3 passing; …; FAIL lines ['… H1 (line 7): revision 8501ceb… not in self', '… H2 (line 7): revision 8501ceb… not in self']; …); 34 other case(s) hold`: unbounded, the stand-in ran its 10 s and exited 1, read as an unknown revision.
* `ok self-plant C45: case C45 reports it (--placeholder gobble=.: exit 0; want 2 and the usage line, no row checked; …); 34 other case(s) hold`
* The plants of the rows whose cases were re-laid: `ok self-plant C10: … 'W3 (line 8): line 1 past the end of inlink/inner.txt (0 lines)' …; 34 other case(s) hold`;
  `ok self-plant C14: …; 34 other case(s) hold`; `ok self-plant C20: …; 34 other case(s) hold`; and C29's, with its moved anchor, `ok self-plant C29: case C29 reports it (exit 0;
  want 1, S1 timed out, 1 of 2 pass; …); 34 other case(s) hold`.

**Gates.**

| Gate | Command | Host | Result |
| :--- | :--- | :--- | :--- |
| G-st | `python3 scripts/check_claims.py --self-test` | this Mac, Python 3.14.10 | exit 0, `took 75.4 s`, `133 case runs`, `70 checks, 70 passed, 0 failed` (`build3.txt`) |
| G-st | `python3.12 scripts/check_claims.py --self-test` | this Mac, Python 3.12.15 | exit 0, `took 76.4 s`, `133 case runs`, `70 checks, 70 passed, 0 failed` (`gst-312.txt`) |
| G-st with `--budget` | `python3 scripts/check_claims.py --self-test --budget 3826` | this Mac | exit 0, `took 76.4 s`, `71 checks, 71 passed, 0 failed` (`gst-budget.txt`) |
| G-cp (C13) | `plant.py --repo <scratch clone of go-shared with the phase's files> gcp-plants.json`, pass 1's plants file unchanged (`if problem is None and ident in seen:` made `if False:`, `want` `FAIL case C13`) | this Mac, scratch | exit 0, `CAUGHT duplicate-id-passes [C13]: FAIL case C13: …`, `plants: 1 run, 1 caught, 0 not caught`; the clone's status unchanged (`gcp/gcp.txt`) |
| G-rows | `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md --phase P3a --output <plant.py's P2a pass 3 local output> --output t2/t2-mac-1.txt` | this Mac | exit 0, `check_rows: 151 rows in the tables, 151 in the map, 112 case rows up to P3a checked, 0 failed` (`grows/grows.txt`). `plant.py` is byte-identical to P2a pass 3's (SHA-256 `f7502a9d…`), so that run's output stands for its 77 rows |
| G-rows' plant | the same command on a scratch copy of the MADR with a row `C99` added to B7's table | this Mac, scratch | exit 1, `FAIL C99: in a table, not in the phase map`, `152 rows in the tables, 151 in the map` (`grows/grows-own-plant.txt`) |
| C40's plant | the same command on a scratch copy of the MADR with H1's P2b row before P3a's | this Mac, scratch | exit 1, 16 `FAIL` lines (`no case` and `no self-plant` for P2b's eight case rows), `120 case rows up to P3a checked, 16 failed` (`grows/grows-c40-plant.txt`) |
| G-rec | `python3 scripts/check_records.py --check-all` | this Mac | exit 0, no output (`gates/gate-rec.txt`); its plant, a broken relative link appended to a scratch clone's `docs/README.md`: exit 1, `broken relative link: docs/README.md:38: no-such-file.md` |
| G-lint | `npx --yes markdownlint-cli2@0.23.2` | this Mac | exit 0, `Linting: 5 files`, `0 issues`; its plant, a 213-character line with spaces past column 200 in a scratch clone's `docs/architecture.md`: exit 1, `MD013/line-length Line length [Expected: 200; Actual: 213]` |
| G-disc | `python3 scripts/check_disclosure.py --repo <scratch clone with the phase's files, the new one intent-to-add>` | this Mac, scratch | exit 0, `disclosure: 29 files scanned, 0 finding(s), 0 unreadable`; its plant, a home path appended to the clone's `scripts/check_claims.py`: exit 1, one finding, `macOS home path` |
| G-red | `python3 ~/.global-git-hooks/github-disclosure.py redact`, no `--apply`, in that clone | this Mac, scratch | `redact: would edit 0 file(s)`; its plant, this host's own home path in the copy: `would edit 1 file(s)` |
| G-rev | the coordinator's delta review | — | not run by the builder: the coordinator's step |

G-rec, G-lint, G-disc and G-red were run again over the final files after this record was written (`gates-final/`); the results are as above.

**T2, `B_claims`** (B2's procedure; `measure.py`, `t2/`): `check_claims.py --self-test --full`, three runs on each host, one host's runs at a time, this Mac's under `run-heavy`;
every run exit 0 with `70 checks, 70 passed, 0 failed` and `1260 case runs`.

| Host | Runs (`took`) | `R` | slowest `c = W / R` |
| :--- | :--- | :--- | :--- |
| this Mac (Python 3.14.10, `run-heavy`) | 587.2, 582.5, 589.6 s | 1,260 | 0.467937 s |
| the Linux machine (`run-on-host --need linux --no-wsl`; landed on the Linux machine, not WSL) | 453.3, 453.9, 457.3 s | 1,260 | 0.362937 s |
| the Windows laptop (`run-on-host --need windows`, `python`) | 1,062.2, 1,068.2, 1,068.3 s | 1,260 | 0.847857 s |

`c_max` is the Windows laptop's, 1,068.3 s / 1,260 = 0.847857 s. `B_claims = 2 × c_max × 47 × 48 = 2 × 0.847857 × 2,256 = 3,825.5 s`, taken as **3,826 s** (pass 1's was 2,193 s;
P4's CI step limit would be `ceil(3,826 / 60) = 64` minutes). The cost per case run rose on every host (this Mac 0.209 to 0.468 s): C44's case waits on fixed limits, about 9 s
a run by pass 1's cost per case run, and runs 36 times in a `--full` run. Every run on every host was green, so the 35 cases and plants hold on Windows too, C41's and C42's
junctions included. T2's plant: `--self-test --budget 0.01`, exit 1, `FAIL self-test: took 75.7 s, budget 0.01 s`, `71 checks, 70 passed, 1 failed` (`t2-plant.txt`).

**C44's bound** (`git_timing.py`, `git-timing.txt`): pass 1's script, g10a and g10b on the scratch clone below, every git call timed: 173 calls each, the slowest 0.029 s (g10a)
and 0.025 s (g10b). MADR AQ2 gives the value chosen from that, 120 s.

**Step 6, the parity run, and step 6b, g10, again** (`run_g10.py`, `g10/`), as pass 1 ran them: a fresh scratch `git clone --shared` of gobble-cli at `ab46c97`, outside every tree;
the same `--repo`, `--fetched` and `--placeholder` arguments, the same inputs read in place. The first line in every run was `check_claims.py: go-shared 6a3c188-dirty`.

* Each output file is byte-identical to pass 1's: `g10a.txt` (exit 1, `347 of 356 pass`, the same nine `FAIL` lines), `draft.txt` (parity: the same nine failing ids, same exit
  code), `g10a-planted.txt` (C22's plant: exit 1, planted minus unplanted `['G1', 'K38']`, unplanted minus planted `[]`), `g10b.txt` (exit 1, `259 of 356 pass`, 97 `FAIL`
  lines), and `g10a-no-inputs.txt`. No new row refuses any of 0076's 356 rows: none reads through a link that leaves its root, names a repository `.` or `..`, has a slug that is
  `.`/`..` or holds `\` or a drive letter, and no git call timed out; AP7's placeholders are all of the `<name>` form.
* gobble-cli's `git status --porcelain` was the same before and after every run (another stream's two modified 0087 records and one untracked file, untouched).

**Docs rows:**

* `docs/architecture.md:216-237` — fixed: the `read` and `fetched` bullets name the refusals (C41 to C43), the `run` bullet the placeholder form (C45) and the corrected
  `(empty)`, `^text` and text anchors (the review's minor), and a paragraph the git limit (C44).
* `docs/README.md:24-25` — fixed: the 0004 rows name Amendment Q and P3a pass 2.
* `AGENTS.md:114` — unchanged: its pre-add sentence covers the new cases.
* `README.md` and `docs/README.md` "I want to…": "check a record's evidence index" — open, as pass 1 left it: P3b's row, with its guide.
* docs: searched `README.md`, `AGENTS.md`, `docs/README.md`, `docs/architecture.md`.

### P3a deviation entries (2026-12-16), pass 2

* **Three cases re-laid out under MADR A10, no plant swapped.** `full1.txt` showed three plants failing a new case as well as their own; in each, the new case held an input that
  another row's plant reached, so the input was moved, not the plant:
  * C10's plant (read at `HEAD`) failed C41's passing input, a link that stays inside (`inlink/inner.txt`, not at `HEAD`). The input moved to C10's own good record, as row W3:
    a working-tree read through a link inside is C10's condition, and C41's case keeps only the two links that leave. MADR AQ3's C41 Test cell says so.
  * C14's plant (only a record's first failing row printed) failed C44, whose record held two failing rows. C44's hung `cat-file` now runs two records of one checkout in one
    command, the timed-out row and the passing `run` row in the first and the not-run row in the second.
  * C20's plant (no first line) failed C44's check of the first line. C44 now reads the revision line's function directly for its `unknown (…)` text.
* **C29's plant anchor followed its code.** The limit moved from `proc.wait(timeout=RUN_TIMEOUT)` to the call `run_bounded(argv, cwd, RUN_TIMEOUT)`; the plant passes `None` there.
  Its row's Plant cell, "the limit not passed to the run", is unchanged, and the plant failed C29 alone in every `--full` run.
* **C44's stand-in, not a hung git.** No offline input makes a real git call hang on all three systems (a FIFO is POSIX-only; a stub `git` on `PATH` is not found by Windows'
  process creation unless it is an `.exe`). The case therefore replaces `GIT`, the argument list that starts git, with `hang.py`, which hangs on one subcommand and runs the real
  git for the rest. What is tested is the runner, the limit, the tree kill and the reporting, as C29 tests them for `run` rows.
* **The repository-name rule is read on the name** (MADR AQ2, C43): a sibling checkout that is itself a symlink to elsewhere is still found, as B6 found it; the ruling's text names
  `.`/`..`.
* **The marker format gains C43's check.** The name check is shared, so a marker row naming `..` is refused too; its case is C43's (index rows), and the marker format's own
  failure lines stay P3b's.

**Pass count:** P3a pass 2 of at most 2. Built; awaiting the coordinator's delta review (G-rev), staging, and the owner's commit.

### P3a deviation entry (2026-12-16): pass 3 (a third pass, deviation, owner ruling quoted)

* **Finding (delta review of pass 2).** A timeout in the `toplevel` git call was not remembered: every `Record` ran `rev-parse --show-toplevel` itself, and only `Git.run` filled `hung`,
  so each record in a checkout where `git rev-parse` hangs waited another 120 s. MADR AQ2 says "After one timeout in a checkout, git is not run there again".
* **Owner ruling, 2026-12-16:** "Pass 3: fix, then commit (Recommended)" (the option: a narrow third pass remembers `toplevel` timeouts per directory, a test, a plant, red first).
* **Fix.** `Record.__init__` keeps a `toplevel` timeout in `Git.hung`, keyed by the record's resolved directory; a later record there takes no git call and fails with
  `not run: git rev-parse timed out after … earlier in this checkout`. Files: `scripts/check_claims.py` only, plus this entry.
* **Test, red first.** C44's `rev-parse` step now reads two records of one directory in one run, with `hang.py` counting its hangs in `hang.count` (no wall-clock assertion): the second
  record's row must be the not-run line and git must have run at most twice (the revision line, which C20's plant drops, and one record). On pass 2's code: `FAIL case C44: a hung git rev-parse: exit 1, run 3 times`.
* **Plant.** No new plant row: C44's plant (the limit not passed) is unchanged and still fails C44 alone; the count stays 70. The memo was removed on a scratch copy and C44 failed alone.

**Pass count:** P3a pass 3 (deviation). Built; awaiting the coordinator's review, staging, and the owner's commit.

### P3a committed (2026-12-16; noted 2026-12-17)

P3a, its three passes together, is commit `edded0b`, "feat(claims): add check_claims.py to verify evidence rows" (2026-12-16): `scripts/check_claims.py` (new, 1,638
lines), `AGENTS.md`, `docs/README.md`, `docs/architecture.md` and this pair (`git show --stat edded0b`). HEAD is `2eef2a7`. P3b's modes are not built.

## Amendment R — 2026-12-17: phases P3c and P3d, the symbol mode and the Files mode (approved 2026-12-17)

**Status: approved, 2026-12-17,** under the owner's ruling "Fix these, my check, then accept (Recommended)", after the coordinator's check of record pass 4's
items; MADR Amendment R accepted the same day. P3c runs next, then P3d.

~~**Status: proposed, 2026-12-17.** MADR Amendment R decides the two modes for gobble-cli's 0089 pair, as rows C46 to C76 and O9 to O12, with two of them open: C75
(DN6) and C76 (DN7). This amendment adds the phase that builds them. Nothing here runs until the owner accepts MADR Amendment R, rules DN6 and DN7, and approves this
amendment. Records only: no script is written by it. Whatever it does not name stands.~~

**Status: not approved, 2026-12-17, record pass 4, the last record pass.** Pass 4 is a record failure: the delta check of pass 3 closed pass 3's five fixes and
found three plants that fail a case other than their own (C74's plant (b), C68's and C69's). The owner ruled, 2026-12-17, the label exact, **"Fix these, my
check, then accept (Recommended)"** (MADR AR16, its ruling row; this amendment's "Record pass 4" section, at the end). The coordinator verifies each listed item;
then MADR Amendment R is accepted and this amendment approved, with no further reviewer delta check. Nothing here runs until then. Records only.

~~**Status: not approved, 2026-12-17, record pass 3.**~~ *(Superseded by record pass 4's status above; pass 3's text follows, kept as written.)* Pass 3 is a record failure: the delta check of pass 2 found five defects in rows pass 2 had accepted, and the
owner ruled, 2026-12-17, the label exact, **"Pass 3: apply all five (Recommended)"** (MADR AR15, its ruling row). MADR Amendment R is proposed again, with row C88
added to P3d; this amendment follows it (its "Record pass 3" section, at the end). Nothing here runs until the delta check of the five, the MADR's acceptance and
this amendment's approval. Records only.

~~**Status: approved, 2026-12-17.**~~ *(Struck by record pass 3; pass 2's text follows, kept as written.)* MADR Amendment R, ~~accepted the same day,~~ decides the two modes for gobble-cli's 0089 pair as rows C46 to C87, C58b, C59b, C61b and
C69b, and O9 to O15; none is open. The rulings it carries, the labels exact:

* gobble-cli's 0089 MR11, **"In go-shared, a mode of check_claims.py"**, and MR9, **"History at 5cc4f77, new names later (Recommended)"** (record pass 1);
* DN6, **"Next, before P2b (Recommended)"**; DN7, **"Required; install v0.23.0 where missing (Recommended)"**; the phase, **"Split: P3c symbols, P3d Files
  (Recommended)"**; and the review's twelve cases, **"Apply all recommended fixes (Recommended)"** (record pass 2, MADR AR14).

This amendment adds the two phases that build the modes. Records only: no script is written by it. Whatever it does not name stands. Each phase waits for its own go.

### Where P3c and P3d run

Decided (MADR row C75): P1a, P1b, P2a, P3a (all built), then **P3c, P3d, P2b, P2c, P3b, P4**. H1's P3c and P3d rows stand after P3a's, so
`tools/check_rows.py --phase P3c` and `--phase P3d` ask for none of P2b's cases, and P2b's own G-rows run, `--phase P2b`, includes both phases' rows.

### P3c — The symbol mode

**Rows.**

* **Cases (31):** C46 to C67 with C61b (C58 and C59 are their go legs), and C77 to C84. *(2026-12-18, P3c build pass 3, MADR AR17, under the owner's
  rulings "Pass 3: add 3 rows, fix all (Recommended)" and "Pull in all three": **37**, with C89 to C94: the `--repo` check (C89), relative repository paths
  (C90), go doc's other stderr lines (C91), an unclosed fence (C92), a names row's timeout (C93) and a record named twice (C94).)*
* **Other rows:** C74 (the MR9 ruling, by its cases and step 6's S7 plants), C75 (DN6, by G-rows and its plant), T2 (measured).

**Files.** The phase may create or change only:

* `scripts/check_claims.py`: the `--symbols` mode and its flags (`--built`, `--deleted-at`, `--repo self=DIR`, `--rev`); the Markdown reader; the markers and their
  look-alikes; the names table and its validation; the trees and `in <name>` regions; directory classification and module discovery; the go version probe; the pinned
  environment; the seam with its cache rule, `GO` and `GO_TIMEOUT`; the go doc runner and its bound; the declaration search with its word boundary and struct shapes;
  the fall-backs; messages made relative; the mode's output and exits; the self-test's `gofix`, `other`, `nomod` and `newgo` fixtures; 31 cases and 31 `SELF_PLANTS`
  entries; and the docstring (usage, Amendment R named). The Files mode's flags are not added: until P3d, `--files`, `--symbol`, `--against` and `--phase` are unknown
  flags, refused with exit 2 naming the flag, which is what C65's Files-mode inputs ask; *(P3c build pass 3, MADR AR17: also the repository-path normaliser
  for `--repo` and `--search` (C89, C90), go doc's forms read on every stderr line (C91), the CommonMark fence opener and the unclosed-fence `FAIL` (C92),
  the names row's own check left `FAIL` on a timeout (C93), the refusal of a record named twice (C94), the `gdep` fixture, six cases and six `SELF_PLANTS`
  entries, and C65's and C77's tightened cases)*
* `docs/architecture.md`: the `check_claims.py` subsection gains the symbol mode;
* `AGENTS.md`: the pre-add sentence for `scripts/check_claims.py` names what the self-test needs (`git` and `go`) and Amendment R;
* `docs/README.md`: the 0004 rows' status;
* this pair: the execution record, dated notes and deviation entries.

`tools/check_rows.py`, `scripts/plant.py` and every other file are unchanged. Nothing is written to gobble-cli or any consuming repository.

**Steps.** Each output goes to `<scratch>/go-shared-0004-p3c/`, its exit code captured before anything reads it.

0. **Re-ground**, at the phase's base:
   1. Every `path:line` and `path` `symbol` that MADR Amendment R cites in this repository (`scripts/check_claims.py`'s `run_bounded`, `git_call`, `Git`, `Record.repo`,
      `split_lines`, `inside`, `main`, `self_test`, `run_cases`, `judge_plant` and `SELF_PLANTS`, at `2eef2a7`) is re-read and reported held, moved or gone. A gone one
      is a stop.
   2. The go doc probes of MADR AR3 and AR14 are re-run on this macOS machine, in a scratch module: case matching with and without `-c`; test files; a
      `//go:build windows` file with and without `GOOS`; a type error and a syntax error; a nested module; an empty module cache; the struct shapes (`T.E`, `T.Q`,
      `T.X`, `T.Promoted`, `A.Promoted`, `G.Inner`); `Lon` beside `Long`; a package of only a `_windows.go` file and one of only an `integration`-tagged file; a module
      whose `go` line is `go 1.99`; a caller's `GOWORK` naming a `go.work` with no module; `GOFLAGS=-tags=integration`. `go version` is recorded. A result unlike the
      record's is a stop.
   3. `go version` on the Linux machine and the Windows laptop, one host at a time: `~/.agents/skills/available-dev-hosts/scripts/run-on-host --need linux --no-wsl --
      go version`, then `run-on-host --need windows -- go version`. Each must be go1.22 or newer, the fixtures' floor (MADR AR10, C83); an older one is a stop.
   4. gobble-cli's 0089 pair is read at its current text, at its commit or, if still uncommitted, in the working tree with its SHA-256 recorded: rows S2 and S7, MR9
      and MR11, the g10 line, the names table's marker and header, and the phase headings. A change since 2026-12-17 to S7's markers, the header, g10's spelling or the
      heading form `### Pn.` is a stop.
   5. `git cat-file -e HEAD:scripts/check_claims.py` exits 0, and `python3 scripts/check_claims.py --self-test` exits 0 at the base with `70 checks, 70 passed,
      0 failed`.
1. **Fixtures** (MADR AR10, with its record-pass-2 list): `gofix`, three commits (`Old`, then `Mid`, then `New`), every `go.mod` with the line `go 1.22`; every AR3
   shape (unexported, generic, test-only, `w_windows.go`, `l_linux.go`, `p/tag.go` under `//go:build integration` with `Tagged` calling `F`, a type error, a syntax
   error, `nested/` with its own `go.mod`); `use/use.go` calling `F`; `q/q.go` with `h`, called by `F`; `p/q.go` with `Helper`; a `Tree` type with `Admit`, `Stop` and
   `Wait`; `shapes/shapes.go` (C78, C79; record pass 3: with the top-level line `var One, Two int`); `tagonly/t.go` (C80); a working-tree edit adding `Dirty` and an untracked `p/new.go` with `Fresh`, both made after the last
   commit; `other`, two commits, the second renaming one name; `nomod`, one commit, a `.go` file and no `go.mod`; `newgo`, one commit, `go 1.999` (C83); records with
   fences, markers, look-alikes, a names table and the headings `### P1.` and `### P2.`, and a CRLF copy of one; a copy of a record in a directory in no work tree
   (C82); a `go.work` naming no module (C84; record pass 4, MADR AR16: in a sibling directory of the one holding the trees, outside every tree and its
   parents); a stand-in `go` that hangs on `doc` and answers `env GOVERSION` (C59, C77). Every tree is written in the self-test's
   `Context`, before any case, and never changed after. *(P3c build pass 3, MADR AR17: also `gdep`, one commit, a module requiring `example.com/dep
   v1.0.0` with `p/p.go` importing it, and an empty module-cache directory for C91.)*
2. **Red first.** Write the 31 cases and their 31 self-plants, each with its declared neighbours (MADR Amendment C, section C2), against a skeleton whose mode does
   nothing. `--self-test` exits 1 on each new case; the 70 existing checks hold. Record the counts. *(Record pass 3, MADR AR15, FIX-4: a case reads from the
   summary line only the count its row names, T for C46 and C47, O for C57, and P only in C48, so C48's plant fails C48 alone.)*
3. **Build**, re-running `--self-test` after each item:
   1. the flags and their refusals (C65); the `go` check (C58); `--repo self=DIR` and the records' work tree (C82);
   2. the Markdown reader: fences, units, code spans, cites, CRLF (C46, C47);
   3. the markers, regions and look-alikes (C60, C61, C61b); the names table, its validation, `--built` and `--deleted-at`, and the names rows' own check (C62, C63,
      C64, C81);
   4. the trees: the working tree, the temporary checkout, `--rev` (C60, C66), and `in <name>` regions (C67);
   5. directory classification and `OTHER` (C57); module discovery (C56); the go version probe (C83); the pinned environment (C84);
   6. the seam and its cache rule (C77); the go doc runner with its bound (C48, C49, C51, C55, C59);
   7. the declaration search, its word boundary and struct shapes, the file check and the fall-backs (C50, C52, C53, C54, C78, C79, C80); messages made relative
      (C80); *(record pass 3: the search also takes several names on a top-level `var` or `const` line, C78's `Two` and `Tw`; no P3c case sees the relative
      messages fail, since no input makes go print an absolute path in a passing run: C86 and P3d's step 4 do, MADR AR15)* *(record pass 4, MADR AR16: the
      block, field and name-list rules read one boundary constant, C78; messages are made relative under each spelling of the root, on Windows `C:/…`, `C:\…` and
      an 8.3 short name, and printed with `/`, AR7's C80 note)*
   8. the mode's output and exits.
   9. *(P3c build pass 3, MADR AR17, under "Ratify both; pass 3 follows the order (Recommended)": each a build item of its own, its case written first and
      seen red against the code before its fix, then the fix, then one `--self-test`.)* C89 and C90, one normaliser; C91; C92; C93; C94; C65's and C77's
      tightened cases, each seen red on the review's mutant.
4. **G-cp:** on a scratch copy of the finished script outside this tree, make go doc's exit status unread. `--self-test` must exit 1 with a `FAIL case C48` line.
   Other `FAIL case` lines are expected and allowed: this copy plant also fails C49, C50, C54, C64, C66 and C67 (MADR AR14), which is why it is not C48's self-plant.
5. **The full matrix.** `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- python3 scripts/check_claims.py --self-test --full` on this macOS machine. A
   self-plant that also fails a case outside its own is swapped for another change in its own row's code, or a case's input moved within its row's condition, under
   A10, each swap a dated entry here.
6. **The consumer run (C74)**, read-only, outside every tree:
   1. **The clone.** `git clone --quiet <the gobble-cli checkout> <scratch>/gobble-p3c`, a local clone, which copies every branch; then
      `git -C <scratch>/gobble-p3c checkout --quiet --detach <the checkout's HEAD commit>`. `git -C <scratch>/gobble-p3c cat-file -e 938fd19^{commit}` must exit 0,
      since 0089's Defects table cites `runBatch` in a `938fd19` region; if not, a stop. The 0089 pair is at its commit, or copied in from the working tree, named by
      SHA-256.
   2. `--symbols --built '' --deleted-at 5cc4f77` over both records: exit 0. Record the counts. At AR3's snapshot the stand-in counted 68 passing, 3 skipped, 14
      `OTHER` and no failure; a difference is named and explained in the record, and a `FAIL` line is a stop. ~~0089's missing names row for the new `Tree` (MADR AR13,
      item 5) gives no line at P0 and is not this phase's.~~ *(Struck in record pass 4, MADR AR16, FIX-A: 0089's names table now has the `Tree` row, built in P1,
      so `Tree` cites are `SKIP` with `--built ''`.)*
   3. 0089-PLAN P0 step 3's S7 plants, each on a copy of the 0089 MADR in the clone, run with that copy and the 0089 PLAN (whose `### Pn.` headings
      the names rows' phases need, C81) and `--built P0`: (a) the Defects table's `runBatch` cites moved out of their
      `938fd19` region; (b) ~~`Tree.Admit` taken out of the names table and cited outside a region~~ (record pass 4, MADR AR16, FIX-A) `CheckBudget` taken out
      of the names table and cited, with its file `subagent/budget.go`, outside a region: `git grep 'func CheckBudget'` exits 1 at `5cc4f77` and 0 at `938fd19`,
      while `Tree.Admit` would follow 0089's `Tree` row and be `SKIP`. Each must give `FAIL` lines; quote them. Then the same two copies
      placed outside every tree and run with `--repo self=<scratch>/gobble-p3c` (C82): the same `FAIL` lines.
   4. gobble-cli's `git status --porcelain`, and the absence of `.git/worktrees`, are the same before and after every run, in the clone and in the live checkout.
7. **Docs:** `docs/architecture.md`'s `check_claims.py` subsection gains the symbol mode: 0089's g10 invocation (MADR AR13), the markers and look-alikes, the names
   table and its validation, `--built`, `--deleted-at`, `--rev`, `--repo self=DIR`, `OTHER` and `SKIP`, the go version probe, the pinned environment, the bounds and
   the tools needed. `AGENTS.md`'s pre-add sentence becomes "Before every commit that touches `scripts/check_claims.py`, run `python3 scripts/check_claims.py
   --self-test` (needs `git` and `go`; offline; 0004-MADR A9 and Amendment R)."; `docs/README.md`'s 0004 rows.

**Tests.** One `--self-test` case per case row, named by its row, each with its own self-plant. C74 by step 6 and its plants; C75 by G-rows and its plant; T2 by the
measurement below.

**Gates.**

* **G-st:** `python3 scripts/check_claims.py --self-test`, then the same under `python3.12`, on this macOS machine: exit 0 both, `132 checks, 132 passed, 0 failed`
  (66 cases and 66 self-plants), and 133 with `--budget B_claims`. *(Record pass 2: pass 1's "74 + 74" counted P3b's twelve unbuilt cases; MADR AR14.)*
  *(P3c build pass 3, MADR AR17: `144 checks, 144 passed, 0 failed` (72 cases and 72 self-plants), and 145 with `--budget B_claims`.)*
* **G-cp:** step 4's planted copy: exit 1, with a `FAIL case C48` line.
* **Step 6's runs:** 6.1 the clone holds `938fd19`; 6.2 exit 0; 6.3 the two plants' `FAIL` lines, inside the clone and outside every tree; 6.4 nothing changed.
* **G-rows:** `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md --phase P3c --output <plant.py's last local self-test output>
  --output <this phase's --full output>`: exit 0. Its plant: a scratch copy of the MADR with C84 taken out of H1's P3c row, on which the same command prints
  `FAIL C84: in a table, not in the phase map`, exit 1. C75's plant: a scratch copy of the MADR with H1's P2b row moved before P3c's, on which the same command
  prints `FAIL <row>: no case` for P2b's case rows, exit 1.
* **G-rec, G-lint (5 files), G-disc, G-red:** as Amendment A's gate table, each seen failing on its own plant.
* **T2, the three-host measurement** *(2026-12-22 annotation: a Windows full run takes `--timeout 10800`, the 3-hour limit; see the dated entry at the end of this record)* (B2's procedure, Amendment C's `--full`): `check_claims.py --self-test --full`, three runs on each host, one host at a time, never
  two heavy runs on one host: on this macOS machine through `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- python3 scripts/check_claims.py --self-test
  --full`; on the Linux machine through `~/.agents/skills/available-dev-hosts/scripts/run-on-host --need linux --no-wsl -- python3 scripts/check_claims.py --self-test
  --full`; on the Windows laptop through `run-on-host --need windows -- python scripts/check_claims.py --self-test --full`. A `"ran":false` line, or a fallback to
  another host, is not a measurement. `B_claims = 2 × c_max × 90 × 91` (record pass 3; was `89 × 90`; P3c build pass 3, MADR AR17: `96 × 97`), recorded here as T2's P3c budget. Its plant: `--self-test --budget 0.01`, exit 1 with
  `FAIL self-test: took …`.
* **G-rev:** the coordinator's code review of the diff, no open blocker.

**Exit.** No blocker. Every case row has its case and its own self-plant, each plant failing its own case and holding its declared neighbours. C74 is met by step 6
and its plants, C75 by G-rows and its plant. T2 is measured on the three hosts. The gates are recorded with host and exit code. The docs rows are returned as
`path:line — fixed` or `path:line — open: <reason>`, then `docs: searched <paths>`. The coordinator stages; the owner commits with `git commit --no-edit`. P3c's commit
is not the one gobble-cli's 0089 pins; P3d's is.

**Passes.** At most two build passes; a third is a deviation: stop and prompt. *(2026-12-18: the third, P3c build pass 3, is the owner's ruling "Pass 3: add
3 rows, fix all (Recommended)" on pass 2's code review, the deviation entry below; it is the last.)* *(2026-12-18, after
pass 3's code review: a follow-up changed source after pass 3, under the owner's ruling "Fix now; full re-runs
(Recommended)"; it is recorded as pass 3's follow-up, not a fourth pass.)*

**Below the record (record pass 4, MADR AR16, under "Fix these, my check, then accept (Recommended)").** A case found during the build that lies below the rules
the MADR's rows state is caught by a red-first self-test case with its own self-plant (step 2's form) and recorded as a dated deviation entry in this PLAN. It is
not a new record pass. A finding that breaks a decided row, its outcome, its test or its plant, is still a stop: stop and prompt.

**Size.** L: 31 cases and plants, four fixture repositories (`gofix`, `other`, `nomod`, `newgo`), and about as much code again as P3a's frame. It holds no gopls work.
*(P3c build pass 3: 37 cases and plants, and a fifth repository, `gdep`.)*

### P3d — The Files mode

**Rows.**

* **Cases (12; record pass 3, was 11):** C58b, C59b, C68 to C72 with C69b, and C85 to C88.
* **Other rows:** C73 (the MR11 ruling, by step 6 and its plant), C76 (DN7, by step 0's gopls versions on the three hosts and by C58b's and C87's self-plants), T2
  (measured again).

**Files.** The phase may create or change only:

* `scripts/check_claims.py`: the `--files` mode and its flags (`--symbol`, `--against`, `--phase`, `--repo self=DIR`, `--rev self=REV`); the gopls check, the pin
  `GOPLS_VERSION` and the version check; the position, in byte columns; gopls references under three `GOOS` values; callees; the line parser and its unreadable-line
  `FAIL`; the comparison with a phase's Files list and its entry rules; the seam's `GOPLS` and `GOPLS_TIMEOUT` and the gopls bound; the self-test's gopls requirement;
  the fixture additions (`p/pos.go`; `plan.md` with `### P5.`, `### P7.`, `### P8.` without a Files block, and `### P17.`; gopls stand-ins that hang on `references`,
  print an unreadable line, print another version, print an unreadable version, and exit 2 at a position; ~~C69's child process with a caller's `GOFLAGS`~~); ~~11 cases and
  11 `SELF_PLANTS` entries~~; and the docstring. *(Record pass 3, MADR AR15: `p/pos.go` writes `Pos` across three lines; C86's stand-in holds the fixture's resolved
  absolute root and prints nothing for `call_hierarchy`; C58b's third input puts the `v0.22.0` stand-in first on a child's `PATH`, on Windows as a `gopls.cmd`; C88's
  two child processes replace C69's caller-`GOFLAGS` child; 12 cases and 12 `SELF_PLANTS` entries.)* *(Record pass 4, MADR AR16: C86's stand-in builds its
  path with `os.path.join`, the host's separator throughout, and prints its well-formed line in gopls's one-line form; the self-test's version check runs the path
  `shutil.which("gopls")` returned, `gopls.cmd` on Windows, C58b.)*
* `docs/architecture.md`: the `check_claims.py` subsection gains the Files mode;
* `AGENTS.md`: the pre-add sentence names `gopls` v0.23.0;
* `docs/README.md`: the 0004 rows' status;
* this pair: the execution record, dated notes and deviation entries.

`tools/check_rows.py`, `scripts/plant.py` and every other file are unchanged. Nothing is written to gobble-cli or any consuming repository. Outside every repository,
step 0 may install gopls v0.23.0 on a host that lacks it (C76): a write to that host's Go binary directory and module cache, recorded as a host change.

**Steps.** Each output goes to `<scratch>/go-shared-0004-p3d/`, its exit code captured before anything reads it.

0. **Re-ground**, at the phase's base:
   1. P3c's commit is an ancestor of `HEAD`, and `python3 scripts/check_claims.py --self-test` exits 0 there with ~~`132 checks, 132 passed, 0 failed`~~
      (P3c build pass 3, MADR AR17) `144 checks, 144 passed, 0 failed`.
   2. The gopls probes of MADR AR3 and AR14 are re-run on this macOS machine, in a scratch module: `gopls references` under three `GOOS` values, with and without `-d`;
      `gopls call_hierarchy` on a function and on a type; a byte column and a rune column on a line holding non-ASCII text; and `gopls references` with
      `GOFLAGS=-tags=integration`, which must list a tagged file's reference, so that ~~C69's caller-`GOFLAGS` input~~ C88's plant (record pass 3) can fail; and,
      for C69b, `gofmt -l` on `p/pos.go` with `Pos` across three lines, and `gopls references -d` at its four byte positions and at `NonASCII`'s rune column (MADR
      AR15's probes). A result unlike the record's is a stop.
   3. **gopls on the three hosts (C76, DN7: "Required; install v0.23.0 where missing (Recommended)")**, one host at a time:
      * this macOS machine: `~/.agents/skills/available-dev-hosts/scripts/run-heavy -- gopls version`;
      * the Linux machine: `~/.agents/skills/available-dev-hosts/scripts/run-on-host --need linux --no-wsl -- gopls version`;
      * the Windows laptop: `run-on-host --need windows -- gopls version`.

      Each must print `golang.org/x/tools/gopls v0.23.0`. A host where gopls is missing, or prints another version, gets
      `run-on-host --need <os> -- go install golang.org/x/tools/gopls@v0.23.0` (on this macOS machine, the same command through `run-heavy`). The install needs network,
      once, outside the tool's `GOPROXY=off`. Then `gopls version` is run again the same way and must print v0.23.0, from the `PATH` the self-test runs with. Each
      install is recorded here as a host change, with the host and the output. An install that fails, or a gopls that is installed but not on that `PATH`, is a stop.
   4. gobble-cli's 0089 pair is read again (SHA-256 recorded): S3, MR11, step 0's rule, and P3's and P4's Files blocks. A change since P3c's step 0 to step 0's spelling
      of the scan is a stop.
1. **Fixtures:** the additions listed under Files, written in the self-test's `Context` before any case, as P3c's.
2. **Red first.** Write the ~~11 cases and their 11 self-plants~~ 12 cases and their 12 self-plants (record pass 3: C88 added) with declared neighbours against a
   skeleton whose Files mode does nothing. `--self-test` exits 1 on each new case; the ~~132~~ 144 (P3c build pass 3) existing checks hold. Record the counts.
3. **Build**, re-running `--self-test` after each item:
   1. the Files mode's flags and refusals, which replace the unknown-flag refusals of C65's Files-mode inputs; the gopls check (C58b); the version pin and check (C87);
   2. the position, in byte columns (C69b);
   3. gopls references under three `GOOS` values, and callees (C69, C70); the seam's gopls leg and its bound (C59b); the caller's `GOFLAGS` never reaching gopls
      (C88, record pass 3);
   4. the line parser, Windows forms included, and the unreadable-line `FAIL` (C68, C86);
   5. the comparison and its entry rules (C71, C85); the Files faults (C72);
   6. the mode's output and exits.
4. **G-cp:** on a scratch copy of the finished script outside this tree, split a location at its first `:`. `--self-test` must exit 1 with a `FAIL case C68` line.
   *(Record pass 4, MADR AR16, FIX-B: this split is a copy plant only, and other `FAIL case` lines are allowed, as for P3c's C48 copy plant: on Windows it breaks
   every real gopls path. C68's own self-plant is the `<line>:<col>-<line>:<col>` form not matched.)* *(Record pass 3, MADR AR15, FIX-5: a second scratch copy prints go's and gopls's messages without making them relative. `--self-test` must exit 1 with a
   `FAIL case C86` line; other `FAIL case` lines are allowed, as for the first copy.)*
5. **The full matrix**, as P3c's step 5. ~~C84's self-plant now also fails C69, its declared neighbour from this phase (MADR C84).~~ *(Struck in record pass 3: a
   declared neighbour must hold (`judge_plant`). C84's plant replaces only the pinned `GOWORK` and holds C88; C88's replaces only the pinned `GOFLAGS` and holds
   C84; MADR AR15, FIX-3.)*
6. **The consumer run (C73)**, read-only, outside every tree:
   1. **The clone**, fresh, as P3c's step 6.1, `938fd19` included.
   2. `--files --symbol acpserver/minion.go:linkFor --against <the 0089 PLAN> --phase P3`, then `--files --symbol acpserver/minion.go:takeMinions --symbol
      acpserver/peer.go:refuseMinion --against <the 0089 PLAN> --phase P4`: exit 0 each, the `file` lines recorded. A `FAIL` line is a stop. Where it comes from 0089's
      Files text, such as a base name whose directory its block does not name (C85), the coordinator carries the line to gobble-cli's writer (MADR AR13, item 7).
   3. C73's plant: a copy of the PLAN in the clone with `acpserver/minionbg.go` taken out of P3's Files list. The P3 run exits 1 with exactly one `FAIL` line, naming
      `acpserver/minionbg.go`.
   4. gobble-cli's `git status --porcelain`, and the absence of `.git/worktrees`, are the same before and after every run, in the clone and in the live checkout.
7. **Docs:** `docs/architecture.md`'s `check_claims.py` subsection gains the Files mode (0089's step 0 invocation, the comparison and its entry rules, the gopls pin and
   its install line, the bounds); `AGENTS.md`'s pre-add sentence becomes "Before every commit that touches `scripts/check_claims.py`, run `python3
   scripts/check_claims.py --self-test` (needs `git`, `go` and `gopls` v0.23.0; offline; 0004-MADR A9 and Amendment R)."; `docs/README.md`'s 0004 rows.

**Tests.** One `--self-test` case per case row, named by its row, each with its own self-plant. C73 by step 6 and its plant; C76 by step 0's versions and C58b's and
C87's self-plants; T2 by the measurement below.

**Gates.**

* **G-st:** as P3c's, on this macOS machine: exit 0 both, ~~`154 checks, 154 passed, 0 failed` (77 cases and 77 self-plants), and 155~~ (record pass 3)
  ~~`156 checks, 156 passed, 0 failed` (78 cases and 78 self-plants), and 157~~ (P3c build pass 3, MADR AR17) `168 checks, 168 passed, 0 failed` (84 cases
  and 84 self-plants), and 169 with `--budget B_claims`.
* **G-cp:** step 4's planted copy: exit 1, with a `FAIL case C68` line; (record pass 3) its second copy: exit 1, with a `FAIL case C86` line.
* **Step 0.3's versions:** v0.23.0 on each of the three hosts, after any install.
* **Step 6's runs:** 6.2 exit 0 twice; 6.3 exit 1 with one `FAIL` line; 6.4 nothing changed.
* **G-rows:** as P3c's, with `--phase P3d`. Its plant: a scratch copy of the MADR with C87 taken out of H1's P3d row: `FAIL C87: in a table, not in the phase map`,
  exit 1.
* **G-rec, G-lint (5 files), G-disc, G-red:** as Amendment A's gate table, each seen failing on its own plant.
* **T2:** as P3c's, on the three hosts, one at a time, with the Files cases now in the matrix. *(2026-12-22 annotation: Windows full runs use `--timeout 10800`; see the dated entry at the end of this record.)* `B_claims = 2 × c_max × 90 × 91` (record pass 3; was `89 × 90`;
  P3c build pass 3, MADR AR17: `96 × 97`),
  recorded here as T2's P3d budget; it
  stands for P2b and P4. *(2026-12-21, "Commit on one host; three hosts at push (Recommended)": the three-host leg, `c_max`, `B_claims` and G-st with `--budget`
  are deferred to the pre-push run; see "P3d pass 2 deviation entries", below.)*
* **G-rev:** the coordinator's code review of the diff, no open blocker.

**Exit.** No blocker. Every case row has its case and its own self-plant, each plant failing its own case and holding its declared neighbours. C73 is met by step 6 and
its plant, C76 by step 0's versions and its plants. T2 is measured on the three hosts. The gates are recorded with host and exit code. The docs rows are returned as for
P3c. The coordinator stages; the owner commits with `git commit --no-edit`.

**The commit 0089 waits for.** P3d's commit, the first after `2eef2a7` to hold both modes, is the one gobble-cli's 0089 P0 pins (its "Base and pins" row for
go-shared). The push is the owner's. The coordinator tells gobble-cli's writer its id, with MADR AR13's change text: items 1 and 2, item 3 as replaced in record pass
2, and items 5 to 7.

**Passes.** At most two build passes; a third is a deviation: stop and prompt.

**Below the record (record pass 4, MADR AR16).** As P3c's: a case below the MADR's rows is a red-first self-test case with its own self-plant and a dated
deviation entry here, not a new record pass; a finding that breaks a decided row is a stop.

**Size.** M: 11 cases and plants, one fixture file, a plan fixture and five gopls stand-ins, and gopls installs on at most two hosts. *(Record pass 3: 12 cases
and plants, with C88's two child runs and C58b's stand-in on `PATH`.)*

### Rollout, amended

The consumer table gains one row:

| Consumer step | Needs |
| :--- | :--- |
| gobble-cli 0089's g10 and step 0 (its P0 and every later phase) | P3d (P3c gives g10 alone; 0089 pins P3d) |

Rollback before gobble-cli names the commit: revert P3d's changes, then P3c's, to the four files. Afterwards: a new commit here, and gobble-cli's own record. A gopls
installed on a host stays there; removing it is the owner's.

### What this amendment does not do

It builds nothing and runs no gate. It does not change P2b, P2c, P3b or P4, except to put P3c and P3d before P2b. It writes nothing to gobble-cli or any consuming
repository. P4's workflow will need P3d's budget and a step installing `gopls` v0.23.0; that is P4's, amended when P4 is next approved.

### Record pass 2 (2026-12-17)

What changed from pass 1's draft, which was not committed:

* **The phase split.** Pass 1's single P3c, size L, built both modes. Under "Split: P3c symbols, P3d Files (Recommended)" it becomes P3c (symbol mode, L) and P3d
  (Files mode, M), each with its own Files, steps, gates and exit; 0089's P0 pins P3d's commit.
* **DN6 and DN7 ruled.** The order is decided (C75). Step 0.3 of P3d holds DN7's install, through `run-on-host`, with its network need; this macOS machine's check
  runs through `run-heavy`. Pass 1's step 0.4 probed gopls only on Linux and Windows.
* **The twelve fixes.** P3c gains C61b and C77 to C84; P3d gains C69b and C85 to C87; C49, C51, C46, C68, C69 and C71 change their inputs (MADR AR14). The
  fixtures, build items and the counts follow.
* **Facts corrected.** G-st's count: pass 1's "N = 74 cases + 74 self-plants" becomes 132 (133) after P3c and 154 (155) after P3d. G-cp's line is a `FAIL case
  C48` line among others, the copy plant failing six other cases too. `B_claims` uses `89 × 90`.
* **The consumer clone.** Step 6 clones gobble-cli locally with every branch and checks that `938fd19` is in the clone before reading its region.

### Record pass 3 (2026-12-17): a record failure

Pass 3 is a third pass on this amendment's records, a record failure: the delta check of pass 2 found five defects in rows pass 2 had accepted and this
amendment had approved. Pass 2's approval is struck, not deleted, and the amendment is not approved.

| Ruling | What it changes here |
| :--- | :--- |
| The owner, 2026-12-17, the label exact: **"Pass 3: apply all five (Recommended)"**. Option text: "Set Amendment R back to 'proposed'; apply the checker's fix for each: widen the search to 'var/const A, NAME' and write the struct across lines; give the two rows phases; a P3d row of its own for GOFLAGS; a new plant or input for C48; an input with an absolute path for C80. Then a delta check of the five, then accept." | the status above; P3c steps 1, 2 and 3.7 and T2; P3d's Rows, Files, steps 0.2, 2, 3.3, 4 and 5, G-st, G-cp, T2 and Size |

* **FIX-1 (C69b, C78).** P3c's `shapes/shapes.go` gains `var One, Two int`; P3d's `p/pos.go` writes `Pos` across three lines; P3d's step 0.2 re-runs pass 3's
  position probes.
* **FIX-2 (C81).** The `pp` and `docs` rows' phases are in the MADR's row; no step changes.
* **FIX-3 (C84, C88).** P3d gains C88: 12 cases. C69's caller-`GOFLAGS` child is gone; C88's two children replace it. Step 5's claim that C84's plant fails C69 is
  struck.
* **FIX-4 (C48).** P3c step 2: a case reads only the summary count its row names. G-cp's C48 copy plant is unchanged.
* **FIX-5 (C80, C86).** P3d's step 4 gains a second copy plant, messages not made relative, caught by C86.
* **Follow-ups.** C58b's third input (the self-test's `; found v0.22.0`), C86's `call_hierarchy` answer, C71's wording and C77's fresh `Context` are in the MADR's
  rows; P3d's Files names the stand-ins.
* **Counts.** P3c: 31 cases, G-st 132 (133). P3d: 12 cases, G-st 156 (157). `B_claims = 2 × c_max × 90 × 91`; `R_final` 8,190. H1 maps 205 rows.

### Record pass 4 (2026-12-17): the last record pass, a record failure

Pass 4 is a fourth pass on this amendment's records, a record failure: the delta check of pass 3 closed its five fixes and found three plants that fail a case
other than their own. The owner was told and ruled; this is the last record pass.

| Ruling | What it changes here |
| :--- | :--- |
| The owner, 2026-12-17, the label exact: **"Fix these, my check, then accept (Recommended)"**. Option text: "One last pass on each: 0089 pass 5 (the 6 items plus follow-ups) and go-shared pass 4 (the 3 plant fixes). I verify each listed item myself, then accept both, with no further reviewer delta check. Anything finer is caught by the phases' red-first race tests (-race -count=50) and recorded as a dated deviation. Gets to building soonest." | the status above; P3c steps 1, 3.7, 6.2 and 6.3; P3d's Files and step 4; the "Below the record" rule in P3c and P3d |

* **FIX-A (C74).** P3c step 6.3's plant (b) is 0089-PLAN P0 step 3's: `CheckBudget` taken out of the names table and cited, with its file
  `subagent/budget.go`, outside a region (`git grep 'func CheckBudget'` exits 1 at `5cc4f77`, 0 at `938fd19`). Step 6.2's sentence on 0089's missing `Tree` row
  is struck: the row exists.
* **FIX-B (C68, C86).** C68's self-plant is the `<line>:<col>-<line>:<col>` form not matched (MADR C68). The first-`:` split stays as P3d step 4's G-cp copy
  plant. C86's well-formed line is in the one-line form.
* **FIX-C (C69).** C69's self-plant keeps only the last `GOOS` run's files, with no union (MADR C69, AR16's probe).
* **Follow-ups.** C80's root spellings on Windows and `/` output (P3c step 3.7); C84's `go.work` outside every tree and its parents (P3c step 1); C58b's version
  check on the path `shutil.which` returned, and C86's separators (P3d's Files); C78's one boundary constant (P3c step 3.7).
* **The build rule.** P3c and P3d each gain "Below the record": a case below the MADR's rows is a red-first self-test case and a dated deviation entry, not a
  record pass; a finding that breaks a decided row is a stop. For this Python tool the ruling's "red-first race tests" are those self-test cases (MADR AR16).
* **Counts.** Unchanged from pass 3.

### P3c pass 1 execution record (2026-12-17): stopped before the build

**Approval.** Amendment R approved 2026-12-17 under the owner's ruling "Fix these, my check, then accept (Recommended)"; the owner's go for P3c, relayed by the
coordinator. P3c pass 1, a fresh builder, at go-shared `313ca28` (clean). Every output named below is under `<scratch>/gs-p3c/logs/`, this session's scratch
directory (the PLAN's `<scratch>/go-shared-0004-p3c/`), each with its exit code captured before anything read it. No file of the phase's Files was changed but
this pair's text below and `docs/README.md`'s 0004 PLAN row.

**Step 0, the re-ground.**

* **0.1, this repository's cites** (`r0-diffstat.txt`, exit 0). `git diff --stat 2eef2a7 HEAD` names only `docs/README.md` and this pair, so
  `scripts/check_claims.py` is byte-identical at the base. Each cited symbol held: `run_bounded` (`:131`), `git_call` (`:151`), `Git` (`:485`), `Record.repo`
  (`:570`), `split_lines` (`:178`), `inside` (`:357`), `main` (`:786`), `self_test` (`:1578`), `run_cases` (`:1543`), `judge_plant` (`:1563-1575`, as AR15 and AR16
  cite it) and `SELF_PLANTS` (`:1489`). None moved or gone.
* **0.2, the go doc probes** (`r0-2-godoc-probes.txt`, exit 0; a throwaway scratch module, go1.27.5, the pinned environment). Every result is the record's
  (AR3, AR14, AR15): `f` exit 0 without `-c` and `no symbol f` with it; a test-only function `no symbol`; `WinOnly` exit 1 on this macOS machine and 0 with
  `GOOS=windows`; a type error exit 0; a syntax error exit 1, `<path>/syntax/s.go:3:9: expected ')', found '{'`; the nested module `no such package` from the
  outer root and exit 0 from its own; an empty `GOMODCACHE` exit 0; `T.E`, `T.Q`, `T.X`, `T.Promoted` and `A.Promoted` `no method or field`; `G.Inner` exit 0;
  `Lon` `no symbol` beside `Long` exit 0; `Two` exit 0; a package of only a `_windows.go` file, and one of only an `integration`-tagged file, `no such package`;
  `go 1.99` `go.mod requires go >= 1.99 (running go 1.27.5; GOTOOLCHAIN=local)`; a caller's `GOWORK` naming an empty `go.work` `no modules were found in the
  current workspace`; `GOFLAGS=-tags=integration` `no symbol Tagged`. go doc prints the resolved temporary path (`/private/…` on this macOS machine), C80's
  resolved spelling.
* **0.3, go on the other hosts** (`r0-3-linux.txt`, `r0-3-windows.txt`, one host at a time): the Linux machine (`run-on-host --need linux --no-wsl`, landed on
  the Linux machine, not WSL) `go version go1.27.5 linux/amd64`, exit 0; the Windows laptop (`run-on-host --need windows`) `go version go1.27.5 windows/amd64`,
  exit 0. Both at or above the fixtures' floor, go1.22.
* **0.4, gobble-cli's 0089 pair**, committed at gobble-cli `1a9ae0f` (its HEAD, clean): MADR SHA-256 `06c4ad99…`, PLAN `eae6ec80…`, the same in the working
  tree. S7's markers, the names table's marker and exact header (MADR `:940`, `:942`), g10's spelling (PLAN `:172`, flags before the records, `--deleted-at
  5cc4f77`) and the heading form `### P0.` to `### P14.` are as Amendment R reads them; MR9 (`:241`, `:1256`) and MR11 (`:243`, `:1258`) unchanged. No stop.
* **0.5** `git cat-file -e HEAD:scripts/check_claims.py` exit 0; `python3 scripts/check_claims.py --self-test` exit 0, `took 74.0 s`, `133 case runs`, `70 checks,
  70 passed, 0 failed` (`r0-5-selftest-base.txt`).

**Before step 1: the plants checked against the rows, on paper.** Before writing fixtures, each of P3c's 31 self-plants was read against every P3c case's
inputs as the rows state them, with the step 0.2 probes and one more (`go doc -u` with and without `-c` on `t`, `t.m`, `t.pm`, `m`, `T.f`, `I.Do`, `g`, `v`, `C`
and `f` in a package that also declares `F`, `G`, `T` and `T.M`: every one exit 0 both ways but `f`, exit 1 with `-c`; so C49's plant leaves C51 holding). One
row's plant cannot fail its own case as the rows are written: the deviation entry below. The build stopped there, under the brief's stop rule; no fixture,
case, plant or production code was written.

**Not reached:** steps 1 to 7, the red-first counts, G-st (the count stays 70), G-cp, the full matrix, T2, the consumer run, G-rows and the docs gates.

**Pass count:** P3c pass 1 of at most 2, stopped before the build.

### P3c deviation entry (2026-12-17): C56's self-plant is not caught by its case (a stop)

* **Evidence.** C56's Plant is "go doc run from the tree's root, so `N` fails". Run from the outer module's root, go doc gives `doc: no such package: <path>/nested/n`
  for `./nested/n` (step 0.2's probe, `r0-2-godoc-probes.txt`, as AR3). C80's fall-back (AR7, record pass 2, and AR15: "The fall-back keys on the message, not on its
  cause") then searches the directory's files, since `nested/n` holds `n.go`, and finds `func N(`, so `nested/n/n.go` `N` passes under the plant. C56's other input,
  the `in nomod` cite, never reaches go doc. So C56's case holds under its own plant, and `--self-test` would print `FAIL self-plant C56: case C56 still holds`. The
  defect is in the record, not in code: C56's Plant (record pass 1) predates C80's fall-back (record pass 2), and no delta check read the two together. It
  existed before this pass; nothing was built.
* **Why it is a stop.** It breaks a decided row's plant. PLAN step 5's A10 swap covers a plant that also fails another case, not one its own case does not catch;
  and the "Below the record" rule sends a finding that breaks a decided row to the owner.
* **Resolutions**, recommended first:
  1. **(Recommended) Add one input to C56: `` `nested/n/n.go` `Nope` ``**, a symbol the nested package lacks. Expected: `FAIL …: no symbol Nope in nested/n in
     self's working tree`. Under the written plant, go doc from the root gives `no such package`, C80's fall-back finds nothing and prints `… (no package for this
     system; its files searched)`, so C56 fails on that line and the Plant stays as written. The input reaches no other plant (it is upper-case, in a package no
     other case cites, and no other plant changes the nested module's `no symbol` path). Cost: a dated note amending C56's Condition and Outcome in the MADR, and
     its case one cite longer; RD3, the nested module, is then pinned by a line that differs only in its suffix.
  2. **Swap C56's plant for another change in its row's code:** when no `go.mod` is found above the directory, use the tree's root as the module, so the `in nomod`
     cite reaches go doc and fails with go's own line instead of `no go.mod above x at nomod <rev>`. Only `nomod` lacks a `go.mod`, so it fails C56 alone. Cost: a
     dated note on C56's Plant; RD3's rule (go doc from the nearest `go.mod`) has no plant any case sees, since C80's fall-back masks a wrong module for every cite
     whose declaration the search can find.
  3. **Narrow C80's fall-back** to a directory that is in the module go doc ran from (no nested `go.mod` between them), so a wrong module is go doc's `no such package`
     and fails. Cost: changes C80's decided rule (AR7's pass-2 and pass-3 notes, which key on the message), a new decision, and a fresh look at C80's and C56's cases
     together.
* **Doing nothing:** C56's self-plant is never caught, G-st cannot reach `132 checks, 132 passed`, and the nested-module rule (RD3) is untested.

**Seen on paper in the same read, not stops; the build will record each as a dated entry when it meets it:**

* **C67's plant also fails C56 and C57** ("`in <name>` ignored" reads their `in nomod` and `in other` cites in `self`, where `revision <rev> not in self` replaces
  their expected lines). Step 5's A10 swap applies: the plant becomes "`--rev <name>=REV` ignored for `in` regions", which fails C67's `--rev other=<c2>` run alone.
* **C55's plant reaches C80**, whose Outcome holds C55's syntax-error line: under C55's plant that cite passes and prints nothing. C80's case is laid out under A10
  so that every syntax-error line it sees must be C55's (none, under C55's plant), as P3a pass 2 re-laid three cases; C80 still pins relative messages.
* **C65's Plant cell** says the run with `--built P1,phase2` "exits 0" under the plant. With C81's `--built` validation (record pass 2) it prints
  `FAIL --built: phase2 is no phase heading of the records named` and exits 1; C65 expects exit 2, so the plant is still caught.
* **C50's Plant cell** says the plant makes "the first fail". Under AR7's existing-file rule (go doc's `no symbol`, then the declaration search in the cited file) the
  first input passes; the plant is caught by the second input's line (`no symbol TestGone in p`, not `no declaration of TestGone in p/p_test.go`) and the fourth
  (the missing test file fails).

### P3c deviation resolution (2026-12-17): C56 gains a `Nope` input (the owner's ruling)

* **The ruling**, the owner, 2026-12-17, relayed by the coordinator, the label exact: **"Add a 'Nope' input to C56 (Recommended)"**. Option text: "C56 also
  cites nested/n/n.go Nope: a clean run prints 'no symbol Nope in nested/n …', while under the plant the line gains C80's '(no package for this system; its
  files searched)', so C56 fails. The plant stays as written; a dated MADR note on C56."
* **What changes.** MADR row C56 gains a dated note on its Condition and Outcome (`` `nested/n/n.go` `Nope` ``; the clean-run line `FAIL …: no symbol Nope in
  nested/n in self's working tree`; under the plant the same line ending `(no package for this system; its files searched)`). C56's Plant cell, its case's
  name and every other row are unchanged; no count changes (31 cases, G-st 132, 133 with `--budget`).
* **Why it is recorded so.** This is the bootstrap of a decided ruling, written at P3c pass 2's step 0, before any code. Pass 2 builds C56's case with the
  three inputs and catches the written plant by the `Nope` line.

### P3c pass 2 deviation entries (2026-12-17), below the record

Each is recorded under P3c's "Below the record" rule (MADR AR16). No decided outcome changes: each is a case's layout or
a plant's swap under A10, or a note on a Plant cell's wording.

* **C67's plant swapped under A10.** The Plant cell, "`in <name>` ignored, so the cites are read in `self`", also fails
  C56 and C57, whose `in nomod` and `in other` cites would be read in `self` (pass 1's paper read). The self-plant is the
  swap step 5 names, "`--rev <name>=REV` ignored for `in` regions" (`rev = region.rev`), which fails C67's
  `--rev other=<c2>` run alone (`Beta` passes at `<c1>`).
* **C55's plant and C80, laid out under A10.** C80's Outcome holds C55's syntax-error line. C80's case asks that a
  syntax-error line, when there is one, begin with C55's text, and that there be at most one; under C55's plant (every go
  doc failure sent to the declaration search, so `S` passes) there is none, and C80 holds. C80 still pins `Nope`'s line,
  both `W` cites, and no leak of the fixture's absolute path, the home directory or a module path.
* **C54's plant narrowed under A10.** The Plant cell, "the fall-back to the declaration search removed", written as the
  whole `if exists and self.declared(…)` branch removed, also failed C79 (`devplants1.txt`): go doc gives
  `no method or field` for `T.E` and `T.Q`, embedded fields, which the same branch passes when the cited file declares
  them. The self-plant removes the fall-back for go doc's `no symbol` only, the message a file left out by the host's
  build gives (`if exists and "no symbol " not in message and self.declared(…)`): `Tagged` fails on every system and
  `WinOnly` off Windows, and C79 holds (`devplants2.txt`, and every `--full` run).
* **C65's Plant cell, its wording.** The cell says the run with `--built P1,phase2` "exits 0" under the plant. With C81's
  `--built` validation it prints `FAIL --built: P1 is no phase heading of the records named` and the same for `phase2`
  (C65's record holds no heading), and exits 1; C65 wants exit 2, so the plant is caught.
* **C50's Plant cell, its wording.** The cell says the plant makes "the first fail". Under AR7's existing-file rule the
  first input passes (go doc's `no symbol`, then the declaration search in `p/p_test.go`); the plant is caught by the
  second input's line, `no symbol TestGone in p in self's working tree` where `no declaration of TestGone in p/p_test.go
  …` is wanted, and by the fourth (the missing test file fails).
* **C58's Plant cell, its wording.** The cell says the first input "reaches go doc and fails with another line". The
  first input's child has neither `go` nor `git` on `PATH`, so under the plant it stops one step earlier, at the records'
  work tree: `check_claims.py: <record> is in no git work tree: pass --repo self=DIR`, exit 2. That is another line than
  `cannot run go: not on PATH`, so the plant is caught.
* **Every symbol case reads its record's summary line.** The first red run (`red.txt`) passed C51 and C52 on the
  skeleton: each wants no line and exit 0, which a mode that does nothing also gives. Each case now also asks for the
  record's `symbols: <record>: …` line, without reading its counts (FIX-4: a case reads only a count its row names), and
  the second red run (`red2.txt`) failed all 31.
* **C77's fresh `Context` is a fresh cache.** The case swaps in a cache of its own for its calls and restores the run's
  after them. The cache is the one shared state its calls touch, so writing the fixture trees again for each of its 67
  runs in `--full` would buy nothing. Neither its stand-in's calls nor the real go's reach the run's cache.
  *(2026-12-18, P3c build pass 3: ratified by the owner, the label exact, **"Ratify both; pass 3 follows the order
  (Recommended)"**: "Both entries stand as recorded, with your ruling quoted. Pass 3 runs the self-test after each build
  item and shows red before the fix for its new rows." MADR C77's note.)*
* **C59's stand-in gets a fresh argument list each run** (a new marks directory), so no cache entry of it is shared
  between runs, even under C77's plant, which stores a timed-out result.
* **Implementation notes, no new outcome.** argparse's prefix matching is off (`allow_abbrev=False`), so `--symbol` is an
  unknown flag in P3c and not `--symbols` (C65's inputs 5 and 8). *(2026-12-18, P3c build pass 3, under "Pass 3: add 3
  rows, fix all (Recommended)" ("Fix the PLAN entry wording"): it also ends prefix matching for every claims-mode flag.
  At `313ca28`, `--rep`, `--plac` and `--form` were taken as `--repo`, `--placeholder` and `--format`; with
  `allow_abbrev=False` each is exit 2, `unrecognized arguments` (MADR AR17's probe). A caller that spelled a claims-mode
  flag by a prefix must spell it whole.)* A names row whose phase is no phase heading is left
  out of the run's table, as C81's Plant cell implies ("the `P15` row is taken" only under the plant). A temporary
  checkout's clone sets `core.hooksPath` to an empty directory of its own, so a global hooks path runs no hook there. The
  self-test prints a case's note on its `ok` line (`ok case C58: the --self-test input not run: …`) where a host cannot
  run an input; no run so far needed one.
* **The order of the work.** The symbol mode's code was drafted before the cases. Red first was then shown on a skeleton
  copy outside the tree (the symbol mode's production code removed, `--symbols` and its flags accepted and doing
  nothing, the self-test's go requirement removed): every one of the 31 cases failed and every one of the 31 self-plants
  reported its anchor absent, the 70 existing checks holding. Step 3's build items were not each followed by a
  self-test run; the finished build was run, and its failures fixed, as the execution record below gives.
  *(2026-12-18, P3c build pass 3: ratified by the owner, the label exact, **"Ratify both; pass 3 follows the order
  (Recommended)"**: "Both entries stand as recorded, with your ruling quoted. Pass 3 runs the self-test after each build
  item and shows red before the fix for its new rows." Pass 3 follows step 3's order: its execution record below.)*

### P3c pass 2 execution record (2026-12-17 to 2026-12-18)

**Approval.** The owner's ruling on pass 1's stop, 2026-12-17, relayed by the coordinator: **"Add a 'Nope' input to C56
(Recommended)"** (the deviation resolution above). P3c pass 2, a fresh builder, the second build pass of P3c, at go-shared
`313ca28` with pass 1's uncommitted records kept. Every output named below is under `<scratch>/gs-p3c2/`, this session's
scratch directory (the PLAN's `<scratch>/go-shared-0004-p3c/`), logs in `logs/`, each with its exit code captured before
anything read it. The throwaway drivers there (`devrun.py`, `devplants.py`, `make_skeleton.py`, `consumer.py`,
`gates.py`, `gcp.py`, `grows.py`, `measure.py`) are not committed, as P3a's were not.

**Step 0, re-run only where it could have moved** (pass 1's re-ground held on every item):

* **0.4, gobble-cli's 0089 pair at `1a9ae0f`** (gobble-cli's HEAD, its status clean): MADR SHA-256 `06c4ad99…`, PLAN
  `eae6ec80…`, at the commit and in the working tree, as pass 1 read them. No stop.
* **0.5** `run-heavy -- python3 scripts/check_claims.py --self-test` at the base: exit 0, `took 76.3 s`, `133 case runs`,
  `70 checks, 70 passed, 0 failed` (`r0-5-selftest-base.txt`).
* pass 1's go doc probes, re-run on this macOS machine for the message forms the build reads (`r0-2-godoc-probes-rerun.txt`,
  exit 0): every result as pass 1's and the record's. Two forms the record abbreviates: the syntax error is `doc: <abs>/syntax/s.go:3:9:
  expected ')', found '{' (and 1 more errors)`, so C55's case asks for a line that begins with its Outcome's text; a
  caller's `GOWORK` gives `go: cannot match "all": no modules were found in the current workspace; see 'go help work'`.
* **The step-0 records:** the MADR's dated note on C56 and the deviation resolution above, before any code.

**What pass 2 changed.**

* `scripts/check_claims.py` (SHA-256 `b0325b90…` at every gate run below): the symbol mode, `--symbols` with
  `--built`, `--deleted-at`, `--repo`, `--rev` and `--search`, and the refusals of `--format`, `--heading`, `--fetched` and
  `--placeholder` with it (AR4); the Markdown reader (fences, units, single-backtick spans, cites; AR5); the markers,
  regions and look-alikes, the names table merged across the run's records and validated against their phase headings,
  and the names rows' own check (AR6); `self` from `--repo self=DIR` or the one work tree; the working tree and the
  temporary `--shared` checkouts; directory classification and `OTHER`; module discovery; the go version probe; the
  pinned environment; the seam `tool_call` with its cache rule; the bounded go doc runner; the declaration search with its
  one boundary constant and the struct shapes; the file check, the fall-backs and C79's branch; messages made relative,
  under each spelling of the root (AR7). The self-test gains the `gofix`, `other`, `nomod` and `newgo` fixtures, the
  `go.work` beside them, a directory in no work tree, the stand-in `hanggo.py`, 31 cases and 31 `SELF_PLANTS` entries,
  `go` as a requirement (`FAIL self-test: go must be on PATH`), one seam cache for the run shared by every mutant, and a
  case's note on its `ok` line. The docstring names the mode and Amendment R.
* `docs/architecture.md`: the `check_claims.py` subsection gains "The symbol mode, `--symbols`" (0089's g10 invocation, the
  markers and look-alikes, the names table and its validation, `--built`, `--deleted-at`, `--rev`, `--repo self=DIR`,
  `OTHER` and `SKIP`, the go version probe, the pinned environment, the bounds, the output and exits), and the self-test
  needs `go`. `AGENTS.md`: the pre-add sentence, as step 7 words it. `docs/README.md`: the 0004 PLAN row. The MADR: the
  dated note on C56. This PLAN: the resolution, the entries above, and this record.

**Red first** (`red2.txt`; the skeleton `red/check_claims.py`, written by `make_skeleton.py` from the finished script).
`run-heavy -- python3 check_claims.py --self-test` on the skeleton: exit 1, `132 checks, 70 passed, 62 failed`. Every one
of the 31 new cases failed: 28 on the mode doing nothing (no line, no summary, exit 0; for instance `FAIL case C48: exit 0;
want 1, the two lines, and 1 of 3 pass (got P None)`), C58 (`no go for --symbols: exit 0; want 2 and the PATH line`), C65
(`['--symbols', '--built', 'P1,phase2']: exit 0; want 2`), C77 (`raised AttributeError: … no attribute 'tool_call'`).
Every one of the 31 new self-plants failed `anchor found 0 times, want 1`. The 35 P3a cases and their 35 plants held. The
first red run (`red.txt`, exit 1, `132 checks, 72 passed, 60 failed`) passed C51 and C52; the entry above gives why and
the fix.

**Green** (this macOS machine):

* `devrun.py` over the 31 cases, then `devplants.py` with each new plant against the 31 new cases in one shared `Context`
  (`dev1.txt`, `devplants1.txt`, `devplants2.txt`): all 31 cases `ok`; 29 plants caught alone; C54's also failed C79 (the
  entry above) and C77's anchor was written with the wrong indent (`anchor found 0 times`). Both fixed; then each caught
  alone.
* `build1.txt`, `run-heavy -- python3 scripts/check_claims.py --self-test`: exit 1, `132 checks, 131 passed, 1 failed`,
  `FAIL self-plant C4: anchor found 2 times, want 1`: the new mode's `if not total:` held C4's anchor text. The line was
  rewritten (`if not reading.cites:`). `build2.txt`: exit 0, `took 141.5 s`, `238 case runs`, `132 checks, 132 passed,
  0 failed`.
* **Step 5, the full matrix** (`full1.txt`, `run-heavy --timeout 14400 -- python3 scripts/check_claims.py --self-test
  --full`): exit 0, `took 1970.8 s`, `4422 case runs` (66 × 67), `132 checks, 132 passed, 0 failed`. No self-plant failed a
  case outside its own, so no plant was swapped at step 5; C67's and C54's swaps were made before it (the entries above).

**Cases and plants caught: 31 of 31** (`full1.txt`, each plant run against all 66 cases, `65 other case(s) hold` on every
`ok self-plant` line). What each case reported under its own plant, abbreviated:

| Row | Its case's report under its own plant (`full1.txt`) | Other cases holding |
| :--- | :--- | :--- |
| C46 | exit 1; want 1, T 5 (got 4), no line naming Missing, and only the second record's no symbol cites; FAIL lines ['FAIL <gofix>/c46-none.md: no symbol cites'] | 65 |
| C47 | exit 1; want 0, no line, T 2 (got 4); FAIL lines ["FAIL <gofix>/c47.md: p/p.go Missing (line 6): no symbol Missing in p in self's working tree", 'FAIL <gofix>/c47.md: p/p.go Missing (line 11): revision nosuch not in self', 'FAIL <gofix>/c47.md: line 12: history region opened here is not closed', 'FAIL <gofix>/c47.md: p/p.go g… | 65 |
| C48 | exit 1; want 1, the two lines, and 1 of 3 pass (got P 3); FAIL lines ["FAIL <gofix>/c48.md: p/p.go Missing (line 3): no symbol Missing in p in self's working tree", "FAIL <gofix>/c48.md: p/p.go T.Missing (line 5): no method or field T.Missing in p in self's working tree"] | 65 |
| C49 | exit 1; want 1, the record's summary line and the lines ["FAIL …: p/p.go Old (line 9): no symbol Old in p in self's working tree", "FAIL …: p/gone.go f (line 13): no symbol f in p in self's working tree"], got ["FAIL <gofix>/c49.md: p/p.go Old (line 9): no symbol Old in p in self's working tree"]; FAIL lines ["FAIL <gofix>/c4… | 65 |
| C50 | exit 1; want 1, the record's summary line and the lines ["FAIL …: p/p_test.go TestGone (line 5): no declaration of TestGone in p/p_test.go in self's working tree", "FAIL …: p/p.go helperOnlyInTest (line 7): no symbol helperOnlyInTest in p in self's working tree"], got ["FAIL <gofix>/c50.md: p/p_test.go TestGone (line 5): no s… | 65 |
| C51 | exit 1; want 0, the record's summary line and the lines [], got ["FAIL <gofix>/c51.md: p/gone.go t (line 5): no symbol t in p in self's working tree", 'FAIL <gofix>/c51.md: p/p.go t.m (line 7): go doc: doc: symbol t is not a type in package p installed in "p"', 'FAIL <gofix>/c51.md: p/gone.go t.m (line 9): go doc: doc: symbol… | 65 |
| C52 | exit 1; want 0, the record's summary line and the lines [], got ["FAIL <gofix>/c52.md: p/p.go G.Get (line 5): G.Get is not declared in p/p.go in self's working tree; go doc finds it in p"]; FAIL lines ["FAIL <gofix>/c52.md: p/p.go G.Get (line 5): G.Get is not declared in p/p.go in self's working tree; go doc finds it in p"] | 65 |
| C53 | exit 0; want 1, the record's summary line and the lines ["FAIL …: p/p.go Helper (line 3): Helper is not declared in p/p.go in self's working tree; declared in p/q.go"], got []; FAIL lines [] | 65 |
| C54 | exit 1; want 1, the record's summary line and the lines ["FAIL …: p/w_windows.go NotThere (line 7): no symbol NotThere in p in self's working tree"], got ["FAIL <gofix>/c54.md: p/w_windows.go WinOnly (line 3): no symbol WinOnly in p in self's working tree", "FAIL <gofix>/c54.md: p/tag.go Tagged (line 5): no symbol Tagged in p… | 65 |
| C55 | exit 0; want 1 and one line beginning "syntax does not parse in self's working tree: syntax/s.go:3:9: expected ')', found '{'"; FAIL lines [] | 65 |
| C56 | exit 1; want 1, the record's summary line and the lines ['FAIL …: x/x.go X (line 7): no go.mod above x at nomod <rev>', "FAIL …: nested/n/n.go Nope (line 11): no symbol Nope in nested/n in self's working tree"], got ['FAIL <gofix>/c56.md: x/x.go X (line 7): no go.mod above x at nomod <rev>', "FAIL <gofix>/c56.md: nested/n/n.g… | 65 |
| C57 | exit 1; want 1, the five lines and O 3 (got 4); FAIL lines ['FAIL <gofix>/c57.md: zz/x.go X (line 13): zz holds no Go package at other <rev>'] | 65 |
| C58 | no go for --symbols: exit 2; want 2 and the PATH line; FAIL lines []; stderr 'check_claims.py: <gofix>/c58.md is in no git work tree: pass --repo self=DIR' | 65 |
| C59 | exit 1; want 1, F timed out, G not run, the region's F checked; FAIL lines ["FAIL <gofix>/c59.md: p/gone.go F (line 3): no symbol F in p in self's working tree"] | 65 |
| C60 | exit 1; want 1, the record's summary line and the lines ['FAIL …: p/p.go F (line 17): revision <rev> not in self'], got ['FAIL <gofix>/c60.md: p/p.go Mid (line 9): no symbol Mid in p at self <rev>', 'FAIL <gofix>/c60.md: p/p.go F (line 17): revision <rev> not in self']; FAIL lines ['FAIL <gofix>/c60.md: p/p.go Mid (line 9): n… | 65 |
| C61 | exit 1; want 1, the record's summary line and the lines ['FAIL …: line 3: symbols: end with no region open', 'FAIL …: line 7: malformed marker', 'FAIL …: line 8: malformed marker', 'FAIL …: line 9: malformed marker', 'FAIL …: line 13: history region opened here is not closed'], got ['FAIL <gofix>/c61.md: line 3: symbols: end … | 65 |
| C61b | exit 1; want 1, the record's summary line and the lines ['FAIL …: line 5: malformed marker', 'FAIL …: line 7: malformed marker', 'FAIL …: line 9: malformed marker', 'FAIL …: line 11: malformed marker'], got ['FAIL <gofix>/c61b.md: line 11: malformed marker']; FAIL lines ['FAIL <gofix>/c61b.md: line 11: malformed marker'] | 65 |
| C62 | --built '': exit 1; want 1, three SKIP lines and NotAName failing; FAIL lines ["FAIL <gofix>/c62.md: p/p.go NotAName (line 18): no symbol NotAName in p in self's working tree"] | 65 |
| C63 | exit 1; want 0, the record's summary line and the lines ['SKIP …: p/p.go Temp (line 16): built in P1 and deleted in P2'], got ["FAIL <gofix>/c63.md: p/p.go Gone (line 14): no symbol Gone in p in self's working tree", 'SKIP <gofix>/c63.md: p/p.go Temp (line 16): built in P1 and deleted in P2']; FAIL lines ["FAIL <gofix>/c63.md… | 65 |
| C64 | exit 0; want 1, the record's summary line and the lines ["FAIL …: line 11: names row: Never is built in P1, which is built, but no symbol Never in p in self's working tree"], got []; FAIL lines [] | 65 |
| C65 | ['--symbols', '--built', 'P1,phase2']: exit 1; want 2, stderr naming 'phase2', nothing checked; FAIL lines ['FAIL --built: P1 is no phase heading of the records named', 'FAIL --built: phase2 is no phase heading of the records named'] | 65 |
| C66 | exit 0; want 1, the record's summary line and the lines ['FAIL …: p/p.go Dirty (line 3): no symbol Dirty in p at self HEAD', 'FAIL …: p/new.go Fresh (line 5): no symbol Fresh in p at self HEAD'], got []; FAIL lines [] | 65 |
| C67 | exit 1; want 1, the record's summary line and the lines ['FAIL …: o/o.go Beta (line 17): no symbol Beta in o at other <rev>', 'FAIL …: o/o.go Alpha (line 23): no checkout of missing (pass --repo missing=DIR)'], got ['FAIL <gofix>/c67.md: o/o.go Alpha (line 23): no checkout of missing (pass --repo missing=DIR)']; FAIL lines ['… | 65 |
| C77 | the stand-in ran 1 times (want 2); the real go's entries [60.0, 120.0] (want [60.0, 120.0]); FAIL lines [] | 65 |
| C78 | exit 0; want 1, the record's summary line and the lines ["FAIL …: shapes/shapes.go Lon (line 7): no symbol Lon in shapes in self's working tree", "FAIL …: shapes/shapes.go T.Nam (line 13): no method or field T.Nam in shapes in self's working tree", "FAIL …: shapes/shapes.go Tw (line 17): no symbol Tw in shapes in self's worki… | 65 |
| C79 | exit 1; want 1, the record's summary line and the lines ['FAIL …: shapes/shapes.go T.X (line 15): X is promoted into T from E; cite E.X', 'FAIL …: shapes/shapes.go T.Promoted (line 17): Promoted is promoted into T from E; cite E.Promoted', 'FAIL …: shapes/shapes.go A.Promoted (line 19): A is an alias of E; cite E.Promoted'], … | 65 |
| C80 | exit 1; want 1, Nope's line, at most C55's syntax line, no leak (leaked 0); FAIL lines ['FAIL <gofix>/c80.md: tagonly/t.go W (line 3): go doc: doc: no such package: tagonly', 'FAIL <gofix>/c80.md: tagonly/gone.go W (line 5): go doc: doc: no such package: tagonly', 'FAIL <gofix>/c80.md: tagonly/t.go Nope (line 7): go doc: doc:… | 65 |
| C81 | no --built: exit 1; want 1, the record's summary line and the lines ['FAIL …: line 11: names row: built in P15, which is no phase heading of the records named', 'FAIL …: line 12: names row: deleted in P16, which is no phase heading of the records named', 'FAIL …: line 13: names row: Package pp is not a directory of self holdi… | 65 |
| C82 | with --repo self=: exit 2; want the original's output (exit 1); FAIL lines []; stderr 'check_claims.py: <tmp>/notree/c82.md is in no git work tree: pass --repo self=DIR' | 65 |
| C83 | exit 1; want 2 and the one go.mod line on stderr; FAIL lines ['FAIL <newgo>/c83.md: p/p.go F (line 3): go doc: go: go.mod requires go >= 1.999 (running go 1.27.5; GOTOOLCHAIN=local)', 'FAIL <newgo>/c83.md: p/p.go F (line 5): go doc: go: go.mod requires go >= 1.999 (running go 1.27.5; GOTOOLCHAIN=local)'] | 65 |
| C84 | with the caller's GOWORK and GOFLAGS: 1 ['FAIL <gofix>/c84.md: p/p.go F (line 3): go doc: go: cannot match "all": no modules were found in the current workspace; see \'go help work\'', 'FAIL <gofix>/c84.md: p/gone.go Tagged (line 5): go doc: go: cannot match "all": no modules were found in the current workspace; see \'go help… | 65 |

**Gates.**

| Gate | Command | Host | Result |
| :--- | :--- | :--- | :--- |
| G-st | `run-heavy -- python3 scripts/check_claims.py --self-test` | this Mac, Python 3.14.10 | exit 0, `took 141.5 s`, `238 case runs`, `132 checks, 132 passed, 0 failed` (`build2.txt`) |
| G-st | `run-heavy -- python3.12 scripts/check_claims.py --self-test` | this Mac, Python 3.12.15 | exit 0, `took 142.0 s`, `238 case runs`, `132 checks, 132 passed, 0 failed` (`gst-312.txt`) |
| G-st with `--budget` | `run-heavy -- python3 scripts/check_claims.py --self-test --budget 15070` | this Mac | exit 0, `took 142.4 s`, `133 checks, 133 passed, 0 failed` (`gst-budget.txt`) |
| G-cp (C48) | `run-heavy -- python3 gcp.py`: `plant.py --repo <scratch clone of go-shared with the phase's files> gcp-plants.json`, go doc's exit status unread (`        if rc == 0:` made `        if True:`), `want` `FAIL case C48` | this Mac, scratch | exit 0, `CAUGHT go-doc-exit-unread [C48]: FAIL case C48: exit 1; want 1, the two lines, and 1 of 3 pass (got P 1); …`, `plants: 1 run, 1 caught, 0 not caught`; the clone's status unchanged (`gcp/gcp.txt`) |
| Step 6's runs | `consumer.py` | this Mac, scratch | 6.1 the clone holds `938fd19`; 6.2 exit 0; 6.3 the two plants' `FAIL` lines, in the clone and outside every tree; 6.4 nothing changed (below) |
| G-rows | `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md --phase P3c --output <plant.py's P2a pass 3 local output> --output logs/full1.txt` | this Mac | exit 0, `check_rows: 205 rows in the tables, 205 in the map, 143 case rows up to P3c checked, 0 failed` (`grows/grows.txt`); `plant.py` byte-identical to P2a pass 3's (SHA-256 `f7502a9d…`) |
| G-rows' plant | the same command on a scratch copy of the MADR with C84 taken out of H1's P3c row | this Mac, scratch | exit 1, `FAIL C84: in a table, not in the phase map`, `205 rows in the tables, 204 in the map` (`grows/grows-own-plant.txt`) |
| C75's plant | the same command on a scratch copy of the MADR with H1's P2b row moved before P3c's | this Mac, scratch | exit 1, 16 `FAIL` lines (`no case` and `no self-plant` for P2b's eight case rows, `FAIL S6b: no case` first), `151 case rows up to P3c checked, 16 failed` (`grows/grows-c75-plant.txt`) |
| G-rec | `python3 scripts/check_records.py --check-all` | this Mac | exit 0, no output (`gates/gate-rec.txt`, and over the final files `gates-final/gate-rec.txt`, as for the three below); its plant, a broken relative link appended to a scratch clone's `docs/README.md`: exit 1, `broken relative link: docs/README.md:38: no-such-file.md` |
| G-lint | `npx --yes markdownlint-cli2@0.23.2` | this Mac | exit 0, `Linting: 5 files`, `0 issues` (re-run over the final files); its plant, a 213-character line with spaces past column 200 in a scratch clone's `docs/architecture.md`: exit 1, `MD013/line-length Line length [Expected: 200; Actual: 213]` |
| G-disc | `python3 scripts/check_disclosure.py --repo <scratch clone with the phase's files>` | this Mac, scratch | exit 0, `disclosure: 29 files scanned, 0 finding(s), 0 unreadable` (re-run over the final files); its plant, a home path appended to the clone's `scripts/check_claims.py`: exit 1, one finding, `macOS home path` |
| G-red | `python3 ~/.global-git-hooks/github-disclosure.py redact`, no `--apply`, in that clone | this Mac, scratch | `redact: would edit 0 file(s)` (re-run over the final files); its plant, this host's own home path in the copy: `would edit 1 file(s)` |
| Identifiers | the diff searched for the local account name, the host aliases and home-path prefixes, with a control word | this Mac | no hit (exit 1), the control word found |
| G-rev | the coordinator's code review | — | not run by the builder: the coordinator's step |

**T2, `B_claims`** (B2's procedure; `measure.py`, `t2/`): `check_claims.py --self-test --full`, three runs on each host, one
host's runs at a time, never two heavy runs on one host; every run exit 0, `4422 case runs`, `132 checks, 132 passed,
0 failed`.

| Host | Runs (`took`) | `R` | slowest `c = W / R` |
| :--- | :--- | :--- | :--- |
| the Linux machine (`run-on-host --need linux --no-wsl --timeout 21600`; landed on the Linux machine, `transport=rsync`, not WSL) | 1,393.6, 1,393.7, 1,396.3 s | 4,422 | 0.315762 s |
| the Windows laptop (`run-on-host --need windows --timeout 21600`, `python`; `transport=scp+tar unpack=gnu-tar`) | 4,058.1, 4,068.2, 4,040.9 s | 4,422 | 0.919991 s |
| this Mac (Python 3.14.10, `run-heavy --timeout 21600`) | 1,972.0, 1,968.3, 1,968.5 s | 4,422 | 0.445952 s |

The hosts ran in that order, one host's three runs at a time, the script's SHA-256 `b0325b90…` throughout. `c_max` is
the Windows laptop's, 4,068.2 s / 4,422 = 0.919991 s. **`B_claims = 2 × c_max × 90 × 91 = 2 × 0.919991 × 8,190 =
15,069.5 s`, taken as 15,070 s**, T2's P3c budget (P3a's was 3,826 s; P4's CI step limit would be `ceil(15,070 / 60) =
252` minutes, P3d's measurement standing for it). Against P3a's, the cost per case run fell on this Mac (0.468 to
0.446 s) and the Linux machine (0.363 to 0.316 s), where the seam's cache serves most go doc calls, and rose on the
Windows laptop (0.848 to 0.920 s), where the new cases' `--shared` checkouts and child processes cost most; the matrix
grew from 1,260 to 4,422 case runs. Every run on every host was green, so the 31
cases and plants hold on Windows and Linux too: the declaration search, the relative messages under Windows' root
spellings (C55, C80), the stand-in's tree kill (C59, C77) and the `gopls`-free self-test. T2's plant: `--self-test
--budget 0.01`, exit 1, `FAIL self-test: took 142.1 s, budget 0.01 s`, `133 checks, 132 passed, 1 failed`
(`t2-plant.txt`).

**Step 6, the consumer run (C74)** (`consumer.py`, `consumer/`), read-only for gobble-cli's live checkout:

* **6.1 the clone** (`consumer.txt`): `git clone --quiet <the gobble-cli checkout> <scratch>/gs-p3c2/consumer/gobble-p3c`,
  exit 0, then `checkout --quiet --detach 1a9ae0f…` (the live checkout's HEAD), exit 0;
  `git cat-file -e 938fd19^{commit}` in the clone, exit 0. The 0089 pair in the clone: MADR `06c4ad99…`, PLAN
  `eae6ec80…`, at the commit. `git diff --stat 5cc4f77 1a9ae0f -- '*.go'` in the live checkout names no file, so
  every working-tree cite read at `1a9ae0f` reads `5cc4f77`'s Go, as 0089's P0 step 2 asks.
* **6.2 g10** (`consumer/g10.txt`), from the clone's root:
  `python3 <go-shared>/scripts/check_claims.py --symbols --built '' --deleted-at 5cc4f77 docs/decisions/0089-MADR-….md
  docs/decisions/0089-PLAN-….md`: exit 0, no `FAIL` line, first line `check_claims.py: go-shared 313ca28-dirty`;
  `symbols: …0089-MADR…: 54 of 88 pass, 0 skipped, 34 other` and `symbols: …0089-PLAN…: 18 of 21 pass, 3 skipped,
  0 other`: 109 cites, 72 passing, 3 skipped, 34 `OTHER`. The difference from AR3's stand-in (68 passing, 3 skipped, 14
  `OTHER`, at the pair's snapshot `5950258e`/`216a3332`) is the pair's growth since, at `06c4ad99`/`eae6ec80`: every
  `OTHER` cite names another repository's file, acp-go-sdk2's root files (`connection.go`, `agent_gen.go`,
  `observer.go`, `types_gen.go`, `serve.go`, `helpers.go`, `middleware.go`; `.` holds no Go file in gobble-cli) and
  go-llmprovider-sdk's (`llmprovider/…`, no such top-level directory in gobble-cli), and none fails. The three `SKIP`s
  are the PLAN's `subagent/budget.go` `CheckBudget` (built in P1), `agent/agent.go` `Config.MaxToolCalls` and
  `acpserver/minion.go` `canNest` (built in P6).
* **6.3 0089 P0 step 3's S7 plants**, each on a copy of the 0089 MADR with a copy of the PLAN beside it, `--built P0`,
  and, as the brief asks, `--repo self=<the clone>` in every plant run; once with the copies in the clone
  (`plants/`), once outside every tree (`plants-outside/`, `git rev-parse` there exit 128):
  * (a) the Defects table's two `runBatch` rows (D1, D5) moved out of the `938fd19` region, after its `end` marker:
    exit 1 both times, the same two lines, `FAIL <copy>: agent/agent.go runBatch (line 168): no symbol runBatch in agent
    in self's working tree` and the same at line 169; the MADR's summary `52 of 88 pass`. (0089's PLAN text says the
    stand-in saw three `runBatch` cites at record pass 2; the pair at `06c4ad99` holds two in the region.)
  * (b) `CheckBudget` taken out of the names table's P1 row and cited, `` `subagent/budget.go` `CheckBudget` ``, in a
    paragraph after the last region: exit 1 both times, `FAIL <copy of the MADR>: subagent/budget.go CheckBudget (line
    1479): no symbol CheckBudget in subagent in self's working tree`, and the same for the PLAN's own cite of it
    (`plan.md`, line 315), which with no row is read at the working tree instead of skipped (the PLAN's skips 3 to 2).
* **6.4** gobble-cli's live checkout: `git status --porcelain` empty and no `.git/worktrees`, before and after the whole
  run; in the clone and the live checkout, status and `.git/worktrees` the same before and after each of the five runs
  (`unchanged True` on each).

**Docs rows:**

* `docs/architecture.md:252-294` — fixed: the self-test needs `git` and `go`; "The symbol mode, `--symbols`" added (0089's
  g10 invocation, the markers, the names table, `--built`, `--deleted-at`, `--rev`, `--repo self=DIR`, `OTHER` and
  `SKIP`, the go version probe, the pinned environment, the bounds, the output and exits; the Files mode named as P3d's).
* `AGENTS.md:119` — fixed: "(needs `git` and `go`; offline; 0004-MADR A9 and Amendment R)", step 7's sentence.
* `docs/README.md:25` — fixed: the 0004 PLAN row names P3c pass 2.
* `scripts/check_claims.py`'s docstring — fixed: the `--symbols` usage and a paragraph on the mode; `--self-test` exits 2
  without `git` or `go`.
* `README.md` and `docs/README.md` "I want to…" — open, as P3a left them: a row for checking a record's evidence is P3b's,
  with its guide.
* docs: searched `README.md`, `AGENTS.md`, `docs/README.md`, `docs/architecture.md`.

**Not done in this pass:** G-rev (the coordinator's code review), staging and the commit are the coordinator's and the
owner's. P3d is not started.

**Pass count:** P3c pass 2 of at most 2. Built; awaiting the coordinator's review (G-rev), staging, and the owner's commit.

### P3c pass 3 deviation entries (2026-12-18)

* **A third build pass (the "Passes" rule).** The coordinator's code review of pass 2 (G-rev) found a blocker
  (`--repo self=DIR` unchecked), two new-path bugs, two decided-row cases that passed a wrong implementation, and three
  open questions (MADR AR17). The owner ruled, 2026-12-18, the labels exact: **"Pass 3: add 3 rows, fix all
  (Recommended)"**, **"Ratify both; pass 3 follows the order (Recommended)"** and **"Pull in all three"** (option texts
  in MADR AR17). Pass 3 is that ruling's pass and the last: rows C89 to C94 are written first, then built in step 3's
  order, item 9.
* **C55's Outcome is matched as a prefix.** C55's Outcome quotes the line ending `found '{'`; go appends
  ` (and 1 more errors)` after it (pass 2's probe, its execution record's step 0), and pass 2's case asked for a line
  that begins with the Outcome's text. Pass 2 recorded that only in its step 0; it is recorded here as a deviation and
  in a dated MADR note on C55's Outcome. No outcome changes: the case and its plant stand.
* **C47's plant narrowed under A10 (step 5).** C47's Plant cell, "the fence tracking removed", also fails C92: with no
  fence tracked, C92's unclosed backtick fence gives no `FAIL` line. The self-plant becomes the tilde fence's tracking
  removed (`FENCE_RE` matches backticks only), so C47's `~~~go title` fence is read, its `Missing` cite and its
  `at nosuch` marker with it, and C47 fails while C92 holds. A dated note on C47's Plant cell in the MADR.
* **Three new rows laid out so that no existing plant fails them** (A10; read on paper before any code, MADR AR17):
  C90 compares each relative run with its absolute twin (C63's and C66's plants change both alike); C91's inputs pass
  by no fall-back of C54's or C80's (their plants remove those fall-backs); C93 calls the names row's own check directly
  with the tree marked hung, as a timeout marks it (C59's plant, the limit not passed, would fail a real timeout).
* **Ratifications.** The pass-2 entries "C77's fresh `Context` is a fresh cache" and "The order of the work" are marked
  ratified, the ruling quoted, above.
* **Follow-ups outside the record, not built** (MADR AR17): `ABS_PATH_RE` turns a bare `/` in a go message into
  `<abs>`; `SYMBOL_RE` reads `util.go` as `TYPE.NAME`; an unparsed failure in a module whose dependency the cache lacks
  prints go's first warning line rather than go doc's `doc:` line.

### P3c pass 3 execution record (2026-12-18)

**Approval.** The owner's rulings of 2026-12-18 on P3c pass 2's code review, relayed by the coordinator, the labels exact:
**"Pass 3: add 3 rows, fix all (Recommended)"**, **"Ratify both; pass 3 follows the order (Recommended)"** and **"Pull in
all three"** (MADR AR17). P3c build pass 3, a fresh builder, the third and last build pass of P3c, at go-shared `313ca28`
with pass 2's uncommitted work kept. Every output named below is under `<scratch>/gs-p3c3/`, this session's scratch
directory, logs in `logs/`, each with its exit code captured before anything read it. The throwaway drivers there
(`mutrun.py`, `review_mutants.py`, `evidence_c91.py`, `consumer3.py`, `grows3.py`, `measure3.py`, `ident_scan.py`,
`plants_table3.py`, the probes) and pass 2's reused ones (`devrun.py`, `devplants.py`, `gates.py`, `gcp.py`) are not
committed.

**Step 0, the re-ground.** The six files were as pass 2 left them: `git status --short` named exactly
`scripts/check_claims.py`, `AGENTS.md`, `docs/README.md`, `docs/architecture.md` and this pair, at HEAD `313ca28`, and
`scripts/check_claims.py`'s SHA-256 began `b0325b90`. No stop.

**Step 2, the records, before any code.**

* The MADR: Amendment R's status note; rows C89 to C94 in AR10's table, each with its ruling quoted; dated notes on AR4
  (exits), AR5 step 2 (C92's opener and unclosed fence), AR6 (C93), AR7 (C89 and C90's normaliser, C91's forms, C93's
  bounds), AR10's fixtures (`gdep`, C90's directory); notes on C47's Plant cell (A10), C55's Outcome, C65's and C77's
  Test cells; T2's `R_final`; AR12's six inputs; AR13's pass-3 counts block; H1's P3c row and its dated note; AR17; the
  matrix consequence.
* This PLAN: P3c's Rows (37 cases), Files, step 1's fixture, step 3's item 9, G-st, T2's formula, Passes and Size; P3d's
  step 0.1, step 2, G-st and T2; the two pass-2 entries marked ratified; the `allow_abbrev=False` entry's claims-mode
  sentence; the pass 3 deviation entries above; this heading.
* `G-rec` (`logs/s2-grec.txt`): exit 0. `G-rows --phase P3c` over pass 2's outputs (`logs/s2-grows.txt`): exit 1,
  `211 rows in the tables, 211 in the map, 149 case rows up to P3c checked, 12 failed`, the twelve lines `FAIL C89: no
  case` and `FAIL C89: no self-plant` to C94: the record holds together, and the six rows have no case yet.
* **Read on paper against every P3c plant, before any code.** Four collisions, each settled in the rows before the code
  (the deviation entries above): C90 compares outputs, so C63's and C66's plants leave it; C91's inputs pass by no
  fall-back of C54's or C80's; C93 calls the own check directly, so C59's plant leaves it; C47's plant narrowed to the
  tilde fence, since every fence untracked also failed C92 (`logs/mut-c47-original.txt`: under the original plant C47
  fails, and so does C92, `T 2 (got 3)` and no fence line).
* **C90's row amended during the build, before its self-test.** The first form of C90's case (three absolute twins,
  `--rev self=<third>`) took 5.6 s a run, 18 temporary clones; the row and the case now use `--rev self=<first>`, so one
  checkout of `gofix` serves the region, `--deleted-at` and `--rev`, and one absolute run for all three relative runs:
  8 clones, 2.8 s. The outcome is the same; the red was shown on the first form (`logs/red-c90.txt`) and on the second
  by its plant (`logs/st-c90.txt`).

**Step 3, the build, in item 9's order; one build item, one self-test** (`run-heavy -- python3 scripts/check_claims.py
--self-test`, this Mac). Each case was written first and run alone against the code before its fix (`devrun.py`).

| Item | Red first, against the code before the fix | The fix | Self-test after it |
| :--- | :--- | :--- | :--- |
| C89 | `logs/red-c89.txt`: `--repo self=<missing>`: exit 0, every cite `OTHER`, no stderr: the review's blocker | `repo_problem` and `symbol_options`, the normaliser, called where the symbol mode's options are built; `self_checkout` takes git's spelling of `self`'s top level from it | `st-c89.txt`: exit 0, `134 checks, 134 passed`, 136.9 s |
| C90 | `logs/red-c90.txt`: the relative run's lines `cannot check out <rev> of self: fatal: repository 'gofix' does not exist` (and `of other`) on every read at a revision, where the absolute run prints only `Missing`'s line | `repo_path`: each `--repo` and `--search` path `Path(value).resolve()`, once | `st-c90.txt`: exit 0, `136 checks, 136 passed`, 141.0 s |
| C91 | `logs/red-c91.txt`: each of the three cites `FAIL …: go doc: go: module lookup disabled by GOPROXY=off` | `go_doc` returns the whole standard error as the text its forms are read from, the first line kept for an unparsed failure; `judge` reads `no symbol`, `no method or field` and `no such package` from it. C54's and C80's plant anchors follow the rename (`in forms`), the plants unchanged | `st-c91.txt`: exit 0, `138 checks, 138 passed`, 142.2 s |
| C92 | `logs/red-c92.txt`: exit 0, no line, `T 2 (got 1)`: the inline-code line opened a fence | the opener rule (a backtick fence's info string holds no backtick); the fence keeps its opening line; the end-of-record `FAIL`. C47's plant narrowed | `st-c92.txt`: exit 0, `140 checks, 140 passed`, 142.7 s |
| C93 | `logs/red-c93.txt`: `[('pass', None), ('pass', None)]`: the marked-hung check passed by the `_test.go` search | `own()` searches the `_test.go` files only when `not tree.go_hung` | `st-c93.txt`: exit 0, `142 checks, 142 passed`, 149.0 s |
| C94 | `logs/red-c94.txt`: exit 1, `names row: Helper in p is also on line 11 of <rec>` | `run_symbols` refuses a record whose `normcase(realpath)` it has seen (this folds no case on macOS; the follow-up below compares file identity) | `st-c94.txt`: exit 0, `144 checks, 144 passed`, 145.4 s |
| C65 | the tightened case on the review's `mut65.py` (`logs/red-c65-mut65.txt`): `FAIL: ['--built', 'P1']: … stderr 'check_claims.py: a flag goes only with --symbols'`, where pass 2's case holds; each of the mutant's two edits applied alone to the current script (`logs/red-c65-edits.txt`) fails it on `--format` and on `--built`; on the current code it holds | none: the code names each flag; the case was the defect | `st-c65.txt`: exit 0, `144 checks, 144 passed`, 147.3 s |
| C77 | the tightened case on the review's `mut77.py` (`logs/red-c77-mut77.txt`): `the third call served from the cache: False`, where pass 2's case holds; the lookup removed from the current script (`logs/red-c77-edit.txt`): the same | none: the seam serves the cache; the case was the defect | `st-c77.txt`: exit 0, `144 checks, 144 passed`, 146.9 s |

Each new plant was also run against its neighbours before its self-test (`devplants.py`; `logs/devplants-c91.txt`,
`-c92.txt`, `-c93.txt`, `-c94.txt`): each caught by its own case alone; C59's plant leaves C93 holding, and C54's and
C80's leave C91. Then the script's docstring gained the new exits (no plant's anchor touched); every run below is at
SHA-256 `387a7906…`.

**C91's other forms under the warning, outside the self-test** (`evidence_c91.py`, `logs/evidence-c91.txt`): a scratch
module requiring `example.com/dep`, `GOMODCACHE` empty: `p/w_windows.go` `WinOnly`, `p/p.go` `T.E` and `tagonly/t.go` `W`
pass; `Missing`, `T.Nope` and `tagonly/t.go` `Nope` fail with their own forms (`… (no package for this system; its files
searched)` for the last); `syntax/s.go` `S` is `FAIL …: go doc: go: module lookup disabled by GOPROXY=off`, the
follow-up the deviation entries name.

**Step 4, the full matrix** (`logs/full1.txt`, `run-heavy --timeout 14400 -- python3 scripts/check_claims.py --self-test
--full`): exit 0, `took 2330.0 s`, `5256 case runs` (72 × 73), `144 checks, 144 passed, 0 failed`. Every one of the 72
`ok self-plant` lines ends `71 other case(s) hold`. The rows this pass added or changed, under their own plants:

| Row | Its case's report under its own plant (`full1.txt`) | Other cases holding |
| :--- | :--- | :--- |
| C47 | exit 1; want 0, no line, T 2 (got 3); FAIL lines ["FAIL <gofix>/c47.md: p/p.go Missing (line 11): no symbol Missing in p in self's working tree", 'FAIL <gofix>/c47.md: line 12: history region opened here is not closed', 'FAIL <gofix>/c47.md: p/p.go g (line 15): revision nosuch not in self'] | 71 |
| C54 | exit 1; want 1, the record's summary line and the lines ["FAIL …: p/w_windows.go NotThere (line 7): no symbol NotThere in p in self's working tree"], got ["FAIL <gofix>/c54.md: p/w_windows.go WinOnly (line 3): no symbol WinOnly in p in self's working tree", "FAIL <gofix>/c54.md: p/tag.go Tagged (line 5): no symbol Tagged in p… | 71 |
| C65 | ['--symbols', '--built', 'P1,phase2']: exit 1; want 2, stderr naming 'phase2', nothing checked; FAIL lines ['FAIL --built: P1 is no phase heading of the records named', 'FAIL --built: phase2 is no phase heading of the records named'] | 71 |
| C77 | the stand-in ran 1 times (want 2); the real go's entries [60.0, 120.0] (want [60.0, 120.0]); the third call served from the cache: True (want True); FAIL lines [] | 71 |
| C80 | exit 1; want 1, Nope's line, at most C55's syntax line, no leak (leaked 0); FAIL lines ['FAIL <gofix>/c80.md: tagonly/t.go W (line 3): go doc: doc: no such package: tagonly', 'FAIL <gofix>/c80.md: tagonly/gone.go W (line 5): go doc: doc: no such package: tagonly', 'FAIL <gofix>/c80.md: tagonly/t.go Nope (line 7): go doc: doc:… | 71 |
| C89 | --repo self=<tmp>/c89-nosuch: exit 0; want 2, only 'check_claims.py: --repo self=<tmp>/c89-nosuch: no such directory', nothing checked; FAIL lines [] | 71 |
| C90 | ['--repo', 'self=gofix', '--repo', 'other=other']: exit 1, the absolute run's 1; want its output, its FAIL lines ['FAIL <gofix>/c90.md: p/p.go Missing (line 27): no symbol Missing in p at self <rev>']; FAIL lines ["FAIL <gofix>/c90.md: line 11: names row: Package p: cannot check out <rev> of self: fatal: repository 'gofix' do… | 71 |
| C91 | exit 1; want 1, the record's summary line and the lines ["FAIL …: p/p.go Missing (line 5): no symbol Missing in p in self's working tree", "FAIL …: p/p.go T.Nope (line 7): no method or field T.Nope in p in self's working tree"], got ['FAIL <gdep>/c91.md: p/p.go T.E (line 3): go doc: go: module lookup disabled by GOPROXY=off',… | 71 |
| C92 | exit 0; want 1, only ['FAIL <gofix>/c92.md: line 9: code fence opened here is not closed'], T 2 (got 2), no line naming Missing; FAIL lines [] | 71 |
| C93 | the own check, go marked hung and not: [('pass', None), ('pass', None)]; want [('fail', 'names row: helperOnlyInTest is built in P1, which is built, but not run: go doc timed out after 2 s earlier in this tree'), ('pass', None)]; FAIL lines [] | 71 |
| C94 | <gofix>/c94.md after <gofix>/c94.md: exit 1; want 2, only 'check_claims.py: <gofix>/c94.md: named twice (the same file as <gofix>/c94.md)', nothing checked; FAIL lines ['FAIL <gofix>/c94.md: line 11: names row: Helper in p is also on line 11 of <gofix>/c94.md', 'FAIL <gofix>/c94.md: line 11: names row: Helper in p is also on … | 71 |

**Step 5, G-st** (this Mac): `python3` 3.14.10, exit 0, `took 150.8 s`, `258 case runs`, `144 checks, 144 passed, 0
failed` (`logs/gst-python3.txt`); `python3.12` 3.12.15, exit 0, `took 146.2 s`, the same counts (`logs/gst-312.txt`);
`--self-test --budget B_claims` not run in pass 3: it waited for this Mac's T2, which was stopped (step 6); the follow-up's record carries it.

**Step 6, T2, `B_claims`** (B2's procedure; `measure3.py`, `t2/`): three runs on each host, one host's runs at a time,
the hosts in the order below, never two heavy runs on one host; the script's SHA-256 `387a7906…` throughout; every run
exit 0, `5256 case runs`, `144 checks, 144 passed, 0 failed`.

| Host | Runs (took) | `c` of the slowest run |
| :--- | :--- | :--- |
| the Linux machine (`run-on-host --need linux --no-wsl`, rsync) | 1,600.8, 1,603.3, 1,601.0 s | 1,603.3 / 5,256 = 0.305042 s |
| the Windows laptop (`run-on-host --need windows`, scp+tar) | 5,302.8, 5,256.2, 5,267.0 s | 5,302.8 / 5,256 = 1.008904 s |
| this macOS machine (`run-heavy`) | 2,285.1 s (run 1); runs 2 and 3 not made: the coordinator stopped the driver after run 1 | — |

No `c_max` or `B_claims` is taken from these runs. The follow-up below changes the script, and T2 measures the committed
script: all of this T2 is superseded by the follow-up's (its execution record).

**Step 7, the consumer run (C74)** (`consumer3.py`, `consumer/`, `logs/consumer.txt`; a first run during step 4, at the
same SHA, gave the same lines, `logs/consumer-early.txt`), read-only for gobble-cli's live checkout:

* **6.1** a local clone of the checkout, detached at `1a9ae0f…` (its HEAD); `cat-file -e 938fd19^{commit}` exit 0; the
  0089 pair `06c4ad99…` and `eae6ec80…`, as pass 2's.
* **6.2 g10**, from the clone's root, `--symbols --built '' --deleted-at 5cc4f77` over both records: exit 0, no `FAIL`;
  MADR `54 of 88 pass, 0 skipped, 34 other`, PLAN `18 of 21 pass, 3 skipped, 0 other`, as pass 2's.
* **A relative `--repo self=`** (new): `--repo self=.` from the clone's root, and `--repo self=gobble-p3c` from its parent
  with the records named relative to it: each exit 0, its output identical to the same run with the clone's absolute
  path (`identical: True`).
* **A missing `--repo self=`** (new): `--repo self=<scratch>/no-such-checkout`: exit 2, one stderr line,
  `check_claims.py: --repo self=<…>/no-such-checkout: no such directory`, no `symbols:` line.
* **6.3 the S7 plants**, `--built P0 --repo self=<the clone>`, in the clone and outside every tree (`rev-parse` exit
  128 there): (a) exit 1 both times, `agent/agent.go runBatch (line 168)` and `(line 169)`: `no symbol runBatch in agent
  in self's working tree`; (b) exit 1 both times, `subagent/budget.go CheckBudget (line 1479)` in the MADR copy and
  `(line 315)` in the PLAN: `no symbol CheckBudget in subagent in self's working tree`. As pass 2's.
* **6.4** the live checkout's `git status --porcelain` empty and no `.git/worktrees`, before and after the whole run; the
  clone's and the live checkout's state the same around each run (`unchanged True` on each).

**Step 8, the gates.**

| Gate | Command | Host | Result |
| :--- | :--- | :--- | :--- |
| G-st | as step 5 | this Mac | exit 0, 144 of 144, under `python3` and `python3.12`; `--budget` not run (the follow-up's) |
| G-cp (C48) | `run-heavy -- python3 gcp.py`: pass 2's `gcp-plants.json` (`        if rc == 0:` made `        if True:`, the anchor still unique) through `plant.py` on a scratch clone holding the phase's files | this Mac, scratch | exit 0, `CAUGHT go-doc-exit-unread [C48]: FAIL case C48: exit 1; want 1, the two lines, and 1 of 3 pass (got P 1); …`, `plants: 1 run, 1 caught, 0 not caught`, the clone's status unchanged (`gcp/gcp.txt`) |
| Step 6 (consumer) | `consumer3.py` | this Mac, scratch | as step 7 above |
| G-rows | `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md --phase P3c --output <plant.py's P2a pass 3 local output> --output logs/full1.txt` | this Mac | exit 0, `check_rows: 211 rows in the tables, 211 in the map, 149 case rows up to P3c checked, 0 failed` (`grows/grows.txt`); `scripts/plant.py` (`f7502a9d…`) and `tools/check_rows.py` unchanged |
| G-rows' plant | the same on a scratch copy with C84 taken out of H1's P3c row | this Mac, scratch | exit 1, `FAIL C84: in a table, not in the phase map`, `211 rows in the tables, 210 in the map` |
| C75's plant | the same on a scratch copy with H1's P2b row before P3c's | this Mac, scratch | exit 1, 16 `FAIL` lines (`no case` and `no self-plant` for P2b's eight case rows), `157 case rows up to P3c checked, 16 failed` |
| G-rec | `python3 scripts/check_records.py --check-all` | this Mac | exit 0; its plant, a broken link appended to a scratch clone's `docs/README.md`: exit 1, `broken relative link: docs/README.md:38: no-such-file.md` |
| G-lint | `npx --yes markdownlint-cli2@0.23.2` | this Mac | exit 0, `Linting: 5 files`, `Summary: 0 issues in 0 files`; its plant, a 213-character line in a scratch clone's `docs/architecture.md`: exit 1, `MD013/line-length … [Expected: 200; Actual: 213]` |
| G-disc | `python3 scripts/check_disclosure.py --repo <scratch clone with the phase's files>` | this Mac, scratch | exit 0, `disclosure: 29 files scanned, 0 finding(s), 0 unreadable`; its plant, a home path appended to the clone's `scripts/check_claims.py`: exit 1, one finding, `macOS home path` |
| G-red | `python3 ~/.global-git-hooks/github-disclosure.py redact`, no `--apply`, in that clone | this Mac, scratch | exit 0, `redact: would edit 0 file(s)`; its plant: `would edit 1 file(s)` |
| Identifiers | `ident_scan.py`: the added lines of `git diff 313ca28` over the six files, searched for the local account name, this host's short name, the fleet's host aliases and home and temporary-directory prefixes, with a control word | this Mac | exit 0, no hit in 2,366 added lines, the control word in 61 (`logs/ident.txt`); its plant, the same scan of the G-disc plant clone: exit 1, 2 hits (`logs/ident-plant.txt`) |
| G-rev | the coordinator's code review | — | not run by the builder |

The first `gates.py` run was given a relative output directory, and G-disc and its plant exited 2 on a doubled path
(`can't open file …/gates/gates-clone/gates/gates-clone/scripts/…`): a driver argument error, not a gate result. It was
re-run with the absolute directory (`logs/gates.txt`, the lines above).

**Docs rows:**

* `docs/architecture.md:256-303` — fixed: the symbol mode's fences (an unclosed one fails; inline code in three
  backticks opens no fence), go doc's verdict from every stderr line, a names row's timeout, the repository paths
  resolved and checked, and the exits (1: a fence left open; 2: a `--repo` DIR that cannot be used, a record named
  twice).
* `docs/README.md:24-25` — fixed: the 0004 MADR row names rows C46 to C94 and P3c build pass 3; the PLAN row names pass 3.
* `scripts/check_claims.py`'s docstring — fixed: the new exits, the resolved repository paths, go doc's stderr.
* `AGENTS.md:119` — unchanged: its pre-add sentence states no count and no behaviour this pass moves.
* docs: searched `README.md`, `AGENTS.md`, `docs/README.md`, `docs/architecture.md`.

**Counts changed in the record this pass:** MADR AR13's new block (Amendment R rows 54 → 60; case rows 43 → 49; P3c's
31 → 37; decided 47 → 53; H1 205 → 211; `check_claims.py` case rows 90 → 96; `R_final` `90 × 91` = 8,190 → `96 × 97` =
9,312; P3c's matrix `31 × 32` → `37 × 38`; G-st after P3c 132 (133) → 144 (145), after P3d 156 (157) → 168 (169); a
`--full` run after P3c 4,422 → 5,256 case runs); T2's row; H1's P3c row and note (211 rows, 96 case rows); AR17's
counts; the Consequences' matrix; this PLAN's P3c Rows (31 → 37), G-st (144, 145), T2's `B_claims` formula (`96 × 97`),
Size (37); P3d's step 0.1 (144), step 2 (144), G-st (168, 169), T2's formula (`96 × 97`); `docs/README.md`'s rows;
`B_claims` not set in pass 3 (the follow-up's).

**Not done in this pass:** G-rev (the coordinator's code review), staging and the commit are the coordinator's and the
owner's. The three follow-ups outside the record are not built. P3d is not started.

**Pass count:** P3c pass 3, the third and last build pass, under the owner's ruling. Built; its code review (G-rev)
found no blocker and led to the follow-up below. The docs gates above ran before this record was appended; the
follow-up's gates run over the final files.

### P3c pass 3 follow-up entry (2026-12-18)

* **The ruling.** The coordinator's code review of pass 3 (G-rev) found no blocker. Its Important finding 1: C93's case
  only pre-marks the tree, so a guard keyed on the reason text passes it while a real go doc timeout becomes a pass. Its
  Minor finding 3: C94 compares `os.path.normcase(os.path.realpath(…))`, which folds no case on macOS, so `--symbols
  rec.md REC.md` on a case-insensitive file system exits 1, not 2. The owner ruled, 2026-12-18, the label exact: **"Fix
  now; full re-runs (Recommended)"**, whose text was: "A short follow-up adds a C93 case where go doc really times out,
  and makes C94 compare file identity rather than spelling. Each new case must catch a planted break. Then the full
  planted-break run, three self-test runs on each machine, and the gobble 0089 records run again. … P3c then commits
  with every row tested." This is a follow-up inside pass 3 under that ruling, not a fourth build pass.
* **What it builds** (MADR C93's and C94's Test notes, AR17's follow-up paragraph): C93's third leg, go doc itself
  timing out through a stand-in seam on an unmarked tree; C94's comparison by file identity (`os.stat`'s `st_dev` and
  `st_ino`) and its third run, made where the file system folds case. Each leg is written first and seen red before its
  fix: C94's against pass 3's code on this macOS machine; C93's, whose code is already right, against the review's
  mutant (the guard keyed on the reason text) and against C93's own plant, on copies. Then the fix (C94 only), then one
  `--self-test`.
* **What it runs again:** the full matrix, every plant caught by its own case alone; G-st under `python3` and
  `python3.12`; T2, three runs on each host, one host at a time, with `c_max` and `B_claims` by this phase's formula; the
  budget plant and G-st with `--budget B_claims`; the consumer run (step 6); every gate with its plant. Pass 3's T2 is
  superseded in full: T2 measures the committed script.
* **Counts:** unchanged. Both legs belong to existing cases, so the cases (72), the self-plants (72), G-st `144 checks`
  (145 with `--budget`) and a `--full` run's 5,256 case runs stand; AR13's pass-3 block stands.
* **Follow-ups outside the record, not built:**
  * A git timeout while `--repo self=DIR` is checked (`repo_problem`, `scripts/check_claims.py`) prints
    `check_claims.py: --repo self=DIR: <git's timeout>, finding the record's top-level`, which names
    the record's top level, not DIR. It fails closed (the review's Minor finding 4).
  * `pairs()` keeps only the last of a repeated name, so `--repo self=<missing> --repo self=<good>` drops the first value
    unchecked and runs. Pre-existing (the review's Minor finding 5).
  * C91 pins two of its three forms. Its `no such package` form under go's warning is unpinned: an input that reaches it
    passes by C80's fall-back, so C80's plant would fail C91 too, and a plant fails its own case alone (A10; the review's
    Minor finding 2).
  * C94 takes `st_ino` as the file system reports it. A file system that reports 0 for every file would make two
    different records one, and the run would exit 2 naming the second. It fails closed (found in this follow-up).
  * Pass 3's three stand: `ABS_PATH_RE` turns a bare `/` in a go message into `<abs>`; `SYMBOL_RE` reads `util.go` as
    `TYPE.NAME`; an unparsed failure in a module whose dependency the cache lacks prints go's first warning line rather
    than go doc's `doc:` line.

### P3c pass 3 follow-up execution record (2026-12-18)

**Approval.** The owner's ruling of 2026-12-18 on the code review of P3c pass 3, relayed by the coordinator, the label
exact: **"Fix now; full re-runs (Recommended)"** (the follow-up entry above; MADR AR17's follow-up paragraph). A fresh
builder, at go-shared `313ca28` with pass 3's uncommitted work kept. Every output named below is under
`<scratch>/gs-p3c3f/`, this session's scratch directory, logs in `logs/`, each with its exit code captured before
anything read it. The throwaway drivers there (`assemble3.py`, `fill3f.py`, `fillgates.py`, `measure3f.py`,
`plants_table3f.py`, `waitfile.py`, the `spec-*.json` files) and the earlier ones reused (`mutrun.py`, `consumer3.py`, `grows3.py`, `ident_scan.py` from pass 3;
`devrun.py`, `gates.py`, `gcp.py`, `consumer.py`, `plants_table.py` from pass 2) are not committed.

**Step 1, the re-ground.** `git status --porcelain` named exactly `scripts/check_claims.py`, `AGENTS.md`,
`docs/README.md`, `docs/architecture.md` and this pair, on `main` at HEAD `313ca28`; `scripts/check_claims.py`'s SHA-256
began `387a7906`; `run-heavy --status` showed no run on this Mac. Pass 3's T2 driver on this Mac had been stopped by the
coordinator after its first run. No stop.

**Step 2, the records, before any code.**

* The MADR: Amendment R's status gains a dated follow-up note; AR4's exits a note (C94's "the same file" is the same file
  by identity); C93's Test cell a dated note (its third leg), the ruling quoted; C94's Outcome its "compared once
  resolved" struck for "compared by identity", and its Test cell a dated note (the identity rule, its third run), the
  ruling quoted; AR17's C93 bullet a note, and a follow-up paragraph quoting the ruling, with the counts unchanged.
* This PLAN: pass 3's execution record appended from its builder's draft, its placeholders filled (its T2 marked
  superseded; its `--budget` and `B_claims` the follow-up's), with C90's amendment from 18 clones to 8 in its step 2; the
  follow-up entry; this record.
* `G-rec` (`logs/s2-grec.txt`): exit 0.

**Step 3, the two legs; each written first and seen red, then its fix, then one self-test** (`run-heavy --
python3 scripts/check_claims.py --self-test`, this Mac).

| Leg | Red first | The fix | Self-test after it |
| :--- | :--- | :--- | :--- |
| C93, go doc itself times out | the code is right, so the leg was run against copies (`mutrun.py`, `logs/red-c93.txt`): the review's mutant (the guard `not (why or "").startswith("not run")`) fails C93, `got [('fail', … not run: go doc timed out after 2 s earlier in this tree'), ('pass', None), ('pass', None)]`, while C64, C59 and C50 hold; C93's own plant (the guard removed) fails C93, `[('pass', None), ('pass', None), ('pass', None)]`; under C59's plant (the limit not passed) and C77's (store always) C93 holds; on the current code C93, C59 and C64 hold. Pass 3's case on the same mutant holds (`logs/red-c93-oldcase.txt`): the new leg is what catches it | none: the case swaps the seam (`tool_call`) for a stand-in that answers `doc` with `timed out after 2 s` on an unmarked tree, and puts it back | `logs/st-c93.txt`: exit 0, `144 checks, 144 passed`, 148.8 s |
| C94, the upper-case name | `devrun.py C94` on the script with the new run and pass 3's comparison (`logs/red-c94.txt`): exit 1, `FAIL …/records/C94.MD: line 11: names row: Helper in p is also on line 11 of …/records/c94.md`, where 2 and one stderr line are wanted. This Mac's file system folds case, so the run was made | `run_symbols` compares each record's `os.stat` (`st_dev`, `st_ino`), not `os.path.normcase(os.path.realpath(…))`; C94's plant anchor unchanged. Then C94, C82 and C2 hold (`logs/dev-c94.txt`) | `logs/st-c94.txt`: exit 0, `144 checks, 144 passed`, 149.1 s; `ok case C94` with no note: the upper-case run made |

`docs/architecture.md`'s exits gained "(the same file by identity, however it is spelled)". Every run below is at
SHA-256 `cf33b307…`, the script's final bytes.

**Step 4, the full matrix** (`logs/full1.txt`, `run-heavy --timeout 14400 -- python3 scripts/check_claims.py --self-test
--full`): exit 0, `took 2301.4 s`, `5256 case runs`, `144 checks, 144 passed, 0 failed`; 72 `ok case` lines, and every
one of the 72 `ok self-plant` lines ends `71 other case(s) hold`. The rows this follow-up touches, and the two plants
its C93 leg was laid out against:

| Row | Its case's report under its own plant (`full1.txt`) | Other cases holding |
| :--- | :--- | :--- |
| C59 | exit 1; want 1, F timed out, G not run, the region's F checked; FAIL lines ["FAIL <gofix>/c59.md: p/gone.go F (line 3): no symbol F in p in self's working tree"] | 71 |
| C77 | the stand-in ran 1 times (want 2); the real go's entries [60.0, 120.0] (want [60.0, 120.0]); the third call served from the cache: True (want True); FAIL lines [] | 71 |
| C93 | the own check, go marked hung, not, and go doc timing out: [('pass', None), ('pass', None), ('pass', None)], the last tree marked 'go doc timed out after 2 s'; want [('fail', 'names row: helperOnlyInTest is built in P1, which is built, but not run: go doc timed out after 2 s earlier in this tree'), ('pass', None), ('fail', 'n… | 71 |
| C94 | <gofix>/c94.md after <gofix>/c94.md: exit 1; want 2, only 'check_claims.py: <gofix>/c94.md: named twice (the same file as <gofix>/c94.md)', nothing checked; FAIL lines ['FAIL <gofix>/c94.md: line 11: names row: Helper in p is also on line 11 of <gofix>/c94.md', 'FAIL <gofix>/c94.md: line 11: names row: Helper in p is also on … | 71 |

**Step 5, G-st** (this Mac): `python3` 3.14.10, exit 0, `took 144.5 s`, `258 case runs`, `144 checks, 144 passed, 0
failed` (`logs/gst-python3.txt`); `python3.12` 3.12.15, exit 0, `took 145.2 s`, the same counts (`logs/gst-312.txt`).
T2's plant, `--self-test --budget 0.01` (`logs/t2-plant.txt`, after step 6): exit 1, `FAIL self-test: took 149.4 s,
budget 0.01 s`, `145 checks, 144 passed, 1 failed`; G-st with `--budget 18461` (`logs/gst-budget.txt`): exit 0, `took
150.8 s`, `145 checks, 145 passed, 0 failed`.

**Step 6, T2, `B_claims`** (B2's procedure; `measure3f.py`, `t2/`): three runs on each host, one host's runs at a time,
in the order below, never two heavy runs on one host. Before each run the driver checked the script's SHA-256
(`cf33b307…`); before each remote host's runs, `git hash-object scripts/check_claims.py` there gave the local blob
(`af577054…`; `logs/hash-linux.txt`, `logs/hash-windows.txt`). Every run exit 0, `5256 case runs`, `144 checks, 144
passed, 0 failed`.

| Host | Runs (took) | `c` of the slowest run |
| :--- | :--- | :--- |
| this macOS machine (`run-heavy`) | 2,307.8, 2,328.1, 2,375.0 s | 2,375.0 / 5,256 = 0.451865 s |
| the Linux machine (`run-on-host --need linux --no-wsl`, rsync, landed on the Linux machine) | 1,590.3, 1,591.3, 1,592.9 s | 1,592.9 / 5,256 = 0.303063 s |
| the Windows laptop (`run-on-host --need windows`, scp+tar, landed on the Windows laptop) | 5,205.1, 5,206.4, 5,209.8 s | 5,209.8 / 5,256 = 0.991210 s |

`c_max` is the Windows laptop's, 5,209.8 s / 5,256 = 0.991210 s. **`B_claims = 2 × c_max × 96 × 97 = 2 × 0.991210 ×
9,312 = 18,460.3 s`, taken as 18,461 s**, T2's P3c budget (pass 2's was 15,070 s; P4's CI step limit would be
`ceil(18,461 / 60) = 308` minutes). No `"ran":false` line and no fall-back to another host in any run. Every run on every
host was green, so the 72 cases and plants hold on all three systems, C93's stand-in seam and C94's identity rule
included.

C94's upper-case run was made on this Mac and the Windows laptop (`ok case C94`), and not on the Linux machine (`ok case
C94: the upper-case run not made: this file system does not fold case`).

**Step 7, the consumer run (C74)** (`consumer3.py`, `consumer/`, `logs/consumer.txt`), read-only for gobble-cli's live
checkout:

* **6.1** a local clone of the checkout, detached at `1a9ae0f…` (its HEAD); `cat-file -e 938fd19^{commit}` exit 0; the
  0089 pair `06c4ad99…` and `eae6ec80…`.
* **6.2 g10**, from the clone's root, `--symbols --built '' --deleted-at 5cc4f77` over both records: exit 0, no `FAIL`,
  first line `check_claims.py: go-shared 313ca28-dirty`; MADR `54 of 88 pass, 0 skipped, 34 other`, PLAN `18 of 21 pass,
  3 skipped, 0 other`, as pass 3's.
* **A relative `--repo self=`**: `--repo self=.` from the clone's root, and `--repo self=gobble-p3c` from its parent with
  the records named relative to it: each exit 0, its output identical to the same run with the clone's absolute path
  (`identical True`).
* **A missing `--repo self=`**: exit 2, one stderr line, `check_claims.py: --repo self=<…>/no-such-checkout: no such
  directory`, no `symbols:` line.
* **6.3 the S7 plants**, `--built P0 --repo self=<the clone>`, in the clone and outside every tree (`rev-parse` exit
  128 there): (a) exit 1 both times, `agent/agent.go runBatch (line 168)` and `(line 169)`: `no symbol runBatch in agent
  in self's working tree`; (b) exit 1 both times, `subagent/budget.go CheckBudget (line 1479)` in the MADR copy and
  `(line 315)` in the PLAN: `no symbol CheckBudget in subagent in self's working tree`. As pass 3's.
* **6.4** the live checkout's `git status --porcelain` empty and no `.git/worktrees`, before and after the whole run;
  the clone's and the live checkout's state the same around each run (`unchanged True` on each).

**Step 8, the gates** (over the final files, after this record and the README row were written).

| Gate | Command | Host | Result |
| :--- | :--- | :--- | :--- |
| G-st | as step 5 | this Mac | exit 0, 144 of 144, under `python3` and `python3.12`; with `--budget 18461`, exit 0, 145 of 145 |
| G-cp (C48) | `run-heavy -- python3 gcp.py`: pass 2's `gcp-plants.json` (`        if rc == 0:` made `        if True:`, the anchor still unique) through `plant.py` on a scratch clone holding the phase's files | this Mac, scratch | exit 0, `CAUGHT go-doc-exit-unread [C48]: FAIL case C48: exit 1; want 1, the two lines, and 1 of 3 pass (got P 1); …`, `plants: 1 run, 1 caught, 0 not caught`, the clone's status unchanged (`gcp/gcp.txt`) |
| Step 6 (consumer) | `consumer3.py` | this Mac, scratch | as step 7 above |
| G-rows | `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md --phase P3c --output <plant.py's P2a pass 3 local output> --output logs/full1.txt` | this Mac | exit 0, `check_rows: 211 rows in the tables, 211 in the map, 149 case rows up to P3c checked, 0 failed` (`grows/grows.txt`); `scripts/plant.py` (`f7502a9d…`) and `tools/check_rows.py` (`923bd393…`) unchanged |
| G-rows' plant | the same on a scratch copy with C84 taken out of H1's P3c row | this Mac, scratch | exit 1, `FAIL C84: in a table, not in the phase map`, `211 rows in the tables, 210 in the map` |
| C75's plant | the same on a scratch copy with H1's P2b row before P3c's | this Mac, scratch | exit 1, 16 `FAIL` lines (`no case` and `no self-plant` for P2b's eight case rows), `157 case rows up to P3c checked, 16 failed` |
| G-rec | `python3 scripts/check_records.py --check-all` | this Mac | exit 0; its plant, a broken link appended to a scratch clone's `docs/README.md`: exit 1, `broken relative link: docs/README.md:38: no-such-file.md` |
| G-lint | `npx --yes markdownlint-cli2@0.23.2` | this Mac | exit 0, `Linting: 5 files`, `Summary: 0 issues in 0 files`; its plant, a 213-character line in a scratch clone's `docs/architecture.md`: exit 1, `MD013/line-length … [Expected: 200; Actual: 213]` |
| G-disc | `python3 scripts/check_disclosure.py --repo <scratch clone with the phase's files>` | this Mac, scratch | exit 0, `disclosure: 29 files scanned, 0 finding(s), 0 unreadable`; its plant, a home path appended to the clone's `scripts/check_claims.py`: exit 1, one finding, `macOS home path` |
| G-red | `python3 ~/.global-git-hooks/github-disclosure.py redact`, no `--apply`, in that clone | this Mac, scratch | exit 0, `redact: would edit 0 file(s)`; its plant: `would edit 1 file(s)` |
| Identifiers | `ident_scan.py`: the added lines of `git diff 313ca28` over the six files, searched for the local account name, this host's short name, the fleet's host aliases and home and temporary-directory prefixes, with a control word | this Mac | exit 0, no hit in 2,733 added lines, the control word in 84 (`logs/ident.txt`); its plant, the same scan of the G-disc plant clone: exit 1, 2 hits (`logs/ident-plant.txt`) |
| G-rev | the coordinator's code review | — | not run by the builder |

**Docs rows:**

* `docs/architecture.md:298-299` — fixed: a record named twice is the same file by identity, however it is spelled.
* `docs/README.md:25` — fixed: the 0004 PLAN row names the follow-up and `B_claims`.
* `scripts/check_claims.py`'s docstring — unchanged: it names "a record named twice" and no comparison rule.
* `AGENTS.md:119` — unchanged: its pre-add sentence states no count and no behaviour this follow-up moves.
* docs: searched `README.md`, `AGENTS.md`, `docs/README.md`, `docs/architecture.md`.

**Counts:** unchanged by the follow-up: 72 cases and 72 self-plants, G-st `144 checks` (145 with `--budget`), a `--full`
run's 5,256 case runs, AR13's pass-3 block, H1's 211 rows. Set: `B_claims`, T2's P3c budget, 18,461 s (pass 2's: 15,070 s).

**Not done:** G-rev (the coordinator's code review of the follow-up), staging and the commit are the coordinator's and
the owner's. The follow-ups in the entry above are not built. P3d is not started.

**Pass count:** P3c pass 3 and its follow-up under the owner's ruling "Fix now; full re-runs (Recommended)". Every P3c
row has its case and its own self-plant, each plant caught by its own case alone. Built; awaiting the coordinator's
review, staging, and the owner's commit.

### P3d pass 1 deviation entries (2026-12-19)

Each is recorded under P3d's "Below the record" rule (MADR AR16). No decided outcome changes: each is a case's layout, a
plant's swap under A10, an order of work, or a reading of the rows where they are silent.

* **Step 0.3's order of hosts.** The step lists this macOS machine first. Its heavy queue was five runs deep (other
  streams' work), so the Linux machine ran first, then the Windows laptop, then this Mac, still one host at a time.
* **C71's plant swapped under A10 (step 5).** The Plant cell, "directory entries not honoured", also fails C85: C85's
  block lists `p/`, so with no directory entry honoured each scanned `p/` file fails beside `use/use.go`
  (`logs/mut-c71-original.txt`: C71 and C85 fail, C72 holds). The self-plant is the other change in C71's own row that
  its Outcome names, "nothing is read from P17's section": the section not ended at the next heading of its level. P7's
  section then runs on into P17's, whose prose names `use/use.go`, so the copy without `use.go` passes and C71 fails;
  C85 and C72 hold. The plan fixture's P7 Files block runs to its section's end, so the plant reaches P17's prose. A
  dated note on C71's Plant cell in the MADR.
* **C65's case, from P3d** (step 3.1). Its Files-mode inputs are the tool's own refusals now, replacing argparse's
  `unrecognized arguments` that the case read in P3c: `--symbol p/p.go:F` with a record names `--symbol` (it goes only
  with `--files`); `--files --symbol p/p.go:F --phase P1` names `--phase` (it needs `--against`); `--files` alone names
  `--files` (it needs `--symbol`). The four `--symbol` values run with `--files` and no record, since a value is the
  Files mode's to refuse, and each stderr must name the value. A flag or value is matched as a word, so `--symbol`
  inside `--symbols` does not count (AR17's finding 4, kept), and no input may print the Files mode's summary.
* **C58b's inputs without gopls.** The Test cell runs its second input only where git's and go's directories hold no
  `gopls`. The first input's child has the same two directories on `PATH`, so it is held to the same condition; the
  case's `ok` line says when neither ran. The third input runs on every host.
* **C72's gopls exiting 2.** The Outcome's line names `GOOS=<os>`: the case asks for one such line per `GOOS`, in AR8's
  order, since each run's failure is its own; the other runs go on, and no `file` line is printed.
* **Readings where the rows are silent, below the record.** `--against` without `--phase` is refused like `--phase`
  without `--against` (AR4's usage writes them as a pair). `--files` refuses a RECORD, the claims and symbol modes'
  flags, `--search`, and a `--repo` or `--rev` other than `self` (AR4's usage names only `self`). A callee outside the
  repository prints no line: AR4's `callee` lines are repository-relative and its `outside` lines are references'. An
  `outside` line's path is made relative by C80's rule, so a path outside every root prints `<abs>`. After a gopls call
  times out, the symbol stops, and each later symbol is `FAIL --symbol …: not run: <the timeout> earlier in this tree`.
  A heading inside a fenced block is no heading for the comparison. The seam stores a real gopls call's result as it
  stores go's: AR10's store rule names `GO` and `GOPLS`, so the self-test records `GOPLS` as it started
  (`GOPLS_REAL`).
* **The order of the work.** The Files mode's code was drafted before step 2. Step 2's skeleton and the stage before
  each step 3 item were then cut from it (`stages.py`, each item removed by edits whose anchors are asserted), so each
  item's cases were run red against the stage before the item, and each item's stage self-tested, in step 3's order, as
  P3c pass 3 ran its items under "Ratify both; pass 3 follows the order (Recommended)". Item 2's position reads
  `byte_col`, which P3c built with the declaration search; item 2 adds the Files mode's use of it.

### P3d build pass 1 execution record (2026-12-19)

**Approval.** The owner's word of 2026-12-19, relayed by the coordinator, the label exact: **"Start P3d (Recommended)"**,
whose text was: "A fresh builder: step 0 checks gopls on each machine and installs v0.23.0 where missing (network), then
builds the 12 cases red first with plants, the full runs on all three machines, the consumer run, then a code review and
your commit."; with DN7's standing ruling **"Required; install v0.23.0 where missing (Recommended)"**. P3d build pass 1,
a fresh builder, at go-shared `8c381df` (P3c's commit, equal to `origin/main`, the tree clean). Every output named below
is under `<scratch>/gs-p3d/`, this session's scratch directory, logs in `logs/`, each with its exit code captured before
anything read it. The throwaway drivers there (`runlog.py`, `probe_gopls.py`, `dev.py`, `stages.py`, `reds.py`,
`stagerun.py`, `finalruns.py`, `consumer4.py`, `gcp3d.py`, `grows4.py`, `measure4.py`, `waitrc.py`, the `spec-*.json`
and `gcp-plants.json` files) and P3c's reused ones (`gates.py`, `consumer.py`, `ident_scan.py`) are not committed.

**Step 0, the re-ground.**

* **0.1** `8c381df` is `HEAD`, so P3c's commit is its own ancestor; `scripts/check_claims.py`'s SHA-256 began
  `cf33b307`. `run-heavy -- python3 scripts/check_claims.py --self-test` at the base (`logs/s0-base-selftest.txt`): exit
  0, `took 146.6 s`, `258 case runs`, `144 checks, 144 passed, 0 failed`. The MADR's cites of `judge_plant` at
  `scripts/check_claims.py:1563-1575` (AR15, AR16) moved with P3c's code; the function stands, now after the case table.
* **0.2** the gopls probes, this macOS machine, go1.27.5, gopls v0.23.0, the pinned environment, in a scratch module
  written from the self-test's own `gofix` files with P3d's `p/pos.go` and `use/use.go` (`probe_gopls.py`,
  `logs/s0-gopls-probes.txt`, exit 0): `gopls references -d` at `F` lists `p/l_linux.go`, `p/p.go`, `p/p_test.go` and
  `use/use.go` under `GOOS=linux`, the last three under `darwin`, and `p/p.go`, `p/p_test.go`, `p/w_windows.go` and
  `use/use.go` under `windows`; without `-d` the declaration's own file is not listed; with `GOFLAGS=-tags=integration`
  `p/tag.go` is listed. `gopls call_hierarchy` on `F` exits 0 with `caller[0]`, `caller[1]`, `identifier` and a
  `callee[0]` whose target is `q/q.go`; on the type `T`, exit 2, `gopls: T is not a function`. `gofmt -l` on `p/pos.go`,
  `use/use.go` and `p/p.go` lists nothing. `gopls references -d` at `Pos.M` 7:12, `Pos.Fld` 4:2, `B2` 9:9 and
  `NonASCII` 11:9 (its byte column) each exit 0 listing `p/pos.go` and `use/use.go`; at `NonASCII`'s rune column, 11:8,
  exit 2, `gopls: no identifier found`. Every line in the one-line form. As the record says; no stop.
* **0.3** gopls on the three hosts (C76), one host at a time, in the order of the deviation entry above: the Linux
  machine (`run-on-host --need linux --no-wsl -- gopls version`, landed on the Linux machine, `logs/s0-gopls-linux.txt`),
  the Windows laptop (`run-on-host --need windows -- gopls version`, `logs/s0-gopls-windows.txt`), and this macOS machine
  (`run-heavy -- gopls version`, `logs/s0-gopls-mac.txt`): each exit 0, `golang.org/x/tools/gopls v0.23.0`. gopls was
  present at the pin on all three, on the `PATH` the self-test runs with, so no host was installed and no host change is
  recorded.
* **0.4** gobble-cli's 0089 pair at its commit `1a9ae0f` (gobble-cli's `HEAD`): MADR SHA-256 `06c4ad99…`, PLAN
  `eae6ec80…`, the same as at P3c's step 0. S3, MR11, step 0's rule (its item 3 spells the scan `--files --symbol
  <path>:<Symbol>… --against docs/decisions/0089-PLAN-….md --phase <Pn>`) and P3's and P4's Files blocks read as
  before. No stop.

**What pass 1 changed.**

* `scripts/check_claims.py`: the Files mode, `--files` with `--symbol`, `--against`, `--phase`, `--repo self=DIR` and
  `--rev self=REV`, and its refusals; `GOPLS`, `GOPLS_TIMEOUT` (300 s) and the pin `GOPLS_VERSION`, with the version
  check; the position from the declaration search, in byte columns; `gopls references -d` under three `GOOS` values and
  their union; callees from one `call_hierarchy`; the location reader, matched from the right, with Windows' case and
  separator rule, and the unreadable-line `FAIL`; the section, Files block and entry rules of the comparison; the
  output and exits; the seam storing real gopls calls (`GOPLS_REAL`); the self-test's gopls requirement. The self-test
  gains `p/pos.go`, a `use/use.go` that refers to it, the plan fixture and its C71 copy, the stand-ins
  `goplsstand.py`, `goplsc86.py` (written with `gofix`'s resolved root) and C58b's `gopls`/`gopls.cmd`, 12 cases and 12
  `SELF_PLANTS` entries, and C65's Files-mode inputs (the entry above). The docstring names the mode.
* `docs/architecture.md`, `AGENTS.md`: below. The MADR: the dated note on C71's Plant cell. This PLAN: the deviation
  entries above and this record.

**Step 2, red first** (`logs/red-stage0.txt`; the skeleton `stages/stage0.py`, written by `stages.py` from the finished
script). `run-heavy -- python3 stage0.py --self-test`: exit 1, `168 checks, 144 passed, 24 failed`. Every one of the 12
new cases failed (for instance `FAIL case C69: exit 0; want 0 and the file lines […], got []`; `FAIL case C68: … references
read as [None, None, None]`), and so did C65, on its Files-mode inputs (`['--symbol', 'p/p.go:F', <rec>]: exit 1; want 2`).
Five new self-plants reported their anchors absent (C58b, C69, C72, C86, C87); six others (C59b, C68, C69b, C70, C71, C85)
found their anchors but also failed a declared neighbour that the skeleton fails anyway; C88's held, its anchor being
P3c's pinned `GOFLAGS`. The 71 other P3c and P3a cases and the 72 existing self-plants held.

**Step 3, the build, in step 3's order; one build item, one self-test** (`run-heavy -- python3 stage<k>.py --self-test`
on this Mac for items 1 to 5, and in the tree for item 6). Each item's cases were run first against the stage before it
(`reds.py`, `dev.py`): `logs/red-item<k>.txt`, then `logs/green-item<k>.txt` on its own stage.

| Item | Red first, against the stage before | Self-test after it |
| :--- | :--- | :--- |
| 1. flags and refusals; the gopls check (C58b); the pin and its check (C87) | C65 (`--symbol` with a record: exit 1, want 2), C58b (exit 0, want 2 and the `PATH` line), C87 (exit 0, want 2 and the version line); all three `ok` on stage 1 | `logs/st-item1.txt`: exit 1, `168 checks, 149 passed, 19 failed`, 150.2 s |
| 2. the position, in byte columns (C69b) | C69b: no `file` line; on stage 2 still none, since the references are item 3's | `st-item2.txt`: exit 1, `149 passed, 19 failed`, 150.8 s |
| 3. references under three `GOOS` values, callees (C69, C70); the seam's gopls leg and bound (C59b); `GOFLAGS` (C88) | C69 `got []`, C70, C59b (`the stand-in run 0` times), C88 (`files []`); on stage 3 the files are right and the cases wait for item 6's exits and summary | `st-item3.txt`: exit 1, `150 passed, 18 failed`, 254.2 s |
| 4. the location reader, Windows forms included; the unreadable-line `FAIL` (C68, C86) | C68 `references read as [None, None, None]`; C86 exit 0, no line; C68 `ok` on stage 4 | `st-item4.txt`: exit 1, `151 passed, 17 failed`, 254.8 s |
| 5. the comparison and its entry rules (C71, C85); the Files faults (C72) | C71, C85 and C72 each without their `FAIL` lines | `st-item5.txt`: exit 1, `151 passed, 17 failed`, 249.7 s |
| 6. the output and exits | C69, C70, C71, C72, C85, C86 without the summary line or exit 1; every case `ok` on stage 6 (`logs/green-item6.txt`) | `logs/st-item6.txt`, in the tree: exit 0, `took 262.0 s`, `296 case runs`, `168 checks, 168 passed, 0 failed` |

Before the stages were cut, each new plant was run against the new cases and C84 and C65 in one `Context`
(`dev.py plants`, `logs/devplants1.txt`, `logs/devplants2.txt`): each caught by its own case alone, once C71's case read
its summary's tail and not its file count (the first form failed under C69's plant, whose file count drops to four while
C71's Outcome holds). C71's Plant cell's own change failed C85 too (`logs/mut-c71-original.txt`): the swap above. Every
run below is at SHA-256 `1a6a6b27…`, the script's final bytes.

**Step 4, G-cp** (`run-heavy -- python3 gcp3d.py`: `plant.py --repo <a scratch clone holding the phase's files>
gcp-plants.json`, `gcp/gcp.txt`): exit 0, `plants: 2 run, 2 caught, 0 not caught`, the clone's status unchanged.
`CAUGHT location-split-at-first-colon [C68]` (`    return text[:m.start()]` made `    return text.split(":")[0]`):
`FAIL case C68: root C:\W\gofix: references read as [None, None, None]`; `CAUGHT messages-not-made-relative [C86]`
(`relative_message` returning its text): `FAIL case C86: exit 1; want 1, one line per GOOS […]`.

**Step 5, the full matrix** (`logs/full1.txt`, `run-heavy --timeout 21600 -- python3 scripts/check_claims.py
--self-test --full`): exit 0, `took 4123.5 s`, `7140 case runs` (84 × 85), `168 checks, 168 passed, 0 failed`; 84 `ok
case` lines, and every one of the 84 `ok self-plant` lines ends `83 other case(s) hold`. No plant was swapped at step 5;
C71's swap was made before it.

**G-st** (this Mac): `python3` 3.14.10, item 6's run above; `python3.12` 3.12.15 (`logs/gst-312.txt`): exit 0, `took
256.9 s`, `296 case runs`, `168 checks, 168 passed, 0 failed`. With `--budget B_claims` and T2's plant: below, after T2.

**Step 6, the consumer run (C73)** (`consumer4.py`, `consumer/`, `logs/consumer.txt`), read-only for gobble-cli's live
checkout:

* **6.1** a fresh local clone of the checkout, detached at `1a9ae0f…` (its `HEAD`); `cat-file -e 938fd19^{commit}` exit
  0; the 0089 pair `06c4ad99…` and `eae6ec80…`.
* **6.2**, from the clone's root: `--files --symbol acpserver/minion.go:linkFor --against <the 0089 PLAN> --phase P3`:
  exit 0, `gopls: golang.org/x/tools/gopls v0.23.0`, the `file` lines `acpserver/minion.go`,
  `acpserver/minion_0076_test.go`, `acpserver/minionbg.go`, `acpserver/minionbg5_0076_test.go` and
  `acpserver/minionsession.go`, the `callee` lines `acpserver/minionclient.go`, `acpserver/peer.go` and
  `subagent/pool.go`, `files: 5 files from 1 symbols, 0 not in P3's Files list`. `--files --symbol
  acpserver/minion.go:takeMinions --symbol acpserver/peer.go:refuseMinion … --phase P4`: exit 0, `acpserver/agent.go`,
  `acpserver/minion.go`, `acpserver/modes.go` and `acpserver/peer.go`, the callee `acpserver/minionsession.go`, `files: 4
  files from 2 symbols, 0 not in P4's Files list`. As AR3's stand-in found, five files and four. No `FAIL` line, so
  nothing is carried to gobble-cli's writer. g10 again at this script: exit 0, first line `check_claims.py: go-shared
  8c381df-dirty`, MADR `54 of 88 pass, 0 skipped, 34 other`, PLAN `18 of 21 pass, 3 skipped, 0 other`, as P3c's.
* **6.3** C73's plant, a copy of the PLAN in the clone with `acpserver/minionbg.go` taken out of P3's Files block: the P3
  run exits 1 with exactly one `FAIL` line, `FAIL <copy>: P3: acpserver/minionbg.go is not in the Files list (from
  acpserver/minion.go:linkFor)`, and `1 not in P3's Files list`.
* **6.4** the live checkout's `git status --porcelain` and the absence of `.git/worktrees` the same before and after the
  whole run, and the clone's and the live checkout's state the same around each run (`unchanged True` on each). The
  live checkout's status is not empty: another stream's uncommitted edits, untouched.

**G-rows** (`grows4.py`, `grows/`): `python3 tools/check_rows.py --madr docs/decisions/0004-MADR-house-the-plant-tool.md
--phase P3d --output <plant.py's local self-test, run again for this pass, logs/plantpy-local.txt: exit 0, 156 of 156>
--output logs/full1.txt`: exit 0, `check_rows: 211 rows in the tables, 211 in the map, 161 case rows up to P3d checked, 0
failed`. Its plant, a scratch copy with C87 taken out of H1's P3d row: exit 1, `FAIL C87: in a table, not in the phase
map`, `211 rows in the tables, 210 in the map`. `scripts/plant.py` and `tools/check_rows.py` unchanged.

**T2, stopped on the Linux machine (a stop under the "Below the record" rule).** `measure4.py`, `t2/`: the Linux
machine's runs 1 and 2 (`run-on-host --need linux --no-wsl`, rsync, landed on the Linux machine, the script's SHA-256
`1a6a6b27…`) each exit 1, `took 2897.6 s` and `2881.5 s`, `7140 case runs`, `168 checks, 167 passed, 1 failed`: `FAIL
self-plant C58b: case C58b still holds`, with `ok case C58b: the inputs without gopls not run: git's or go's directory
holds gopls on this host`. On the Linux machine `git`, `go` and `gopls` are all in one directory (the user's local
`bin`, read with `command -v` over ssh), so a child `PATH` of "the directories of git and go", which C58b's Test cell
names for its first two inputs, always holds gopls there: neither input can be made, and C58b's plant (the Files mode's
`shutil.which("gopls")` check removed) is seen only by the first input. The third input runs and holds under the plant.
This macOS machine and the Windows laptop keep the three in separate directories, so C58b and its plant hold there (the
full matrix above). A decided row's test cannot meet its plant on one of the three hosts: the brief's stop. No case,
assertion or plant was changed for it, and the Windows laptop's and this Mac's T2 runs were not started. Run 3 on the
Linux machine was left to end on its own. `c_max`, `B_claims`, G-st with `--budget` and T2's plant wait for the ruling.

**The decision needed (C58b's Test cell).**

1. **The child's `PATH` is a scratch directory holding only `git` and `go` (Recommended).** The case writes links to the
   two tools `shutil.which` finds (on Windows, `.cmd` shims, as C58b's third input already writes one for its
   stand-in) into a directory of its own, and its first two inputs run with that directory alone on `PATH`, so gopls
   is absent on every host and the "not run" note never applies. A dated note on C58b's Test cell; C58's inputs are
   unchanged. Cost: one case's layout and one MADR note, then the full matrix on this Mac and T2 on the three hosts
   again (about 9 hours of host time, the Windows laptop's three runs the longest).
2. **Move gopls out of the Linux machine's shared directory** (a host change: `go install` into another `GOBIN` on the
   self-test's `PATH`). Cost: no code change, but the case still depends on where each host keeps its tools, and the
   next host that shares a directory hits the same stop.
3. **Leave C58b's first two inputs host-dependent and accept the Linux machine's `FAIL self-plant C58b`.** Not offered:
   it leaves a failing check in G-st on one host, a workaround.

Doing nothing leaves P3d without a three-host T2, so its commit, the one gobble-cli's 0089 P0 pins, waits.

**Not run yet, waiting for the ruling:** T2 on the Windows laptop and on this Mac; `c_max` and `B_claims`; G-st with
`--budget`; T2's plant; G-rec, G-lint, G-disc, G-red and the identifier scan over the final files (run once over these
files, below); G-rev, staging and the commit.

**The docs gates, over this pass's files** (this Mac; `gates.py` on scratch clones, `gates/`, and `ident_scan.py`):
G-rec exit 0, its plant (a broken link in `docs/README.md`) exit 1; G-lint (`npx --yes markdownlint-cli2@0.23.2`) exit
0, `Linting: 5 files`, `0 issues`, its plant (a 213-character line) exit 1, `MD013`; G-disc exit 0, `29 files scanned, 0
finding(s)`, its plant (a home path in the script) exit 1, one finding; G-red `would edit 0 file(s)`, its plant `would
edit 1 file(s)`; the identifier scan of `git diff 8c381df` over the six files (the local account name, this host's short
name, the fleet's host aliases, home and temporary-directory prefixes) exit 0, no hit in 961 added lines, the control
word in 36; its plant, the G-disc plant clone, exit 1, 2 hits.

**Docs rows:** `docs/architecture.md:252-254` and `300-342` — fixed: the self-test needs `gopls` v0.23.0; "The Files mode,
`--files`" (0089's step 0 invocation, the position and the three `GOOS` runs, callees, the location reader, the
comparison and its entry rules, the gopls pin and its install line, the bounds, the output and exits). `AGENTS.md:119` —
fixed: step 7's sentence. `docs/README.md:24-25` — fixed: the 0004 rows. `scripts/check_claims.py`'s docstring — fixed:
the `--files` usage and a paragraph; `--self-test` exits 2 without gopls v0.23.0. docs: searched `README.md`,
`AGENTS.md`, `docs/README.md`, `docs/architecture.md`.

**Pass count:** P3d build pass 1 of at most 2, stopped before T2 completed.

### P3d pass 2 deviation entries (2026-12-21)

Both rulings are the owner's, 2026-12-21, the labels exact. Pass 1's stop above ("The decision needed (C58b's Test cell)") is
resolved by the first; the second changes where P3d's three-host measurement runs.

* **C58b's Test cell, under "Scratch PATH with only git and go (Recommended)".** Found: on the Linux machine `git`, `go` and `gopls`
  share one directory, so C58b's first two inputs (`PATH` = "the directories of `git` and `go`") could not be made there, and its
  plant was seen only by the first input (pass 1, T2). Decided: the case writes a link to each of the two tools `shutil.which` finds,
  `git` and `go` (on Windows a `.cmd` shim), into a scratch directory of its own, and those two inputs run with that directory alone
  on `PATH`, so gopls is absent on every host and the "not run" note never applies. The third input, C58's inputs and C58b's plant
  are unchanged. Files added to the phase's scope: none (`scripts/check_claims.py`, C58b's case, and the MADR's dated note on C58b's
  Test cell). Step 2's red-first rule: the layout changes a case's inputs, not its decided outcome; the plant is re-seen below.
* **T2's three-host leg, under "Commit on one host; three hosts at push (Recommended)".** Found: T2 as P3c's runs the full self-test
  matrix on this Mac, the Linux machine and the Windows laptop, three runs each (about 9 hours of host time, the Windows laptop's
  the longest). Decided: P3d is committed after its gates pass on this Mac. **Deferred to the one pre-push run, before go-shared is
  pushed:** T2's three-host leg (the full matrix, `--self-test --full`, on this Mac, the Linux machine and the Windows laptop);
  `c_max` and `B_claims = 2 × c_max × 90 × 91`, which take the slowest host's per-case time; G-st with `--budget B_claims`, which
  needs `B_claims`; and step 0.3's versions on the three hosts (done at pass 1, all v0.23.0, and unchanged by this pass; it is
  re-read on each host by the pre-push run). **Measured on this Mac alone, in this pass:** ~~the full self-test~~ the self-test in local mode (*corrected 2026-12-21, G-rev: no `--full` run exists at the final bytes on any host; the pre-push `--full` closes it*), G-st under `python3`
  and `python3.12`, G-cp, G-rows, step 6's consumer run (pass 1's record stands, re-run only if the pre-push run changes the
  script), G-rec, G-lint, G-disc, G-red, the identifier scan and T2's plant (`--self-test --budget 0.01`). The pre-push run must
  also close the Linux machine's pass-1 failure with a full self-test there, not the single case run in this pass. P3d's commit is
  the one gobble-cli's 0089 P0 pins; the pin's run is the self-test on that commit, and its three-host T2 evidence arrives with the
  pre-push run.

### P3d, pass 2 (2026-12-21)

**Approval.** The owner's rulings of 2026-12-21, the labels exact: **"Scratch PATH with only git and go (Recommended)"** and **"Commit on one host; three hosts at push (Recommended)"**
(the deviation entries above). Build pass 2 of at most 2, a fresh builder, at go-shared `8c381df` (equal to `origin/main`), pass 1's work in the tree. Outputs are
under `<scratch>/goshared-p3d-p2/`, each exit captured before anything read it; the throwaway drivers there (`clone/onecase.py`, `heavy.py`) are not committed.
Nothing is staged or committed.

**What pass 2 changed.** `scripts/check_claims.py`, `case_c58b` only: its first two inputs run with a scratch directory alone on `PATH`, holding a
link (a `.cmd` shim on Windows) to the `git` and the `go` that `shutil.which` found; the "not run" note and its skip are removed; the third input
is unchanged. The MADR: the dated note on C58b's Test cell. This PLAN: the deviation entries above, the T2 line's annotation and this record.

**C58b's plant, seen on the new layout** (`clone/onecase.py C58b --plant`, a scratch copy of the tree holding pass 2's files, one case and its plant, not the matrix):
this macOS machine, exit 0, `case C58b: ok`, then the plant (the Files mode's `shutil.which("gopls")` check removed) `plant caught`: C58b fails with
`['--files', '--symbol', 'p/p.go:F'] with PATH without gopls: exit 2; want 2 and 'check_claims.py: cannot run gopls: not on PATH (install
golang.org/x/tools/gopls@v0.23.0)' on stderr; … stderr 'check_claims.py: cannot run gopls: No such file or directory'`, and C87 holds. The Linux machine
(`run-on-host --need linux --no-wsl --timeout 900 -- python3 onecase.py C58b --plant`, landed on the Linux machine, one case, exit 0, `logs/c58b-linux.txt`):
the same output, `case C58b: ok` (where pass 1's layout failed) and `plant caught`. The Windows laptop was not run (its `.cmd` shim branch is read, not run, until the pre-push run).

**G-st, this Mac** (`run-heavy -- python3 scripts/check_claims.py --self-test`, `logs/selftest-mac.txt`): exit 0, `took 265.3 s`, `296 case runs`, `168 checks,
168 passed, 0 failed`; no `FAIL` line, 84 `ok case` and 84 `ok self-plant`, `ok case C58b` with no "not run" note. Under `python3.12`
(`logs/gst312.txt`): exit 0, `took 263.0 s`, `296 case runs`, `168 checks, 168 passed, 0 failed`.

**T2's plant** (`--self-test --budget 0.01`, this Mac, `logs/t2plant.txt`): exit 1, `FAIL self-test: took 259.4 s, budget 0.01 s`, `169 checks, 168 passed, 1 failed`.

**G-cp** (`run-heavy -- python3 gcp3d.py`, `plant.py` on a scratch clone holding the phase's files; `gcp/`, `logs/gcp.txt`): exit 0, `plants: 2 run, 2 caught,
0 not caught`, the clone's status unchanged. `CAUGHT location-split-at-first-colon [C68]`: `FAIL case C68: root C:\W\gofix: references read as [None, None, None], the callee
as None; …`; `CAUGHT messages-not-made-relative [C86]`: `FAIL case C86: exit 1; want 1, one line per GOOS […]`.

**G-rows** (`tools/check_rows.py --madr <MADR> --phase P3d --output <plant.py's local self-test, logs/plantpy-local.txt: exit 0, 156 of 156> --output logs/selftest-mac.txt`):
exit 0, `check_rows: 211 rows in the tables, 211 in the map, 161 case rows up to P3d checked, 0 failed`. Its plant, a scratch copy of the MADR with C87 taken out of H1's P3d
row: exit 1, `FAIL C87: in a table, not in the phase map`, `211 rows in the tables, 210 in the map`. Pass 1's `--output` of the full matrix is not reused, since the script changed.

**The docs gates, over the final files** (this Mac; `gates.py` on scratch clones, `gates/`, run again after this record was written, and `ident_scan.py`): G-rec exit 0, its plant
(a broken link in `docs/README.md`) exit 1, `1 broken relative link(s)`; G-lint exit 0, `Linting: 5 files`, `0 issues`, its plant (a 213-character line) exit 1, `MD013`; G-disc exit 0,
`29 files scanned, 0 finding(s)`, its plant (a home path in the script) exit 1, `1 finding(s)`; G-red `would edit 0 file(s)`, its plant `would edit 1 file(s)`; the identifier scan of
`git diff 8c381df` over the six files (the local account name, this host's short name, the fleet's host aliases, home and temporary-directory prefixes) exit 0, no hit in 1,046
added lines, the control word in 43. A first G-disc run in this pass exited 2 on a relative output path given to the driver; it was re-run with an absolute one, and no gate was changed.

**Step 6, the consumer run:** not re-run. Pass 1's record stands at the script before pass 2; pass 2 changed only C58b's case, which the consumer run does not touch.
**Not run, deferred to the pre-push run (the deviation entry above):** T2's three-host leg (`--self-test --full` on this Mac, the Linux machine and the Windows laptop); `c_max`
and `B_claims`; G-st with `--budget B_claims`; step 0.3's versions on the three hosts, re-read; the full self-test on the Linux machine.

*G-rev, 2026-12-21 (`code-reviewer`): READY, no blocker in P3d's rows. Follow-ups, not built: (1) important, a record gap for the owner: in Files mode a bare NAME matches a method of any type (AR7's search, `scripts/check_claims.py:2008`), so `p/p.go:F` with `func (T) F()` above `func F()` scans the method and misses the function's callers with no FAIL; amend AR8 so a bare NAME matches only `func NAME(`, `type`, `var` or `const`, or so two candidates FAIL (0089's three symbols unaffected); (2) the greedy `.* in ` split at `:1835` and the relative-path resolution at `:1979` (cosmetic; callees never compared); (3) `--against ""` / `--phase ""` without `--files` silently ignored at `:2208-2209`; (4) open: `gopls references -d` exiting 0 with no output passes as "0 files" (`:1996`); (5) the Files mode has not yet run on Windows; the pre-push run is its first; (7) 0089 P0 quotes a fresh first line from a clean checkout at this commit (C73).*

**Deviation, 2026-12-22: T2's Windows leg accepted by owner exception.** Owner ruling, 2026-12-22, quoted: "exception in this case, 150 of 168 is close enough. future runs should be 3 hour limit."

Runs (logs in the scratch directory, `gs-prepush/`):

* this macOS machine, `run-heavy -- python3 scripts/check_claims.py --self-test --full`, `t2-mac.log`: exit 0, `took 4177.8 s`, `168 checks, 168 passed, 0 failed`.
* the Linux machine, `run-on-host --need linux --no-wsl`, `t2-linux.log`: exit 0, `took 2972.2 s`, `168 checks, 168 passed, 0 failed`.
* the Windows laptop, `run-on-host --need windows`, `t2-windows.log`: exit 124, `timed_out: true` at the 7,200 s job limit, 150 of 168 done (the count is the coordinator's; the log has no summary line; it holds 84 `ok case` lines and no `FAIL` line).
* the pre-push disclosure guard, `guard.log`: exit 0.

Decided: the Windows leg is accepted by owner exception at 150 of 168 done, with no failure in any log. It is not a complete 168-check run. Future Windows full runs of this T2 use a 3-hour limit (`--timeout 10800`). The T2 procedure's step text at the "three-host measurement" bullet and the T2 gate line carries the annotation above, in place.

**Open, for the next T2 run; none blocks the push, per the ruling:**

1. `c_max`, and `B_claims = 2 × c_max × 90 × 91`, need a complete Windows per-case timing.
2. G-st with `--budget B_claims` needs `B_claims`.
3. Step 0.3's gopls on the three hosts: these runs did not re-read gopls versions.
4. The `:2165` line says three runs on each host; one run per host was made. The second and third runs are open.
