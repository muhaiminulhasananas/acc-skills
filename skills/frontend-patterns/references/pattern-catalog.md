# Frontend Pattern Catalog — detail expansion

Companion to the main skill. Activate for building React components
(composition, props, rendering), state (useState/useReducer/Zustand/
Context), data fetching (SWR/React Query/server components), performance
(memoisation, virtualisation, code splitting), forms (validation,
controlled inputs, Zod), client routing/navigation, accessible responsive UI.

## 1. Composition over inheritance/configuration

Small composable pieces beat a configurable monolith:

```tsx
interface CardProps { children: React.ReactNode; variant?: "default" | "outlined" }
export function Card({ children, variant = "default" }: CardProps) {
  return <div className={`card card-${variant}`}>{children}</div>;
}
export const CardHeader = ({ children }) => <div className="card-header">{children}</div>;
export const CardBody = ({ children }) => <div className="card-body">{children}</div>;
// <Card><CardHeader>Title</CardHeader><CardBody>Content</CardBody></Card>
```

Signal to split: props that only matter together, boolean-prop explosions
(`isX`, `showY`, `hideZ`), or consumers fighting the API with overrides.
Signal not to: one consumer, no variation — inline it.

## 2. Compound components

Tightly-coupled families (tabs, accordion, menu) share implicit state via
context so markup stays declarative:

```tsx
const TabsContext = createContext<{ activeTab: string; setActiveTab: (t: string) => void } | undefined>(undefined);
export function Tabs({ children, defaultTab }) {
  const [activeTab, setActiveTab] = useState(defaultTab);
  return <TabsContext.Provider value={{ activeTab, setActiveTab }}>{children}</TabsContext.Provider>;
}
export function Tab({ id, children }) {
  const ctx = useContext(TabsContext);
  if (!ctx) throw new Error("Tab must be used within Tabs");  // fail loud, early
  return <button className={ctx.activeTab === id ? "active" : ""}
                 onClick={() => ctx.setActiveTab(id)}>{children}</button>;
}
```

The throw-on-missing-provider guard is part of the pattern: misuse becomes a
clear error, not silent breakage. Add keyboard/ARIA semantics (tablist,
aria-selected, arrow keys) when building real tabs — the shape above is the
state skeleton, not the finished widget.

## 3. Render props (children as function)

When the consumer must control rendering of supplied state:

```tsx
interface DataLoaderProps<T> {
  url: string;
  children: (data: T | null, loading: boolean, error: Error | null) => React.ReactNode;
}
```

The loader owns fetch state; the child function renders spinner/error/list.
Modern default is a hook returning the same triple — render props remain
right when rendering must be inverted (virtualised rows, headless
primitives) or when distributing through JSX composition. Either way:
cancellation on unmount/url change and distinct loading/error/data are
mandatory; a hand-rolled loader without abort is a race condition.

## 4. Custom hooks

State hook with stable callback:

```tsx
export function useToggle(initial = false): [boolean, () => void] {
  const [value, setValue] = useState(initial);
  const toggle = useCallback(() => setValue(v => !v), []);
  return [value, toggle];
}
```

Async hook pitfalls, learned the hard way: keep the latest fetcher/options
in refs updated by an effect, so `refetch` stays referentially stable even
when callers pass inline functions/object literals; otherwise every render
creates a new `refetch`, the fetch effect re-runs after each state update,
and you have an infinite fetch loop. Shape: `{ data, error, loading,
refetch }`, `enabled` option to defer, effect keyed by `[key, enabled,
refetch]`, callbacks read from the options ref. In production prefer a data
library (React Query/SWR) that already solves caching, dedupe, retries, and
invalidation — hand-roll only to learn or for truly local async.
Debounce hook: state + effect with `setTimeout`, cleanup clears the timer,
deps `[value, delay]`; typical use debounces a search query by ~500 ms
before firing the search effect. Name hooks by behaviour, return stable
references where consumers memoise, never call hooks conditionally, and let
hooks own their subscriptions/cleanup.

## 5. State management choices

Context + reducer for a subtree with structured state and defined
transitions:

```tsx
type Action =
  | { type: "SET_MARKETS"; payload: Market[] }
  | { type: "SELECT_MARKET"; payload: Market }
  | { type: "SET_LOADING"; payload: boolean };
```

Reducer is a pure switch returning new state; provider holds
`useReducer(reducer, initial)`; a `useMarkets()` accessor throws when used
outside the provider. Split contexts by change frequency so a ticking value
does not rerender the tree; memoise the provider value. Decision ladder:
local `useState` → lifted state → context+reducer for a subtree → URL state
for shareable view state (filters, pagination, tab) → server-state library
for remote data → global store (Zustand/Redux) only for genuinely app-wide
client state. Derive during render; an effect syncing state from props is
usually a bug. Never copy server data into a client store.

