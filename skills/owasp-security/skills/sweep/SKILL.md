---
name: sweep
description: "Phase 2 of owasp-security — walk the OWASP checklist for the categories the code touches, trace each candidate from an attacker-controlled entry point to its sink, and gather candidates with file, line, and verbatim evidence."
---

# Sweep (OWASP Security, Phase 2)

Collect candidates. Judge nothing yet — triage decides what is real.

## Inputs

- The scope phase return: entry points, trust boundaries, files in scope,
  references loaded, tier, report path.
- `references/review-checklist.md`, `references/owasp-top10-2025.md`, and
  the loaded language / config / ASVS references.

## Steps

1. **Read the checklist sections the code touches.** Skip sections the
   change does not touch. A checked-off gap is a lead to trace, not a
   finding.
2. **Read the code, file by file, in scope order.** Use `muse.read` for
   every file that carries a candidate. Use `muse.exec` grep only to find
   leads (for example, a search for `innerHTML`, `pickle.loads`,
   `shell=True`, `eval(`) — a grep hit is a lead, not a candidate, until
   the file is read.
3. **For each lead, trace the input-to-sink path.** Start at an entry point
   from the scope phase and follow the data to the sink: the query, the
   command, the HTML render, the deserialiser, the file path, the redirect,
   the log line. Record every hop. If the trace dies at a control
   (validation, allowlist, ORM parameterisation, auth middleware), record
   the control and drop the lead — it never becomes a candidate.
4. **Write each surviving candidate in the fixed candidate format:**

   ```markdown
   ### C-03 — Injection (A05:2025) — candidate
   - **Location:** `app/routes.py:42`
   - **Path:** `request.args["sort"]` -> f-string -> `conn.execute(...)`
   - **Evidence (verbatim):** the exact lines, up to 10
   - **Control seen (if any):** what sits between input and sink, or "none"
   - **Open question for triage:** what is still unknown (for example, whether the value can leave the allowlist)
   ```

5. **Enforce the per-category budget.** `MAX_CANDIDATES_PER_CATEGORY` is
   20. When a category hits 20, stop collecting in that category and record
   the cutoff. Never silently drop a candidate past the budget — count it.
6. **Cover the ten checks explicitly.** The candidate list ends with a
   coverage line per check: injection, broken authentication,
   sensitive-data exposure, XXE, broken access control, misconfiguration,
   XSS, insecure deserialisation, known-vulnerable components,
   logging/monitoring — each marked `covered`, `not touched by this code`,
   or `not reviewed (budget)`. A06 insecure design and A10 exceptional
   conditions get the same line when the code touches them.
7. **Check the config and supply-chain surfaces when they are in scope.**
   Dockerfiles, Vercel/Supabase config, lockfiles, CI workflows — read them
   against `references/config-and-supply-chain.md` with the same
   input-to-sink discipline (what runs as root, what executes code someone
   outside the repo controls).

## Rules

- Never report a candidate without file, line, and a verbatim quote. A
  candidate whose line numbers come from memory is not a candidate.
- Never mark a lead as a finding. Sweep collects; triage judges.
- Never skip a category because it "looks fine" — mark it `covered` with
  the evidence of what was read, or `not touched` with the reason.
- Never run a scanner, probe a live service, or execute untrusted code to
  "confirm" a candidate. Confirmation is a code trace, not an exploit.

## Return contract

Return exactly this, nothing else:

- `candidates:` the full candidate list in the fixed format, ordered by category (A01 → A10, then LLM, then ASI).
- `coverage:` one line per check — covered / not touched / not reviewed (budget) — with the evidence for each.
- `leads_dropped:` count, plus one line each for leads dropped at a control (file:line and the control).
- `budget:` whether any category hit the 20-candidate cutoff, and which.
- `files_read:` count of files actually read vs files in scope.
