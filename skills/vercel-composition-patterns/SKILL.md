---
name: vercel-composition-patterns
description: "Use when building, refactoring, or reviewing how a Vercel/Next.js App Router app is composed: pages, layouts, middleware, server and client components, compound components, and providers. Triggers on boolean-prop bloat, prop drilling, a component that does too much, server/client boundary mistakes, or a layout that re-renders when it should persist. Do NOT use for deploying (use deploy-to-vercel) or for caching/fetch strategy (use next-cache-components-optimizer)."
---

# Vercel Composition Patterns (Muse)

Compose a Next.js app on Vercel so each piece is explicit, reusable, and in the
right runtime — pages and layouts that persist, server components that fetch,
client components that interact, middleware that guards, and compound
components that replace boolean-prop sprawl. Built from Vercel's own
`vercel-composition-patterns` skill (vaferkhanom/Website-skills, v1.0.0),
rebuilt for Muse: the original is a static list of 8 React rules with
React-Native-flavoured examples and no Next.js App Router, no verification,
and no way to act on a real codebase; this version audits a real app, designs
the composed tree, rewrites it, and proves the result builds and renders.

## When to use

- The user asks to structure, compose, refactor, or review a Next.js app's
  pages, layouts, components, or providers.
- A component has grown boolean props (`isThread`, `isEditing`, `showX`) or
  `renderX` props, or state is trapped inside one component while siblings
  need it.
- Something renders in the wrong place: a layout remounts on navigation, a
  client component imports server-only code (Supabase service key, `fs`),
  data fetching happens in a client component, or middleware runs where a
  layout or server component should decide.
- The user asks for a compound component, a provider, explicit variants, or
  how to split server vs client work.

## When NOT to use

- The user only wants to **deploy** or get a live URL — use
  `deploy-to-vercel`. This skill never deploys; the verify phase hands off to
  it only if the user asks for a preview.
- The user only wants **caching, revalidation, or fetch dedup** strategy —
  that is `next-cache-components-optimizer`'s job (not present in the current
  inventory; if it is added later, it owns `fetch` cache options,
  `revalidatePath`/`revalidateTag`, and partial prerendering decisions).
  This skill decides *where* data is fetched (which server component), not
  *how long it is cached*.
- The app is not Next.js / not on Vercel — the App Router, middleware, and
  edge rules below do not apply; answer directly instead.
- A one-line React question ("what does `use()` do?") — answer directly,
  no phases.

## Boundary, stated once

| Skill | Owns | Does not own |
|---|---|---|
| `vercel-composition-patterns` (this) | How the app is composed: routes, layouts, templates, loading/error boundaries, parallel & intercepting routes, server/client split, middleware placement, compound components, providers | Deploying, domains, env vars, cache lifetimes |
| `deploy-to-vercel` | Deploying, preview/production URLs, rollback, env-var setup | How components are structured |
| `next-cache-components-optimizer` | Cache/fetch strategy (`'use cache'`, revalidation, dedup) | Component structure, routing |

If a task touches both sides, run this skill first (composition decides what
exists), then hand the result to the other skill — never do the other skill's
job inside this one.

## Standing rules

- **Composition over configuration.** Never add a boolean prop to change what
  a component renders; compose a different variant from shared pieces.
- **Server by default.** A component is a Server Component unless it needs
  interactivity, browser APIs, or event handlers. Client components are
  leaves, not roots: push `'use client'` as deep as the tree allows.
- **Never claim what was not run or seen.** A refactor is done only when the
  verify phase ran the build/typecheck and fetched the route. A file listing
  is not proof a route renders.
- **Never put a secret in chat or in a file.** Supabase keys, service-role
  keys, and tokens are set through connectors and never echoed, pasted into
  code examples, or written into skill files. The service-role key never
  reaches a client component — that is a verify-phase failure, not a warning.
- **Approval before outward action.** A preview deploy, a git push, and any
  production change need the user's explicit approval for that run. Refactoring
  local files the user named is covered by the request itself.
- **Budgets are hard stops.** Audit: max 30 files read per run. Implement:
  max 2 fix-and-retry cycles per failing check, then stop and report.
  Verify: max 3 fetch attempts per route. When a budget is spent, stop and
  report — never retry endlessly.
- **Web React, not React Native.** The original's examples use `TextInput`
  and `onPress`; every example in this skill is web Next.js (`<input>`,
  `onClick`, `className`). If a source you read shows native APIs, translate
  them — never copy them into a web app.

## The 8 rules (condensed from the original; full wording lives in the phases)

