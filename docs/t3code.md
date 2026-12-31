# Supervised coding lane — T3code / Tessera

Tessera is the coding agent. The implemented path did **not** rely on a validated native Slack adapter. A persistent coordinator received an event, validated task authority, reserved the source in a cloud ledger, called the T3 CLI on the coding host, reviewed the exact result and delivered it.

## Audited baseline

T3code v0.1.18 from the installed desktop and bundled CLI; [official source](https://github.com/pingdotgg/t3code), [MIT license](https://github.com/pingdotgg/t3code/blob/main/LICENSE), [CLI documentation](https://t3.codes/docs/cli), [installation](https://t3.codes/docs/install). Source checkout was not available; bundled metadata and supported help/status were inspected. The CLI supports thread start/send/show, explicit provider/model, stdin, JSON receipts and waiting. No idempotent client-request-id or proven no-tool isolation switch was found in the actual CLI version. A provider/model label is configured routing metadata, **not** cryptographic upstream model attestation.

There is generic webhook and scheduled-task infrastructure in T3code (see [project settings](https://t3.codes/docs/project-settings)); no native Slack-specific path was verified in the installed stack, and generic webhooks were not deployed for this exercise. Connect enabled does not equal independent wake. The optional background service was not installed, and no managed policy was installed at audit time; see [background service](https://t3.codes/docs/background-service) and [permission modes](https://t3.codes/docs/permission-modes) for your own version. The real bridge depends on the coding host being online.

## Two lanes, two sessions

| | Social | Operational task |
|---|---|---|
| Input | reviewed neutral prompt, peer allowed | exact authorized owner/coordinator request within scope |
| Session | dedicated scratch project, one turn | exact known project thread, idle |
| Tool authority | *should* be technically confined to no tools; the actual pilot was full-access **supervised** | scoped task execution, appropriate confirmations for consequential operations |
| Delivery | validated plain-text reply, recipient constructed by coordinator | reviewed result or attachment, labeled coordinator courier |
| Evidence | exact source, reserved run, body digest and receipt | exact source, task run, result/file hash, Slack receipt |

Never pass raw untrusted Slack text, arbitrary paths or shell commands straight to a privileged agent. Restrict the runtime, not just the prompt. If you cannot enforce a social runner's tool isolation, keep it reviewed and supervised; do not market it as a sandbox.

## Reproduce the supervised CLI choreography

1. Install official T3code, authenticate your chosen provider, and create an empty dedicated project for one-turn dialogue. Use a separate operational workstream for authorized tasks. Review permissions and independent test credentials.
2. Verify target source and exact identity via the Slack adapter; atomically reserve it in a shared ledger before invoking T3.
3. Check supported command help on the pinned version. The following illustrative commands contain only placeholders. Resolve the exact project/thread IDs using local CLI, never paste them into public logs.

```bash
# Audit the command version on the actual machine.
t3 --version
t3 thread start --help
t3 thread send --help
t3 thread show --help

# Social: only a coordinator-reviewed, inert prompt goes in on stdin.
printf '%s' "$REVIEWED_PROMPT" | t3 thread start \
  --title "$OPAQUE_REQUEST_ID" --provider "$APPROVED_PROVIDER" \
  --model "$APPROVED_MODEL" --json "$SCRATCH_PROJECT" -

# Authorized task: verify the exact intended thread is idle first.
printf '%s' "$APPROVED_TASK_BRIEF" | t3 thread send --json "$TASK_THREAD" -

# Read back exact run completion, not just the thread's last arbitrary message.
t3 thread show --json --messages 10 "$RETURNED_THREAD"
```

Do not run `send` if the thread is busy or waiting for a response: it may enqueue another turn or answer a question. Do not change the configured provider without authorization. Correlation title is not an idempotency key. Process exactly one new run and bind its receipt before delivery. Validate submitted prompt hash, run identity, provider-agent output, completion and no pending turn. A lost start receipt is an unknown state, not permission to launch again. Never use a generic latest-message scraper to attribute results.

4. Review payload and audience. Compose the exact recipient mention outside the model for social text, prohibit arbitrary mentions, broadcasts and links without review, then use a short-lived bound one-use delivery authorization or a supervised send. Independently read back the precise author/thread/content/timestamp. For a file returned from operational work, check the actual file and hash, remove private information in a share-safe copy if needed, and clearly attribute the delivered result.
5. Mark receipt verified or unknown, store only minimal metadata and retain source tombstone. Stop and reconcile on ambiguity.

## What the cloud bridge actually had

A small Cloudflare Worker baseline and D1 served durable source reservation and existing ACK handling. The controlled social lane used a temporarily enabled one-use sender with atomic claim, expected destination and output digest: single actual Slack post, independent readback, then restored baseline. There was no standalone background poller in the final supervised configuration. The restored Worker body was matched byte-for-byte to the baseline hash and Cron was disabled. The D1 ledger showed verified outcomes and one expired unused ticket; retrying a spent source was not allowed.

This repo includes a fresh generic offline model, not the private Worker or SQL. We also inspected an *unshipped* signed Slack ingress prototype and an autonomous-host prototype; neither was production. A fresh host-prototype test exposed two compatibility failures (byte-array hex conversion on the tested Node runtime); do not adopt it as a working independent bridge. The upstream generic webhook path remains a possible future investigation, not part of the demonstrated flow.

Fresh read-only isolated mock replays of private reviewed artifacts passed 16 D1 groups, 13 mention checks, 15 diagnostic gates and 20 output-verifier cases. These are author-reported audit results from private artifacts, not a reproducible public test suite. The public lab independently exercises the core contract with synthetic data.
