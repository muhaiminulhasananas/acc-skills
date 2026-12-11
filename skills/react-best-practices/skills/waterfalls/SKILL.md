---
name: react-best-practices-waterfalls
description: Phase 1 of react-best-practices — eliminate data-fetching waterfalls: sequential awaits, deferred awaits, partial dependencies, API-route promise timing, and Suspense boundaries. Use first on any slow page, route handler, or server component, before any other phase. Highest-impact checks in the skill.
---

# Waterfalls (React Best Practices, Phase 1)

Waterfalls are the #1 performance killer in this skill's rule set. Each sequential `await` adds a full network round trip. Check every `async` function, server component, and route handler in the file list for the six checks below, in this order.

## Checks

### 1. `async-parallel` — P0, rule claims 2–10× improvement

- **Check:** two or more independent `await`s in sequence in one function.
- **Fix:** start them together and await once.
```tsx
// Before
const user = await fetchUser()
const posts = await fetchPosts()
// After
const [user, posts] = await Promise.all([fetchUser(), fetchPosts()])
```
- **Do not flag** when a later call genuinely needs an earlier result — that is `async-dependencies`, not this rule.

### 2. `async-dependencies` — P0, rule claims 2–10× improvement

- **Check:** `Promise.all` where one task waits for the whole batch before starting a dependent call (e.g. profile waits for config even though it only needs the user).
- **Fix:** start each task at the earliest possible moment. Preferred: `better-all` (install it if absent — say so in the finding, don't assume it's there).
```tsx
import { all } from 'better-all'
const { user, config, profile } = await all({
  async user() { return fetchUser() },
  async config() { return fetchConfig() },
  async profile() { return fetchProfile((await this.$.user).id) },
})
```
- **Fix without a new dependency:** create all promises first, `await Promise.all()` at the end.

### 3. `async-defer-await` — P1

- **Check:** an `await` at the top of a function whose result is only used inside one branch.
- **Fix:** move the `await` into the branch that uses it, so the other branch returns without waiting.

### 4. `async-cheap-condition-before-await` — P1

- **Check:** `await getFlag()` (or any async flag/remote value) evaluated before a cheap synchronous condition in the same `if`.
- **Fix:** evaluate the cheap condition first, await only when it passes.
```tsx
// Before
const flag = await getFlag()
if (flag && cheapCondition) { /* ... */ }
// After
if (cheapCondition) {
  const flag = await getFlag()
  if (flag) { /* ... */ }
}
```
- **Do not flag** when the cheap condition is expensive, depends on the flag, or side effects must run in a fixed order.

### 5. `async-api-routes` — P1

- **Check:** in a route handler / API route, promises created late or awaited before independent work is started.
- **Fix:** start promises early, await late — create the promise, do the independent work, then await.

### 6. `async-suspense-boundaries` — P1

- **Check:** a slow async section with no `<Suspense>` boundary, so the whole page waits for it; or one giant boundary around everything instead of boundaries per slow section.
- **Fix:** wrap each slow section in its own `<Suspense fallback={...}>` so fast content streams first and slow sections stream in.

## Version gates

- None of these rules are version-gated, but `async-dependencies` with `better-all` is a new-dependency proposal: flag it, don't silently add the dependency. If the project already has `better-all`, use it; if not, offer the no-dependency alternative in the finding.

## Return contract

Return a findings list. Each finding: `file:line`, rule id, severity (P0/P1), one line on what's wrong, incorrect → correct code. Order findings by severity, then by the order of the checks above. If a file has no waterfall, say so in one line — never invent a finding to fill the list.
