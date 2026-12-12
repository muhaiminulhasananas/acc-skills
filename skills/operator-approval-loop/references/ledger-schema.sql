-- Approval ledger schema (SQLite dialect; adapt types for Postgres).
-- Design goals: epoch-bound decisions, immutable approval snapshots,
-- single active delivery claim, append-only audit rows, and a freeze
-- switch that makes the whole ledger read-only during incident review.
-- This is a reference implementation to adapt, not a drop-in product.

PRAGMA foreign_keys = ON;

CREATE TABLE IF NOT EXISTS obligations (
    id            INTEGER PRIMARY KEY,
    counterparty  TEXT NOT NULL,
    channel       TEXT NOT NULL,
    direction     TEXT NOT NULL CHECK (direction IN ('outbound','inbound')),
    status        TEXT NOT NULL DEFAULT 'drafted'
                  CHECK (status IN ('drafted','approved','rejected','sent','cancelled')),
    epoch         INTEGER NOT NULL DEFAULT 1 CHECK (epoch >= 1),
    created_at    TEXT NOT NULL,
    updated_at    TEXT NOT NULL
);

-- One open drafted obligation per (counterparty, channel, direction):
-- re-filing updates the same obligation and bumps its epoch.
CREATE UNIQUE INDEX IF NOT EXISTS one_open_obligation
    ON obligations (counterparty, channel, direction)
    WHERE status IN ('drafted','approved');

CREATE TABLE IF NOT EXISTS obligation_drafts (
    obligation_id INTEGER PRIMARY KEY REFERENCES obligations(id),
    epoch         INTEGER NOT NULL,
    body          TEXT NOT NULL,
    body_sha256   TEXT NOT NULL CHECK (length(body_sha256) = 64),
    origin_platform TEXT,
    origin_channel  TEXT,
    origin_thread   TEXT,
    origin_user     TEXT,
    priority      TEXT NOT NULL DEFAULT 'P2'
                  CHECK (priority IN ('P0','P1','P2','P3')),
    context_json  TEXT NOT NULL DEFAULT '{}',
    filed_at      TEXT NOT NULL
);

CREATE TABLE IF NOT EXISTS obligation_decisions (
    id            INTEGER PRIMARY KEY,
    obligation_id INTEGER NOT NULL REFERENCES obligations(id),
    epoch         INTEGER NOT NULL,
    operator_id   TEXT NOT NULL,
    verdict       TEXT NOT NULL CHECK (verdict IN ('approved','rejected')),
    nonce         TEXT NOT NULL,
    note          TEXT,
    decided_at    TEXT NOT NULL,
    UNIQUE (obligation_id, nonce)          -- double-tap idempotency
);

-- Immutable snapshot written by the authorised decision writer at
-- approval time. Dispatch reads ONLY this table for text/destination.
CREATE TABLE IF NOT EXISTS approval_snapshots (
    decision_id   INTEGER PRIMARY KEY REFERENCES obligation_decisions(id),
    obligation_id INTEGER NOT NULL REFERENCES obligations(id),
    epoch         INTEGER NOT NULL,
    body          TEXT NOT NULL,
    body_sha256   TEXT NOT NULL CHECK (length(body_sha256) = 64),
    destination   TEXT NOT NULL,
    created_at    TEXT NOT NULL
);

CREATE TRIGGER IF NOT EXISTS snapshot_no_update
BEFORE UPDATE ON approval_snapshots
BEGIN SELECT RAISE(ABORT, 'approval snapshots are immutable'); END;

CREATE TRIGGER IF NOT EXISTS snapshot_no_delete
BEFORE DELETE ON approval_snapshots
BEGIN SELECT RAISE(ABORT, 'approval snapshots are immutable'); END;

CREATE TABLE IF NOT EXISTS delivery_claims (
    token         TEXT PRIMARY KEY,        -- random, unguessable
    obligation_id INTEGER NOT NULL REFERENCES obligations(id),
    decision_id   INTEGER NOT NULL REFERENCES obligation_decisions(id),
    state         TEXT NOT NULL DEFAULT 'claimed'
                  CHECK (state IN ('claimed','dispatching','unknown',
                                   'delivered','cancelled')),
    claimed_at    TEXT NOT NULL,
    updated_at    TEXT NOT NULL,
    UNIQUE (decision_id)                   -- a decision is claimed once, ever
);

-- At most one active (non-terminal) claim per obligation.
CREATE UNIQUE INDEX IF NOT EXISTS one_active_claim
    ON delivery_claims (obligation_id)
    WHERE state IN ('claimed','dispatching','unknown');

