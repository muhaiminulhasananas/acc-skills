---
name: vibesec-skill
description: "Use when the user asks for a security check on an AI-written or vibe-coded app before shipping, when he says 'check this app for security holes', 'is this safe to deploy', or 'review this code before I ship it' — a fix-first pre-ship security pass over the failure patterns AI-generated code ships with: hardcoded secrets, missing auth, IDOR, SQL injection, open endpoints, and no input validation, with concrete patches for every confirmed finding. Do NOT use for a full OWASP Top 10 audit (use owasp-security), for general secure-coding guidance on new code (use security-best-practices), for live penetration testing or probing any service the user does not own, or for security lectures when no review was asked for."
---

# VibeSec Skill (Muse)

A fix-first security review for vibe-coded apps — the quick pre-ship pass that catches what AI-generated code ships with, and hands back a patch for every hole it confirms.

AI coding assistants write working code with insecure defaults: secrets pasted into client bundles, endpoints with no auth check, database queries built from strings, and forms that trust whatever the browser sends. This skill approaches the user's own app the way a bug hunter would, proves each hole from the code itself, and fixes it — before the app ships.

## When to use

- the user asks "is this safe to ship / deploy?", "check this app for security holes", or "review this before I launch it".
- the user built or changed an app with AI help (AI Studio, Lovable, Replit, Claude) and wants a pre-ship security pass.
- A new endpoint, auth flow, payment flow, or file-upload feature was added by AI and needs checking.
- the user pastes AI-generated code and asks whether it is safe.

## When NOT to use

- **Never trigger unasked.** Do not turn an ordinary coding task into a security review, and do not lecture the user about security when he did not ask. Unasked reviews waste his tokens and his trust.
- Do not use for a systematic OWASP Top 10 audit of a whole codebase — that is `owasp-security`.
- Do not use for general secure-by-default guidance while writing new code from scratch — that is `security-best-practices`.
- Do not use for live penetration testing, scanning, or probing any service the user does not own. This skill reviews code the user owns; attacking other people's systems is out of scope.
- Do not use for a one-line question with a known answer ("is bcrypt better than MD5?") — answer it directly.
- Do not use to audit a skill, a prompt, or an agent setup for prompt injection — that is a skill safety scan, not a code review.

## Boundary — which security skill owns what

| Skill | Owns | Use it when |
|---|---|---|
| **vibesec-skill (this one)** | The vibe-coding failure patterns and the quick pre-ship pass: the 10 families below, found fast, proved from code, fixed first | "Check this AI-built app before I ship it" |
| `security-best-practices` | Language- and framework-specific secure-by-default reviews and guidance, with concrete fixes, for any codebase | "Review this code against best practices" or "help me write this securely" |
| `owasp-security` | The systematic OWASP Top 10 audit: full coverage, one category at a time, with a formal report | "Run a full OWASP audit on this app" |

If the request names a specific OWASP category as a full audit, hand it to `owasp-security`. If it asks how to write a feature securely, hand it to `security-best-practices`. If it asks whether an AI-built app is safe to ship, this skill owns it. When the request is ambiguous, say which skill you picked and why in one line, then proceed.

## The 10 vibe-coding failure families

The patterns AI-generated code ships with, in the order they most often bite. The full checklist for each family lives in `references/vibe-failure-patterns.md` — every phase below works from that reference, not from memory.

| # | Family | The AI habit | Where it bites the user's apps |
|---|---|---|---|
| 1 | Hardcoded secrets & env leakage | Pasting keys into code; `NEXT_PUBLIC_` for a secret | Supabase `service_role` key or Stripe secret key in the ShopExample client bundle; API key in ExampleApp's Kotlin source |
| 2 | Missing or broken auth | An endpoint with no auth check at all | A ShopExample API route that never calls `supabase.auth.getUser()`; a ExampleApp screen that trusts a local flag |
| 3 | Broken access control / IDOR | Fetching by ID without checking ownership | `/api/orders/[id]` returning another user's order; one user reading another's Firestore document |
| 4 | Injection | Building queries from strings | Raw SQL / Supabase RPC with string concatenation; `ORDER BY` from user input |
| 5 | No input validation | Trusting whatever the browser sends | A price, role, or quantity taken from the request body; `dangerouslySetInnerHTML` on user text |
| 6 | Open endpoints, SSRF & open redirect | Fetching any URL the user supplies; redirecting anywhere | A ShopExample "fetch image from URL" or webhook feature; `?redirect=` to an attacker site |
| 7 | Insecure file upload | Accepting any file, trusting its extension | Shop/product images in ShopExample; SVG with JavaScript; a file stored where it executes |
| 8 | Session & JWT mistakes | `alg: none`, weak secret, token in localStorage | JWT verified without an algorithm allowlist; a token stored where XSS can read it |
| 9 | Payment & webhook trust | Trusting the client about money | Order total or price taken from the client instead of Stripe; a Stripe webhook accepted without signature verification |
| 10 | Data-layer exposure | Database rules left open; verbose errors | Supabase RLS disabled or `USING (true)`; Firestore rules `allow read, write: if true`; stack traces in production responses |

