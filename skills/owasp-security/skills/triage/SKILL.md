---
name: triage
description: "Phase 3 of owasp-security — apply the four-question triage rubric to every candidate, rate severity by exploitability, drop or downgrade failures, check LLM and Agentic IDs, and handle decoys and conditional risks."
---

# Triage (OWASP Security, Phase 3)

Decide what is real. Most candidates die here — that is the phase working.

## Inputs

- The sweep phase return: the full candidate list, coverage lines, leads dropped.
- The triage rubric and severity scale from the main skill.
- `references/asvs-llm-agentic.md` for LLM/Agentic ID checks.

## Steps

1. **Apply the four questions to every candidate, in order:**
   1. Is the input actually attacker-controlled? Trace it back to a real
      entry point. A value that only ever comes from a constant, an enum,
      or trusted internal config is not an injection source — drop the
      candidate and record the reason.
   2. Is the sink reachable with that input? Check for validation, an
      allowlist, an ORM, or a framework-level control between input and
      sink. Check for auth middleware (`middleware.ts`, `proxy.ts`,
      Express/Django/Rails middleware, a base controller, decorators)
      before calling a route unauthorised. Enforcement is often
      centralized rather than per-route. If a control blocks the path,
      drop the candidate and record the control.
   3. What is the blast radius? Who can trigger it, what do they get, and
      does it cross a trust boundary? An SSRF reaching cloud metadata
      differs from one reaching localhost only.
   4. Can the attacker perform every step? Each step of the exploit must
      be possible from the attacker's position. If a step needs a
      capability the code does not show the attacker having, the candidate
      becomes `needs verification`, never High or Critical.
2. **Rate severity by exploitability, not by pattern.** Use the fixed scale:
   Critical (unauthenticated RCE, auth bypass, mass data exposure), High
   (authenticated exploitation crossing a trust boundary), Medium (needs a
   specific condition or a second flaw), Low (defense-in-depth gap with no
   demonstrated exploit path), Info (hardening suggestion, labelled as not
   a vulnerability). If a severity cannot be justified from the code, drop
   it one level and say why.
3. **Handle decoys explicitly.** A safe look-alike (for example an `ORDER BY`
   built with an f-string whose column comes from a fixed allowlist map)
   is dropped as a candidate and named in the report as checked-and-safe,
   in one line. Never report a decoy as exploitable.
4. **Handle conditional risks explicitly.** A real risk whose exploit needs
   a precondition the code does not show (for example a symlink race that
   needs a way to plant a symlink on the server) is rated Medium or lower,
   labelled `needs verification`, and states the precondition plainly.
   Never rate a conditional risk High or Critical.
5. **Check every LLM and Agentic ID.** Each LLM/ASI ID must carry its risk
   name, for example "LLM03 Excessive Agency". Use 2026 IDs only —
   translate any 2025 ID with the table in
   `references/asvs-llm-agentic.md`. A finding that cites a 2025 pairing
   (for example "LLM06 Excessive Agency") is wrong and must be corrected
   before the report phase.
6. **Check every ASVS ID.** Cite ASVS 5.0 IDs only. 4.0 IDs do not map to
   5.0 — `V2.1.1` meant password length in 4.0 and means something else
   now. If a candidate cites a 4.0 ID, correct it or drop the citation.
7. **Assign confidence.** Confirmed (the full path is visible in the code),
   Likely (one hop is inferred from a standard framework behaviour — say
   which hop), or Needs verification (say exactly what could not be seen).
8. **Deep tier only:** re-read every Critical/High candidate's evidence in
   the source file a second time before it passes to report. A second read
   that breaks the path downgrades the candidate — record the change.

## Rules

- Never upgrade a severity to make a report look thorough. A report with
  no Critical findings and an honest Medium list beats a padded one.
- Never report a candidate that failed question 1 or 2. Dropped candidates
  go in the dropped list with their reason, never in the findings.
- Never assert reachability either way when the code does not show it. Say
  what could not be seen.
- Never invent a CWE or OWASP ID. If no ID fits, leave the ID blank and say so.

## Return contract

Return exactly this, nothing else:

- `findings:` the surviving findings in the fixed finding format (ID, severity, OWASP/CWE/LLM/ASI IDs with risk names, file:line, path, verbatim evidence, one-sentence impact, fix, verify step, confidence, status open), highest severity first.
- `dropped:` one line per dropped candidate — candidate ID, the rubric question it failed, and the evidence (control, constant source, or missing capability).
- `checked_and_safe:` one line per decoy checked and found safe.
- `needs_verification:` the findings labelled as such, with the exact precondition or unseen code named.
- `id_checks:` LLM/ASI IDs verified against the 2026 table, ASVS IDs verified as 5.0 — or "no LLM/Agentic/ASVS IDs cited".
- `counts:` candidates in, findings out, dropped, by severity.
