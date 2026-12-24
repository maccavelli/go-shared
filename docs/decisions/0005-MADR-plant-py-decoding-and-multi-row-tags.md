---
status: "accepted"
date: 2026-12-24
decision-makers: owner
---
# Make plant.py decode test output as UTF-8 and let one test declare several rows

## Context and Problem Statement

Two follow-ups on `scripts/plant.py`. (1) On Windows `subprocess.run(..., text=True)` (line 458) decodes test output with the code page, which crashes on bytes the code page cannot map; HFSC runs worked around it with `PYTHONUTF8=1`. Confirmed 2026-12-22. (2) A consumer test that covers several rows must leave its failures untagged, because a failure tagged with another row counts against a plant. This extends 0004-MADR-house-the-plant-tool.md; its accepted rows do not cover either.

## Decision Drivers

* A silent wrong answer in a gate or tool is worse than a loud one.
* Each fix is small and needs a test seen failing first.
* Fleet records name no host, account or real path.

## Considered Options

* Decode as UTF-8 with replacement; add a multi-row tag form (recommended for row P1; the tag form is the open row)
* Fix decoding only
* Leave as listed

## Decision Outcome

Chosen option: "Decode as UTF-8 with replacement; add a multi-row tag form", because decoding is decided and the tag form is already satisfied at HEAD (P2).

Accepted 2026-12-24 on the owner's ruling, quoted: "Fix both copies (Recommended)". The option read: "go-shared: switch stdout/stderr to UTF-8 in main (~3 lines) with a self-test run under PYTHONUTF8=0, red first. magictools: a small record to decode with replacement at plant.py:278, with a probe test. Both tested on mac419." The stream error handler chosen for P1a is `errors="replace"`, the same as the decode at line 458, so a character the stream cannot hold never raises.

### State table

| Row | Case | State | Outcome | Test |
| :--- | :--- | :--- | :--- | :--- |
| P1 | test output not valid in the code page or UTF-8 | superseded by P1a and P3 | go-shared's decode (line 458) is already `encoding="utf-8", errors="replace"` and does not crash on Windows (2026-12-24 run, see Windows evidence) | none; P1a and P3 carry it |
| P1a | the report prints text the stdout code page cannot encode (Windows, stdout a pipe or file, `PYTHONUTF8` unset) | decided 2026-12-24 (owner: "Fix both copies (Recommended)"), built | `main` makes stdout and stderr UTF-8 with `errors="replace"` (`reconfigure`) before any output; no `UnicodeEncodeError` at line 994 | self-test case S69: a command plant whose failure line holds `€` and `日`, run in a child under `PYTHONUTF8=0` and `PYTHONIOENCODING=cp1252` (forced, so the red shows on macOS too); red first (child traceback), plant S69 (the reconfigure loop disabled) caught |
| P3 | the HFSC crash: `mcp-server-magictools/scripts/plant.py:278` is a separate copy that still uses `text=True` | decided 2026-12-24 (owner ruling above), built in that repository's own record, `0060-MADR-decode-plant-py-test-output-as-utf-8.md` (records live with the code) | decode as UTF-8 with replacement there, and the same stream change for its print path | that repository's `scripts/plant_test.py`: `byte-0x81-output-is-caught` and `non-code-page-text-is-reported` |
| P2 | test failure tagged with several rows | decided: already satisfied at HEAD, nothing built. `TAG_RE` (`scripts/plant.py` line 88) accepts a tag listing several rows, `[S1,S1s,W8]`, and the judge holds a plant's row when any listed row is its own (`f.tag.split(",")`) | self-test case S66 (`[R5,R6]` tag, plant row R6, CAUGHT) and its self-plant S66, both in the tree at HEAD |

### Windows evidence (2026-12-24, native Windows laptop, Python 3.14, UTF-8 mode off, preferred encoding cp1252)

* The follow-up's origin is the HFSC plant runs in `mcp-server-magictools` (its 0044 PLAN: `UnicodeDecodeError`, then `TypeError` in `judge_expect`). Those runs used that repository's own `scripts/plant.py`, not go-shared's; the record's premise named the wrong file.
* Reproduced there: a command case printing byte 0x81 ends in `UnicodeDecodeError: 'charmap' codec can't decode byte 0x81` from `subprocess.py` `_readerthread` (`scripts/plant.py:278`, `text=True`), exit 1.
* go-shared `scripts/plant.py`: `run_process` returns exit 1 and the text with replacement characters; no decode crash. The same file crashes later on a failing test whose line holds `€` or `日`: `UnicodeEncodeError: 'charmap' codec can't encode characters` at `print(line, flush=True)` (`scripts/plant.py:994`), because stdout is cp1252. With `PYTHONUTF8=1` the run exits 0 and prints `CAUGHT p1 [R1]: ... café € 日本 ✗ �`. That is the real go-shared defect; the other prints (976, 1003, 1045, 1061) share it.
* Every other `open` and `read_text` in go-shared's tool names `utf-8` (lines 289, 393, 749, 756, 1282, 1307, 1512); the self-test's `text=True` children (lines 1785, 1977, 2026, 2367) and `read_text()` at 2534 take the locale and are test-only.
* go-shared's `--self-test` was not run on Windows in this pass: the host queue was full. It ran in P1a's build (see the PLAN's execution record).
* The same locale-dependent reads in the self-test (`text=True` children and `read_text()`; now at lines 1789, 1981, 2032, 2373 and 2542) were given `encoding="utf-8"` in the P1a build.

## Consequences

* Good, because each decided row has one test that fails on the unfixed tool.
* Good, because the Windows report no longer needs `PYTHONUTF8=1`.
* Bad, because the report is now UTF-8 whatever the console: a person reading it live on a cp1252 console sees mojibake for non-ASCII text, where before the run crashed.
