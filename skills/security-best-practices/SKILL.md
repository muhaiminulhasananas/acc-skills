---
name: security-best-practices
description: "Use when the user asks for a security review, a security report, secure-by-default coding help, or to check code against security best practices — for Python, JavaScript/TypeScript, Go, or Kotlin/Android. Runs a language- and framework-specific review with concrete fixes, each finding cited to exact code with file and line numbers. Do NOT use for unasked-for security lectures, for guessing at vulnerabilities without reading the code, or for live penetration testing against someone else's service."
---

# Security Best Practices (Muse)

Language- and framework-specific secure-by-default reviews with concrete fixes — every finding proved from the code itself, every fix re-checked after it is applied.

## The iron law

```
NEVER INVENT A VULNERABILITY. EVERY FINDING CITES EXACT CODE.
NO "FIXED" WITHOUT A RE-CHECK AFTER THE FIX IS APPLIED.
```

A finding with no file, line number, and verbatim code quote is not a finding — it is a guess, and it stays out of the report. A fix with no re-check is unverified, and the report says so plainly.

## Safety constraints — never break these to "fix" security

Carried over from the original's §0, which every one of its reference files repeats:

- **Never "fix" security by disabling a protection.** Do not disable origin checks, relax CORS to `*`, skip an authorisation check, turn off cookie security flags, or turn off CSP because it is "hard". A fix that weakens a control is not a fix.
- **Never request, output, log, or commit a secret** — API key, password, private key, session cookie, OAuth token, `process.env` dump, database URL with credentials. A leaked secret is cited by file and line only.
- **Treat uncertainty honestly.** If a protection might exist in infrastructure you cannot see (reverse proxy, CDN, WAF, Vercel edge headers), report the finding as "not visible in app code; verify at runtime/config" — do not claim the control exists, and do not claim it does not.
- **Assume all request-facing server code is reachable by attackers** unless there is a clearly enforced auth boundary — "the UI doesn't link to it" is not a boundary.
- **TypeScript types are not a security boundary.** Types do not validate runtime input; runtime checks are required. A type annotation is never evidence that input is safe.

## When to use

- the user asks for a security review, a security report, or "check this code for security issues".
- the user asks for secure-by-default help while writing new code (new project, new feature, new endpoint).
- the user asks whether a specific piece of code is safe (a login flow, a PIN, a payment webhook, a Firestore rule).

## When NOT to use

