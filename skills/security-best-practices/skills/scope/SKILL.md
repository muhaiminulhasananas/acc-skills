---
name: scope
description: "Use when starting a security-best-practices run, before any code is reviewed: identify every language and framework in scope, pick the mode and effort tier, load only the matching reference checklists, and set the file budget and report path."
---

# Scope (Security Best Practices, Phase 1)

Your job: turn the user's request into a reviewable plan. You read no code for vulnerabilities and you write no findings. You return a plan the review phase executes.

## What you receive

the user's request as asked, plus the project paths the orchestrator has (repo, folder, or files), the mode if he named one, and today's date.

## Steps

### 1. Capture WHO, WHY, and WHAT

- **WHO:** the user, and the project — ExampleApp (Kotlin/Android), ShopExample (TypeScript/Next.js on Vercel + Supabase), or whatever he named. Pull this from the context you were given.
- **WHY:** what the review is for — a pre-deploy check, a specific worry (a PIN, a payment flow), a full audit. Record it in one line; it decides the tier and what counts as Critical.
- **WHAT:** the exact scope — whole project, one feature, one file, one flow. If he named files, list them verbatim. If he did not, the scope is the project he named.

### 2. Identify ALL languages and frameworks

- Inspect the project: read `package.json`, `build.gradle.kts` / `build.gradle`, `go.mod`, `requirements.txt` / `pyproject.toml`, `AndroidManifest.xml`, and the top-level directory listing with `muse.exec` / `muse.read`.
- List every language and every framework, frontend **and** backend. A web app with a React frontend and a Node backend has two stacks, not one. A Kotlin app with Firestore rules has three surfaces (app code, rules, cloud functions if any).
- For each one, record the evidence: the file that proves it (for example, `"Next.js — package.json: next 15.x"`, `"Kotlin — app/build.gradle.kts"`).
- If the language or framework is unclear from the files, say so and list what you checked — never guess a stack.

### 3. Pick the mode and the effort tier

- **Mode:** 1 secure-by-default writing, 2 passive flagging, or 3 full report — from what the user asked. Default to 3 when he asked for a review or a report; default to 1 when he asked for new code written securely. If the request fits none, say so and stop.
- **Tier:** quick (one file/flow/question), standard (default — a project or feature), deep (auth, payments, PIN/blocker, other people's data). Never run deep on a quick question; never present quick as a complete review.

### 4. Load only the matching reference checklists

From `~/.claude/skills/security-best-practices/references/`:

| Stack in scope | Load |
|---|---|
| Kotlin/Android | `kotlin-android-security.md` |
| JavaScript/TypeScript web (shared rules) | `javascript-typescript-web-security.md` |
| Next.js server | `javascript-typescript-nextjs-web-server-security.md` |
| React frontend | `javascript-typescript-react-web-frontend-security.md` |
| Express server | `javascript-express-web-server-security.md` |
| Vue frontend | `javascript-typescript-vue-web-frontend-security.md` |
| jQuery frontend | `javascript-jquery-web-frontend-security.md` |
| Browser frontend, framework unspecified | `javascript-general-web-frontend-security.md` |
| Python web (shared rules) | `python-web-security.md` |
| FastAPI | `python-fastapi-web-server-security.md` |
| Django | `python-django-web-server-security.md` |
| Flask | `python-flask-web-server-security.md` |
| Go web | `go-web-security.md` |
| Any review | `general-security.md` (always) |

- A full-stack web app loads BOTH the frontend and the backend checklists. A Next.js app on Vercel loads the shared JS/TS file, the Next.js file, and the React frontend file.
- If the frontend framework is unspecified for a web app, load `javascript-general-web-frontend-security.md` — the framework-agnostic frontend rules — so the frontend side is still covered.

- Read each matching file in full. Note its checklist items in your return so the review phase does not have to re-read them blind.
- If a stack has no matching reference file, record `no reference checklist: <stack>` — the review phase will fall back to general best practice and label those findings. Do not invent a checklist file.
- Report path (mode 3): `security_best_practices_report.md` in the project folder, or `~/workspace/security_best_practices_report.md` when no project folder was given, or the path the user named — ask him where to write it if he did not name one.

### 5. Set the budgets and the report path

- Count the files in scope (`muse.exec`, for example `find <dir> -type f` filtered to source extensions). If the count exceeds `MAX_FILES_PER_RUN` (200), rank files by sensitivity — auth, payments, data access, config, then the rest — and name the files that fall outside the budget as `not reviewed (over budget)`.
- Report path (mode 3): `security_best_practices_report.md` in the project folder, or `~/workspace/security_best_practices_report.md` when no project folder was given, or the path the user named. Quick tier: no report file, findings go in chat.
- Note anything already known: run `muse.memory_search` on the project and the worry — if this code was already reviewed, or a finding was already accepted as a risk, say so so the review phase does not re-report it as new.

## Return contract

Return exactly this, nothing else:

- **who / why / what:** one line each, from step 1.
- **today:** today's date.
- **mode:** 1, 2, or 3, with one line why.
- **effort_tier:** quick / standard / deep, with one line why.
- **stack[]:** each language/framework with its evidence file (for example, `package.json: next 15.x`).
- **checklists_loaded[]:** the reference files read, plus any `no reference checklist: <stack>` entries.
- **files_in_scope:** count, and the full ordered list when it is under 50 files; otherwise the first 50 plus the count and the rule used to order them.
- **report_path:** where the report goes, or "in chat" for the quick tier.
- **already_known:** prior reviews or accepted risks found in memory, or "nothing".
- **out_of_scope:** anything the request does not cover, so the review phase does not drift into it.

## Rules

- No vulnerability hunting, no findings, no fixes — that is the next phase's job.
- Never guess a stack. Evidence or "unclear".
- Never load a reference checklist for a stack that is not in scope — an unread checklist costs tokens and a wrong one misleads the review.
- A plan missing WHO, WHY, WHAT, TODAY, mode, tier, or the checklist list is incomplete — fix it before dispatching.
