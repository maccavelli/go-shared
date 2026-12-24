---
status: "complete"
date: 2026-12-24
associated-madr: "0005-MADR-plant-py-decoding-and-multi-row-tags.md"
---
# Implement: Make plant.py decode test output as UTF-8 and let one test declare several rows

Associated MADR: [0005-MADR-plant-py-decoding-and-multi-row-tags.md](0005-MADR-plant-py-decoding-and-multi-row-tags.md)

## Grounding Reference

The MADR above. Its cited lines are re-read at HEAD as step 1 before anything is built.

## Prerequisites

* The MADR is accepted (2026-12-24, on the owner's ruling "Fix both copies (Recommended)").

## Goal

Land the decided rows of the MADR's state table, each with a test seen failing first: P1a here, P3 in the magictools repository's own record, P2 already satisfied at HEAD.

## Scope

Only the tool and its tests named in the MADR, and this repository's records index. Nothing else changes.

## Implementation Steps

1. Re-ground `scripts/plant.py` `main` and the self-test's locale-dependent reads at HEAD.
2. Add self-test case S69 and its self-plant; run `--self-test`: S69 red.
3. Fix P1a: `main` reconfigures `sys.stdout` and `sys.stderr` to UTF-8 with `errors="replace"`.
4. Give the self-test's `text=True` children and `read_text()` an explicit `utf-8` encoding.
5. Gates: `--self-test` on this Mac and on the Windows laptop; `check_records --check-all`; markdownlint.

Exit criterion: no blocker, every decided row tested, plants caught.

## Verification

* `python3 scripts/plant.py --self-test` exits 0 (this Mac and the Windows laptop).
* `python3 scripts/check_records.py --check-all` exits 0.

## Rollback

One commit per phase after the pre-add checks; revert the commit to roll back. No release or tag is involved.

## Completion Criteria

No blocker, every decided row tested, every plant caught, the repository's own gates exit 0.

## Deviations

* **2026-12-24, Windows investigation.** The owner ruled "Investigate on Windows". The HFSC crash came from mcp-server-magictools' own `scripts/plant.py` (`text=True`, line 278), reproduced on the Windows laptop as `UnicodeDecodeError` byte 0x81. go-shared's decode at line 458 does not crash; its real Windows defect is `UnicodeEncodeError` printing a report line holding `€` or `日` (then at line 994). Step 3 became P1a.

## Execution Record

### Phase 1, pass 1 (2026-12-24)

* Red: S69 added; `--self-test` on macOS before the fix: `FAIL case S69` (the child's `UnicodeEncodeError` traceback under `PYTHONUTF8=0`, `PYTHONIOENCODING=cp1252`) and `FAIL self-plant S69: anchor found 0 times` (158 checks, 2 failed).
* Fix: `main` reconfigures stdout and stderr (`errors="replace"`); explicit `utf-8` on the five locale-dependent self-test reads.
* Green on macOS: 158 checks, 158 passed, 0 failed, 303 case runs (self-plant S69 caught: the reconfigure loop disabled).
* Windows laptop: the full `--self-test` finished in 1,894 s with exit 1: 143 checks, 142 passed, 1 failed: `FAIL self-plant S41: case S41 still holds`. Case S69 and its self-plant passed there. S41 is not a row of this record; whether it fails at HEAD without this change is not yet shown. The PLAN stays in-progress until that is run and ruled.
* Not done: P3 is built in the magictools repository's 0060 records; P2 needed no change (S66).
* S41 on the Windows laptop (2026-12-24): a driver ran case S41 clean, then S41, S19 and S20 under self-plant S41, on a clean clone of HEAD (before this change) and on the working tree. Both gave the same result: the clean case passes, and under the plant S41 still holds. So the S41 self-plant failure predates this record and is not caused by P1a; it is recorded as a follow-up (a Windows host or git difference, since 0004-PLAN recorded S41 green on this laptop). The Windows self-test otherwise passes (142 of 143), including S69.
