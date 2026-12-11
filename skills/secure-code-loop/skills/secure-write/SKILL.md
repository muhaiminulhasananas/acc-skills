---
name: secure-code-loop-secure-write
description: "Use when the threat list is done and code must be written or rewritten (phase 2: secure write) — write the code the threat list demands: input validation at the trust boundary, parameterized queries, salted slow password hashing with constant-time compare, one generic auth error, rate limits, no secret in code or logs, least privilege. Do NOT use to test code, to hunt for bugs, or to skip a control because the happy path works."
---

# Secure Write (Secure Code Loop, Phase 2)

Write the smallest code that satisfies the spec and carries every control the threat list demands. A control skipped here is a finding the hunt will report later — build it now.

## Inputs

- The threat list from phase 1, with the control demanded per CRITICAL and HIGH threat.
- The spec: what the code must do, one slice at a time.

## Steps

1. **Write one slice at a time.** One function or one endpoint per slice. Keep the slice small enough that its tests and its controls fit on one screen.
2. **Validate input at the trust boundary.** Apply canonicalize, then sanitize, then validate at each boundary: first bring the value to one canonical form, then strip what the sink cannot accept, then check it against the rule. Reject input that fails the rule; never clean it up and carry on. Type, length, range, and allow-list checks belong at the entry point, before the value reaches any logic. A negative distance, a missing field, or an oversized upload fails here, with a plain error.
3. **Parameterize every query and command.** Database queries use bound parameters, never string concatenation. Shell, file-path, and redirect targets are built from allow-lists, never from raw user input.
4. **Never trust client-supplied values for server-owned state.** Extract only the expected named values from any request — never spread a whole request body into a query, an update, or a session. Ownership, role, and tenant always come from the verified session, never from a field the client sent.
5. **Handle authentication the safe way.** Passwords are stored with a salted slow hash (bcrypt, Argon2, or PBKDF2 with a high iteration count — never a fast hash, never a plain hash, never plaintext). Compare hashes with a constant-time compare. Login failure returns one generic message for every cause ("invalid username or password") so the response never tells an attacker which half was wrong. Add a rate limit and a lockout after a small number of failed attempts.
6. **Keep secrets out of the code.** No password, token, API key, or private key in source, tests, comments, or logs. Secrets come from the environment or the secret store at run time. Log events, never credentials — a log line that contains a password is a finding.
7. **Encode output for its sink.** HTML output is escaped, URLs are encoded, log lines are escaped so a newline in user input cannot forge a log entry.
8. **Fail closed and say little.** An error path denies access by default and returns a plain message. Stack traces, SQL errors, and internal paths never reach the user.
9. **Apply least privilege.** Each credential, token, and permission gets the smallest scope that lets the slice work — read-only where read is enough, no admin token for a user action.

## Return contract

Return to the coordinator:

- `files_changed:` file and line range per slice.
- `controls_applied:` threat id → control → file and line where it lives.
- `controls_skipped:` any demanded control not applied, with the reason — a skipped control becomes a hunt finding, it never disappears quietly.

## Rules

- One slice per edit. A second slice belongs to the next cycle, after this one is tested.
- Never write a test in this phase — tests belong to phase 3.
- Never weaken a control to make a test pass. A test that fails against the control is a wrong test.
- Demo data only in code and comments. No real credential, token, or personal record.

## Example

Slice: rider-app login. Validation rejects an empty username at the boundary. The password is checked with PBKDF2-HMAC (600,000 iterations, per-user salt) and `hmac.compare_digest`. Failure returns "invalid username or password" for a bad user and a bad password alike. Five failed attempts in ten minutes lock the account for fifteen minutes. The stored hash and the salt never appear in a log line.