| # | Rule | Impact |
|---|---|---|
| 1 | Avoid boolean prop proliferation — compose instead of `isX`/`showX` props | CRITICAL |
| 2 | Use compound components with shared context (`Provider` + `Frame` + pieces) | HIGH |
| 3 | Decouple state management from UI — only the provider knows the implementation | MEDIUM |
| 4 | Define a generic context interface: `state`, `actions`, `meta` | HIGH |
| 5 | Lift state into provider components so siblings outside the UI can reach it | HIGH |
| 6 | Create explicit component variants (`ThreadComposer`, not `Composer isThread`) | MEDIUM |
| 7 | Prefer composing `children` over `renderX` props (render props only when the parent must pass data back, e.g. `renderItem`) | MEDIUM |
| 8 | React 19: `ref` is a regular prop (no `forwardRef`); `use()` replaces `useContext()` and may be called conditionally — React 19+ only, skip on React 18 | MEDIUM |

## Next.js composition map (what the original never covered)

- **Route groups** `(group)` organise without changing the URL; **parallel
  routes** (`@slot`) render independent sections side by side; **intercepting
  routes** (`(.)`, `(..)`) overlay a route (e.g. a modal) while keeping the
  underlying page.
- **`layout.tsx` persists across navigation; `template.tsx` remounts.**
  Shared chrome (nav, sidebar) goes in a layout; per-navigation reset
  (a form that must clear) goes in a template. Putting chrome in a page or
  a template is the classic remount bug.
- **`loading.tsx` / `error.tsx` / `not-found.tsx`** are the streaming and
  failure boundaries — a slow server component suspends inside `loading.tsx`
  instead of blocking the whole page.
- **Middleware (`middleware.ts`)** runs on the Edge before the route: auth
  gates, redirects, geo/locale. It is not a data-fetching layer and must stay
  small — no Supabase service-role calls, no heavy work; if a decision needs
  data, do it in the server component or route handler behind the gate.
- **Server vs client:** fetch from Supabase in a Server Component or Route
  Handler with the anon key (or service-role key server-side only); pass
  serialisable data down as props. A client component that imports
  `supabaseAdmin`, `fs`, or a `*.server.*` module is a boundary violation.
- **Route Handlers (`route.ts`)** are the API surface: mutations, webhooks,
  and anything a client component must call over HTTP — never a server action
  smuggled through a client prop chain, and never direct DB access from the
  browser.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task
context (subagents don't inherit context). Phases run in order; each phase's
return is verified before the next starts. A subagent's "success" report is
never evidence on its own — check the files, the build output, and the fetched
route yourself before telling the user it works.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Audit | `skills/audit/SKILL.md` | Maps the real app: route tree, layouts, server/client split, middleware, providers; lists every composition violation with file:line evidence |
| 2. Design | `skills/design/SKILL.md` | Designs the target tree: layouts, compound components, provider interfaces (`state`/`actions`/`meta`), explicit variants — returns the plan before any code changes |
| 3. Implement | `skills/implement/SKILL.md` | Rewrites the components per the design, web React + React 19 rules, correct server/client directives; returns a diff summary |
| 4. Verify | `skills/verify/SKILL.md` | Typecheck + build, fetches the affected routes, checks streaming and the server/client boundary; hands off to `deploy-to-vercel` only if a preview was asked for |

## Effort tiers — scale to the request

| Tier | When | Phases |
|---|---|---|
| quick | One component, one rule (e.g. "remove these boolean props") | Audit (that file only) → Implement → Verify (typecheck only) |
| standard | The default: a feature, a page, or a refactor across several files | All 4 phases |
| full | A new app skeleton or a whole-app restructure (e.g. ShopExample web app) | All 4 phases; design returns the full route tree + provider map before implement starts, and verify fetches every top-level route |

Never run a full tier on a quick request. Never present a quick tier as a
fully checked refactor — say which checks were skipped.

## Return schema (every run ends with this)

```text
Composition result
- Scope: <routes / components touched>
- Violations found: <count, each with file:line + rule #>
- Changes made: <files created / edited, one line each>
- Verification: <typecheck: pass/fail, build: pass/fail, routes fetched: <url> -> <status>>
- Not done / needs a decision: <anything skipped, with the reason>
- Handoff: <deploy-to-vercel / next-cache-components-optimizer, only if the user asked>
```

## Worked example

**ShopExample web app, shop list page.** User: "the shop list page re-renders the
whole layout when I switch areas, and the filter has six boolean props".
Audit maps `app/(shop)/layout.tsx`, `app/(shop)/[area]/page.tsx`, and
`ShopList` with `isQuick`, `isExpress`, `showFashion`, `showMedicine`,
`showGadgets`, `isLoading` — rules 1 and 6 violated, and the area filter
state lives in the page so the layout remounts. Design: keep the area shell
in `(shop)/layout.tsx` (persists across area switches), fetch shops in the
`[area]` server component from Supabase, replace the six booleans with
explicit variants `QuickShops` / `ExpressShops` composed from a `ShopList`
compound component (`ShopList.Provider` with a `state`/`actions`/`meta`
interface, `ShopList.Card`, `ShopList.Filters`), and move the filter state
into the provider so the map preview outside the list can read it. Implement
rewrites the three files, `'use client'` only on the filter leaf. Verify runs
the typecheck and build, fetches `/example-city` and confirms 200 with the
layout shell intact — and does not deploy, because no preview was asked for.
