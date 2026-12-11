---
name: review
description: "Use during a security-best-practices run, after scoping: read the code against the loaded reference checklists, gather file-and-line evidence for every finding, and write the severity-ranked report. Never invent a vulnerability; a finding without exact code behind it does not exist."
---

# Review (Security Best Practices, Phase 2)

Your job: read the code, prove every finding from the code itself, and write the report. You fix nothing — fixes are Phase 3, after the user approves them.

## What you receive

The scope phase's return: mode, tier, stack with evidence, checklists loaded, files in scope (security-sensitive first), report path, already-known findings and accepted risks, and today's date.

## Steps

### 1. Read the checklists you were given

- Re-read the loaded reference files if you need the exact checklist wording. Do not load checklists the scope phase did not list.
- If a stack has `no reference checklist`, fall back to well-known best practice for that stack and label every such finding `no reference checklist` in the report. If you need current framework guidance, use `browser.search` / `browser.open`, and cite the URL and the date checked next to the finding.

### 2. Read the code — in sensitivity order

- Work through the files in the order the scope phase gave: auth first, then payments, then data access, then config, then the rest.
- Read each file with `muse.read`. Never judge a file from its name, its imports, or a grep snippet alone.
- A targeted grep (for example, for a hardcoded secret pattern or a raw SQL string) is a lead, not a finding: open the file, read the surrounding code, and only then decide.
- Use the hunting patterns in the loaded reference checklist when one lists them (the Next.js checklist's §14 is the fullest): high-signal greps such as `process.env` in `"use client"` modules, Server Actions with DB writes and no authorisation, `proxy.ts` / `middleware.ts` matchers that exclude sensitive routes, `dynamic = 'force-static'` on user-specific data, and `fetch(userProvidedUrl)`. For every lead, confirm the same three things before calling it a finding: data origin (untrusted vs trusted), sink type (HTML/DOM, SQL, subprocess, files, redirect, outbound HTTP), and the protective controls present (schema validation, allowlists, middleware checks, authorisation helpers, edge protections).
- Skip nothing silently: every file you did not read goes in the report's "not checked" section with the reason (over budget, binary, generated, out of scope).

### 3. Judge each candidate against the checklist

For each suspicious piece of code, ask in order:

1. **Is it actually reachable?** Dead code, an unused function, or a route behind an admin-only check is not the same as a live endpoint. Trace the call path before calling it a finding.
2. **Does the checklist actually forbid it?** Quote the checklist item. If no checklist item covers it, it is either `no reference checklist` (general best practice) or not a finding at all.
3. **What can an attacker — or a misbehaving user — actually do with it, in this project?** Write the one-sentence impact from the answer. If the answer is "nothing, because…", it is not a finding; note it as checked-and-clear only if the user would otherwise worry about it.
4. **What severity?** Use the main skill's fixed severity scale. If the severity cannot be justified from the code, drop it one level and say why.

**Do not report:** lack of TLS in local development; a `Secure` cookie missing where the app is not on TLS; HSTS missing (never recommend HSTS casually — see the main skill). Do not report a theoretical weakness with no path to exploit it in this code.

### 4. Write every finding in the fixed format

```markdown
### F-07 — [High] <short title>
- **Rule:** `<rule ID from the loaded checklist, e.g. NEXT-WEBHOOK-001; or "no reference checklist">`
- **File:** `<path>:<line>` — `<short code excerpt>`
- **Evidence (verbatim):** up to 10 lines of exact code
- **Impact (one sentence):** what can actually be done with this, in this project
- **Fix:** a concrete code snippet or exact config change
- **Mitigation:** defence-in-depth if the immediate fix is hard (omit only if the fix is trivial and immediate)
- **False positive notes:** what to verify if uncertain — for example, whether a proxy, CDN, or platform already enforces this control ("not visible in app code; verify at runtime/config")
- **Verify:** the command, test, or manual check that proves the fix worked
- **Status:** open
```

- Number findings `F-01`, `F-02`, … in severity order: all Critical first, then High, then Medium, then Low.
- **File and line, always** — copied from `muse.read`, never from memory.
- **A concrete fix, always.** If no concrete fix exists, write `Fix: no fix known — <why>` and keep the finding.
- **A verify step, always.** Without one, the finding can never become "fixed".
- **Never copy a secret value into the report.** If the finding is a leaked secret, give the file and line and tell the user to rotate it. The value itself stays out of the report, out of chat, out of every file.
- If `MAX_FINDINGS` (50) is hit, report the 50 highest-severity findings and add one line: `N further findings not reported — over budget`, with the count.

### 5. Write the report file (mode 3) or the chat summary (quick tier)

Report file (`security_best_practices_report.md` at the scope phase's report path):

```markdown
# Security Best Practices Report — <project>
Date: <today> · Tier: <tier> · Scope: <what was reviewed>
## Executive summary
<3–5 sentences: how many findings, by severity; the one thing to fix first>
## Critical
<findings F-01… in full>
## High
<findings in full>
## Medium
<findings in full>
## Low
<findings in full>
## Accepted risks (already known)
<prior accepted risks from scope, with reasons — not re-reported as new findings>
## What was not checked
<files over budget, uncovered stacks, exclusions — named>
```

- Quick tier: no report file. Return the same content in chat, condensed: executive summary plus Critical/High findings in full, Medium/Low as one line each.
- Mode 1 (secure-by-default writing): no report at all — the review phase does not run. If you were dispatched in mode 1, say so and stop.
- Mode 2 (passive flagging): return only Critical/High findings, one line each, in chat. No report file.
- After writing the report file, read it back once to confirm the file numbers, line numbers, and quotes survived intact. Then tell the user where the report was written and offer to explain any finding and the reason behind the best-practice guidance behind it.

## Return contract

Return exactly this, nothing else:

- **report_path:** where the report was written, or "in chat" (quick tier / mode 2).
- **counts:** findings by severity — Critical / High / Medium / Low — plus the over-budget count if any.
- **findings[]:** every finding in the fixed format (Critical and High in full; Medium/Low in full in the report file, one line each in the chat return).
- **checked_and_clear:** up to 3 things the user might worry about that you checked and found safe, one line each (omit if none).
- **what_was_not_checked:** files over budget, uncovered stacks, exclusions — named.
- **next_step:** "Awaiting the user's approval to fix: <finding IDs>" (mode 3) — never start fixing.

## Rules

- Never invent a vulnerability. A finding without file, line, and verbatim quote does not exist.
- Never fix code in this phase. Never edit the project.
- Never downgrade a finding to make the report look better, and never inflate one to make it look thorough — the severity scale decides, not the desired shape of the report.
- Never present a quick-tier result as a complete project review.
