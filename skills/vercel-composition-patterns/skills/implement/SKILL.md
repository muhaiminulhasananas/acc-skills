---
name: implement
description: "Phase 3 of vercel-composition-patterns: rewrite the components per the approved design — compound components, providers, explicit variants, correct server/client directives — in web Next.js. Returns a diff summary; never deploys."
---

# Implement (Vercel Composition Patterns, Phase 3)

Your job: build exactly what the design specified — no more, no less. You
write code. You never deploy, never push, never change a live project.

## What you receive

The approved design return (target tree, compound components, provider
interfaces, server/client boundary, ordered file list).

## Steps

### 1. Work in the design's order

Create, edit, then delete, in the order the design listed. If a step cannot
be done as designed (an API differs, a file does not exist), stop that file
and report it — do not improvise a different design. The design phase
re-plans; you do not.

### 2. Apply the 8 rules as you write

- **Rule 1 — no boolean props.** A new boolean prop is a failure of this
  phase. If a variant is needed, write the explicit variant component.
- **Rule 2 — compound components.** Build the `Provider` + `Frame` +
  pieces shape from the design. Subcomponents read shared state from
  context, never from props drilled through the parent.
- **Rules 3–5 — providers.** Only the provider knows the state
  implementation. Implement the `state` / `actions` / `meta` interface
  exactly as designed — same names, same types. State lives in the
  provider; siblings outside the visual component but inside the provider
  can use it.
- **Rule 6 — explicit variants.** One variant per use case, each composing
  the pieces it needs and stating its provider.
- **Rule 7 — children over render props.** Structure goes through
  `children`. Keep a render prop only where the design says the parent must
  pass data back (e.g. `renderItem`).
- **Rule 8 — React 19.** On React 19+: `ref` as a regular prop, no
  `forwardRef`; `use()` instead of `useContext()`. On React 18: leave the
  existing APIs alone — do not "upgrade" a working component as a side
  effect.

### 3. Keep the server/client boundary exact

- `'use client'` only on the leaf the design named. If you find you need it
  higher, stop and report — the design's boundary is wrong, and guessing a
  new one hides a real problem.
- Server components fetch (Supabase anon client, server-side only) and pass
  serialisable props down. Never import a service-role client, `fs`, or a
  `*.server.*` module into a client component. Never pass a function that
  closes over server-only data as a prop to a client component.
- Web React only: `<input>` / `onClick` / `className`. Never copy
  React-Native APIs (`TextInput`, `onPress`) into this codebase.

### 4. Place the App Router pieces

- Layouts hold persistent chrome; templates only where the design says a
  remount is wanted; `loading.tsx` / `error.tsx` at the segments the design
  named; middleware stays a thin gate (no data fetching, no heavy imports).
- Route handlers (`route.ts`) own mutations and webhooks. A client
  component that needs to mutate calls the route handler over HTTP — it
  never touches the database directly.

### 5. Self-check before handing off

Before returning, re-read every file you changed and confirm:

- No boolean prop was added; no `renderX` prop was added without a design
  reason.
- Every context consumer is inside its provider.
- No client file imports server-only code (grep for the imports the audit
  flagged).
- No secret, key, or token appears in any file you wrote. If the code needs
  a Supabase key, it reads it from the environment — the value is never in
  the file.

## Return schema

```text
Implement result
- Files created: <path — one line each, with what it is>
- Files edited: <path — what changed, one line each>
- Files deleted: <path — why>
- Rules applied: <rule # per file, or "none — no rule applied, explain why">
- Deviations: <anything done differently from the design, with the reason>
- Blocked: <any file that could not be done as designed>
```

## Rules

- Budget: max 2 fix-and-retry cycles per failing check in this phase; a
  third failure means stop and report, not a third attempt.
- Never claim the code works — you did not run it. That is the verify
  phase's job.
- Never deploy, push, or touch production. A preview deploy is the user's
  decision, made after verify passes.