CREATE TABLE IF NOT EXISTS obligation_deliveries (
    id            INTEGER PRIMARY KEY,
    obligation_id INTEGER NOT NULL REFERENCES obligations(id),
    decision_id   INTEGER NOT NULL REFERENCES obligation_decisions(id),
    claim_token   TEXT NOT NULL REFERENCES delivery_claims(token),
    coordinate    TEXT NOT NULL,           -- provider message id / receipt ref
    evidence_json TEXT NOT NULL DEFAULT '{}',
    delivered_at  TEXT NOT NULL,
    UNIQUE (obligation_id, decision_id)    -- one proof of send per decision
);

-- Receipts may only be inserted for a claim that is dispatching/unknown
-- (i.e. a send was actually attempted), never for a merely-claimed row.
CREATE TRIGGER IF NOT EXISTS receipt_requires_dispatch
BEFORE INSERT ON obligation_deliveries
WHEN NOT EXISTS (
    SELECT 1 FROM delivery_claims
    WHERE token = NEW.claim_token AND state IN ('dispatching','unknown'))
BEGIN SELECT RAISE(ABORT, 'receipt without dispatch attempt'); END;

CREATE TRIGGER IF NOT EXISTS receipt_no_update
BEFORE UPDATE ON obligation_deliveries
BEGIN SELECT RAISE(ABORT, 'delivery receipts are append-only'); END;

CREATE TRIGGER IF NOT EXISTS receipt_no_delete
BEFORE DELETE ON obligation_deliveries
BEGIN SELECT RAISE(ABORT, 'delivery receipts are append-only'); END;

-- Current draft view: what an operator decision would bind to right now.
CREATE VIEW IF NOT EXISTS current_drafts AS
SELECT o.id AS obligation_id, o.counterparty, o.channel, o.status,
       o.epoch, d.body, d.body_sha256, d.priority, d.filed_at
FROM obligations o
JOIN obligation_drafts d
  ON d.obligation_id = o.id AND d.epoch = o.epoch;

-- Bound drafts: approvals whose snapshot still matches the live epoch.
-- Anything not in this view must not dispatch.
CREATE VIEW IF NOT EXISTS bound_approvals AS
SELECT s.decision_id, s.obligation_id, s.epoch, s.body,
       s.body_sha256, s.destination
FROM approval_snapshots s
JOIN obligations o ON o.id = s.obligation_id
WHERE o.epoch = s.epoch AND o.status = 'approved';

-- Freeze switch: insert a row to make ledger tables read-only during
-- incident review / legal hold. Triggers below consult it.
CREATE TABLE IF NOT EXISTS ledger_freeze (
    id INTEGER PRIMARY KEY CHECK (id = 1),
    frozen_at TEXT NOT NULL,
    reason TEXT NOT NULL
);

CREATE TRIGGER IF NOT EXISTS freeze_obligations_insert
BEFORE INSERT ON obligations
WHEN EXISTS (SELECT 1 FROM ledger_freeze)
BEGIN SELECT RAISE(ABORT, 'ledger frozen'); END;

CREATE TRIGGER IF NOT EXISTS freeze_obligations_update
BEFORE UPDATE ON obligations
WHEN EXISTS (SELECT 1 FROM ledger_freeze)
BEGIN SELECT RAISE(ABORT, 'ledger frozen'); END;

CREATE TRIGGER IF NOT EXISTS freeze_drafts_insert
BEFORE INSERT ON obligation_drafts
WHEN EXISTS (SELECT 1 FROM ledger_freeze)
BEGIN SELECT RAISE(ABORT, 'ledger frozen'); END;

CREATE TRIGGER IF NOT EXISTS freeze_drafts_update
BEFORE UPDATE ON obligation_drafts
WHEN EXISTS (SELECT 1 FROM ledger_freeze)
BEGIN SELECT RAISE(ABORT, 'ledger frozen'); END;

CREATE TRIGGER IF NOT EXISTS freeze_decisions_insert
BEFORE INSERT ON obligation_decisions
WHEN EXISTS (SELECT 1 FROM ledger_freeze)
BEGIN SELECT RAISE(ABORT, 'ledger frozen'); END;

CREATE TRIGGER IF NOT EXISTS freeze_claims_insert
BEFORE INSERT ON delivery_claims
WHEN EXISTS (SELECT 1 FROM ledger_freeze)
BEGIN SELECT RAISE(ABORT, 'ledger frozen'); END;

CREATE TRIGGER IF NOT EXISTS freeze_claims_update
BEFORE UPDATE ON delivery_claims
WHEN EXISTS (SELECT 1 FROM ledger_freeze)
BEGIN SELECT RAISE(ABORT, 'ledger frozen'); END;
