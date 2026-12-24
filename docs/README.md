# Documentation

This tree holds three kinds of document:

- reports that measured something;
- the decisions behind the work;
- guides you follow to do a thing.

- **[architecture.md](architecture.md)** — how the pieces fit together, as they are now.
- **guides/** — task-shaped walkthroughs. None exists yet; the first real guide creates this directory.
- **[decisions/](decisions/)** — numbered MADR/PLAN pairs.
- **reports/** — what was observed, deciding nothing. None exists yet; the first report creates this directory.

## Records

| Number | Kind | Record | Status |
| :--- | :--- | :--- | :--- |
| 0001 | MADR | [Create `go-shared` and scaffold it to the fleet workspace standard](decisions/0001-MADR-scaffold-go-shared-workspace.md) | accepted |
| 0001 | PLAN | [Implement creating `go-shared` and scaffolding it to the fleet workspace standard](decisions/0001-PLAN-scaffold-go-shared-workspace.md) | complete |
| 0002 | MADR | [Ship one library-compatibility check, `scripts/check_libs.py`, that any Go repository runs against its own libraries](decisions/0002-MADR-shared-library-compatibility-check.md) | accepted |
| 0002 | PLAN | [Implement the shared library-compatibility check](decisions/0002-PLAN-shared-library-compatibility-check.md) | complete |
| 0003 | MADR | [House the home-path disclosure check in go-shared](decisions/0003-MADR-house-disclosure-check.md) | accepted |
| 0003 | PLAN | [Implement the shared home-path disclosure check](decisions/0003-PLAN-house-disclosure-check.md) | complete |
| 0004 | MADR | [House the plant tool in go-shared](decisions/0004-MADR-house-the-plant-tool.md) | accepted; Amendment P (the claims checker first, for gobble-cli's g10) accepted 2026-12-16, with DN4 and DN5 ruled the same day and rows C22 to C40 decided: no open row; Amendment Q (reads kept inside their roots, git calls bounded, the placeholder form; rows C41 to C45) accepted by the owner's ruling 2026-12-16; Amendment R (the symbol and Files modes of `check_claims.py` for gobble-cli's 0089; rows C46 to C94, C58b, C59b, C61b, C69b and O9 to O15) accepted 2026-12-17 after the coordinator's check of record pass 4: record pass 3 (2026-12-17, a record failure) withdrew pass 2's acceptance and applied the delta check's five fixes; record pass 4 (2026-12-17, the last record pass, a record failure) applied the three plant fixes (C68, C69, C74) and four follow-ups; P3c build pass 3 (2026-12-18, AR17) added the decided rows C89 to C94 and tightened C65's and C77's tests under the owner's rulings on P3c pass 2's code review; P3d build pass 1 (2026-12-19) swapped C71's plant under A10, a dated note; no open row |
| 0004 | PLAN | [Implement housing the plant tool in go-shared](decisions/0004-PLAN-house-the-plant-tool.md) | in-progress; Amendment P approved 2026-12-16 (P3a runs next, before P2b; 30 cases); P3a pass 1 built 2026-12-16 (`scripts/check_claims.py`); P3a pass 2 (Amendment Q, 35 cases) built 2026-12-16; P3a committed (`edded0b`); Amendment R approved 2026-12-17 (after record pass 4 and the coordinator's check): P3c (the symbol mode, 31 cases) then P3d (the Files mode, 12 cases), both before P2b; P3c pass 1 (2026-12-17) stopped before the build: C56's plant is not caught by its case; the owner ruled "Add a 'Nope' input to C56 (Recommended)"; P3c pass 2 (2026-12-17 to 18) built the symbol mode: 31 cases red first and their 31 self-plants caught, G-st 132 (133 with `--budget 15070`), T2 green on the three hosts, `B_claims` 15,070 s; P3c build pass 3 (2026-12-18, MADR AR17) added C89 to C94 and tightened C65 and C77: 37 cases and 37 self-plants, G-st 144; its follow-up (2026-12-18, "Fix now; full re-runs (Recommended)") added C93's real-timeout leg and C94's file-identity rule, then re-ran the full matrix, G-st 144 (145 with `--budget 18461`) and T2 on the three hosts, `B_claims` 18,461 s; P3c committed (`8c381df`); P3d build pass 1 (2026-12-19) built the Files mode: 12 cases red first and their 12 self-plants caught (C71's swapped under A10), G-st 168, the full matrix 7,140 case runs green, the consumer run green; stopped at T2: on the Linux machine `git`, `go` and `gopls` share one directory, so C58b's plant is not caught there; awaiting the owner's ruling on C58b's Test cell |
| 0005 | MADR | [Make plant.py decode UTF-8 and let a test declare several rows](decisions/0005-MADR-plant-py-decoding-and-multi-row-tags.md) | accepted 2026-12-24 (owner ruling: fix both copies); P1a built, P3 built in the magictools repository's 0060 record, P2 already satisfied at HEAD (S66) |
| 0005 | PLAN | [Implement: Make plant.py decode UTF-8 and let a test declare several rows](decisions/0005-PLAN-plant-py-decoding-and-multi-row-tags.md) | complete |

## I want to…

| I want to… | Start here |
| :--- | :--- |
| understand how this fits together | [architecture.md](architecture.md) |
| know the rules agents follow in this repository | [AGENTS.md](../AGENTS.md) |
| know why the repository has the files and gates it has | [0001-MADR-scaffold-go-shared-workspace.md](decisions/0001-MADR-scaffold-go-shared-workspace.md) |
| check my repository against the latest library tags | [0002-MADR-shared-library-compatibility-check.md](decisions/0002-MADR-shared-library-compatibility-check.md) |
| know why the home-path disclosure check lives here | [0003-MADR-house-disclosure-check.md](decisions/0003-MADR-house-disclosure-check.md) |
| prove a test catches a planted break, on a scratch clone | [0004-MADR-house-the-plant-tool.md](decisions/0004-MADR-house-the-plant-tool.md) |
