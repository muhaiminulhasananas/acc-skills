# Real-Task Test — secure-code-loop (2026-11-18)

Subject: a small Python login function. The loop ran in full: threat model →
secure write → secure test → hunt → fix → verify gate. Demo data only.

## Phase 1 — Threat model

| Id | Threat | Severity |
|---|---|---|
| T-1 | Brute force — unlimited guesses, no lockout | HIGH |
| T-2 | User enumeration — distinct errors for bad user vs bad password | MEDIUM |
| T-3 | Timing attack — plain `==` on password hashes | MEDIUM |
| T-4 | Weak password storage — fast unsalted SHA-256 | HIGH |

## Phase 2–3 — Vulnerable code + security tests

`login_vulnerable.py` was written with all four holes. `test_login.py` holds
8 tests: happy path, lockout, lock expiry, enumeration, constant-time
compare, no plain equality, per-user salt, slow hash.

Round 1 result (against the vulnerable code): **1 passed, 7 failed.**
The tests caught every hole — lockout missing, enumeration responses differ,
no constant-time compare, plain `==` on hashes, identical stored hashes,
fast hash. Only the happy path passed.

## Phase 4 — Hunt

Findings (all confirmed by the failing tests, with file and line evidence):
F-1 brute force, no lockout (`login_vulnerable.py`, no lockout code at all);
F-2 enumeration (`login_vulnerable.py:11` returns `"user not found"`,
line 14 returns `"wrong password"`); F-3 timing (`login_vulnerable.py:13`,
`==` on hex digests); F-4 weak storage (`login_vulnerable.py:7`, unsalted
`hashlib.sha256`). Secrets scan over the test dir: clean.

## Phase 5 — Fix

`login_fixed.py`: PBKDF2-HMAC with 600,000 iterations and a per-user salt;
`hmac.compare_digest`; one generic error (`"invalid username or password"`)
for every failure; dummy hash for unknown users so timing stays uniform;
lockout after 5 failed attempts in 10 minutes, 15-minute lock.

## Phase 6 — Verify gate

Round 2 result (against the fixed code): **8 passed, 0 failed.**
Secrets scan: clean. All CRITICAL and HIGH findings closed with passing
re-test evidence. **Verdict: PASS, round 2.**

## Remaining risks (written down, not hidden)

- PBKDF2 is good, but Argon2 or bcrypt is stronger for new systems — the
  fixed code uses PBKDF2 because it is standard-library only.
- The lockout lives in memory, so it resets if the process restarts; a
  shared store is needed for multi-instance deployment.
- No multi-factor authentication yet — a stolen password alone still logs in.
- A clean test run is not a complete security assessment — the gate lists
  what it checked (8 tests, secrets scan) and what it could not check
  (production deployment, real attacker traffic).
