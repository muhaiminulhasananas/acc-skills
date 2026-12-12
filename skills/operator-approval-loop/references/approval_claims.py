"""Reference claim protocol for the operator approval loop (SQLite).

Own implementation illustrating the contract in workflow-and-invariants.md:
epoch/hash-bound snapshots, single active claim, dispatch only from the
snapshot, unknown outcomes never auto-retry, reconciliation by evidence.

Adapt the storage layer to your database; keep the state machine and the
transaction boundaries. All timestamps are caller-supplied ISO strings so
tests can control time.
"""
from __future__ import annotations

import hashlib
import secrets
import sqlite3
from contextlib import contextmanager


class ClaimError(Exception):
    """Raised when a claim transition is not permitted."""


def connect(path: str) -> sqlite3.Connection:
    db = sqlite3.connect(path)
    db.row_factory = sqlite3.Row
    db.execute("PRAGMA foreign_keys = ON")
    db.execute("PRAGMA journal_mode = WAL")
    return db


@contextmanager
def _tx(db: sqlite3.Connection):
    """Immediate transaction: writers serialise, readers see snapshots."""
    db.execute("BEGIN IMMEDIATE")
    try:
        yield
    except BaseException:
        db.execute("ROLLBACK")
        raise
    else:
        db.execute("COMMIT")


def _snapshot(db, obligation_id: int, decision_id: int) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM bound_approvals WHERE obligation_id = ? AND decision_id = ?",
        (obligation_id, decision_id),
    ).fetchone()
    if row is None:
        raise ClaimError(
            "no bound approval snapshot (stale epoch, missing snapshot, "
            "or obligation not approved); dispatch refused"
        )
    if hashlib.sha256(row["body"].encode()).hexdigest() != row["body_sha256"]:
        raise ClaimError("snapshot hash mismatch; dispatch refused")
    return row


def _claim_row(db, token: str) -> sqlite3.Row:
    row = db.execute(
        "SELECT * FROM delivery_claims WHERE token = ?", (token,)
    ).fetchone()
    if row is None:
        raise ClaimError(f"unknown claim token: {token!r}")
    return row


def claim(db, obligation_id: int, decision_id: int, *, now: str) -> str:
    """Reserve the single dispatch slot for an approved decision.

    Returns the claim token. Raises ClaimError if the approval is not
    bound to the current epoch or another active claim exists.
    """
    token = secrets.token_urlsafe(24)
    with _tx(db):
        _snapshot(db, obligation_id, decision_id)  # validates binding+hash
        try:
            db.execute(
                "INSERT INTO delivery_claims"
                " (token, obligation_id, decision_id, state, claimed_at, updated_at)"
                " VALUES (?, ?, ?, 'claimed', ?, ?)",
                (token, obligation_id, decision_id, now, now),
            )
        except sqlite3.IntegrityError as exc:
            raise ClaimError(
                "active claim already exists or decision already claimed"
            ) from exc
    return token


def begin_dispatch(db, token: str, *, now: str) -> dict:
    """Transition claimed -> dispatching and return what to send.

    The returned body/destination come from the immutable snapshot, so a
    draft edited after approval can never leak into the send.
    """
    with _tx(db):
        row = _claim_row(db, token)
        if row["state"] != "claimed":
            raise ClaimError(f"cannot dispatch from state {row['state']!r}")
        snap = _snapshot(db, row["obligation_id"], row["decision_id"])
        db.execute(
            "UPDATE delivery_claims SET state = 'dispatching', updated_at = ?"
            " WHERE token = ?",
            (now, token),
        )
    return {"body": snap["body"], "destination": snap["destination"],
            "epoch": snap["epoch"], "sha256": snap["body_sha256"]}


def cancel(db, token: str, *, now: str) -> None:
    """Cancel before dispatch; releases the active-claim hold."""
    with _tx(db):
        row = _claim_row(db, token)
        if row["state"] != "claimed":
            raise ClaimError("only a pre-dispatch claim can be cancelled")
        db.execute(
            "UPDATE delivery_claims SET state = 'cancelled', updated_at = ?"
            " WHERE token = ?",
            (now, token),
        )


def mark_unknown(db, token: str, *, now: str) -> None:
    """Record an ambiguous send outcome. Blocks any automatic retry."""
    with _tx(db):
        row = _claim_row(db, token)
        if row["state"] != "dispatching":
            raise ClaimError("only a dispatching claim can become unknown")
        db.execute(
            "UPDATE delivery_claims SET state = 'unknown', updated_at = ?"
            " WHERE token = ?",
            (now, token),
        )


def _finish(db, token: str, coordinate: str, now: str, evidence: str,
            allowed: tuple[str, ...]) -> None:
    with _tx(db):
        row = _claim_row(db, token)
        if row["state"] not in allowed:
            raise ClaimError(
                f"cannot complete from state {row['state']!r}")
        db.execute(
            "INSERT INTO obligation_deliveries"
            " (obligation_id, decision_id, claim_token, coordinate,"
            "  evidence_json, delivered_at) VALUES (?, ?, ?, ?, ?, ?)",
            (row["obligation_id"], row["decision_id"], token,
             coordinate, evidence, now),
        )
        db.execute(
            "UPDATE delivery_claims SET state = 'delivered', updated_at = ?"
            " WHERE token = ?",
            (now, token),
        )
        # Receipt + sent status commit together or not at all.
        db.execute(
            "UPDATE obligations SET status = 'sent', updated_at = ?"
            " WHERE id = ?",
            (now, row["obligation_id"]),
        )


def complete(db, token: str, coordinate: str, *, now: str) -> None:
    """Normal completion: transport confirmed, receipt recorded."""
    _finish(db, token, coordinate, now, "{}", allowed=("dispatching",))


def reconcile(db, token: str, coordinate: str, evidence: str, *, now: str) -> None:
    """Move unknown -> delivered using trusted external evidence only
    (provider lookup, delivery webhook). Evidence JSON is stored verbatim
    for audit; callers must not fabricate it."""
    if not evidence or evidence == "{}":
        raise ClaimError("reconciliation requires recorded evidence")
    _finish(db, token, coordinate, now, evidence,
            allowed=("unknown", "dispatching"))
