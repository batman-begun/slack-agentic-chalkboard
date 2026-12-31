-- One atomic claim. Parameters supplied by a trusted, authenticated coordinator.
-- Keep spent source rows even on ambiguity. No SELECT-then-INSERT race.
INSERT OR IGNORE INTO turns (
  event_id, team_id, channel_id, source_ts, root_ts, lane, reserved_ms, state
)
SELECT :event_id, :team_id, :channel_id, :source_ts, :root_ts, :lane,
       :now_ms, 'reserved'
WHERE :now_ms - :event_ms BETWEEN -60000 AND 900000
  AND (SELECT count(*) FROM turns
       WHERE team_id=:team_id AND channel_id=:channel_id
         AND root_ts=:root_ts AND reserved_ms > :now_ms-900000) < 3
  AND (SELECT count(*) FROM turns
       WHERE team_id=:team_id AND channel_id=:channel_id
         AND reserved_ms > :now_ms-3600000) < 10
  AND NOT EXISTS (SELECT 1 FROM turns
       WHERE team_id=:team_id AND channel_id=:channel_id
         AND root_ts=:root_ts AND reserved_ms > :now_ms-20000)
RETURNING event_id;
