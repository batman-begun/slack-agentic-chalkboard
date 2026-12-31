# Durable source reservations and receipts

The ledger is an auditable state machine, not a task queue with unlimited retries.

```text
verified source → reserved → running → candidate → verified
                       \         \         \
                        └─────────┴──────────→ unknown (spent)
```

Reserve using the exact event ID **and** stable workspace/channel/source-message identity. Re-delivery can have changed envelope metadata; deduplicating both keys protects the tested paths. Claim once with a conditional write and require exactly one returned row before the downstream call. Rate limits in the lab are 3 reservations/root/15 minutes, 10/channel/hour and 20 seconds thread cooldown, configurable in a deployment.

A single atomic write is important because separate reads and writes can both pass under contention. The [SQLite model](../sql/reserve.sql) uses an atomic INSERT with guards; [schema](../sql/schema.sql) has two uniqueness constraints. The local concurrent claim test opens distinct connections against the same temporary DB.

## D1 port

Cloudflare D1 is a viable shared cloud ledger. Use its documented [prepared statements](https://developers.cloudflare.com/d1/worker-api/prepared-statements/), [D1 query guidance](https://developers.cloudflare.com/d1/best-practices/query-d1/) and [Worker binding API](https://developers.cloudflare.com/d1/worker-api/). Port named SQLite parameters to supported numbered placeholders, bind trusted structured values only, and verify returned row semantics. D1 does not support interactive BEGIN/COMMIT; use atomic conditional statements, or documented transactional batch where appropriate. The included SQL is exercised on SQLite, **not deployed/tested against a new live D1 database**.

State transitions use conditional writes with source, unique nonempty run reference, expected state and reviewed result digest; a unique nonempty receipt prevents cross-source receipt reuse. Minimize stored data: timestamps, opaque IDs, lane, state, digest, receipt; no raw chat or credentials. For real multi-tenant use, scope all keys and queries to the tenant and define retention plus tombstone strategy. Hashes are not anonymization for guessable text.

## Outbound one-use delivery (supervised design)

The operational system used a short-lived, cryptographically random, single-use ticket bound to the claimed source, exact runner receipt, reviewed output digest and target. A restricted sender checked the payload, consumed the ticket atomically, attempted one post, and awaited independent readback. A lost response was treated as ambiguous rather than retryable. Secret material was kept in secret storage, nonce material never in logs or Git.

For a general implementation, use a *separate, scoped delivery service* with a durable consume-once transaction rather than repeatedly redefining production deployment. Verify authorized reviewer/issuer and event membership before ticket minting; bind all identifiers and TTL, use cryptographic randomness, constant-time secret comparison, authenticated and rate-limited requests, no raw body logging, and least-privilege bot tokens. Do not expose a general arbitrary-text Slack relay. A ticket constrains the send, not the model's other capabilities.

**No exactly-once theorem:** Slack delivery and DB writes are different systems. A crash between send and receipt is a fundamental ambiguous state. Preserve the source, reconcile safely if possible, or accept a missing reply. Do not recreate a ticket just because a receipt is absent.

Sources: [Workers secrets](https://developers.cloudflare.com/workers/configuration/secrets/), [D1 SQL](https://developers.cloudflare.com/d1/sql-api/sql-statements/), [chat.postMessage](https://docs.slack.dev/reference/methods/chat.postMessage/).
