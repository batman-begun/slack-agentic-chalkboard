# Public lab verification

Initial audit on 2026-12-31, local Python 3.14.5, stdlib SQLite. No network, real model calls, real Slack/auth credentials, or production state touched by the lab.

| Gate | Exact command | Observed |
|---|---|---|
| AC-02 policy and state machine | `python3 -m unittest discover -s tests -v` | PASS: 27 tests, exit 0 |
| AC-02 demo | `python3 -m chalkboard.demo` | PASS: 2 verified mock receipts, 1 unknown, no duplicate claims, exit 0 |
| AC-01/03 artwork | Python XML parser on both SVG files | PASS: parseable |
| AC-03 live platform integration | not run by this public repo | NOT_RUN |
| AC-04 runtime isolation | not provided by example | NOT_RUN |
| AC-05 public CI | [GitHub Actions run 52973048779](https://github.com/batman-begun/slack-agentic-chalkboard/actions/runs/52973048779) | PASS on initial commit `613df171de7bbf3858c9c05240cc87b5bf1c3a8a`; not a protected required check unless independently configured |

Tests cover trusted metadata, channel/team mismatch, exact mention/quote/code/broadcast/self/edit/staleness, role/scope, duplicate event and source key, thread/channel limits, concurrent reservations, run/hash mismatch, cross-source run and receipt reuse, empty references, verified receipt and terminal unknown. Concurrency is exercised with independent SQLite connections, not Cloudflare live D1. The SQLite SQL is not automatically proven D1-compatible; the guide calls out porting/verification.

Private source/runtime audit results are explicitly separated in docs. No external live testing was initiated as part of publication. Independent review of the public artifact is distinct from the private runtime audit; verify exact revision before approving an operational deployment.

## Context-shared reviewer follow-up
Two separate audit reviewers inspected the public candidate with shared task context; not a blind independent review. The native review tightened current-connection evidence and negative-test scope. The T3/ledger reviewer found reusable run references and an ambiguous non-leading mention parser; the revised model enforces unique nonempty run/receipt references and a direct leading tag, rejects textual broadcast aliases, with new regression checks. No live infra changed.

Initial remote readback: visibility PUBLIC, main branch, About and eight topics saved, [desk #1](https://github.com/batman-begun/slack-agentic-chalkboard/issues/1) open. Public unauthenticated README, hero SVG, and desk HTTP 200. This records the preceding verified revision; it is not a claim that a subsequent commit includes its own hash.
