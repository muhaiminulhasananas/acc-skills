---
name: verify
description: "Use when running a vibesec-skill review after the scan, to triage every finding: confirm it is reachable and exploitable from the code as written, kill false positives with the reason quoted, and assign severity P0/P1/P2. Never confirm a finding you did not re-read."
---

# Verify (VibeSec, Phase 3)

Your job: separate real holes from noise. Re-read every scan finding in its code, decide whether an attacker can actually reach and exploit it, kill the ones that cannot, and severity-rank the ones that can. A finding you did not re-read stays unverified — it never becomes confirmed.

## What you receive

The scan return (findings with quotes, families cleared, files scanned / not scanned) and the inventory return (entry points, auth boundary, data flows).

## Steps

### 1. Re-read every finding in its code

- Open each finding's file at the quoted lines with `muse.read`. If the code at those lines does not match the quote, the finding is void — record it as void with the reason.
- Never confirm a finding from the scan's quote alone. The quote is a pointer; the file is the evidence.

### 2. Test reachability from the code

For each finding, answer three questions from the code in front of you:

- **Reachable?** Can an unauthenticated or low-privilege caller reach this code path? Trace the route: is there middleware, a guard, or a caller check between the internet and this line? Quote the guard if one exists, or record "no guard found".
- **Exploitable?** Does the vulnerable operation actually run on attacker-controlled input? A string-concatenated query over a hardcoded value is not exploitable; the same query over a request parameter is.
- **Impact?** What does the attacker gain — another user's data, money movement, account takeover, secret disclosure, or only a low-value error message? Name the gain in one line.

### 3. Kill false positives, with the reason quoted

A finding is killed when any one of these holds, and the kill reason quotes the code that proves it:

- The code path is unreachable from any entry point (dead code, admin-only route behind a verified guard).
- The input is validated or parameterized before the dangerous operation (quote the validation).
- The "secret" is a public key, a placeholder, or an example value (quote the surrounding context that proves it).
- The policy the scan flagged is narrowed by another policy the scan did not read (quote the narrowing rule).

Killed findings go in the `killed` list with the reason — they never appear in the confirmed list, and the final report names them so the user sees what was checked and cleared.

### 4. Assign severity

| Severity | Meaning | Examples |
|---|---|---|
| P0 — don't ship | Exploitable now, serious gain | Auth bypass, IDOR on user data, RLS open, Stripe price from client, secret in client bundle, SQL injection on user input |
| P1 — fix before launch | Exploitable, limited gain, or needs an extra step | Missing CSRF on a settings form, open redirect, verbose errors leaking internals, weak password policy |
| P2 — fix after launch | Hard to exploit, low gain, or defense-in-depth | Missing security header, missing rate limit, overly broad CORS on a read-only endpoint |

- When two severities could fit, pick the higher one and say why in one line. Never downgrade a finding to make the report look better.
- A finding whose reachability you could not determine from the code is `unverified`, never P2. It goes in its own list with the exact question that would settle it (for example, "is this route behind the auth middleware? Check `middleware.ts`").

### 5. Check the blast radius

- For each confirmed P0, name the data or money at stake in one line: which table, which users, which amount. For ShopExample that means the orders, products, and payments tables and the rider/customer accounts; for ExampleApp it means the Firestore user documents and the partner-approval flow.
- If one root cause explains several findings (for example, "no auth check on any API route"), group them under that root cause and count them once in the summary — the report fixes the cause, not just the symptoms.

## Rules

- **Never confirm what you did not re-read.** A finding confirmed from a quote alone is a guess.
- **Never invent reachability.** If the route table or middleware was not read, the finding is unverified, not confirmed and not killed.
- **Never downgrade to flatter the report.** Severity follows the table above.
- **No live probing.** Reachability is decided from the code, never by sending requests to a live service.

## Return contract

Return to the orchestrator:

- `confirmed:` the list — family, location, quote, reachable (yes/no + guard quote or "no guard found"), exploitable (yes/no + the attacker input), impact (one line), severity (P0/P1/P2), root-cause group if any.
- `killed:` the list — location, kill reason, and the code quote that proves it.
- `unverified:` the list — location, and the exact question that would settle it.
- `void:` scan findings whose quote did not match the file, with the reason.
- `summary_counts:` confirmed P0 / P1 / P2, killed, unverified, void.
- `ship_blockers:` the confirmed P0 list, in one line each — the pre-ship phase turns this into the verdict.
