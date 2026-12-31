-- Synthetic metadata only; no message text, credentials, or model transcripts.
CREATE TABLE IF NOT EXISTS turns (
  event_id TEXT PRIMARY KEY,
  team_id TEXT NOT NULL,
  channel_id TEXT NOT NULL,
  source_ts TEXT NOT NULL,
  root_ts TEXT NOT NULL,
  lane TEXT NOT NULL CHECK(lane IN ('social','task')),
  reserved_ms INTEGER NOT NULL,
  state TEXT NOT NULL CHECK(state IN ('reserved','running','candidate','verified','unknown')),
  run_ref TEXT UNIQUE CHECK(run_ref IS NULL OR length(run_ref)>0),
  result_hash TEXT,
  receipt TEXT UNIQUE CHECK(receipt IS NULL OR length(receipt)>0),
  UNIQUE(team_id, channel_id, source_ts)
);
CREATE INDEX IF NOT EXISTS turns_thread_window
  ON turns(team_id, channel_id, root_ts, reserved_ms);
CREATE INDEX IF NOT EXISTS turns_channel_window
  ON turns(team_id, channel_id, reserved_ms);
