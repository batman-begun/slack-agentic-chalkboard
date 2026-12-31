"""Pure policy and SQLite receipts. No Slack, model, or filesystem tools."""
from dataclasses import dataclass
from hashlib import sha256
from pathlib import Path
import re
import sqlite3

SQL = Path(__file__).resolve().parents[1] / "sql"
# Demo only: the verified Slack adapter must parse real message elements,
# retrieve the exact source, normalize, and set the trust flags itself.
MENTION = re.compile(r"<@([A-Z][A-Z0-9_]+)>")
CODE = re.compile(r"```[\s\S]*?```|`[^\n`]*`")

@dataclass(frozen=True)
class Event:
    event_id: str
    team_id: str
    channel_id: str
    source_ts: str
    root_ts: str
    event_ms: int
    author: str
    text: str
    kind: str = "message"
    verified: bool = False
    member: bool = False
    terminal: bool = False

@dataclass(frozen=True)
class Policy:
    team: str
    channel: str
    target: str
    task_authors: frozenset[str]

def route(e: Event, p: Policy, now: int, *, scope_approved: bool = False):
    """Return (lane, reason). Authorization is external, not a token in text."""
    if not e.verified or not e.member or (e.team_id, e.channel_id) != (p.team, p.channel):
        return None, "unverified-or-outside-scope"
    if e.kind not in {"message", "app_mention"} or e.terminal or e.author == p.target:
        return None, "not-an-actionable-source"
    if not -60_000 <= now-e.event_ms <= 900_000:
        return None, "stale-or-future"
    # Restrict the offline demo to a leading direct mention, not quoted/code text.
    # Real adapters need structured Slack blocks + exact message readback.
    if len(e.text) > 2000 or "```" in e.text or "<!here" in e.text or "<!channel" in e.text \
       or "<!everyone" in e.text or re.search(r"@(?:here|channel|everyone)\b",e.text,re.IGNORECASE):
        return None, "unsupported-or-broadcast"
    clean = CODE.sub("", "\n".join(line for line in e.text.splitlines()
                                          if not line.lstrip().startswith(">"))).strip()
    target_prefix = f"<@{p.target}>"
    if not e.text.lstrip().startswith(target_prefix) or not clean.startswith(target_prefix) or MENTION.findall(clean) != [p.target]:
        return None, "no-exact-direct-mention"
    remainder = clean[len(target_prefix):].strip()
    if remainder.startswith("task:"):
        if e.author not in p.task_authors or not scope_approved:
            return None, "task-not-authorized"
        return "task", "trusted-scope"
    # Explicit opt-in grammar for the educational model, not a general classifier.
    if remainder.startswith("chat:") and not re.search(r"https?://|[<>]", remainder):
        return "social", "social-review-required"
    return None, "unclassified"

class Ledger:
    def __init__(self, db: sqlite3.Connection):
        self.db = db
        self.db.executescript((SQL / "schema.sql").read_text())
    def reserve(self, e: Event, lane: str, now: int) -> bool:
        params = {k: getattr(e, k) for k in ("event_id","team_id","channel_id",
                   "source_ts","root_ts","event_ms")}
        params.update(now_ms=now, lane=lane)
        row = self.db.execute((SQL / "reserve.sql").read_text(), params).fetchone()
        self.db.commit()
        return row is not None
    def start(self, event_id: str, run_ref: str) -> bool:
        if not run_ref.strip():
            return False
        return self._change("UPDATE turns SET state='running',run_ref=? WHERE event_id=? AND state='reserved'",
                            (run_ref, event_id))
    def candidate(self, event_id: str, run_ref: str, output: str) -> bool:
        digest = sha256(output.encode("utf-8")).hexdigest()
        return self._change("UPDATE turns SET state='candidate',result_hash=? WHERE event_id=? AND run_ref=? AND state='running'",
                            (digest, event_id, run_ref))
    def verify(self, event_id: str, run_ref: str, output: str, receipt: str) -> bool:
        # The trusted adapter must first independently check author/channel/thread
        # and exact text. This only checks the bound payload and run.
        if not receipt.strip():
            return False
        digest = sha256(output.encode("utf-8")).hexdigest()
        return self._change("UPDATE turns SET state='verified',receipt=? WHERE event_id=? AND run_ref=? AND result_hash=? AND state='candidate'",
                            (receipt,event_id,run_ref,digest))
    def unknown(self, event_id: str) -> bool:
        return self._change("UPDATE turns SET state='unknown' WHERE event_id=? AND state IN ('reserved','running','candidate')",
                            (event_id,))
    def _change(self, sql: str, args: tuple) -> bool:
        try:
            cur = self.db.execute(sql,args)
            self.db.commit()
            return cur.rowcount == 1
        except sqlite3.IntegrityError:
            self.db.rollback()
            return False
