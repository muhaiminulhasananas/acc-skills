---
name: secure-code-loop-hunt
description: "Use when code and tests exist and the change must be attacked before it ships (phase 4: hunt) — adversarial pass over the diff: hunt bugs, OWASP holes, hardcoded secrets and vulnerable dependencies, re-check every candidate against the full file, kill false positives, and rank survivors by severity with file and line evidence. Do NOT use to fix findings, to review against repo standards (that is code-review), or to scan code the user does not own."
---

# Hunt (Secure Code Loop, Phase 4)

Attack the change the way an attacker would — then prove every finding before reporting it. A finding without file and line evidence is a rumour, not a finding.

## Inputs

- The diff: every file the loop changed, plus the tests.
- The threat list from phase 1 and the test results from phase 3.

## Steps

1. **Read the diff, not the whole repo.** Hunt the changed lines and every line they touch. A hunt over the whole codebase belongs to security-audit, not to this phase.
2. **Run the fixed check categories.** Every category runs on every hunt:
   - Bugs: null paths, off-by-one, wrong operator, unhandled empty input, race on shared state, wrong error path.
   - Injection: any user input reaching a query, shell, file path, redirect, or HTML page without a bound parameter, an allow-list, or encoding.
   - Broken access control: an id, role, or ownership check missing on any action that touches another user's data.
   - Broken authentication: session or token handling, expiry, logout, password reset, compare function, lockout.
   - Sensitive-data exposure: a password, token, key, or personal record in a response, error, or log line.
   - Misconfiguration: a debug flag left on, a default credential, an open CORS rule, a permissive file permission.
   - Integrity: a dependency, download, or deserialised object accepted without a check.
   - Logging gaps: a security event (login failure, lockout, access denial) with no log line.
3. **Trace each candidate from entry point to sink, in two phases.** First recon: find candidate sections where attacker-controlled data appears. Then verification: confirm exploitability by tracing the value through the code to the place it is used (the owasp-security method). A candidate with no reachable path from an entry point is not a finding — kill it and note why.
4. **Scan for secrets in the diff.** Search the changed files for key, token, password, secret, private key, and credential patterns, in code, comments, tests, and config. A match is checked by reading the surrounding lines: a variable named `password` that holds a hash is not a leak; a literal key value is.
5. **Audit the dependencies the change adds or touches.** Read the version of each added or changed dependency and check it against the known-vulnerable list for that ecosystem. When a SAST tool is available (Semgrep, CodeQL), run it on the changed files and treat its output as candidates for step 3 — never as verdicts on their own.
6. **Rank the survivors.** CRITICAL: reachable without any credential and reaches data or control. HIGH: a logged-in low-privilege user reaches another user's data or an admin action. MEDIUM: needs a narrow precondition. LOW: leaks a small non-sensitive detail. Every survivor carries file, line, the quoted code, and the attack path in one sentence.

## Return contract

Return to the coordinator:

- `findings:` a table — id, severity, file and line, quoted code, attack path, fix direction.
- `killed:` candidates that did not survive step 3 or 4, with the reason in one line each.
- `scans:` the commands run (secrets grep, SAST tool, dependency check) and their output.

## Rules

- Only the user's own code. Never scan, probe, or test a target he does not own.
- Every finding quotes the exact code. A finding with no quote is a guess.
- Never fix a finding in this phase — findings go to phase 5.
- Never report a tool's raw output as a finding. Tools produce candidates; step 3 produces findings.
- Demo data only. A real secret found in the diff is reported as "secret found at file:line" with its value redacted, never quoted.

## Example

Candidate: `query = "SELECT * FROM riders WHERE id = " + rider_id` in `api.py:42`. Trace: `rider_id` comes from the URL parameter with no validation — reachable. Finding F-1, CRITICAL, SQL injection. Fix direction: bound parameter. Killed candidate: `password_hash` variable name in a test — the value is a hash, not a password; no leak.
