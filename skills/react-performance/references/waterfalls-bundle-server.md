# Waterfalls, bundle, and server detail

## Waterfall patterns
```tsx
// Cheap condition before await: don't fetch for a disabled feature
async function Page({ params, searchParams }) {
  const { tab } = await searchParams
  if (tab !== "reports") return <Overview />
  const report = await getReport(params.id)   // only when needed
  return <Report data={report} />
}

// Independent work in parallel
const [user, orders, settings] = await Promise.all([
  getUser(id), getOrders(id), getSettings(id),
])

// Partial dependency: start early, await late
const ordersPromise = getOrders(id)           // starts now
const user = await getUser(id)                // independent
renderShell(user)
const orders = await ordersPromise            // awaited at use

// Nested fetches parallelised per item (bound concurrency in real code)
const details = await Promise.all(items.map(i => getDetail(i.id)))
```
Composition parallelism in RSC: sibling async Server Components under a
shared parent render concurrently; a parent that awaits data only its
child needs serialises the tree — push the fetch down to the consumer and
wrap that subtree in `<Suspense fallback={...}>` with reserved height.

## Bundle patterns
```tsx
// Direct import, not barrel
import debounce from "lodash/debounce"        // not: import { debounce } from "lodash"

// Heavy component on demand
const Chart = dynamic(() => import("./Chart"), {
  loading: () => <div style={{ minHeight: 320 }} />,
  ssr: false,
})

// Conditional module load + preload on intent
const loadEditor = () => import("./Editor")
<button onMouseEnter={loadEditor} onFocus={loadEditor}
        onClick={async () => setEditor(await loadEditor())}>
  Edit
</button>

// Third-party script deferred
<Script src="https://analytics.example.com/a.js" strategy="lazyOnload" />
```
Statically analysable paths: `import(\`./icons/${name}\`)` defeats
tree-shaking and can bundle a whole directory; map names to explicit
imports. Check first-load JS per route in build output; a route importing
a charting/date/PDF library for one below-fold widget is the classic find.

## Server patterns
```tsx
// Per-request dedupe
export const getUser = cache(async (id: string) => db.user.findUnique({ where: { id } }))

// Authenticate inside the action
"use server"
export async function deletePost(id: string) {
  const session = await auth()
  if (!session) throw new Error("unauthorized")
  const post = await getPost(id)
  if (post.authorId !== session.user.id) throw new Error("forbidden")
  await db.post.delete({ where: { id } })
}

// Non-blocking work after response (Next.js 15)
import { after } from "next/server"
export async function POST(req: Request) {
  const result = await handle(req)
  after(async () => { await logAnalytics(result) })
  return Response.json(result)
}
```
Cross-request LRU cache: key by the exact inputs, bound size, TTL or tag
invalidation, and never store per-user/authorised data under a shared key.
Minimise client props: pass ids and primitives, not whole ORM objects;
serialisation cost and accidental field leakage both shrink.