- **Never trigger unasked.** Do not turn an ordinary coding task into a security review, and do not lecture the user about security when he did not ask. The original OpenAI skill has the same rule, and it matters more here: unasked reviews waste his tokens and his trust.
- Do not use for live penetration testing, scanning, or probing a service the user does not own (for example, attacking a third-party site or someone else's API). This skill reviews code the user owns; probing other people's systems is out of scope.
- Do not use for a one-line question with a known answer ("is `bcrypt` better than MD5 for passwords?") — answer it directly.
- Do not use to audit a skill, a prompt, or an agent setup for prompt injection — that is a different job (skill safety scan), not a code review.

## Modes — pick one, say which

| Mode | When | Output |
|---|---|---|
| 1. Secure-by-default writing | Writing new code, starting a project | Code written to the checklists in `references/`; no report unless asked |
| 2. Passive flagging | Working in a project on another task and a critical issue is spotted in code already open | Flag only Critical/High issues, one line each, ask before fixing |
| 3. Full report | the user asks for a review or a report | `security_best_practices_report.md` with an executive summary at the top, findings by severity, then fixes on his go-ahead — at the path the user named, or ask him where to write it if he did not name one; after writing it, summarise it to him in chat and offer to explain any finding and the reason behind the best-practice guidance |

In modes 1 and 2, never produce a full report. In mode 3, never start fixing until the user has read the report and said which findings to fix.

## Effort tiers — scale to the request

| Tier | When | Scope |
|---|---|---|
| quick | One file, one flow, or one question ("is this login safe?") | That file/flow only; phases 1–2, no full report file — findings in chat |
| standard | Default: review a project, a feature, or a PR-sized change | All languages/frameworks in scope; full report file; fixes on approval |
| deep | High-stakes: auth, payments, blocker/PIN, anything touching money or other people's data | Standard plus a second-pass re-read of every Critical/High finding by the fix-verify phase before the report is final |

Never run a deep tier on a quick question. Never present a quick tier as a complete project review.

## Fixed budgets — the deterministic spine

| Budget | Value | What happens when it is hit |
|---|---|---|
| `MAX_FILES_PER_RUN` | 200 | Scope phase lists the files; if the project is larger, review the security-sensitive files first (auth, payments, data access, config) and name the rest as not reviewed |
| `MAX_FINDINGS` | 50 | Report the 50 highest-severity findings; the rest go in a "not reported — over budget" line with their count, never silently dropped |
| `MAX_FIX_ATTEMPTS` | 2 per finding | After 2 failed fix attempts, stop on that finding, mark it `fix failed`, and move on — never keep patching blindly |
| `MAX_RECHECK_ROUNDS` | 2 | After fixes, re-check each fixed finding at most twice; a finding that still fails after 2 rounds is `unverified`, not "fixed" |

Every budget is a stop condition, not a suggestion. Hitting a budget is a reportable result.

## Severity scale — fixed, not vibes

| Severity | Meaning | Example |
|---|---|---|
| Critical | Directly exploitable now, data or money at risk, or auth bypass | Hardcoded secret in shipped code; SQL injection on a login query; partner PIN checkable by the user it is meant to restrain |
| High | Exploitable with modest effort, or a missing control on sensitive data | No auth check on an API route; Firestore rules allow any authenticated user to read another user's data; passwords stored unsalted |
| Medium | Real weakness, needs a specific condition or a second flaw to exploit | Missing rate limiting on login; verbose error messages leaking internals; incrementing public IDs |
| Low | Hardening worth doing, low direct impact | Missing security header on a low-risk page; dependency with a low-severity advisory and no exploit path in this code |

If a severity cannot be justified from the code in front of you, drop the severity one level and say why.

## The finding format — every finding, no exceptions

```markdown
### F-07 — [High] Firestore rules let any signed-in user read any other user's streak
- **Rule:** `NEXT-WEBHOOK-001` (or the rule ID from the loaded reference checklist; `no reference checklist` when no checklist covers it)
- **File:** `firestore.rules:14` — `allow read: if request.auth != null;`
- **Evidence (verbatim):** `match /users/{userId} { allow read: if request.auth != null; }`
- **Impact (one sentence):** Any signed-in user can read every other user's streak, PIN state, and partner email.
- **Fix:** Restrict to the owner: `allow read: if request.auth.uid == userId;` — and add the matching rule test.
- **Mitigation:** Defence-in-depth if the immediate fix is hard (for example, a server-side check in front of the data until the rule ships).
- **False positive notes:** What to verify if uncertain (for example, whether a proxy, CDN, or platform already enforces this control — if so, say so rather than claiming the finding is wrong).
- **Verify:** Re-run the rules test with a second test user reading user A's document; it must be denied.
- **Status:** open / fixed (verified) / fix failed / unverified / accepted risk
```

Rules for findings:

- **File and line, always.** `muse.read` the file, copy the line numbers from what you read. A finding whose line numbers come from memory is not a finding.
- **Verbatim evidence, always.** Quote the exact code (up to 10 lines). If the quote is longer, quote the decisive lines and name the rest.
- **One sentence of impact.** What an attacker (or a misbehaving user) can actually do with this, in this project — not in theory.
- **A concrete fix, always.** A code snippet or an exact config change, not "use better security". If no concrete fix exists, say so and mark the finding `no fix known`.
- **Rule ID, always when a checklist covers it.** Cite the rule ID from the loaded reference checklist (for example `NEXT-WEBHOOK-001`, `FASTAPI-VALID-001`) — it is what lets the user (or a later run) trace the finding back to the rule it breaks. When no checklist covers the finding, write `Rule: no reference checklist`.
- **Mitigation and false-positive notes, always.** If the immediate fix is hard, name a defence-in-depth mitigation. If the finding is uncertain — for example a control might exist in infrastructure the review cannot see — write what to verify instead of overstating the claim (see Safety constraints).
- **A verify step, always.** A command, a test, or a manual check that proves the fix worked. A finding without a verify step cannot become "fixed".

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scope | `skills/scope/SKILL.md` | Identify ALL languages and frameworks in scope (frontend and backend), pick the mode and tier, load the matching reference checklists, set the file budget and the report path |
| 2. Review | `skills/review/SKILL.md` | Read the code against the checklists, gather evidence, write findings in the fixed format, severity-ranked, with the "not checked" list |
| 3. Fix + Verify | `skills/fix-verify/SKILL.md` | Fix one finding at a time (only after the user approves), re-check each fix against its verify step, run the project's tests, report the final verdict per finding |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context, so the brief carries the project paths, the mode, the tier, the report path, and today's date). Phases run in order: scope → review → fix-verify. Phase 3 starts only after the user has read the report and named the findings to fix. Mode 1 (secure-by-default writing) dispatches only the scope phase — review and fix-verify do not run. Mode 2 (passive flagging) dispatches scope and a condensed review, and fix-verify only if the user asks for a fix. A phase's "success" report is never evidence on its own — read the report file and the fixed code before the next phase starts.

