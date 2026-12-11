---
name: react-best-practices-rerender
description: Phase 5 of react-best-practices — stop unnecessary re-renders: memo, derived state, effect dependencies, lazy state init, transitions, deferred values, and refs for transient values. Use on any component that re-renders often or feels laggy on input. Skipped in full when React Compiler is on.
---

# Re-render (React Best Practices, Phase 5)

A re-render is wasted work when nothing the user sees changed. Check components in the file list for the fifteen checks below. Read them as one pass over each component: state, effects, memos, then event handlers.

## Checks

### 1. `rerender-defer-reads` — P2

- **Check:** a component subscribing to state (or a store selector) that it only reads inside a callback, so every state change re-renders it for nothing.
- **Fix:** read the value inside the callback (via a ref or a getter) instead of subscribing the component.

### 2. `rerender-memo` — P2

- **Check:** an expensive computation or a large subtree re-rendered on every parent render with the same props.
- **Fix:** extract it into its own component wrapped in `memo()`, or memoize the computation (rule 10 covers the computation split).
- **Do not flag** cheap components or components whose props change every render anyway — memo then costs more than it saves.

### 3. `rerender-memo-with-default-value` — P2

- **Check:** a non-primitive default prop created inline (`items = []`, `config = {}`), which is a new reference every render and defeats `memo`.
- **Fix:** hoist the default to module level and use it as the default value.

### 4. `rerender-dependencies` — P1

- **Check:** objects or arrays in a `useEffect`/`useMemo` dependency array that are recreated every render, so the effect re-runs every render.
- **Fix:** use primitive dependencies (ids, strings, numbers) or stabilize the reference with `useMemo`.

### 5. `rerender-derived-state` — P2

- **Check:** a component subscribing to a raw value and deriving a boolean (or other value) on every render when it could subscribe to the derived value.
- **Fix:** subscribe to the derived boolean — the component then re-renders only when the boolean flips.

### 6. `rerender-derived-state-no-effect` — P1

- **Check:** state that mirrors props or other state, synced with a `useEffect` (`useEffect(() => setFullName(first + last), [first, last])`).
- **Fix:** derive it during render; never store a computable value in state.
```tsx
// Before: useState + useEffect syncing fullName
// After:
const fullName = firstName + ' ' + lastName
```
- **Exception:** when the derived value must reset on a prop change and keep local edits, use a `key` prop to reset the component instead.

### 7. `rerender-functional-setstate` — P2

- **Check:** `setState(value)` inside a callback that closes over stale state, forcing the callback's dependencies to include the state and re-create the callback every render.
- **Fix:** functional updates — `setCount(c => c + 1)` — so the callback needs no state dependency.

### 8. `rerender-lazy-state-init` — P2

- **Check:** an expensive value computed on every render and passed to `useState` (`useState(expensiveComputation())`).
- **Fix:** pass a function — `useState(() => expensiveComputation())` — so it runs once.

### 9. `rerender-simple-expression-in-memo` — P2

- **Check:** `useMemo` wrapping a simple primitive expression (`useMemo(() => a + b, [a, b])`).
- **Fix:** drop the `useMemo` — the memo overhead exceeds the computation.

### 10. `rerender-split-combined-hooks` — P2

- **Check:** one `useMemo`/`useEffect` doing two independent tasks with different dependencies, so a change to one recomputes both.
- **Fix:** split into two hooks, each with its own dependencies.

### 11. `rerender-move-effect-to-event` — P1

- **Check:** logic in a `useEffect` that really belongs to a user interaction (a click, a submit) — the effect runs on render instead of on the event.
- **Fix:** move the logic into the event handler. Effects are for synchronizing with external systems, not for responding to clicks.

### 12. `rerender-transitions` — P1

- **Check:** a state update that triggers an expensive re-render (a filter, a large list) made synchronously on every keystroke or click, blocking the input.
- **Fix:** `startTransition` for the non-urgent update so the input stays responsive.
```tsx
const [isPending, startTransition] = useTransition()
startTransition(() => setQuery(value))
```

### 13. `rerender-use-deferred-value` — P1

- **Check:** an expensive render driven directly by a fast-changing value (search input re-rendering a big list on every keystroke).
- **Fix:** `useDeferredValue` for the value the expensive render depends on, so React renders the urgent part first and defers the rest.

### 14. `rerender-use-ref-transient-values` — P2

- **Check:** high-frequency transient values (scroll position, pointer position, animation progress) stored in state, re-rendering on every frame.
- **Fix:** store them in a `ref` and update the DOM directly — no re-render for values the user never sees as React state.

### 15. `rerender-no-inline-components` — P1

- **Check:** a component defined inside another component's render (`function List() { function Item() {...} return <Item/> }`), which remounts on every render and loses state.
- **Fix:** move the component definition to module level.

## Version gates

- **React Compiler gate:** if the triage says `reactCompiler: true`, the compiler memoizes automatically. Skip rules 2, 3, 4, 5, 6, 9, and 10, and return one line saying they were skipped because the compiler handles them. Rules 1, 7, 8, 11–15 still apply.
- `useTransition` and `useDeferredValue` need React 18+. On React 17 or older, skip rules 12–13 and say so.

## Return contract

Return a findings list. Each finding: `file:line`, rule id, severity (P1/P2), one line on what's wrong, incorrect → correct code. Do not flag memo for cheap components — a memo that saves nothing is a finding in the other direction (rule 9), not a missing optimization. If a file has no re-render issue, say so in one line.
