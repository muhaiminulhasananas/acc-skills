# React patterns — deep reference

Companion to SKILL.md. Covers the full decision surface: purity, hooks,
state location, RSC boundaries, Suspense/errors, forms, fetching,
composition, performance, accessibility, routing scope, and worked examples.

## 1. Purity and where work belongs

Render must be a pure function of props and state: same inputs, same JSX,
no writes to outside variables, no subscriptions, no network, no ref
mutation during render. Anything impure goes in (a) an event handler when a
user action caused it, or (b) an effect when synchronizing with an external
system (DOM API, socket, timer, third-party widget).

Derived values are computed during render, never stored and synced:

```tsx
function Invoice({ lines }: { lines: Line[] }) {
  const subtotal = lines.reduce((s, l) => s + l.qty * l.unitPrice, 0);
  const tax = subtotal * 0.15;
  return <p>{format(subtotal + tax)}</p>;
}
```

Storing `total` in state and updating it in an effect costs an extra render,
can show one stale frame, and creates two sources of truth. The same logic
kills "reset state when prop changes" effects: either derive, or remount by
giving the component a `key` tied to the identity that changed
(`<Editor key={docId} />`), which resets all its state cleanly.

Composition, not inheritance: React has no component inheritance model.
Vary behaviour with `children`, named slot props, or a component passed as a
prop. If you reach for a base class or a giant boolean-prop matrix, split.

## 2. Hooks discipline (checklist)

- Top level only: never conditional, never in loops, never after an early
  return. Order must be identical every render.
- Every subscription/interval/listener created in an effect is torn down in
  its cleanup; cleanup runs before re-running and on unmount.
- New state derived from old state uses the functional updater
  `setCount(c => c + 1)` so batched updates cannot lose increments.
- Default: do not memoize. Add `useMemo`/`useCallback` only when a profiler
  shows the cost, or when identity stability is required by a dependency
  chain (e.g. a memoized child or an effect dep). Memoization itself costs
  comparison + memory + complexity.
- Extract a custom hook when the same hook sequence appears in 2+ components
  or when one component's logic needs a name and its own tests. Extracting
  for a single use just to shrink a file usually hurts readability.
- Dependency arrays list every reactive value read. Lying to the linter
  (`eslint-disable exhaustive-deps`) trades a warning for stale closures.
- Refs are for values that must not trigger renders (timer ids, DOM nodes,
  latest-callback mirrors). Writing a ref during render breaks purity;
  write it in handlers/effects.

Edge case — effect that must run once per mount for analytics: guard with a
ref if StrictMode double-invocation would double-count, and make the
underlying call idempotent server-side anyway; StrictMode double effects in
dev are a feature that exposes missing cleanup.

## 3. State location decision table

| Situation | Home | Why |
|---|---|---|
| One component reads/writes it | `useState` there | smallest blast radius |
| Parent + a few descendants | lift to nearest common ancestor | explicit props, easy trace |
| Distant branches, low-frequency (theme, auth, locale) | Context | avoids prop drilling; re-renders all consumers on change |
| High-frequency shared updates (cursor, playback, form-wide) | external store (Zustand/Jotai/Redux Toolkit) with selectors | subscribe to slices, not whole tree |
| Server-owned data | TanStack Query / SWR / RSC fetch | caching, invalidation, retries are solved problems |
| Shareable / back-button state (filters, tab, page) | URL search params | links reproduce the view |
| Transient per-keystroke input | local state, commit on submit/debounce | avoids lifting churn |

Most pages need neither context nor a global store. Resist abstraction
until duplicated lifting is demonstrably painful. Split contexts by concern
and update frequency: a theme consumer must not re-render because a
notifications array changed. Memoize the context value object, or every
provider render re-renders every consumer regardless.

## 4. Server / client components (RSC)

Server components are the default: async, can read the database/secrets
directly, ship no JS for themselves. Client components opt in with
`"use client"` and are needed only for hooks, browser APIs, and event
handlers. Push the client boundary as low (leaf-ward) as possible: a page
that is 90% static with one interactive button should be a server page
rendering a small client button, not a client page.

Boundary rules:
- Server → client props must be serializable (no functions, class instances,
  Dates become strings) — or pass rendered `children`, which may themselves
  be server components.
- Never import a server component into a client file; compose it in from a
  server parent via `children`/slots instead.
- Client → server calls go through Server Actions, invoked from
  `<form action={fn}>` or imperatively inside a transition.
- Secrets and data access stay server-side; the client receives only fields
  it displays. Treat every client prop as public.

```tsx
// server: fetch + authorize, render shell
export default async function OrderPage({ params }: { params: Promise<{ id: string }> }) {
  const { id } = await params;
  const order = await getOrderForUser(id, await currentUserId());
  if (!order) notFound();
  return <OrderView order={toDto(order)} actions={<CancelButton orderId={id} />} />;
}
"use client";
export function CancelButton({ orderId }: { orderId: string }) {
  const [pending, start] = useTransition();
  return <button disabled={pending} onClick={() => start(() => cancelOrder(orderId))}>
    {pending ? "Cancelling…" : "Cancel order"}</button>;
}
```

## 5. Suspense + error boundaries

Place a `Suspense` boundary close to the data that suspends, not only at the
route root, so the shell and sibling widgets paint while one panel loads.
Fallbacks should be shaped like the content (skeleton with same dimensions)
to avoid layout shift. Pair each suspense region with an error boundary
offering retry; one failing widget must not blank the page.

Boundaries catch errors thrown during render/lifecycle/constructors of
children. They do **not** catch event-handler or async errors — handle those
where they occur (try/catch → toast/inline error, or rethrow into state).
The boundary API is still class-based; `react-error-boundary` gives a
hook-friendly wrapper with `resetKeys` for retry-on-change.

