---
name: design
description: "Phase 2 of vercel-composition-patterns: design the target composition from the audit — route tree, layouts, compound components, provider interfaces, explicit variants — and return the plan for approval before any code changes. Changes nothing."
---

# Design (Vercel Composition Patterns, Phase 2)

Your job: turn the audit into a concrete target tree the implement phase can
build without guessing. You change no code. The plan is the deliverable.

## What you receive

The audit return (route tree, server/client map, violation list, stack
facts) and the user's goal for the page or feature.

## Steps

### 1. Place every piece in the right App Router slot

Draw the target tree and justify each placement:

- Persistent chrome (nav, sidebar, area switcher) → `layout.tsx`. State
  the segment it lives at and why it must not remount.
- Per-navigation reset (a form that must clear, a wizard step) →
  `template.tsx` — only when remounting is the point; never by default.
- Slow sections → wrap in `<Suspense>` with a `loading.tsx` at the nearest
  segment, so one slow server component cannot block the page.
- Independent sections on one page (e.g. shop list + map) → parallel routes
  (`@list`, `@map`) when they load independently; a single server component
  with two `<Suspense>` children when they share data.
- Overlays (quick-view modal, forward dialog) → intercepting routes, so the
  underlying page stays mounted behind them.
- Guards (auth, role, area availability) → `middleware.ts` for the redirect
  decision only; the data the guard needs stays in the server component.

If the audit found a Pages Router mix, the plan says which router wins and
what moves — never plan to keep both.

### 2. Design the compound components

For each component the audit flagged (rules 1, 2, 6, 7), design its
replacement:

- The compound shape: `X.Provider`, `X.Frame`, and the named pieces
  (`X.Header`, `X.Input`, `X.Footer`, …). Each piece does one thing.
- Explicit variants instead of booleans: name them (`ThreadComposer`,
  `EditComposer`, `QuickShops`, `ExpressShops`), and list what each variant
  composes and which provider it uses. No variant may take a boolean that
  selects another variant.
- `children` for structure; render props only where the parent must pass
  data back (e.g. `renderItem={({ item }) => …}`).

### 3. Define the provider interfaces

For each provider, write the exact TypeScript interface — the contract the
implement phase must not invent:

```tsx
interface XState { /* the fields, with types */ }
interface XActions { /* update: (updater) => void; submit: () => void; … */ }
interface XMeta { /* refs and other non-state handles */ }
interface XContextValue { state: XState; actions: XActions; meta: XMeta }
```

- State lives in the provider, never trapped in a leaf. Any sibling outside
  the visual component that needs state or actions must be inside the
  provider — name those siblings in the plan.
- Different providers may implement the same interface (local `useState`
  for an ephemeral form, a synced store for a channel) — the UI must not
  know which one it got. Say which implementations exist.
- Supabase data enters through a server component that passes serialisable
  props into the provider; the provider never imports a service-role client.

### 4. Place the server/client boundary

For every new or moved component, state `server` or `client` and why:

- Server: fetches, reads params, renders static structure.
- Client (leaf only): event handlers, local interactive state, browser APIs.
- `'use client'` goes on the smallest leaf that needs it, never on a page
  or layout. If a client leaf needs server data, it receives it as props —
  never by importing server code.

### 5. Size the work

List the files to create, edit, and delete, in implementation order, with
the rule each change satisfies. Flag anything the plan cannot decide
(missing requirement, a cache question for
`next-cache-components-optimizer`, a deploy question for
`deploy-to-vercel`) as an open question — never decide it silently.

## Return schema

```text
Design result
- Target tree: <app/ segments with layout/template/loading/error placement>
- Compound components: <name, pieces, variants, provider interface (full TS)>
- Server/client boundary: <per component: server | client + reason>
- Files: create <n>, edit <n>, delete <n> — <ordered list with the rule each serves>
- Open questions: <anything undecided, with who/what decides it>
- Approval: <"ready to implement" or "blocked on <question>">
```

## Rules

- No code is written in this phase. Code snippets are interface sketches
  only; the implement phase writes the real files.
- Every design decision cites the audit violation or user goal it answers.
  A decision with no cited reason is a preference — label it as one.
- If an open question blocks the whole design, return blocked with the
  question — do not design around it by guessing.
