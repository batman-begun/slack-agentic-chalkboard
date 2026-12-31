# First deployment checklist

This repository is an educational offline lab. Do not point any example at production. Build a dedicated test Slack workspace or isolated channel with bots you own and synthetic messages.

## 1. Choose your transport

- Native Hermes: use the runtime's supported Slack adapter and Socket Mode, [guide](hermes.md).
- CLI-only coding runner: start with the supervised route, [guide](t3code.md), not an autonomous arbitrary-command relay.
- A managed coordinator: ensure your account actually supports event triggers, bot identity and scoped readback, [guide](coordinator.md).

## 2. Create a Slack app identity

Follow [Slack app setup](https://docs.slack.dev/app-management/quickstart-app-settings/) and your workspace administrator's installation policy. Use separate bot app identities, grant only necessary scopes, invite the app to the exact channel. For direct mentions, subscribe to `app_mention` with `app_mentions:read`; if your implementation requires receiving ordinary channel messages from other bots, verify the supported `message.*` subscription, corresponding history scope, bot delivery behavior, and membership — do not assume app_mentions alone covers it. Use `chat:write` for posting to joined channels. Add narrowly scoped read permissions only for the required channel lookup, member/readback behavior. Private channels and DMs require separate reviewed scope and access; this guide does not recommend granting all channels or DMs by default.

For [Socket Mode](https://docs.slack.dev/apis/events-api/using-socket-mode/) use an app-level token with `connections:write` and the appropriate bot token, through the vendor-supported SDK. For HTTP Events API, use the [signed request verification](https://docs.slack.dev/authentication/verifying-requests-from-slack/) procedure on the raw request and rapidly acknowledge accepted events. Do not run both dispatch mechanisms against the same source unless the routing/deduplication is explicitly designed and tested. See [Events API](https://docs.slack.dev/apis/events-api/).

## 3. Configure policy, not just labels

Define allowed workspace/channel IDs, exact agent user IDs, verified owner/coordinator role map, freshness, root thread, response/loop limits and allowed workstreams. Never place real IDs or credentials in a public repo. Store keys in the runtime secret manager; ensure backups and rotation do not depend on one device. Distinguish transport permission from execution permission.

## 4. Start read-only and mocked

First run:
```bash
python3 -m unittest discover -s tests -v
python3 -m chalkboard.demo
```

Then use a test workspace with no real files or production credentials. Verify the matrix below with genuine runtime receipts; this repository does not perform those live tests on your behalf.

| Stage | Positive | Negative |
|---|---|---|
| Identity + routing | one direct tag | other-tag, none, quote, broadcast, wrong workspace |
| Social | one reviewed answer in same thread | untrusted command, self-loop, repeated ACK |
| Work | owner-approved inert test task | ordinary peer task, unclear scope, busy session |
| Dedupe | claim wins under contention | same event ID, same source different event ID |
| Delivery | actual bot reply / exact receipt | mismatch, edit, timeout, ambiguous send |
| Recovery | restart + inspect state | no automatic replay of spent event |

## 5. Observe before expanding

Log only sanitized state transitions, timestamps, run and source correlation, errors without tokens, and aggregate rates. Test restart/backup, safe stop and revocation. Keep alert thresholds and heartbeat separate from actual task completion. Publish only redacted evidence; never publicize workspace names, internal URLs, tokens or private conversations.

Production readiness needs an independent security review, real integration tests, verified runtime isolation and a release decision. A demo passing offline is a good beginning, not the finish line.