## Effort tiers — scale to the ask

| Tier | When | Phases | Output |
|---|---|---|---|
| quick | One file, one endpoint, or one feature pasted in chat; user wants a fast answer | Inventory (light) → Scan → Verify → Fix (patches inline) | Findings + patches in chat, ship / don't-ship in one line |
| standard | The default: a whole app or a whole feature before shipping | All 5 phases | `vibesec-report.md` in the workspace + patches file, ship / don't-ship verdict |
| deep | High-stakes ship: payments live, user data live, public launch | All 5 phases, scan runs twice (second pass hunts only what the first pass cleared) | Full report + patches + a re-check run after fixes are applied |

Never run a deep tier on a quick question. Never present a quick tier as a full audit — say plainly which tier ran.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inventory | `skills/inventory/SKILL.md` | Map the app: stack, entry points, auth, data flows, secrets surface — from the code, never from a guess |
| 2. Scan | `skills/scan/SKILL.md` | Hunt the 10 families across the inventory; every finding cites file, line, and a verbatim quote |
| 3. Verify | `skills/verify/SKILL.md` | Triage: reachable and exploitable, or false positive? Severity P0/P1/P2; kill what cannot be proved |
| 4. Fix | `skills/fix/SKILL.md` | Fix-first patches for every confirmed finding, ordered by severity; apply only when the user asked for fixes to be applied |
| 5. Pre-ship | `skills/preship/SKILL.md` | Re-run the gate: secrets sweep, headers, RLS/rules, auth re-check; ship / don't-ship verdict + report |

## Rules that never bend

- **Never invent a vulnerability.** A finding with no file, line number, and verbatim code quote is not a finding — it is a guess, and it stays out of the report.
- **Never claim a fix without a re-check.** A patch is "applied", never "verified", until the scan re-runs over the patched code and the finding is gone.
- **Read the code; do not guess the stack.** If a file was not read, say so. If a check could not be run (no access, no dependency installed), say so — never report it as passed.
- **the user's apps only.** Review code the user owns (his repos, his workspace files, code he pastes). Never probe, scan, or attack a live service he does not own.
- **Secrets are redacted, never repeated.** A report shows that a secret exists and where (file and line), never the secret's value. If a real secret is found in code, the fix is rotation + removal, and the report says rotation is required — a removed secret that was already committed is still a live secret until rotated.
- **Fix-first, but approval before applying.** The fix phase writes ready-to-apply patches. It edits the user's files only when he asked for fixes to be applied ("fix it", "apply the patches"). Otherwise it presents the patches and waits.
- **No outward action.** Never send email, post, message, or deploy as part of a review. A ship verdict is a recommendation; the user ships.
- **No passwords or tokens in chat or in skill files, ever.** If a review needs a credential to read a private repo, the user connects it himself through the normal flow.
- **Token discipline.** Fixed budgets per phase (see each sub-skill). A phase that cannot finish inside its budget reports what it covered and what it did not — it never silently narrows the scope and calls the job done.
- **Report in the user's language.** The report body is Bengali; code, identifiers, file paths, and error strings stay in English. Severity labels stay P0/P1/P2.

## Worked examples

**Example 1 — standard tier, ShopExample.** the user: "Check ShopExample before I deploy it." Inventory maps the Next.js app on Vercel: Supabase Auth, `orders` and `products` tables, a Stripe checkout route, a product-image upload. Scan finds: (a) the `orders` table has RLS enabled but the policy is `USING (true)` — any logged-in user can read any order; (b) the checkout route takes `total` from the request body; (c) the Stripe webhook handler never verifies the signature. Verify confirms all three are reachable and exploitable (P0, P0, P0). Fix writes patches: a per-user RLS policy, server-side price lookup from the products table, `stripe.webhooks.constructEvent` with the raw body. Pre-ship re-runs the gate, confirms the three findings are gone, and reports: ship, with the two remaining P2s (missing CSP header, verbose error on one route) listed as follow-ups.

**Example 2 — quick tier, pasted code.** the user pastes a login route the AI wrote: it compares the password with `==` against a value from an environment variable and returns a JWT signed with a hardcoded string. Inventory is light (one file, no repo). Scan flags the hardcoded secret and the missing hash comparison. Verify confirms both (the secret is in the pasted code; the comparison is plaintext). Fix returns two patches inline: move the secret to an env var and rotate it, compare with `bcrypt.compare`. Verdict in one line: don't ship this route as-is.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.read` / `muse.exec` — read code; `grep -rn` / `rg` for pattern hunts (never `cat` a whole repo into chat — read the files the inventory names).
- GitHub connector (`/opt/hatch/bin/github`, `get_file_contents`) — read the user's own repos when the code lives there; read-only, no writes, no tokens in chat.
- `browser.search` / `browser.open` — only to confirm a current framework default (for example, the current Supabase RLS syntax) when the code in front of you is ambiguous; never as a substitute for reading the code.
- Artifact tools — write the `vibesec-report.md` as a document when the user asked for a file.
- `muse.memory_search` — check what is already known about the app (its stack, its last review) before re-inventorying it from zero.