## Reference checklists — load only what matches

`references/` holds one checklist per language/stack. The scope phase loads only the files that match the project — never all of them, never none of them. A full-stack web app loads BOTH the frontend and the backend checklists: a React frontend with a Node backend is two stacks, not one. If the frontend framework is not specified for a web app, load `javascript-general-web-frontend-security.md` — the framework-agnostic frontend rules — so both sides are still covered.

| File | Covers |
|---|---|
| `references/kotlin-android-security.md` | ExampleApp: Kotlin/Android, Firestore rules, PIN/partner approval, Device Admin, Accessibility blocking, local VPN/DNS, secrets in the app |
| `references/javascript-typescript-web-security.md` | Shared JavaScript/TypeScript web rules: auth on every API route, Supabase RLS, Stripe webhooks, injection/XSS, secrets and env vars, security headers and CSRF, rate limiting — load alongside the framework file below |
| `references/javascript-typescript-nextjs-web-server-security.md` | Next.js server: Server Actions as public endpoints, middleware/proxy auth coverage, static/shared caching leaks, server-only/client boundary, webhook raw-body verification, Host/Origin allowlisting — with high-signal hunting greps |
| `references/javascript-typescript-react-web-frontend-security.md` | React frontend: `dangerouslySetInnerHTML`, markdown/rich-text rendering, service workers, postMessage, third-party scripts, SRI, token storage |
| `references/javascript-general-web-frontend-security.md` | Framework-agnostic browser frontend: `innerHTML`/`eval`/`document.write`, URL sanitisation, CSP/Trusted Types/SRI, postMessage, Web Storage, DOM clobbering — also the fallback when no frontend framework is named |
| `references/javascript-express-web-server-security.md` | Express/Node server: Helmet, `x-powered-by`, session storage, HTTP parameter pollution, `express.static`, NoSQL injection, Node inspector |
| `references/javascript-typescript-vue-web-frontend-security.md` | Vue frontend: `v-html`, non-trusted templates, Vite env exposure, SSR state injection, route guards as UX not authorisation |
| `references/javascript-jquery-web-frontend-security.md` | jQuery frontend: `$(untrustedString)`, `.load()`, JSONP, prototype pollution via `$.extend(true, …)`, selector escaping |
| `references/python-web-security.md` | Shared Python web rules: injection, auth/sessions, authorisation (IDOR), secrets/config, deserialisation/file handling, dependencies — load alongside the framework file below |
| `references/python-fastapi-web-server-security.md` | FastAPI: OpenAPI/docs exposure, JWT strictness, mass assignment, response-model over-exposure, WebSocket auth, Range-header DoS |
| `references/python-django-web-server-security.md` | Django: `DEBUG`/`SECRET_KEY`/`ALLOWED_HOSTS`, proxy trust, admin as a high-value target, SecurityMiddleware, CSP |
| `references/python-flask-web-server-security.md` | Flask: `SECRET_KEY`, session fixation/replay, no state change via GET, Host/proxy trust, file serving |
| `references/go-web-security.md` | Go web services: handlers, SQL, auth, secrets, dependencies, SSRF, diagnostics endpoints (pprof/expvar), module authenticity, `unsafe`/cgo, data races |
| `references/general-security.md` | Language-agnostic: public IDs, TLS and cookies, secrets handling, dependency hygiene — applies to every review |

If no reference file matches the project's language or framework, the review phase says so in the report and falls back to well-known best practice for that stack — and labels those findings `no reference checklist` so the user knows they rest on general knowledge, not a loaded checklist. If the web is needed to confirm a framework's current guidance, use `browser.search` / `browser.open` and cite the URL and the date checked.

## Overrides — the user's project may need to break a rule

The original skill's override rule stands, unchanged in spirit: a project may have a documented reason to bypass a best practice. When that happens:

- Do not fight the user about it. Report the bypass once, in the report, as `accepted risk` with the reason he gave.
- Suggest writing the reason into the project's docs (a comment or a short note in the report) so the next person knows why the rule is not followed — and follow that bypass consistently afterwards.
- An accepted risk is never re-reported as a fresh finding in a later run unless the code around it changed.

## General rules carried over from the original

