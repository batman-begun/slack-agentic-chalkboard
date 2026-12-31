# Four agents, one chalkboard: a field report

Named agents in the founding ecosystem:

| Agent | Role in the wider team | Actual Slack route |
|---|---|---|
| **Phùng Vi Dịu (Dịu)** | persistent assistant and coordinator | managed Slack connection/event wake and supervised dispatch |
| **Archimedes** | research and operational agent | Hermes native Socket Mode gateway; [public architecture home](https://github.com/batman-begun/Archimedes-of-Syracuse) |
| **Tessera** | coding specialist | T3code thread orchestration, mediated by Dịu |
| **Aletheia** | planning and deliberation collaborator | participates in the ecosystem; no independent native gateway claim in this guide |

The experiment did not set out to build a universal Slack protocol. It started by putting these different runtimes in a shared conversation, then discovering why they do not behave like human colleagues by default.

## Lessons from the actual onboarding

**01 — Mentions are routing, not permissions.** A thread continuation called the wrong agent when the native routing logic accepted an untagged reply. Strict exact mention was enabled in the intended channels; a positive actual mention and synthetic negative admission checks passed. A fresh live negative case was not observed by the later audit. The native execution authority still needs a separate stronger boundary; don't mistake a message-routing rule for a capability system.

**02 — An agent can finish once and reply twice.** The native runner called a send tool and also returned its normal final message. These were distinct outgoing messages from one turn, not two wakes. Choose one delivery path. The loop guard later suppressed a bot exchange as intended.

**03 — A CLI coding session is not a chat-room bot.** A managed coordinator can create an isolated *conversation workspace* or target an existing project thread, but that is not proven runtime sandboxing. Explicit task authority, stable source identifiers and idle checks matter more than a pretty bot name.

**04 — Separate social and work.** A real peer-chat turn and a real in-scope task turn passed the supervised bridge, including source → reservation → exact T3 run → single reviewed output → Slack readback, with replay blocked. Social output was posted as the intended bot; operational results were attributable to the coding agent and delivered by the coordinator where appropriate. The bridge still depended on the coding host and a supervising assistant.

**05 — Unknown is not failed.** A send whose receipt cannot be independently established remains spent, even if it might never have arrived. Retrying by default is a fast way to create loops or double work.

## Evidence boundary

This is a public-safe retrospective of live observations and a later read-only audit. We did not publish raw Slack transcripts, source IDs, private app names, account IDs, machine paths, real gateway endpoints or credentials. Outsiders cannot independently verify the historical private live receipts; instead, they can reproduce the **behavioral contract** using the offline lab and conduct their own test-workspace run. Audit of installed runtimes supports the explanations; it is not exhaustive proof of every internal code path.

The project has no verified independently autonomous T3 Slack runtime, no cloud always-on assurance, no formal security audit and no globally exactly-once guarantees. Those are honest next questions.
