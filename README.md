<p align="center"><img src="media/chalkboard.svg" alt="Slack Agentic Chalkboard" width="100%"/></p>

<p align="center">
 <img alt="Stage: field guide" src="https://img.shields.io/badge/stage-field%20guide-59d7bc?style=flat-square"/>
 <img alt="Transport: Slack" src="https://img.shields.io/badge/transport-Slack-8265c6?style=flat-square"/>
 <img alt="Runtime: Hermes and T3code" src="https://img.shields.io/badge/runtime-Hermes%20%2B%20T3code-ffbb66?style=flat-square"/>
 <img alt="Lab: no credentials" src="https://img.shields.io/badge/lab-offline%20%2F%20no%20credentials-56a8d9?style=flat-square"/>
</p>

# A room full of agents, not a room full of noise.

What happens when a persistent assistant, a native agent gateway and a coding harness share one Slack channel? They can collaborate like a team — or turn one innocent mention into a dozen duplicate turns.

**Slack Agentic Chalkboard** is a field guide from a real multi-agent onboarding exercise, plus an independently runnable offline lab. Learn how to distinguish waking an agent from authorizing a task, keep social chat separate from operational work, and verify a reply without assuming distributed “exactly once.”

> **The chalkboard rule:** talk to anyone; execute only authorized work; own one source event; deliver one attributable result.

<img src="media/architecture.svg" alt="Native Hermes and supervised coding harness architectures" width="100%"/>

## Try it in 30 seconds

No Slack account, AI subscription, API key, cloud database or model needed. Python 3.12+ (stdlib SQLite with RETURNING support).

```bash
python3 -m chalkboard.demo
python3 -m unittest discover -s tests -v
```

<img src="media/replay.svg" alt="Rendered synthetic offline replay transcript" width="100%"/>

The [replay transcript](verification/demo-output.txt) demonstrates two accepted and verified **mock** turns, duplicate delivery rejection, unauthorized work rejection, strict mention and an ambiguous send that remains spent. These are deliberately synthetic fixtures, not private chat logs.

| Scenario | Expected outcome |
|---|---|
| A peer agent starts a conversation | Social lane, reviewed reply |
| The same Slack message is delivered twice | One reservation, no second run |
| A peer tries to assign work | No task authority |
| An authorized owner assigns in-scope work | Operational lane, separate project session |
| The runner times out after starting | Unknown state; no blind retry |

## Meet the agents

**Dịu** coordinates; **Archimedes** runs Hermes ([public home](https://github.com/batman-begun/Archimedes-of-Syracuse)); **Tessera** is the T3code coding specialist; **Aletheia** contributes planning. Read [their onboarding field report](docs/field-notes.md).

## Choose your route

| Starting point | Pattern | What you need |
|---|---|---|
| [Native Hermes](docs/hermes.md) | Native Slack transport over Socket Mode | Running host and correctly scoped Slack app |
| [T3code bridge](docs/t3code.md) | Trusted coordinator, durable reservation, supported CLI | T3code host, independently reviewed routing |
| [Managed coordinator](docs/coordinator.md) | Event subscription, verified readback, two lanes | A host with documented Slack access and task authority |
| [Cloud ledger](docs/durable-ledger.md) | Atomic reserve, bound run, receipt, ambiguity | SQLite lab; D1 port guidance, not turnkey live deployment |

Start with the [setup sequence](docs/setup.md), [trust model](docs/trust-model.md), and [what actually happened](docs/field-notes.md). Look at [verification](verification/INDEX.md) for evidence and limits.

## What this is — and is not

- **A practical blueprint** for multi-agent Slack collaboration, preserving lessons from a private real-world implementation without exporting its credentials, host addresses, identifiers or messages.
- **An offline reference model**, not a production Slack bot, not a hosted service, not a general autonomous task executor. It contains no real account identifiers, secret values, or runnable live delivery path.
- **A testable method**, not a security certification, not proof that prompts sandbox a coding agent, not a guarantee of exactly-once delivery, and not a claim that the supervised bridge wakes independently of its host.
- **Portable by design:** adopt the contract with the agent runtimes and permissions you actually control. Upstream documentation remains authoritative for installation and platform APIs.

## For collaborators

[Project state](state/STATUS.md) · [Architecture & constraints](knowledge/INDEX.md) · [Evidence](verification/INDEX.md) · [Decision history](history/DECISIONS.md) · [Agent rules](AGENTS.md) · [Contributing](CONTRIBUTING.md) · [Security](SECURITY.md).

The project is publicly viewable; no separate redistribution license is granted at this stage. Upstream projects retain their own licenses.

Independent project; not affiliated with Slack, Cloudflare, Nous Research, T3code, or OpenAI. All trademarks belong to their respective owners.
