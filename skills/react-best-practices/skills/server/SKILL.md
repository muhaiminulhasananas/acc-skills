---
name: react-best-practices-server
description: Phase 3 of react-best-practices — server-side performance for Next.js App Router: auth in server actions, React.cache dedup, LRU cross-request caching, prop serialization, hoisted static I/O, no shared module state, and parallel fetching. Use on server components, route handlers, and server actions. Skipped entirely on non-Next.js projects.
---

# Server (React Best Practices, Phase 3)

Server-side work decides response time before the client ever sees a byte. Check server components, route handlers, and server actions in the file list for the ten checks below.

## Checks

### 1. `server-auth-actions` — P0

- **Check:** a server action that trusts the caller without authenticating, or authenticates only on the client.
- **Fix:** authenticate inside the server action exactly as an API route would — session check first, before any read or write. This is a correctness and security finding, not only a performance one; mark it P0 and say so.

### 2. `server-cache-react` — P1

- **Check:** the same database query, auth check, or heavy computation called more than once in one request without `React.cache()`.
- **Fix:** wrap it in `cache()` from `'react'`.
```tsx
import { cache } from 'react'
export const getCurrentUser = cache(async () => {
  const session = await auth()
  if (!session?.user?.id) return null
  return db.user.findUnique({ where: { id: session.user.id } })
})
```
- **Trap:** `cache()` compares arguments by reference — inline objects as arguments always miss. Pass primitives, or the same object reference.
- **Do not flag** `fetch` calls in Next.js — `fetch` is already memoized per request. `cache()` is for DB queries, auth, heavy computation, and file-system work.

### 3. `server-cache-lru` — P1

- **Check:** an expensive computation or fetch repeated across requests with no cross-request cache.
- **Fix:** an LRU cache (e.g. `lru-cache`) at module level with a bounded size and TTL. Say the bound in the finding — an unbounded cache is a memory leak, not a fix.

### 4. `server-dedup-props` — P1

- **Check:** the same data serialized twice into RSC props (passed to two client components, or fetched once per component instead of once per page).
- **Fix:** fetch once in the parent server component and pass the data down.

### 5. `server-hoist-static-io` — P1

- **Check:** static I/O inside a request handler — reading a font, logo, image, or config file on every request (typical in `app/api/og/route.tsx`).
- **Fix:** hoist the read to module level so it runs once at import.
```tsx
// Before: inside GET(), runs on every request
const fontData = await fetch(new URL('./fonts/Inter.ttf', import.meta.url)).then(r => r.arrayBuffer())
// After: module level, runs once
const fontData = await fetch(new URL('./fonts/Inter.ttf', import.meta.url)).then(r => r.arrayBuffer())
export async function GET() { /* use fontData */ }
```

### 6. `server-no-shared-module-state` — P0

- **Check:** a mutable module-level variable holding request-scoped data (current user, request id) that a server component writes and another reads.
- **Fix:** keep request data local to the render tree — pass it as props. Module scope on the server is process-wide shared memory; concurrent renders leak one user's data into another's response. Mark P0 and say it is a correctness/security finding.

### 7. `server-serialization` — P1

- **Check:** large objects, Dates, class instances, or functions passed from a server component to a client component as props.
- **Fix:** pass the minimum plain data the client needs (ids, strings, numbers, plain objects). Serialize Dates to strings at the boundary.

### 8. `server-parallel-fetching` — P0

- **Check:** sequential awaits for independent data inside a server component (same pattern as `async-parallel`, server-side).
- **Fix:** `Promise.all` for independent fetches; restructure the component so sibling components fetch in parallel instead of a parent awaiting then rendering children that fetch.

### 9. `server-parallel-nested-fetching` — P1

- **Check:** a loop that awaits a fetch per item in sequence (`for (const item of items) { await fetchDetail(item) }`).
- **Fix:** map the items to promises and `Promise.all` them.

### 10. `server-after-nonblocking` — P2

- **Check:** logging, analytics, cache revalidation, or cleanup awaited inside the response path, delaying the response for work the user never sees.
- **Fix:** `after()` from `next/server` so the work runs after the response is sent.
- **Gate:** `after()` needs Next.js 15+. On older Next.js, say so and suggest a fire-and-forget with explicit error handling instead — never an unhandled floating promise.

## Version gates

- This whole phase is **out of scope on a non-Next.js project** (Vite SPA, plain React). If the triage says no Next.js, return one line: "server phase skipped — not a Next.js project."
- `React.cache()` and RSC rules need App Router. On Pages Router, skip rules 2, 4, 7 and say so.
- `after()` needs Next.js 15+ (rule 10).

## Return contract

Return a findings list. Each finding: `file:line`, rule id, severity (P0/P1/P2), one line on what's wrong, incorrect → correct code. Rules 1 and 6 are correctness/security findings — label them as such, never as pure performance. If a file has no server issue, say so in one line.
