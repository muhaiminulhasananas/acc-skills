---
name: react-best-practices-client
description: Phase 4 of react-best-practices — client-side data fetching: SWR request deduplication, deduplicated global event listeners, passive scroll listeners, and versioned minimal localStorage. Use on client components that fetch, listen, or persist anything in the browser.
---

# Client (React Best Practices, Phase 4)

Client fetching is where duplicate network requests and janky scrolling hide. Check client components in the file list for the four checks below.

## Checks

### 1. `client-swr-dedup` — P1

- **Check:** the same endpoint fetched from two or more components (or twice in one component) with plain `fetch`/`useEffect`, so the same request flies twice.
- **Fix:** SWR (or React Query) with a shared key — automatic deduplication, caching, and revalidation.
```tsx
import useSWR from 'swr'
const { data } = useSWR('/api/user', fetcher)
```
- **Gate:** if SWR is not installed, say so in the finding and offer the no-dependency alternative (a module-level in-flight promise map) — don't assume the library is there.

### 2. `client-event-listeners` — P2

- **Check:** the same global listener (`window.addEventListener('resize' | 'scroll' | 'keydown', ...)`) registered by more than one component, or registered in an effect without cleanup.
- **Fix:** one shared listener (a tiny shared hook or a module-level registry) plus a cleanup function in every effect that registers one.
```tsx
useEffect(() => {
  const handler = () => { /* ... */ }
  window.addEventListener('resize', handler)
  return () => window.removeEventListener('resize', handler)
}, [])
```

### 3. `client-passive-event-listeners` — P2

- **Check:** a `scroll` or `touch` listener added without `{ passive: true }`, so the browser must wait on the handler before scrolling.
- **Fix:** add `{ passive: true }` wherever the handler never calls `preventDefault()`. If it does call `preventDefault()`, say so and leave it alone.

### 4. `client-localstorage-schema` — P2

- **Check:** `localStorage` writes with no version prefix, storing whole objects (including tokens, PII, or internal flags), or with no try/catch.
- **Fix:** version the key, store only the fields needed, wrap in try/catch (it throws in private browsing and on quota).
```tsx
const VERSION = 'v2'
function saveConfig(config: { theme: string; language: string }) {
  try {
    localStorage.setItem(`userConfig:${VERSION}`, JSON.stringify(config))
  } catch { /* private mode / quota / disabled */ }
}
```
- **Never store tokens, passwords, or PII in localStorage** — if you find any, flag it as a security finding, not a performance one.

## Version gates

- None version-gated. SWR is a dependency question, not a version question — handled in rule 1.

## Return contract

Return a findings list. Each finding: `file:line`, rule id, severity (P1/P2), one line on what's wrong, incorrect → correct code. Tokens or PII in localStorage are security findings — label them as such. If a file has no client issue, say so in one line.
