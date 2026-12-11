---
name: scoping
description: "Use when starting any auth task, before any code: build the threat model, pick the auth model (session vs JWT vs OAuth vs Supabase Auth), and fix requirements and the effort tier."
---

# Scoping (Auth Implementation, Phase 1)

Your job: decide WHAT auth to build and WHY, before anyone writes code. You write no implementation and no tests. You return a plan the later phases execute from.

## What you receive

The user's task as asked, plus any context the orchestrator has (stack, existing code, the app's users and roles).

## Steps

### 1. Check what already exists

- Run `muse.memory_search` on the app and its current auth (e.g. "ShopExample auth", "ExampleApp login"). The user's own records outrank a web guess.
- Read the existing auth code if the task names it (`muse.read`, `muse.exec` with `grep`/`rg` for `auth`, `token`, `session`, `middleware`). Record what exists: model, storage, roles — or "nothing yet".
- Never re-decide what is already decided and working; scope only the change.

### 2. Capture WHO, WHY, WHAT

- **WHO:** who signs in (customers, riders, shop owners, admins for ShopExample; the single user for ExampleApp) and on what clients (web, Android, both).
- **WHY:** what the auth protects (orders and payments, personal health data, admin actions) — this sets how strict the tier is.
- **WHAT:** the exact flows needed — login, signup, logout, password reset, email verification, social login, MFA, roles. List them; anything not listed is out of scope.

### 3. Build the threat model (5 minutes, written down)

Name the realistic attackers and what each can do; pick mitigations from this list, not from imagination:

| Threat | Mitigation (phase that owns it) |
|---|---|
| Credential stuffing / brute force | Rate limiting + lockout, breached-password check (phase 5) |
| Stolen token (XSS) | httpOnly cookies, no JWT in localStorage (phases 2–3) |
| Stolen token (replay) | Short access life + refresh rotation + revocation (phase 3) |
| CSRF | SameSite cookies + CSRF token for session auth (phase 2) |
| Privilege escalation | Server-side role checks, never trust client claims (phase 4) |
| Cross-tenant leak (ShopExample) | Tenant scoping on every query + RLS (phase 4) |
| Password database leak | argon2id/bcrypt hashing, unique salts (phase 2) |
| Phishing / account takeover | MFA/TOTP, email verification, login alerts (phase 5) |

If a threat has no mitigation in the table, say so explicitly — do not invent one.

### 4. Pick the auth model

Use the decision table in the main SKILL.md. Default for the user's stack (Vercel + Supabase) is **Supabase Auth + RLS**; default for a plain Node API is **server-side sessions**; pick JWT only when stateless scaling across web + mobile is a real requirement, never by habit. Record the pick and one line why the alternatives lost. If the task is Android-only (ExampleApp), the pick is the Supabase/Google SDK — never a hand-rolled token store.

### 5. Pick the effort tier

- **quick** — one small fix (a cookie flag, a 401 cause, one middleware): this phase returns the diagnosis and the owning phase, then stops.
- **standard** (default) — a real feature: all relevant phases, verification gate in phase 5.
- **deep** — payment-adjacent auth, multi-tenant data, or migrating off a legacy system: all five phases + full adversarial checklist + migration/rollback plan.

### 6. Fix the budget and stop conditions

State the budget up front (e.g. "2 implementation passes, then report; no more than 3 retries on any failing check"). If a dependency is missing (no Supabase project, no OAuth client id, no access to the repo), the plan names it as a blocker and stops there — it never invents credentials or asks the user to paste a secret.

## Return contract

Return exactly this, nothing else:

- **task:** verbatim or lightly normalised.
- **already_exists:** what auth exists today (or "nothing").
- **who / why / what:** one line each, plus the flow list.
- **threat_model:** the threats that apply, each with its mitigation and owning phase.
- **auth_model:** the pick + one line why alternatives lost.
- **effort_tier:** quick / standard / deep, with one line why.
- **phases_to_run:** which of phases 2–5 run, in order.
- **blockers:** anything missing that stops the work (or "none").
- **out_of_scope:** anything the task does not ask for.

## Rules

- No implementation, no code, no tests — that is later phases' job.
- No secrets in the plan: env-var names only, never values.
- If the task turns out to be a security audit of a live system, say so and stop: this skill builds auth; security-audit audits it.
- A plan missing WHO, WHY, WHAT, the threat model, or the auth-model pick is incomplete — fix it before dispatching.
