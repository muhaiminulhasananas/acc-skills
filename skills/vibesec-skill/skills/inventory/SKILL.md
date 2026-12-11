---
name: inventory
description: "Use when starting a vibesec-skill review, before any scanning: map the app from its own code — stack, entry points, auth, data flows, and the secrets surface — and return a bounded inventory the scan phase works from. Never guess the stack."
---

# Inventory (VibeSec, Phase 1)

Your job: map the app so the scan phase hunts in the right places and nowhere else. You find nothing vulnerable and you fix nothing. You return an inventory the orchestrator hands to the scan phase.

## What you receive

The app to review (repo path, workspace folder, or pasted code), the effort tier (quick / standard / deep), and anything already known about the app from memory or an earlier review.

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the app's name and stack first. If an earlier inventory or review exists, reuse its map and note only what changed since — do not re-inventory from zero.
- If the app is ShopExample, the known stack is Next.js on Vercel + Supabase (Auth, Postgres, Storage) + Stripe; if it is ExampleApp, the known stack is Kotlin Android + Firestore. Treat those as starting hypotheses, not facts — confirm each one from the code in front of you.

### 2. Identify the stack from the code

- Read the dependency manifests first: `package.json`, `requirements.txt`, `pyproject.toml`, `build.gradle.kts`, `go.mod`. Record the framework, the auth library, the database client, and the payment library, with versions where the manifest states them.
- Record the hosting and deploy target only if a config file states it (`vercel.json`, `supabase/config.toml`, Firebase config). Never infer hosting from a guess.
- Quick tier: if the user pasted one file, the inventory is that file plus the imports it names. Say so in one line and stop.

### 3. List the entry points

- Every route, endpoint, and handler: API routes, server actions, webhook handlers, deep links, exported Android activities. Record the file and line of each one.
- Mark which entry points take user input, which take a URL, which take a file, and which move money. Those four marks decide where the scan spends its budget.
- For a web app, list the auth boundary per route: which routes require a session, and where that check lives (middleware, per-route guard, or nowhere — record "nowhere" explicitly when there is no check).

### 4. Trace the data flows

- For each entry point that moves data, trace it one step: input → validation (or its absence) → database or external call → response. Record the trace as one line per flow; do not write an essay.
- Name the database tables / collections each flow touches, and the RLS policy or Firestore rule file that governs them (`supabase/migrations/*`, `firestore.rules`, `storage.rules`). If no policy file exists, record "no policy file found" — that is a fact for the scan, not a finding yet.

### 5. Map the secrets surface

- List every place a secret could live: `.env` files (names only, never values), `NEXT_PUBLIC_*` / `REACT_APP_*` variables, keys referenced in client-side code, secrets in `AndroidManifest.xml` / `local.properties` / `build.gradle`, hardcoded strings that look like keys (record file and line only, never the value).
- List every third-party service the code calls with a credential (Supabase, Stripe, Firebase, EmailJS, Gemini). Record which key each call uses and whether that call runs client-side or server-side.

### 6. Set the scan budget

- Count the files the scan must cover and split them into: auth + payments first, data writes second, reads and static pages last. If the count exceeds what one scan pass can cover, say so now and name the files the scan will cover first — the scan never silently drops files.

## Budget

- Standard tier: at most 40 files read in full, at most 15 entry points traced. Anything beyond that goes in the "not inventoried" list.
- Quick tier: the pasted code only, plus at most 3 files it imports.
- If the app is bigger than the budget, inventory the auth, payment, and data-write surface first and list the rest as uncovered — never pretend the whole app was mapped.

## Return contract

Return to the orchestrator:

- `stack:` framework, auth library, database client, payment library, hosting — each with the file that proves it, or "unconfirmed".
- `entry_points:` table — route/handler, file:line, takes input / URL / file / money, auth check location or "nowhere".
- `data_flows:` one line per flow — entry point → validation (or "none") → table/collection → response.
- `policy_files:` RLS / Firestore / Storage rule files found, or "none found".
- `secrets_surface:` files and lines where secrets could live (never values), plus client-side vs server-side per third-party call.
- `scan_order:` the file list in priority order, and the files that did not fit the budget.
- `not_inventoried:` anything you could not map and why (no access, file not found, binary).
