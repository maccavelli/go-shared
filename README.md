# go-shared

Scripts and tools that the owner's Go repositories share: repository-level checks and helpers that
more than one repository runs, kept in one place so a fix lands once. A consuming repository runs a
tool from a sibling checkout of this repository.

Documentation, decisions and the full index: [docs/README.md](docs/README.md).

## I want to…

| I want to… | Start here |
| :--- | :--- |
| understand how this fits together | [docs/architecture.md](docs/architecture.md) |
| know the rules agents follow in this repository | [AGENTS.md](AGENTS.md) |
| check my repository against the latest library tags | [0002-MADR-shared-library-compatibility-check.md](docs/decisions/0002-MADR-shared-library-compatibility-check.md) |
| know why the home-path disclosure check lives here | [0003-MADR-house-disclosure-check.md](docs/decisions/0003-MADR-house-disclosure-check.md) |
| prove a test catches a planted break, on a scratch clone | [0004-MADR-house-the-plant-tool.md](docs/decisions/0004-MADR-house-the-plant-tool.md) |

## Licence

Apache License 2.0. See [LICENSE](LICENSE).
