-- Runnable demo of expand/backfill/reconcile on a temp table.
-- Run: psql -v ON_ERROR_STOP=1 -f expand-contract-demo.sql
BEGIN;
CREATE TEMP TABLE demo_users (id int PRIMARY KEY, username text, display_name text)
  ON COMMIT DROP;
INSERT INTO demo_users VALUES
  (1, 'anas', NULL), (2, 'ahona', NULL), (3, NULL, NULL), (4, 'shapla', 'stale');

-- Expand already done (display_name exists). Backfill only where missing,
-- preserving values new code already wrote:
UPDATE demo_users SET display_name = username
WHERE display_name IS NULL AND username IS NOT NULL;

-- Reconciliation: rows still disagreeing (id 4 is intentionally stale and
-- must be investigated, not silently overwritten):
SELECT id, username, display_name FROM demo_users
WHERE display_name IS DISTINCT FROM username;
-- Expected: id 4 only. Resolve by deciding which writer is authoritative,
-- then re-run until zero rows before the contract step drops `username`.

-- Safe column-add shapes on the same table:
ALTER TABLE demo_users ADD COLUMN avatar_url text;                 -- nullable: fast
ALTER TABLE demo_users ADD COLUMN is_active boolean NOT NULL DEFAULT true; -- const default
-- Volatile default: add nullable, backfill, then set the default.
ALTER TABLE demo_users ADD COLUMN sampled_at timestamptz;
UPDATE demo_users SET sampled_at = clock_timestamp() WHERE sampled_at IS NULL;
ALTER TABLE demo_users ALTER COLUMN sampled_at SET DEFAULT clock_timestamp();
ROLLBACK; -- demo only; nothing persists
