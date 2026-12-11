---
name: frontend-patterns
description: Frontend engineering patterns for React and Next.js — component composition, custom hooks, state management choices, render performance (memoisation, code splitting, virtualisation), forms, error boundaries, animation, and accessibility basics. Use when building or reviewing React/Next.js components, hooks, state architecture, or investigating slow renders.
---

# Frontend Patterns (React / Next.js)

Patterns are answers to recurring pressures: reuse without rigidity, state
without spaghetti, speed without premature optimisation. Apply them when
the pressure exists; a pattern applied without its problem is just ceremony.

## Composition over configuration

Build components that compose (`<Card><Card.Header/>…`) rather than
mega-components with thirty props. Compound components share implicit state
via context for tightly-coupled families (tabs, accordions, menus). Render
props / children-as-function still fit when the consumer must control
rendering of supplied state. Prefer many small components with clear props
to one configurable monolith; lift state only as high as it is shared.

## Custom hooks extract behaviour

A hook is justified when logic is reused or a component's body mixes
concerns: data fetching with cancellation, debounced values, media queries,
form state, subscriptions with cleanup. Hooks own their effects and cleanup;
components own rendering. Name hooks by behaviour (`useDebouncedValue`),
return stable references where consumers memoise on them, and never call
hooks conditionally.

## State: choose the smallest tool that fits

- **Local state** for component-scoped UI. Most state is this.
- **Lifted state / context + reducer** for a subtree sharing structured
  state with defined transitions. Split contexts by change frequency so a
  ticking value doesn't rerender the whole tree.
- **Server state** (fetching, caching, invalidation) belongs in a data
  library (React Query/SWR or framework equivalent), not hand-rolled
  `useEffect` + `useState` with its race conditions.
- **URL state** for shareable view state: filters, pagination, selected tab.
- **Global store** (Zustand/Redux/etc.) only for genuinely app-wide client
  state. If everything is global, nothing is owned.

Derive during render instead of syncing state with effects; an effect that
sets state from props is usually a bug wearing a pattern's clothes.

## Performance, measured first

Profile before optimising: React DevTools Profiler, bundle analysis, web
vitals. Then, in order of usual payoff: code-split routes and heavy widgets
(`lazy`/dynamic import), virtualise long lists, memoise expensive subtrees
(`memo`, `useMemo`, `useCallback`) where props are actually stable, move
state down so updates rerender less, and keep images/fonts from blocking
render. Memoisation with unstable props is overhead, not optimisation.
In Next.js, prefer server components for data-heavy static parts and push
client components to the interactive leaves; watch bundle size per route.

## Forms

Controlled inputs with schema validation (e.g. Zod) shared between client
and server where possible. Validate on blur/submit, not every keystroke;
show errors next to fields, associated for assistive tech; disable submit
only with a reason the user can discover; preserve input on failure.
Optimistic updates need a rollback path, not hope.

## Errors and loading

Error boundaries around independently-failing regions with retry actions;
suspense/loading states that keep layout stable (skeletons matching final
dimensions). Data hooks expose loading/error/data distinctly — a spinner
forever and an empty screen are both failures of communication.

## Animation and accessibility

Animate transform/opacity, respect `prefers-reduced-motion`, and keep
animation from delaying interaction. Interactive elements are native
buttons/links where possible, focus is visible and managed in overlays,
and keyboard operation is tested, not assumed. (Deep accessibility work has
its own skill; these are the defaults every component owes.)

## Example

A filterable table: filters in URL state, data via query library keyed by
filters, rows virtualised past ~100 items, row component memoised with
stable callbacks, empty/error/loading states distinct, filter changes
debounced. Each pattern answers a named pressure; none is decorative.

## Pitfalls

- Context as a global dumping ground; every update rerenders everything.
- `useEffect` data fetching with no cancellation or cache.
- Premature memoisation obscuring the real render cause.
- Client components at the root of a Next.js tree, shipping the whole app
  to the browser.

## Verification gate

Profiler or vitals evidence for performance claims; keyboard pass on new
interactive components; loading/error/empty states rendered in tests or
storybook; bundle impact noted for new dependencies.