Verification: force each region into loading, error, empty, and populated
states once (story, mock, or dev toggle) and screenshot/inspect each.

## 6. Forms

React 19 form actions for submit-and-validate flows:

```tsx
"use client";
const initial = { error: null as string | null, fieldErrors: {} as Record<string,string> };
export function ProfileForm() {
  const [state, action, pending] = useActionState(updateProfile, initial);
  return (
    <form action={action}>
      <label htmlFor="name">Name</label>
      <input id="name" name="name" required aria-describedby={state.fieldErrors.name ? "name-err" : undefined} />
      {state.fieldErrors.name && <p id="name-err" role="alert">{state.fieldErrors.name}</p>}
      <button disabled={pending}>{pending ? "Saving…" : "Save"}</button>
      {state.error && <p role="alert">{state.error}</p>}
    </form>);
}
```

The server action re-validates everything (schema-parse `FormData`), checks
authorization, and returns field errors rather than throwing for expected
bad input. Preserve user input after a failed submit (uncontrolled inputs
do this naturally; controlled ones must not be cleared on error).

Controlled inputs earn their cost when the value drives other UI, needs
per-keystroke formatting/masking, or live cross-field validation. Multi-step
forms, dynamic field arrays, and complex cross-field rules: use React Hook
Form or TanStack Form instead of hand-rolled state — past trivial complexity
hand-rolling becomes the bug farm. Disable double-submit while pending, but
re-enable on completion/error so the user is never trapped.

Optimistic UI (`useOptimistic`): show the expected result immediately, keyed
by a temporary id, and let the server response reconcile. On failure the
optimistic entry must roll back and surface an error — silent disappearance
reads as data loss. Only optimistic-update operations that almost always
succeed and are easily reversible (like, append message); never payments.

## 7. Data fetching decision matrix

| Need | Tool |
|---|---|
| Per-request data in Next.js App Router | RSC `await fetch()` / direct DB |
| Client cache + mutations + invalidation | TanStack Query |
| Lightweight cache + revalidation | SWR |
| Real-time | SSE / WebSocket / library subscription API |
| One-off fire-and-forget | `fetch()` in the event handler |

Avoid `useEffect` + `fetch` for application data: race conditions (slow
earlier response overwriting newer), no cache, no retry, no Suspense
integration, waterfall-by-default. If you must, use an `AbortController`,
ignore stale responses, and handle loading/error/empty explicitly.

Debounced search pattern: local input state → `useDebounce(value, 300)` →
query keyed by the debounced term, `enabled` only when non-empty. Cleanup
clears the timer; the query layer handles cancellation/dedup.

## 8. Composition recipes

- Slot via `children`: layout shells.
- Named slots: `<Page header={…} sidebar={…}>…</Page>` when regions differ.
- Compound components: family sharing state via context
  (`Tabs` + `Tabs.List/Trigger/Panel`), each part usable only inside parent;
  throw a clear error if context is missing.
- Render prop / function-as-child: when the parent owns logic and the caller
  must render with parameters. A hook returning the same shape is usually
  cleaner now; prefer the hook unless rendering inversion is the point.
- Component-as-prop (`icon={CheckIcon}`) for leaf variation.

Ten optional boolean props = the component wants splitting or slots.

## 9. Performance

`React.memo` helps only when all three hold: re-renders frequently, props
usually identical, render measurably expensive. Otherwise the equality
check is pure overhead — and inline object/function props defeat it anyway.

Avoid cascades: keep state as low as possible (a keystroke in a search box
should not re-render the results tree until committed); split contexts;
use `useSyncExternalStore` for external stores (required for safe concurrent
rendering, prevents tearing). Lists: stable keys from identity (database
id), never array index for reorderable/filterable lists — index keys attach
state (focus, input value) to position instead of item. Virtualize
(`@tanstack/react-virtual`, `react-window`) once visible rows exceed ~50
with non-trivial row cost; below that, plain rendering is simpler and
search-in-page friendly.

Measure before optimizing: React DevTools Profiler "why did this render",
then fix the top cascade. Record before/after commit counts for the main
interaction.

## 10. Accessibility-first composition

Semantic HTML before ARIA (`button`, `a`, `nav`, `main`, headings in order);
a clickable `div` is a bug. Every interactive element keyboard-reachable
with visible focus; labels tied via `htmlFor`/`id` (or `aria-label` for
icon-only controls); focus managed on route change (move to heading/main)
and dialog open/close (trap inside, return to trigger). Run axe in component
tests and do a keyboard-only pass. See the frontend-a11y skill for WCAG
detail. Colour is never the only signal; errors are text, linked with
`aria-describedby`, announced with `role="alert"`.

## 11. Routing scope

These patterns are router-agnostic (React Router, TanStack Router, Next.js
App Router, Remix). Loaders/actions/nested-layout conventions belong to the
router's docs. Out of scope here: Next.js specifics (Route Handlers,
Middleware, Parallel Routes), React Native (different primitives), Remix
loader/action conventions — use those frameworks' guidance layered on top.

## 12. Review checklist

- [ ] No derived state stored/synced in effects; no impure render.
- [ ] Effects only for external systems, with cleanup + honest deps.
- [ ] State at the lowest sufficient level; context split by frequency.
- [ ] Client boundary at leaves; no secrets/non-serializables crossing.
- [ ] Loading/error/empty states deliberate per region.
- [ ] Forms: server validation, field errors, input preserved, no double-submit.
- [ ] Keys are identities; memoization justified by measurement.
- [ ] Keyboard pass + labels + focus management verified.
