---
name: secure-code-loop-threat-model
description: "Use when a secure-code-loop run starts (phase 1: threat model) — build the threat list before any code is written: map entry points, trust boundaries and data flow for the task, name the attacker goal at each point from the OWASP Top 10, and rank each threat by exploitability. Also use when the user asks what can be attacked in a piece of code. Do NOT use to write code, to fix a finding, or to claim a system is safe — this phase lists threats, it proves nothing."
---

# Threat Model (Secure Code Loop, Phase 1)

List what can be attacked before a single line of code is written. A threat the list misses is a control the later phases never build.

## Inputs

- The task: what the code must do, in the user's words.
- The code and project surface: the files, functions, and data the task touches; the language and framework; where input comes from and where output goes.

## Steps

1. **List every entry point.** Each place attacker-controlled data can enter: HTTP parameters, form fields, file uploads, headers, query strings, deep links, intents, push payloads, imported files, clipboard, and any third-party webhook. One line per entry point, with its source.
2. **Draw the trust boundaries.** Mark where data crosses from untrusted to trusted: client to server, user input to database query, file content to parser, token to session store. Every crossing is a place a control must sit.
3. **Trace the data flow.** Follow each input from its entry point to its sink: database, file system, shell, HTML page, log line, redirect target, external API call. A flow with no control at the boundary is a threat.
4. **Name the attacker goal at each point.** Use the OWASP Top 10 as the vocabulary: injection at a query sink, broken access control at an ID in a URL, broken authentication at a login form, sensitive-data exposure at a log line, vulnerable component at a pinned old library, SSRF at a URL the user supplies. One goal per point; a point with two goals gets two rows.
5. **Rank each threat.** CRITICAL: an attacker reaches data or control without any credential. HIGH: a logged-in low-privilege user reaches another user's data or an admin action. MEDIUM: an attack needs a narrow precondition (a specific header, a race, a misconfiguration). LOW: an attack leaks a small amount of non-sensitive detail. Rank by exploitability, not by fear.
6. **Record what is out of scope.** Name the systems the task does not touch (the payment provider, the bank API, the board server) so no later phase invents a control for them.

## Return contract

Return to the coordinator:

- `threats:` a table — id, entry point, trust boundary crossed, attacker goal, sink, severity.
- `out_of_scope:` the systems named in step 6.
- `controls_demanded:` one control per CRITICAL and HIGH threat (for example: T-2 brute force → rate limit + lockout; T-4 weak storage → salted slow hash).

## Rules

- No code is written in this phase. Not a line.
- A threat with no entry point is a guess, not a threat — delete it.
- Severity is set by exploitability. A scary-sounding threat with no reachable entry point is LOW.
- Demo data only. No real credential, token, or personal record appears in the threat list.
- If the task has no entry point at all (pure computation on trusted constants), say so in one line and return an empty threat list — do not invent threats to fill the table.

## Example

Task: a rider-app login endpoint. Entry points: username field, password field. Boundaries: client to server, password to hash compare, session token to store. Threats: T-1 brute force (HIGH), T-2 user enumeration through distinct error messages (MEDIUM), T-3 timing attack on string compare (MEDIUM), T-4 fast unsalted password hash (HIGH), T-5 session token without expiry (HIGH).
