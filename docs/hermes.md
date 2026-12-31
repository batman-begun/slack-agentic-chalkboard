# Native Slack lane — Hermes / Archimedes

Archimedes uses the native Slack gateway in Hermes Agent. This is the short path: an authenticated Slack Socket Mode connection feeds the platform adapter, which gates and routes messages to the agent runtime.

## Audited baseline

The installed source checkout was clean at [Hermes v1.1.2 / d8778557](https://github.com/NousResearch/hermes-agent/tree/d8778557d325ba4ad5c7da02ec9717c7e7b72e66), with the runtime reporting v1.1.2; its package metadata reported a different version, so use the observed CLI version **and** checkout commit rather than assuming metadata equivalence. The upstream code is MIT-licensed; we do not redistribute it here.

| Layer | Source to inspect in that pinned upstream revision |
|---|---|
| Native Slack adapter | `plugins/platforms/slack/adapter.py`: connect, Bolt handlers, prefilter, bot-sender admission, channel gate, message event assembly, send and watchdog |
| Inbound admission | `gateway/run_inbound.py`, `gateway/authz_mixin.py`: principal authorization, chat grants, bot chain admission |
| Session routing | `gateway/session.py`: namespaced session key, channel and root thread |
| Reconfiguration | `gateway/run_platform_reconcile.py`, `gateway/run_profile_reconcile.py`: profile-local affected adapter reconciliation |
| Manifest | `hermes_cli/slack_cli.py`; upstream [Slack documentation](https://github.com/NousResearch/hermes-agent/blob/d8778557d325ba4ad5c7da02ec9717c7e7b72e66/apps/docs/content/en/user-guide/messaging/slack.md) |

## Set up a dedicated profile

1. Install the pinned (or newly reviewed) Hermes version and create a named profile separate from other work. Generate the upstream manifest using `hermes slack manifest --agent-view --write` **after confirming the intended test profile and path**. Inspect the manifest, don't blindly grant every feature.
2. Create a Slack app, enable Socket Mode, create a dedicated app-level token with `connections:write`, install the bot with minimal scopes. Native peer messages may require `message.channels` plus relevant read scope; direct mentions use `app_mention`. Add private/DM/files/commands only if you have specifically reviewed and need them.
3. Store the bot token and app token securely in the named profile's secret mechanism. Verify `auth.test` returns the intended bot/workspace identity. Invite it to a test channel.
4. Configure native strict admission for the intended channels. An illustrative subset of the **extra settings**, not a complete config file:

```yaml
platforms:
  slack:
    enabled: true
    extra:
      require_mention: true
      allow_bots: mentions
      strict_mention: true
      require_mention_channels:
        - REPLACE_WITH_TEST_CHANNEL_ID
      allowed_channels:
        - REPLACE_WITH_TEST_CHANNEL_ID
```

Use real IDs only locally. Verify exact effective configuration and run the negative tests. In the pinned adapter, strict mention plus force-listed channels prevents sticky continuation from listening to untagged messages; merely setting a mention-required list is not equivalent. Free-response channels have special behavior, and one-to-one DMs bypass ordinary channel mention rules. Do not configure free-response channels or mention aliases for strict tests. Consider disabling DMs if your use case needs no DMs; check the supported setting in your pinned version. Start the gateway using the documented profile-specific service or foreground command in the upstream Slack guide; observe the intended profile and connection before sending test traffic.

## Runtime behaviors learned

- Socket Mode is authenticated transport, not authorization. Bolt registers mention/channel handlers; the adapter filters self/system/peer bot events, checks mention gating then builds a normalized message.
- A Slack root thread is mapped to the session key with workspace/channel context. Named profiles separate their runtime state, but conversations in a shared channel thread may share a session. Do not conflate a root thread with a per-agent sandbox.
- The native gateway has bounded **in-memory** event deduplication and loop suppression, including duplicate normalized text, reply-to-reply limits, hop/rate caps, cooldown, and human reset. The audited defaults are 4 hops, 20 bot posts per 300 seconds and 600-second cooldown, keyed by profile/platform/chat rather than per thread. Do not turn this off to make bots reply more often.
- A native gateway may emit its own final response. Calling a manual send tool in the same turn can create a second visible message. Adopt one outbound path; long content may be chunked by the native sender, so distinguish one logical result from one API call.
- Watchdog/reconcile handles reconnect and changed adapter configuration. It is not durable task idempotency and not proof of an always-on host.

## Critical security distinction

Native strict mention controls who wakes, not who may **act**. In the audited code, a peer bot allowed by the bot gate can bypass a human-only allowlist check. A model's profile-memory instruction saying "only the owner/coordinator assigns tasks" is advisory, not an enforced capability boundary. Use a deterministic external authorization dispatcher, restricted toolsets and distinct least-privilege social execution before claiming hardened authority; the original native profile does not provide that guarantee.

## Verification and gaps

Read-only inspection confirmed the runtime process was alive and the profile had strict mention enabled, mention-only peer bot admission and three force-listed channels. The cached Slack status still reported disabled with the earlier adapter-teardown timestamp; whether it was stale or reflected current connectivity could not be independently resolved. Current connection was **not** re-probed to avoid interrupting real work. A prior real direct mention triggered one Hermes turn; a separate duplicate send was traced to manual send plus native final response. A later bot exchange was intentionally blocked by the native loop guard.

Offline audit extracted exact gate and loop-guard functions from the pinned source, exercising 12/12 admission checks and 13 loop-guard assertions plus hop/budget iterations with synthetic fixtures. The upstream full tests were not run by us. For your installation, use a separate fixture environment and run the upstream smoke test with `scripts/run_tests.sh tests/gateway/test_slack_peer_agent_smoke.py -q` after confirming the pinned checkout and test prerequisites. Inspect `tests/gateway/test_slack_peer_agent_smoke.py`, `test_slack_mention.py`, `test_slack_require_mention_channels.py`, `test_slack_bot_auth_bypass.py`, `test_slack_dedup_ttl.py`, `test_session_key_slack_scope.py`, `test_slack_socket_reconnect_heal.py`, and `test_bot_loop_guard.py`.

The host must be awake, connected and able to access its configured model provider. A server can host this runtime but requires its own isolation, secret management and recovery testing. Nothing here attests current uptime or guarantees exactly-once task execution.