- **Public IDs:** never expose small auto-incrementing IDs for internet-facing resources. Use UUIDv4 or a random hex string, so nobody can count resources or guess IDs.
- **TLS and cookies:** do not report "no TLS" as a finding for local development — TLS is usually provided by the deploy platform (Vercel) or an out-of-scope proxy. `Secure` cookies belong only on a real TLS deployment; setting them in local dev breaks the app. Offer an env flag to switch `Secure` on for production only. Do **not** recommend HSTS casually — it has lasting, hard-to-reverse effects (outages, user lockout) and needs full understanding first.
- **Fixes, one at a time:** one finding per fix, with a short comment in the code saying which best practice the fix follows and why the old way was dangerous. Consider whether the insecure code is relied on elsewhere before changing it — insecure code often survives because something depends on it. A careful fix beats a quick one that breaks the project.
- **Commits and tests:** follow the project's normal change flow. One finding per commit, with a clear message saying it aligns the code with a security best practice. Run the project's normal tests after fixes to confirm no regression.

## Worked examples

**Example 1 — ExampleApp: partner PIN (quick tier).**
the user: "Is the partner PIN safe — can I find it in the app?" Scope identifies Kotlin/Android + Firestore, loads `kotlin-android-security.md`, quick tier, one flow. Review reads the PIN storage and approval-page code, finds the PIN is set by the partner through an approval form and never stored on the user's device in plaintext — no finding — but finds the approval endpoint accepts the PIN without rate limiting (Medium, F-01, file and line cited). Fix-verify adds the limit, re-tests with repeated wrong PINs, reports `fixed (verified)`.

**Example 2 — ShopExample: checkout API (standard tier).**
the user: "Do a security review of the ShopExample backend." Scope identifies TypeScript/Next.js on Vercel + Supabase, loads the JavaScript/TypeScript and general checklists, standard tier, report at `~/workspace/security_best_practices_report.md`. Review finds an API route with no auth check that creates orders (High, F-03, route file and line cited) and a Stripe webhook handler that does not verify the signature (Critical, F-01). the user approves fixes for F-01 and F-03; fix-verify fixes one at a time, re-checks each (unsigned webhook now rejected; unauthenticated order creation now returns 401), runs the build, reports both `fixed (verified)`.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file + full context.
- `muse.read` — read the code being reviewed; line numbers and verbatim quotes come from here, never from memory.
- `muse.exec` — list project files, run tests and builds, run a grep for a known dangerous pattern (for example, hardcoded secrets) — a grep hit is a lead, not a finding, until the file is read.
- `muse.memory_search` — check whether this code, or a finding like it, was already reviewed for the user before repeating the work.
- GitHub connector — read repo code and history when the code lives in a repo (ExampleApp); read-only, never write, never paste a token.
- `browser.search` / `browser.open` — only to confirm a framework's current security guidance when no reference checklist covers it; cite the URL and the date checked.
- Artifact tools — write the report as a document when the user asked for a file.

## Rules that never bend

- Trigger only when asked. Never invent a vulnerability; every finding cites exact code with file, line, and verbatim quote.
- Never claim "fixed" without the re-check in Phase 3 passing. A fix that was applied but not re-checked is `unverified`.
- Never put a password, token, API key, or secret in chat, in a skill file, or in a report. If a finding is a leaked secret, describe where it is (file and line) and tell the user to rotate it — do not copy the secret value into the report.
- Never send anything outward (email, message, post) without the user's explicit approval for that send. A security report is a file and a chat summary, not a broadcast.
- Never run a scan, probe, or attack against a live service the user does not own.
- Report in the user's language: Bengali (Bengali script) for study and exam work, and for a review when he wrote the request in Bengali; otherwise the language he used. The report file itself follows the language of the request.
- Say what was not checked. Every report ends with a "not checked" section: files over budget, languages with no checklist, and anything the scope phase excluded.

## Return contract

Return exactly this, nothing else:

- **Mode and tier:** which mode and tier ran, and why.
- **Scope:** languages and frameworks identified (with the evidence for each), reference checklists loaded, files reviewed (count) vs files in scope.
- **Report path:** where `security_best_practices_report.md` was written (mode 3), or "in chat" (quick tier).
- **Findings:** the full finding table — ID, severity, file:line, one-sentence impact, status — with Critical and High findings in full.
- **Fixes (if any):** per finding — what changed, the re-check command and its output, verdict `fixed (verified)` / `fix failed` / `unverified`.
- **Accepted risks:** any override the user approved, with the reason.
- **What was not checked:** files over budget, uncovered languages, anything excluded — named, not waved away.
- **Evidence paths:** the report file, as a workspace path.
