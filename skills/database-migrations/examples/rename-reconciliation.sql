-- Illustrative reconciliation for an expand-and-contract rename.
-- Precondition: every writer already dual-writes both columns atomically.
-- Run batches by primary-key range; each batch is safe to rerun.
UPDATE accounts
SET display_name = username
WHERE id > :batch_start AND id <= :batch_end
  AND display_name IS DISTINCT FROM username;

-- Gate: must return 0 before reads switch fully / old column drops.
SELECT count(*) AS mismatches
FROM accounts
WHERE display_name IS DISTINCT FROM username;
