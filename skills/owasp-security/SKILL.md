---
name: owasp-security
description: "Use when the user asks for an OWASP security review, asks whether code is secure or safe to ship, asks about a vulnerability type (injection, XSS, broken access control and IDOR, broken authentication and authorization, XXE, insecure deserialisation, misconfiguration, sensitive-data exposure, known-vulnerable components, logging failures), or asks to check code against the OWASP Top 10, ASVS 5.0, or the OWASP LLM / Agentic Top 10. Runs a checklist review of the user's OWN code only, traces each candidate from an attacker-controlled entry point to its sink, rates severity by exploitability, and reports findings with a concrete fix and a verify step. Do NOT use for live probing or penetration testing of a deployed service, for scanning code or targets the user does not own, for a tool-backed SAST scan (that is static-analysis), or for the fix-and-recheck loop (that is security-best-practices)."
---

# OWASP Security (Muse)

An OWASP Top 10 secure-coding review of the user's own code: injection, broken
authentication, sensitive-data exposure, XXE, broken access control,
misconfiguration, XSS, insecure deserialisation, known-vulnerable components,
and logging/monitoring failures. Every finding proves its path from an
attacker-controlled entry point to a sink, with file, line, and a verbatim
code quote. A pattern match with no proven path is not a finding.

## The iron law

```
NEVER INVENT A VULNERABILITY. EVERY FINDING CITES EXACT CODE.
NEVER SCAN OR PROBE ANYTHING THE USER DOES NOT OWN.
NO "EXPLOITABLE" WITHOUT A PROVEN INPUT-TO-SINK PATH.
```

## When to use

- the user asks for a security review, a security check, or "is this secure / safe to ship".
- the user names a vulnerability type: injection, XSS, XXE, IDOR, broken access
  control, broken authentication, insecure deserialisation, misconfiguration,
  sensitive-data exposure, vulnerable dependencies, logging failures.
- the user asks about OWASP, ASVS, CWE, prompt injection, MCP server security,
  secrets in code, supply chain, or hardening a Dockerfile or workflow.
- the user asks to check AI-agent or LLM code (RAG, tool calls, model output
  reaching a sink) against the OWASP LLM Top 10 (2026) or Agentic Top 10 (2026).

## When NOT to use

- **Never probe a live service.** This skill reads code, config, and
  lockfiles. It never sends requests at a deployed site, a third-party API,
  or any target the user does not own. A request to attack, probe, or scan
  someone else's service is refused, with the code-review alternative offered.
- Do not use for a tool-backed SAST scan (CodeQL, Semgrep, SARIF) — that is
  the `static-analysis` skill, which owns the tool-availability gate and the
  scan runs. This skill owns the OWASP checklist per finding type.
- Do not use for the fix-and-recheck loop — that is the
  `security-best-practices` skill, which owns the review method, the
  language/framework checklists, and fix-verify. This skill reports findings
  with fixes; applying a fix happens only after the user approves it, through
  that skill.
