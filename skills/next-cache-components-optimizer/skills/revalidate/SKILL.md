---
name: revalidate
description: "Use after caching is implemented: wire freshness — time-based lifetimes, tag-based on-demand invalidation in mutations (revalidateTag, updateTag, revalidatePath), ISR for dynamic params, and a stale-content check that proves each mutation shows fresh data."
---

# Revalidate (Next Cache Components Optimizer, Phase 4)

Your job: make sure cached content goes stale on schedule and fresh on demand. Caching without revalidation is a stale-content bug waiting for a user to find it. You wire the invalidation, then prove it works with a real mutation.

## What you receive

The design plan's tag strategy and invalidation table, the implement return (which routes are cached, with which tags and lifetimes), and the app's mutation paths (Server Actions, Route Handlers, webhooks).

## Steps

### 1. Confirm the time-based layer

For every cached entry, verify the `cacheLife` from the plan is actually in the code (read the file — do not trust the implement report alone). Record per entry: profile (or custom `{ stale, revalidate, expire }` in seconds) and what it means in plain language ("listing refreshes at most hourly, may serve up to 5-minute-stale content to the browser").

- Content that changes only when edited (CMS pages, product details) should use a long lifetime (`max`) **plus** a tag — never a long lifetime with no invalidation path.
- Content with no acceptable staleness must not be cached at all. If you find such an entry, flag it and send it back to streaming/dynamic — do not "fix" it with a shorter lifetime and hope.

### 2. Wire on-demand invalidation into every mutation

For each tag in the plan, find the mutation that changes that data and add the invalidation call:

- **Read-your-own-writes** (the user must see their change immediately — creating/editing their own post, product, or profile): `updateTag` in the Server Action. Server Actions only.
  ```tsx
  'use server'
  import { updateTag } from 'next/cache'

  export async function createPost(formData: FormData) {
    const post = await db.post.create({ data: { /* ... */ } })
    updateTag('posts')
    redirect(`/posts/${post.id}`)
  }
  ```
  `updateTag` immediately expires the tag, refreshes the calling route, and invalidates client cache entries.
- **Background refresh** (slight delay acceptable — catalog updates, stock syncs, CMS webhooks): `revalidateTag('products', 'max')` in the Server Action or Route Handler. Stale content is served immediately while fresh content generates in the background (stale-while-revalidate); `'max'` gives the longest stale window.
  ```tsx
  import { revalidateTag } from 'next/cache'

  export async function updateUser(id: string) {
    // Mutate data
    revalidateTag('user', 'max')
  }
  ```
- **Path-based, last resort**: `revalidatePath('/profile')` only when the tags for a route are unknown. Prefer tags — they target server data more precisely and avoid over-invalidation. Record every `revalidatePath` use and why tags were not possible.

| | `updateTag` | `revalidateTag(tag, 'max')` |
| --- | --- | --- |
| Where | Server Actions only | Server Actions and Route Handlers |
| Behaviour | Immediately expires | Stale-while-revalidate |
| Use case | Read-your-own-writes | Background refresh, slight delay OK |

- Reuse the same tag across functions that must invalidate together. A mutation that changes data under a tag but never invalidates it is a finding, not a TODO — list it as a stale-content risk.
- Webhook-driven content (CMS publish): the webhook's Route Handler must call `revalidateTag` for the affected tags. Verify the handler exists and names the right tags; a webhook with no invalidation call means published content never appears until the lifetime expires.

### 3. Wire ISR for dynamic params

For routes with dynamic segments:

- `generateStaticParams` prerenders the URLs the plan lists at build time.
- Unknown URLs are served the App Shell instantly, then upgraded in the background with their now-known params and cached for the next visitor. Verify this path exists for the routes the plan names — a route with neither `generateStaticParams` nor an ISR upgrade path serves the App Shell forever.
- Note the consequence: the first visitor to an unknown URL sees the shell (fallbacks), the second sees the concrete page.

### 4. Prove freshness with a real mutation (run it, don't assert it)

For each invalidation call you wired (or at least one per tag):

1. Load the cached page and note the content (or its timestamp).
2. Perform the mutation through the real path (the Server Action, the Route Handler, or the webhook — never by editing the database directly and calling it a test).
3. Reload the page and record what changed and how fast:
   - `updateTag`: the new content appears immediately.
   - `revalidateTag(tag, 'max')`: the stale content may appear once, then the fresh content replaces it.
4. Record the result per tag: tag | mutation path | observed behaviour | pass/fail. A tag with no observed test is "untested", never "works".

### 5. Check the client cache too

- After an invalidation, confirm a client-side navigation (not a hard reload) also shows fresh data — `updateTag` invalidates client cache entries; `revalidateTag`/`revalidatePath` client invalidation has a broader scope. If a client navigation still shows stale data after the server is fresh, record it as a finding with the exact steps to reproduce.
- Remember the client router enforces a minimum 30-second `stale` time regardless of configuration — a `stale` shorter than 30s is not a bug, it is the floor.

## Return contract

Return exactly this, nothing else:

- **lifetimes_verified:** one line per cached entry (entry | profile | plain-language meaning | invalidation path).
- **invalidation_wired:** one line per call (tag | call | location file + line | mutation it serves).
- **missing_invalidation:** mutations that change cached data with no invalidation call — each a stale-content risk with the data and the route.
- **freshness_tests:** one per tag tested (tag | mutation path | observed behaviour | pass/fail/untested).
- **client_cache_check:** result of the client-navigation freshness check, with reproduction steps if it failed.
- **isr_status:** per dynamic route — `generateStaticParams` coverage and the unknown-param upgrade path.

## Rules

- Never claim an invalidation works unless you ran the mutation and observed the fresh content.
- Never use `revalidatePath` where a tag would do — and say why when you do.
- Never wire invalidation into a path the user did not approve changing (mutations, webhooks, Server Actions are real behaviour — the plan must have named them; if it did not, list the gap and stop that item).
- A mutation with no invalidation is reported as a risk, never silently left.
- Do not deploy or trigger production webhooks. Tests run against the local/dev environment only.
