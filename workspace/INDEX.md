# Artifact index

| Artifact | Type | Access/evidence |
|---|---|---|
| [README](../README.md) and [hero](../media/chalkboard.svg) | showcase / original SVG | public |
| [Architecture SVG](../media/architecture.svg) | original conceptual diagram | public, no internal routes |
| [Docs](../knowledge/INDEX.md) | tutorial / audit summary | public-safe prose |
| [Core](../chalkboard/core.py), [demo](../chalkboard/demo.py), [SQL](../sql/schema.sql) | offline Python/SQLite original example | synthetic, no dependencies |
| [Replay visual](../media/replay.svg) | original rendering of synthetic output | public, generated from demo transcript |
| [Tests](../tests/test_core.py), [replay output](../verification/demo-output.txt) | executed evidence | local synthetic |
| [CI definition](../.github/workflows/offline.yml) | automated smoke gate | runs on pushes/PRs, branch enforcement not asserted |

No production artifact, private source, or license-restricted upstream code is included. The public reference does not contain the real deployment.
