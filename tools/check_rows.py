#!/usr/bin/env python3
"""Check a record's rows against its phase map and a self-test's output: go-shared's own maintainer tool.

Decided by docs/decisions/0004-MADR-house-the-plant-tool.md, B10 as amended by H3. It lives in tools/, not
scripts/, because no consuming repository runs it.

Usage:
  python3 tools/check_rows.py --madr MADR.md [--phase PN --output FILE [--output FILE ...]]

It reads every table in the MADR whose header's first cell is "Row", and the phase map: the table whose header is
"| Phase | Case rows | Other rows |". A row is struck when its id cell starts with "~~" in any table. Every run checks
that the tables and the map agree:

  FAIL <row>: in a table, not in the phase map
  FAIL <row>: in the phase map, in no table
  FAIL <row>: listed twice in the phase map

With --phase and --output, each case row of every phase up to and including PN, in the map's order, must have a case
line ("ok case <row>", "FAIL case <row>" or "skip case <row>") and a self-plant line ("ok self-plant <row>",
"FAIL self-plant <row>" or "skip self-plant <row>") in one of the outputs:

  FAIL <row>: no case
  FAIL <row>: no self-plant

Exit status: 0 when nothing fails, 1 on any FAIL line, 2 on a usage error or an unreadable file.
"""

from __future__ import annotations

import argparse
import re
import sys
from pathlib import Path

MIN_PYTHON = (3, 12)
ROW_ID = re.compile(r"^(?:~~)?([A-Z]+\d+[a-z]?)\b")
MAP_HEADER = ["Phase", "Case rows", "Other rows"]
CASE_LINE = re.compile(r"^(?:ok|FAIL|skip) case ([A-Z]+\d+[a-z]?)\b")
PLANT_LINE = re.compile(r"^(?:ok|FAIL|skip) self-plant ([A-Z]+\d+[a-z]?)\b")


def cells(line: str) -> list[str]:
    return [c.strip() for c in line.strip().strip("|").split("|")]


def separator(row: list[str]) -> bool:
    return bool(row) and all(set(c) <= set(":- ") for c in row)


def read_tables(lines: list[str]) -> tuple[set[str], set[str], list[str]]:
    """The live row ids, the struck ones, and the first cells that are not a row id, from every table whose
    header's first cell is "Row"."""
    live: set[str] = set()
    struck: set[str] = set()
    unparsed: list[str] = []
    in_table = False
    for line in lines:
        if not line.startswith("|"):
            in_table = False
            continue
        row = cells(line)
        if row and row[0] == "Row":
            in_table = True
            continue
        if not in_table or separator(row):
            continue
        m = ROW_ID.match(row[0])
        if m:
            (struck if row[0].startswith("~~") else live).add(m.group(1))
        else:
            unparsed.append(row[0])
    return live - struck, struck, unparsed


def read_map(lines: list[str]) -> list[tuple[str, list[str], list[str]]] | None:
    """The phase map's rows, in order: (phase, case rows, other rows); None when the record has none."""
    out: list[tuple[str, list[str], list[str]]] = []
    in_map = False
    for line in lines:
        if not line.startswith("|"):
            if in_map:
                break
            continue
        row = cells(line)
        if row == MAP_HEADER:
            in_map = True
            continue
        if not in_map or separator(row):
            continue
        ids = [[x.strip() for x in cell.split(",") if x.strip() and x.strip() != "—"] for cell in row[1:3]]
        out.append((row[0], ids[0], ids[1]))
    return out if in_map else None


def check(madr: Path, phase: str | None, outputs: list[Path]) -> int:
    try:
        lines = madr.read_text(encoding="utf-8").splitlines()
        texts = [p.read_text(encoding="utf-8") for p in outputs]
    except OSError as exc:
        print(f"check_rows.py: cannot read {exc.filename}: {exc.strerror}", file=sys.stderr)
        return 2
    except UnicodeDecodeError as exc:
        print(f"check_rows.py: not UTF-8: {exc}", file=sys.stderr)
        return 2
    live, struck, unparsed = read_tables(lines)
    phase_map = read_map(lines)
    if phase_map is None:
        print(f"check_rows.py: {madr} has no phase map ({' | '.join(MAP_HEADER)})", file=sys.stderr)
        return 2
    phases = [p for p, _, _ in phase_map]
    if phase is not None and phase not in phases:
        print(f"check_rows.py: --phase {phase} is not in the map ({', '.join(phases)})", file=sys.stderr)
        return 2
    fails: list[str] = [f"FAIL {cell!r}: not a row id" for cell in unparsed]
    mapped: list[str] = [rid for _, case_rows, others in phase_map for rid in case_rows + others]
    for rid in sorted(live - set(mapped)):
        fails.append(f"FAIL {rid}: in a table, not in the phase map")
    for rid in mapped:
        if rid not in live and f"FAIL {rid}: in the phase map, in no table" not in fails:
            fails.append(f"FAIL {rid}: in the phase map, in no table")
        if mapped.count(rid) > 1 and f"FAIL {rid}: listed twice in the phase map" not in fails:
            fails.append(f"FAIL {rid}: listed twice in the phase map")
    checked = 0
    if phase is not None:
        cases = {m.group(1) for text in texts for line in text.splitlines() if (m := CASE_LINE.match(line))}
        plants = {m.group(1) for text in texts for line in text.splitlines() if (m := PLANT_LINE.match(line))}
        for name, case_rows, _ in phase_map[: phases.index(phase) + 1]:
            for rid in case_rows:
                checked += 1
                if rid not in cases:
                    fails.append(f"FAIL {rid}: no case")
                if rid not in plants:
                    fails.append(f"FAIL {rid}: no self-plant")
    for line in fails:
        print(line)
    scope = f", {checked} case rows up to {phase} checked" if phase else ""
    print(f"check_rows: {len(live)} rows in the tables, {len(set(mapped))} in the map{scope}, {len(fails)} failed")
    return 1 if fails else 0


def main(argv: list[str] | None = None) -> int:
    if sys.version_info[:2] < MIN_PYTHON:
        print("check_rows.py needs Python 3.12 or later", file=sys.stderr)
        return 2
    ap = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    ap.add_argument("--madr", required=True, type=Path, help="the MADR whose rows and phase map are read")
    ap.add_argument("--phase", help="check case rows of every phase up to this one against --output")
    ap.add_argument("--output", action="append", default=[], type=Path, help="a self-test's output (repeatable)")
    args = ap.parse_args(argv)
    if (args.phase is None) != (not args.output):
        print("check_rows.py: --phase and --output go together", file=sys.stderr)
        return 2
    return check(args.madr, args.phase, args.output)


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
