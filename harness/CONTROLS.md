# Software controls

| Control | Location and owner | Enforced in offline reference? | Verification/gap |
|---|---|---|---|
| C-01 intent/scope | intent/INTENT.md; maintainer | procedural | review scope before any task |
| C-02 architecture | knowledge/INDEX.md, docs; maintainer | documented | no live adapter implemented |
| C-03 reproducibility | README, stdlib Python/SQLite; contributors | PASS locally | CI runs 3.12, check public result |
| C-04 source hygiene | .gitignore, tests; contributors | local/procedural | no external dependencies; scan staged files |
| C-05 change control | AGENTS, CONTRIBUTING; maintainer | procedural | branch protections not asserted; exact SHA review |
| C-06 verification | tests/test_core.py; contributor + reviewer | PASS offline | actual Slack auth and D1 port NOT_RUN |
| C-07 operations | docs/setup.md and trust-model.md; deployment operator | not deployed | use isolated test workspace; configure monitoring, recovery, secret rotation and hard runtime confinement |
| C-08 evidence | verification; maintainer | documented | private receipts redacted; do not conflate evidence types |

Recovery: the lab uses ephemeral SQLite, no live state. Remove only disposable fixture DB under your own scratch directory or rerun with in-memory DB; preserve any real deployment ledger/tombstones. Operational rollout would require independent security review and owner authorization, not existence of this document.