## 6. Performance

Measure first (React DevTools Profiler, bundle analysis, web vitals), then:
- `useMemo` for genuinely expensive computation; copy before sorting —
  `[...markets].sort(...)` — because `Array.prototype.sort` mutates in place
  and mutating props/state corrupts memo comparisons.
- `useCallback` for functions passed to memoised children; pointless without
  a memoised consumer or effect dependency.
- `React.memo` for pure components with stable props (list rows); memo with
  unstable object/array props is overhead, not optimisation.
- Code splitting: `lazy(() => import("./HeavyChart"))` inside `Suspense`
  with a skeleton fallback matching final dimensions; decorative heavy
  pieces (3D background) get `fallback={null}` so they never block content.
  Split routes first, heavy widgets second.
- Virtualisation for long lists (`@tanstack/react-virtual` shape):
  scroll container ref, `useVirtualizer({ count, getScrollElement,
  estimateSize: () => 100, overscan: 5 })`, inner spacer of
  `getTotalSize()` height, rows absolutely positioned with
  `transform: translateY(start)`. Stable keys from item ids, not indices
  when items reorder.
- Move state down so updates rerender less; in Next.js prefer server
  components for data-heavy static parts, client components at interactive
  leaves, and watch per-route bundle size.

## 7. Forms

Controlled inputs with typed form + error state; validate into an errors
object (required, length caps like name ≤ 200 chars, required date), block
submit when invalid, `preventDefault`, async submit with success/error
handling. Prefer schema validation (Zod) shared client/server where
possible. Validate on blur/submit rather than every keystroke; errors beside
fields and programmatically associated; preserve input on failure; disable
submit only with a discoverable reason; optimistic updates need rollback.
Worked shape: `formData`/`errors` state, `validate()` returning boolean and
setting errors, field updates via functional setState spread, error text
rendered conditionally under the input.

## 8. Error boundaries

Class component (still required): `getDerivedStateFromError` sets
`{ hasError, error }`, `componentDidCatch` logs/reports with component
stack, fallback UI shows a message and a "Try again" reset
(`setState({ hasError: false })`). Place boundaries around
independently-failing regions, not only at the app root — one broken widget
should not blank the page. Pair with distinct loading/empty/error states in
data components; suspense fallbacks keep layout stable.

## 9. Animation

Framer Motion shape: `AnimatePresence` around keyed list items with
`initial={{ opacity: 0, y: 20 }}`, `animate={{ opacity: 1, y: 0 }}`,
`exit={{ opacity: 0, y: -20 }}`, `transition={{ duration: 0.3 }}`; modals
animate overlay opacity and content opacity/scale/y together. Animate
transform/opacity only, respect `prefers-reduced-motion`, and never let
animation delay interaction or shift layout.

## 10. Accessibility patterns

Keyboard navigation (dropdown/combobox): track `isOpen` + `activeIndex`;
ArrowDown/ArrowUp clamp the index (`Math.min(i + 1, options.length - 1)` /
`Math.max(i - 1, 0)`), Enter selects and closes, Escape closes;
`preventDefault` on handled keys; container carries `role="combobox"`,
`aria-expanded`, `aria-haspopup="listbox"`. Prefer native elements and
established headless primitives over hand-rolled ARIA when available.
Focus management (modal): save `document.activeElement` on open, focus the
dialog (`role="dialog"`, `aria-modal="true"`, `tabIndex={-1}`), Escape
closes, restore focus to the opener on close; trap Tab within the dialog
while open. Visible focus, labelled controls, and a keyboard pass on every
new interactive component are defaults, not enhancements.

## 11. Routing and data (Next.js notes)

Client routing state that users share or bookmark belongs in the URL;
navigation preserves scroll/focus sensibly; data fetching in server
components where possible, client queries keyed by every input where not.
Loading UI per route segment, error UI with retry, and not-found states are
part of the route design, not afterthoughts.

## 12. Verification gate

- [ ] Composition/compound/render-prop choice matches the pressure; provider
      guards throw on misuse.
- [ ] Hooks own cleanup; async hooks cannot loop on inline callbacks;
      cancellation present.
- [ ] State in the smallest home; server data not duplicated; derived values
      computed in render.
- [ ] Performance claims backed by profiler/vitals/bundle evidence; memo
      only with stable props; lists virtualised past ~100 rows; routes split.
- [ ] Forms validated with associated errors, input preserved on failure.
- [ ] Error boundaries scoped with retry; loading/empty/error distinct.
- [ ] Animation transform/opacity, reduced-motion respected.
- [ ] Keyboard pass + focus management on overlays/menus; axe clean.
