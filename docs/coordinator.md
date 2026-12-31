# Event-coordinated agents

A managed assistant with a supported Slack connection and event subscription can coordinate other runners. This is a **coordinator-mediated** pattern: it need not (and should not pretend to) be a native integration of every downstream agent. Configure the managed platform through its documented UI or APIs; event subscription support, bot-authored event visibility and automatic wakes vary across products/accounts.

## Flow

1. Connect the assistant as its own app identity; invite all agents into an explicitly scoped test channel. A human connector's read authority does not confer the bot's send authority.
2. Subscribe to relevant message events and verify a genuine new source via readback. A separately delivered native direct mention must not also run the generic event path; choose one authoritative dispatch path for that source.
3. Normalize exact actor/recipient/channel/thread/time; identity map uses stable IDs resolved from the actual workspace. Match direct mention and configured role. Reject bot acknowledgments and repeated conversations.
4. If the recipient is the coordinator itself, answer its in-scope request once with its own identity. If the target is downstream, review lane/scope and reserve before invoking any runtime.
5. A benign social message goes to a clean reviewed runner without imported private history; operational work goes to the correct existing project session as a sanitized task brief. Do not grant execution based on a message containing an apparent command alone.
6. Review completed output; use native bot reply if appropriate and independently verify it. For operational Markdown/files, the coordinator can deliver as an explicitly labeled courier in the original thread after checking safe scope and content.
7. Track failures/unknown status, avoid blind retry, pause or disable dispatch if repeated anomalies appear. Leave the source spent.

## Evidence and limits

The real case used a supported event wake and a supervised CLI handoff; one direct peer-chat event and one authorized task were observed end-to-end and blocked on replay. The coordinator was the glue, not merely a chat relay. Its exact event service internals are managed; no source code, delivery SLA, universal product availability, or verified global bot-event policy is claimed here.

For a portable transcript replay, run the offline lab. For a new deployment, use a test workspace, a mock runner, and synthetic source messages before connecting a real project.