- Do not use for a one-line question with a known answer ("is bcrypt better
  than MD5 for passwords?") — answer it directly.
- Do not use for auditing a skill, a prompt, or an agent setup for prompt
  injection — that is a skill safety scan, not a code review.
- Never trigger unasked. Do not turn an ordinary coding task into a security
  review.

## The ten checks — and where they sit in OWASP Top 10:2025

The spawn list below is the headline checklist. The 2025 edition renamed
three categories and added two new ones, so the mapping matters: much OWASP
material online still cites the 2021 list.

| # | Check (what the user asked for) | OWASP Top 10:2025 |
|---|---|---|
| 1 | Injection (SQL, NoSQL, OS command, LDAP, template) | A05 Injection |
| 2 | Broken authentication (weak passwords, session flaws, JWT) | A07 Authentication Failures |
| 3 | Sensitive-data exposure (cleartext, weak crypto, secrets in code) | A04 Cryptographic Failures |
| 4 | XXE (XML external entities) | A02 Security Misconfiguration (2025 filing) |
| 5 | Broken access control (IDOR/BOLA, missing authz, CSRF, open redirect, CORS) | A01 Broken Access Control (now includes SSRF) |
| 6 | Security misconfiguration (debug mode, defaults, headers, cloud) | A02 Security Misconfiguration |
| 7 | XSS (unescaped output, raw HTML sinks) | A05 Injection (output-encoding failure) |
| 8 | Insecure deserialisation (pickle, native formats, unsafe YAML) | A08 Software or Data Integrity Failures |
| 9 | Known-vulnerable components (unpinned, unscanned dependencies) | A03 Software Supply Chain Failures (new in 2025) |
| 10 | Logging and monitoring failures (missing audit events, log injection) | A09 Security Logging and Alerting Failures |

Two 2025 categories have no single row above and are still in scope when the
code touches them: A06 Insecure Design (rate limits, business-logic flaws,
multi-step flows that can be skipped) and A10 Mishandling of Exceptional
Conditions (fail-open errors, stack traces to users) — new in 2025.

Full attack vectors, mitigations, and worked examples per category live in
`references/owasp-top10-2025.md`. The per-category sweep checklist lives in
`references/review-checklist.md`. ASVS 5.0 requirement IDs, the LLM Top 10
(2026), and the Agentic Top 10 (2026) live in
`references/asvs-llm-agentic.md`. Language pitfalls live in
`references/languages.md`. Config, containers, and supply chain live in
`references/config-and-supply-chain.md`.

## Effort tiers — scale to the request

| Tier | When | Scope |
|---|---|---|
| quick | One file, one flow, or one question ("is this login safe?") | That file/flow only; phases 1–2, findings in chat, no report file |
| standard | Default: review a project, a feature, or a PR-sized change | All ten checks on the code in scope; full report file |
| deep | High-stakes: auth, payments, blocker/PIN, anything touching money or other people's data | Standard plus a second triage pass on every Critical/High candidate before the report is final |

Never run a deep tier on a quick question. Never present a quick tier as a
complete project review.

## Fixed budgets — the deterministic spine

| Budget | Value | What happens when it is hit |
|---|---|---|
| `MAX_FILES_PER_RUN` | 100 | Scope lists the files; if the project is larger, review the security-sensitive files first (auth, payments, data access, config) and name the rest as not reviewed |
| `MAX_FINDINGS` | 40 | Report the 40 highest-severity findings; the rest go in a "not reported — over budget" line with their count, never silently dropped |
| `MAX_CANDIDATES_PER_CATEGORY` | 20 | Sweep stops collecting new candidates in a category at 20 and names the cutoff in the report |

Every budget is a stop condition, not a suggestion. Hitting a budget is a
reportable result.

## Severity scale — fixed by exploitability, not by pattern

| Severity | Meaning | Example |
|---|---|---|
| Critical | Unauthenticated remote code execution, auth bypass, or mass data exposure | SQL injection on a login query; Stripe webhook without signature verification |
| High | Authenticated exploitation crossing a trust boundary | IDOR into another user's data; missing auth check on an API route |
| Medium | Real weakness, needs a specific condition or a second flaw to exploit | Missing rate limiting on login; verbose errors leaking internals |
| Low | Defense-in-depth gap with no demonstrated exploit path | Missing security header on a low-risk page; a conditional risk whose precondition is unproven |
| Info | Hardening suggestion; say plainly that it is not a vulnerability | Dependency with a low-severity advisory and no exploit path in this code |

If a severity cannot be justified from the code in front of you, drop the
severity one level and say why. A conditional risk — real, but exploitable
only if a precondition holds that the code does not show (for example a
symlink race that needs a way to plant a symlink) — is rated Medium or lower
and labelled `needs verification`, never High or Critical.

## The triage rubric — before reporting a finding

A pattern match is not a vulnerability. Confirm all four before reporting:

1. **Is the input actually attacker-controlled?** Trace it back to a real
   entry point: a request parameter, header, cookie, uploaded file, webhook,
   queue message, third-party API response, or model output. A value that
   only ever comes from a constant, an enum, or trusted internal config is
   not an injection source.
2. **Is the sink reachable with that input?** Check whether validation, an
   allowlist, an ORM, or a framework-level control already sits between
   them. Look for auth middleware (`middleware.ts`, `proxy.ts`, Express /
   Django / Rails middleware, a base controller, decorators) before flagging
   a route as missing authorization. Enforcement is often centralized
   rather than per-route.
3. **What is the blast radius?** Who can trigger it, what do they get, and
   does it cross a trust boundary? An SSRF reaching cloud metadata differs
   from one reaching localhost only.
4. **Can the attacker perform every step?** Each step of the exploit must
   be possible from the attacker's position. A symlink race needs a way to
   create symlinks on the server; a header attack needs a client that can
   set that header. If a step needs a capability the code does not show the
   attacker having, the finding is `needs verification`, not High.

Report severity by exploitability, not by pattern. State the concrete path
(*this input reaches this sink*) and say explicitly when a finding is
theoretical or defense-in-depth rather than directly exploitable. If
reachability cannot be determined from the code available, say that instead
of asserting either way. If the review finds nothing exploitable, say so
directly. Do not pad the report with Info items to look thorough.

## Finding format — every finding, no exceptions

```markdown
### F-07 — [High] Missing ownership check lets any signed-in user read any invoice (CWE-639, OWASP A01:2025)
- **Location:** `app/routes.py:42`
- **Path:** `GET /api/invoices/<id>` -> `db.get_invoice(id)` -> response, with no owner check
- **Evidence (verbatim):** `row = conn.execute("SELECT ... WHERE id = %s", (invoice_id,)).fetchone()`
- **Impact (one sentence):** Any signed-in user can read any other user's invoice, including billing address.
- **Fix:** Add `AND owner_id = %s` with the current user's id, and return 404 when no row matches.
- **Verify:** Request another user's invoice id as a test user; it must return 404.
- **Confidence:** Confirmed | Likely | Needs verification (say what you could not see)
- **Status:** open
```

Rules for findings:

- **File and line, always.** `muse.read` the file, copy the line numbers
  from what you read. A finding whose line numbers come from memory is not
  a finding.
- **Verbatim evidence, always.** Quote the exact code (up to 10 lines).
- **OWASP + CWE IDs, always.** Write every LLM and ASI ID with its risk
  name, for example "LLM03 Excessive Agency". A bare LLM ID is ambiguous:
  the 2025 and 2026 editions use the same numbers for different risks. Use
  2026 IDs only; translate 2025 IDs with the table in
  `references/asvs-llm-agentic.md`.
- **One sentence of impact.** What an attacker can actually do with this,
  in this project — not in theory.
- **A concrete fix, always.** A code snippet or an exact config change, not
  "use better security". If no concrete fix exists, say so and mark the
  finding `no fix known`.
- **A verify step, always.** A command, a test, or a manual check that
  proves the fix worked.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Confirm the target is the user's own code, map entry points and trust boundaries, pick the tier, load the matching references, set the file budget and the report path |
| 2. Sweep | `skills/sweep/SKILL.md` | Walk the checklist for the categories the code touches, trace input-to-sink paths, gather candidates with file, line, and verbatim evidence |
| 3. Triage | `skills/triage/SKILL.md` | Apply the four-question rubric to every candidate, rate severity by exploitability, drop or downgrade failures, check LLM/Agentic IDs, handle decoys and conditional risks |
| 4. Report | `skills/report/SKILL.md` | Write findings in the fixed format, highest severity first, with fixes, verify steps, run stats, and the "not checked" section |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents do not inherit context, so the brief carries the
project paths, the tier, the report path, and today's date). Phases run in
order: scope → sweep → triage → report. Quick tier dispatches scope and a
condensed sweep only, and triage runs inline on the candidates before the
chat answer — no report file. Deep tier re-runs triage on every
Critical/High candidate before report starts. A phase's "success" report is
never evidence on its own — read the candidate list and the report file
before the next phase starts.

## Worked examples

**Example 1 — ShopExample: IDOR next to a safe decoy (standard tier).**
the user: "Do a security review of the ShopExample backend." Scope confirms the
target is the user's own Next.js + Supabase code, standard tier, report at
`~/workspace/owasp-security/shop-example_report.md`. Sweep finds
`GET /api/invoices/<id>` returning any user's invoice with no ownership
check, and an `ORDER BY` built with an f-string — but the sort column comes
from a fixed allowlist map, so the f-string cannot carry attacker input.
Triage rates the IDOR High (CWE-639, A01:2025, Confirmed) and drops the
ORDER BY as a candidate, noting it as safe in the report. Report lists the
fix (add `owner_id = current user` to the query) and the verify step
(request another user's id as a test user; it must return 404).

**Example 2 — ExampleApp: partner PIN (quick tier).**
the user: "Is the partner PIN safe — can I find it in the app?" Scope
identifies Kotlin/Android + Firestore, quick tier, one flow. Sweep reads the
PIN storage and approval-page code and finds the PIN is set by the partner
through an approval form and never stored on the user's device in plaintext —
no finding — but finds the approval endpoint accepts the PIN without rate
limiting (Medium, A07:2025, file and line cited). Triage confirms the path.
The answer goes in chat with the fix (rate-limit wrong PIN attempts) and
the verify step (repeated wrong PINs must be rejected after the limit).

**Example 3 — AI agent: model output reaches a shell (standard tier).**
the user asks whether his support agent is secure. Sweep traces customer email
text into the model prompt, and the model's tool call into
`subprocess.run(command, shell=True)`. Triage rates it Critical: LLM01
Prompt Injection plus LLM10 Improper Output Handling and ASI02 Tool Misuse
& Exploitation, Confirmed — attacker-written email steers the model into
running an arbitrary shell command. Report recommends removing the general
shell tool (allowlisted commands, no shell, sandboxing, human approval),
not prompt wording alone.

## Self-test — run before claiming the skill works

`references/self-test-cases.md` holds three code snippets with expected
outcomes (an IDOR next to a safe decoy, safe code that must draw no High
findings, a conditional symlink risk that must rate below High). After any
change to this skill, run the three cases through it and check the outcomes
match. A case that scores differently is a regression — fix the skill, not
the expected outcome.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file + full context.
- `muse.read` — read the code being reviewed; line numbers and verbatim quotes come from here, never from memory.
- `muse.exec` — list project files, run a grep for a known dangerous pattern (for example, hardcoded secrets) — a grep hit is a lead, not a finding, until the file is read.
- `muse.memory_search` — check whether this code, or a finding like it, was already reviewed for the user before repeating the work.
- GitHub connector — read repo code and history when the code lives in a repo (ExampleApp); read-only, never write, never paste a token.
- `browser.search` / `browser.open` — only to confirm a framework's current security guidance or an OWASP ID when no reference covers it; cite the URL and the date checked.
- Artifact tools — write the report as a document when the user asked for a file.

## Rules that never bend

- Scope is the user's own code and config only. Never scan, probe, or attack a live service or a third party's system.
- Trigger only when asked. Never invent a vulnerability; every finding cites exact code with file, line, and verbatim quote.
- Never put a password, token, API key, or secret in chat, in a skill file, or in a report. If a finding is a leaked secret, describe where it is (file and line) and tell the user to rotate it — do not copy the secret value into the report.
- Never send anything outward (email, message, post) without the user's explicit approval for that send. A security report is a file and a chat summary, not a broadcast.
- Never claim a finding is fixed — this skill reports; fixes are applied only after the user approves them, and verified through `security-best-practices`.
- Report in the user's language: Bengali (Bengali script) for study and exam work, and for a review when he wrote the request in Bengali; otherwise the language he used. The report file itself follows the language of the request.
- Say what was not checked. Every report ends with a "not checked" section: files over budget, languages with no checklist, and anything the scope phase excluded.

## Return contract

Return exactly this, nothing else:

- **Tier:** which tier ran, and why.
- **Scope:** target confirmed as the user's own code (with the evidence for that), files reviewed (count) vs files in scope, references loaded.
- **Report path:** where the report file was written (standard/deep tier), or "in chat" (quick tier).
- **Findings:** the full finding table — ID, severity, OWASP/CWE IDs, file:line, one-sentence impact, confidence — with Critical and High findings in full.
- **What was not checked:** files over budget, uncovered languages, anything excluded — named, not waved away.
- **Evidence paths:** the report file, as a workspace path.
