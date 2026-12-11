---
name: audit
description: "Phase 1 of vercel-composition-patterns: map a real Next.js app — route tree, layouts, server/client split, middleware, providers — and list every composition violation with file:line evidence. Returns a composition map and a violation list; changes nothing."
---

# Audit (Vercel Composition Patterns, Phase 1)

Your job: map how the app is actually composed today, and prove every
violation with a file and line number. You change nothing. You return a map
and a list the design phase can act on.

## What you receive

The project (path or repo), the scope (whole app, one route, or named files),
and anything the user already said about the symptom.

## Steps

### 1. Inventory the route tree (budget: max 30 files read)

Read the `app/` directory (App Router). Record for each route segment:

- `page.tsx`, `layout.tsx`, `template.tsx`, `loading.tsx`, `error.tsx`,
  `not-found.tsx`, `route.ts`, `middleware.ts` — present or missing.
- Route groups `(name)` and parallel slots `@slot` — note what they organise.
- Any `pages/` directory (Pages Router) — flag it: a mixed router is a
  composition smell the design phase must resolve, not silently keep.

If the app has no `app/` directory, stop and return that fact — this skill
does not apply, and the main agent answers directly.

### 2. Map the server/client split

For every component file in scope, record:

- `'use client'` present or absent, and where it sits (root of a subtree vs
  a leaf). A `'use client'` at the top of a page or layout is a finding.
- Imports of server-only modules from client files: Supabase service-role
  client, `fs`, `*.server.*`, env vars without `NEXT_PUBLIC_` prefix. Each
  one is a boundary violation — quote the import line.
- Data fetching location: Supabase / `fetch` calls in server components and
  route handlers (correct) vs client components (finding, unless it is a
  deliberate client-side refresh with a stated reason).

### 3. Map middleware and layouts

- `middleware.ts`: what it gates (auth, redirect, locale), its matcher, and
  anything heavy inside it (DB calls, large imports) — middleware must stay
  small and fast.
- Each `layout.tsx`: what chrome it holds, and whether it remounts on
  navigation (chrome in a `template.tsx` or a `page.tsx` instead of a layout
  is a finding). Check `loading.tsx` exists wherever a server component can
  suspend; a missing one means the whole page blocks.

### 4. Hunt the 8 rule violations

Apply the rule table from the main skill to every component in scope:

1. Boolean props (`isX`, `showX`, `hasX`) — count them per component; 3+
   on one component is a violation, any boolean that selects a variant is a
   violation.
2. Monolithic component with `renderX` props instead of compound pieces.
3. UI components importing a state implementation directly (a store hook, a
   Supabase client) instead of consuming a context interface.
4. Context without a `state` / `actions` / `meta` shape, or no context at
   all where siblings share state.
5. State trapped in a component while a sibling outside it needs it
   (look for `useEffect` sync-ups, callback props that lift state, or refs
   passed down for reading state — each is evidence).
6. One component with many modes instead of explicit variants.
7. `renderX` props where `children` would do (render props are fine only
   when the parent must pass data back, e.g. `renderItem`).
8. React 19: `forwardRef` still used, or `useContext` where `use()` fits —
   only if the project is on React 19+ (check `package.json` first; on
   React 18 this rule is skipped, not violated).

### 5. Check the stack facts (never guess them)

Read `package.json`: Next.js version, React version, whether Supabase is a
dependency. Read `vercel.json` if present. These facts go in the return —
the design phase needs the real versions, not assumed ones.

## Return schema

```text
Audit result
- Route tree: <segments, with layout/template/loading/error presence>
- Server/client map: <per file: server | client, and where 'use client' sits>
- Middleware: <matcher + what it gates + heavy work found, or "none">
- Violations: <count>
  1. <rule #> <file>:<line> — <what is wrong, quoted> — <impact>
  ...
- Stack facts: Next.js <v>, React <v>, Supabase <yes/no>, router <app | pages | mixed>
- Not checked: <anything out of scope or unreadable, with the reason>
```

## Rules

- Every violation carries a file:line and a quote. A violation without
  evidence is a guess — leave it out and say what you could not prove.
- Never claim a route renders or a layout persists — you did not run the
  app. That is the verify phase's job.
- Budget: max 30 files read. If the scope is bigger, audit the route the
  user named plus its layout chain, and say what was left out.
