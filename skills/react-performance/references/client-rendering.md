# Client fetching, re-render, and rendering detail

## Client fetching
```tsx
// Shared, deduped, cached server state
const { data: user } = useSWR(`/api/users/${id}`, fetcher)
// or TanStack Query: useQuery({ queryKey: ["user", id], queryFn })

// One global listener, many subscribers
useEffect(() => {
  const onResize = () => store.setWidth(window.innerWidth)
  window.addEventListener("resize", onResize, { passive: true })
  return () => window.removeEventListener("resize", onResize)
}, [])

// Versioned, minimal localStorage
const KEY = "prefs:v2"
function loadPrefs() {
  try {
    const raw = localStorage.getItem(KEY)
    return raw ? JSON.parse(raw) : DEFAULTS
  } catch { return DEFAULTS }
}
```

## Re-render patterns
```tsx
const EMPTY: Item[] = []                       // hoisted default identity

function Search({ items = EMPTY }) {
  const [query, setQuery] = useState("")
  const deferred = useDeferredValue(query)     // expensive list lags input
  const visible = useMemo(
    () => items.filter(i => i.name.includes(deferred)), [items, deferred])
  return <List items={visible} />
}

// Derived during render, not via effect
const fullName = `${first} ${last}`            // not useState + useEffect

// Functional update: stable callback, no stale closure
const increment = useCallback(() => setCount(c => c + 1), [])

// Lazy initialiser for expensive state
const [index] = useState(() => buildIndex(records))

// Transition for non-urgent update
const [isPending, startTransition] = useTransition()
onSelect = (tab) => startTransition(() => setTab(tab))

// Transient frequent value in a ref, not state
const lastKeyRef = useRef<string | null>(null)
```
Subscribe to derived booleans: a header needing `scrolled > 10` should
re-render on the boolean flip, not every scroll pixel — selector stores
(Zustand/TanStack) or a ref+state threshold pattern. Split hooks so a
fast-changing dependency does not re-run slow effects sharing the hook.

## Rendering patterns
```tsx
// Long list: skip offscreen rendering
<li style={{ contentVisibility: "auto", containIntrinsicSize: "0 72px" }}>

// Ternary, not && (count=0 would render "0")
{count > 0 ? <Badge>{count}</Badge> : null}

// Activity keeps hidden tab state mounted (React 19)
<Activity mode={tab === "a" ? "visible" : "hidden"}><PanelA /></Activity>

// Resource hints
import { preconnect, preload } from "react-dom"
preconnect("https://api.example.com")
preload("/fonts/inter.woff2", { as: "font", type: "font/woff2" })
```
Hydration theme script: a tiny inline script before the app bundle sets
`document.documentElement.dataset.theme` from localStorage/media query;
the matching `suppressHydrationWarning` goes on `<html>` only. Animate
transform/opacity on wrappers; width/height/top animations force layout.

## Advanced patterns
```tsx
// useLatest: stable callback reading fresh value
function useLatest<T>(value: T) {
  const ref = useRef(value)
  ref.current = value
  return ref
}

// Init once per app load, module scope guard
let telemetryStarted = false
export function initTelemetry() {
  if (telemetryStarted) return
  telemetryStarted = true
  startTelemetry()
}
```
`useEffectEvent`: define the event handler with it, call from effects,
and do not list it in deps — it always sees latest props/state by design.

## Measurement checklist
- [ ] Lighthouse/Web Vitals before and after (LCP, INP, CLS, TBT)
- [ ] React Profiler: render count and duration of the hot subtree
- [ ] Bundle: first-load JS per route, largest new chunks explained
- [ ] Network waterfall: sequential requests identified and parallelised
- [ ] Interaction trace for INP: long tasks attributed to handlers/renders
