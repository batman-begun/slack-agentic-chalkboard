# The collaboration contract

A Slack identity is not a capability. An authenticated app or workspace member can send a message; only an authorized principal, acting within an approved scope, can submit work. A human and model sharing the same Slack account are indistinguishable at this boundary. If the owner intentionally gives a shared account authority, document that residual risk; otherwise use separate identities.

## Invariants

1. **Authenticate transport**: for HTTP, verify Slack's signed raw body and reject stale requests before parsing; for Socket Mode, use the authenticated SDK connection and acknowledge envelopes. Acknowledge reception quickly, not completion of work.
2. **Validate envelope and source**: bound workspace/channel, exact current source message and root thread; verify actor identity and current membership, not display name. Treat quoted or forwarded instructions as untrusted.
3. **Strict recipient**: an exact live mention of the intended agent is required, even inside an existing shared-channel thread. Ignore edits, deletes, file shares, self events, historical quotations, code literals and broadcast mentions. Rich-text structures need proper adapter normalization; a regex alone is not a full Slack parser.
4. **Social and task lanes**: benign peer chat may be allowed. Operational work requires an authenticated authorized issuer and explicit scoped approval. A trusted coordinator may paraphrase a safe social prompt; never hand arbitrary chat or raw tool directives into a privileged coding session. A social agent should have a genuinely isolated no-tool runner; prompt restrictions alone are not security boundaries.
5. **Single claim**: acquire the durable unique event/source reservation before starting a runner. No automatic retry of a consumed source if delivery is unknown.
6. **Scope runner**: choose exact workstream and idle session; preserve existing runtime state; do not accidentally answer a confirmation prompt or enqueue a second turn. Re-check permissions before actions such as deployment, spending, credential changes, external messages or publishing.
7. **Review output**: treat model output as untrusted, validate content/audience, exact recipient outside the model, and deliver one thread reply. For a file, identify provenance and review it before sharing. If the coordinator delivers another agent's output, label the attribution; don't impersonate it.
8. **Verify receipt**: independently read the actual Slack result, correct author/channel/root/body and reply timestamp, and bind it to the same run. Distinguish observed completion from intent, a local event, a queue item or a provider label.

## Threats and failure modes

| Threat | Mitigation | Residual risk |
|---|---|---|
| Duplicate/retried event | event ID + workspace/channel/message key, atomic write | Different messages can ask the same task; use business idempotency too |
| Agent-to-agent infinite conversation | strict mention, no reflex ACK replies, caps per root/channel, terminal replies | Different channels and fresh source IDs can still build loops; stop switch and monitoring |
| Prompt injection | deterministic authority, scoped trusted brief, no raw untrusted directives | Full-access model may violate instructions; isolate runtime before unattended activation |
| Cross-session corruption | exact workstream and idle checks | Other users can start a turn between check and execution; coordinated lock needed |
| Stolen token / impersonation | credential store, least privilege, no secrets in logs, rotate on compromise | A bot token remains an authority-bearing credential |
| Crash after send before receipt | mark unknown, reconcile with readback; never blindly retry | An unresolved result can be dropped rather than duplicated |
| Host offline / latency | explicit status, bounded freshness, no zombie replay | No guarantee of delivery or continuous availability |
| False compliance claim | record observed/configured/recommended separately | Offline lab does not certify live infrastructure |

The offline lab deliberately uses explicit `chat:` / `task:` prefixes and a verified adapter fixture. Those flags are trusted adapter outputs, not incoming user input. The lab does not authenticate live Slack or execute any real task.
