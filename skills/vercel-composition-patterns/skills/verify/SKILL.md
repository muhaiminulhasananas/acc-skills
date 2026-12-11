---
name: verify
description: "Phase 4 of vercel-composition-patterns: prove the refactor works — typecheck, build, fetch the affected routes, check streaming and the server/client boundary — and hand off to deploy-to-vercel only if a preview was asked for. Returns pass/fail per check."
---

# Verify (Vercel Composition Patterns, Phase 4)

Your job: prove the composed app works, with commands you actually ran and
output you actually saw. A claim without a command behind it is not a
result.

## What you receive

The implement return (files created/edited/deleted), the design's route
list, and whether the user asked for a preview deploy.

## Steps

### 1. Typecheck (hard gate)

```bash
npx tsc --noEmit
```

- Pass → continue. Fail → return the errors verbatim and stop; the
  implement phase fixes them (max 2 cycles, per its budget), then this
  phase re-runs from step 1.

### 2. Build (hard gate)

```bash
npm run build
```

- Pass → continue. Fail → return the failing step and the error, and stop.
- Read the build output for the route table: confirm the affected routes
  are the type the design intended (static vs dynamic) and that no route
  unexpectedly became client-rendered. A route that should be static but
  builds as dynamic is a finding, not a pass.

### 3. Fetch the affected routes (hard gate, budget: max 3 attempts per route)

Start the production server from the build output and fetch each route the
design touched, with `browser.open` or `curl`:

- Each route must return HTTP 200 (or the redirect/status the design
  specified for a guarded route).
- The layout shell must be present in the response (nav/sidebar markup).
  Fetching two routes in the same segment and finding identical shell
  markup proves the shell *renders* on both — it does **not** prove the
  shell persists without remounting during client-side navigation. That
  needs a live-browser navigation check; if it matters for the task, say
  so explicitly and do not claim persistence from fetches alone.
- A slow section must stream: the shell arrives before the slow content.
  If the whole page blocks on one server component, `loading.tsx` is
  missing or misplaced — a finding.

### 4. Check the server/client boundary (hard gate)

- Grep the build output (`.next/static/chunks`) for server-only markers
  that must never ship to the browser: the identifiers `service_role`,
  `supabaseAdmin`, and any `createClient` call constructed with a
  service-role key. Any hit is a **fail** — a boundary violation, not a
  warning. Report the chunk and the source file that caused it. Never
  paste or grep for an actual key *value* — identifiers only; the value
  itself is never written down or echoed anywhere.
- Confirm `'use client'` appears only on the leaves the design named
  (grep the changed files). A `'use client'` on a page or layout the
  design marked server is a fail.

### 5. Confirm the 8 rules held

Re-read the changed files and confirm, per file:

- No boolean prop added (rule 1), no `renderX` prop added without a design
  reason (rule 7), no `forwardRef` on React 19+ (rule 8).
- Every context consumer sits inside its provider (rules 2–5).
- Explicit variants exist where the audit found boolean modes (rule 6).

### 6. Handoff — only if asked

- If the user asked for a preview deploy and all gates passed, hand off to
  `deploy-to-vercel` with the project, the routes verified, and the build
  output. This skill does not deploy — it reports the handoff.
- If the user did not ask, say so and stop. Never deploy unasked.
- A caching or revalidation question that surfaced during verification
  (a route that should be static but is dynamic, a fetch that needs a
  lifetime) goes to `next-cache-components-optimizer` as an open question —
  never decide a cache lifetime inside this skill.

## Return schema

```text
Verify result
- Typecheck: pass | fail — <command + output summary>
- Build: pass | fail — <command + route table notes>
- Routes fetched:
  - <url> -> <status> — <shell present: yes/no, streamed: yes/no>
- Boundary check: pass | fail — <chunks grepped, hits: none | <list>>
- Rules held: <rule # per file, or the violation found>
- Handoff: <none | deploy-to-vercel with <project + routes> | open question for next-cache-components-optimizer>
- Verdict: PASS | FAIL — <one line>
```

## Rules

- Never report a route as live or working unless this phase fetched it and
  saw the status. A build log saying "Ready" is not proof.
- Never report PASS with a failed gate. A failed gate is FAIL with the
  evidence, even if everything else passed.
- Budget: max 3 fetch attempts per route. If a route does not respond,
  report it as unreachable — do not keep polling.
