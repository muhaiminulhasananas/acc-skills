# AI Regression Patterns and Setup (ai-regression-testing reference)

## Why this skill exists

When the same model writes code and reviews it, it carries the same
assumptions into both steps:

```text
AI writes fix → AI reviews fix → AI says "looks correct" → bug still exists
```

Observed in production, one field (`notification_settings`) took
four fixes: added to the API response but not the SELECT query
(review missed it — same blind spot); added to SELECT, which raised
a TypeScript error because the column was missing from generated
types; changed to `SELECT *`, fixing the production path but not the
sandbox path (review missed it again, fourth occurrence); finally a
test caught it instantly on first run. The pattern to internalize:
**sandbox/production path inconsistency is the #1 AI-introduced
regression**, and self-review is not a substitute for a mechanical
check. Activate this discipline when an agent (Claude Code, Cursor,
Codex, …) has modified API routes or backend logic, when a bug was
found and fixed, when the project has a sandbox/mock mode usable for
DB-free testing, when running a `/bug-check`-style review, and
whenever multiple code paths exist (sandbox vs production, feature
flags, tenant variants).

## Sandbox-mode API testing setup (Vitest + Next.js App Router)

Most AI-friendly architectures have a sandbox/mock mode; that is the
key to fast, DB-free API tests. Force it in the test setup so no
test can accidentally reach a real database:

```typescript
// vitest.config.ts
import { defineConfig } from "vitest/config";
import path from "path";

export default defineConfig({
  test: {
    environment: "node",
    globals: true,
    include: ["__tests__/**/*.spec.ts"],
    setupFiles: ["__tests__/setup.ts"],
  },
  resolve: { alias: { "@": path.resolve(__dirname, ".") } },
});
```

```typescript
// __tests__/setup.ts — force sandbox mode, no database needed
process.env.SANDBOX_MODE = "true";
process.env.NEXT_PUBLIC_SUPABASE_URL = "";
process.env.NEXT_PUBLIC_SUPABASE_ANON_KEY = "";
```

Blanking the credentials is deliberate: if some path ignores sandbox
mode and tries to connect, it fails loudly in tests instead of
quietly reading production-shaped data.

## Test helper for API routes

One helper builds requests (including the sandbox user header) and
parses responses, so each regression test is a few lines:

```typescript
// __tests__/helpers.ts
import { NextRequest } from "next/server";

export function createTestRequest(
  url: string,
  options?: {
    method?: string;
    body?: Record<string, unknown>;
    headers?: Record<string, string>;
    sandboxUserId?: string;
  },
): NextRequest {
  const { method = "GET", body, headers = {}, sandboxUserId } = options || {};
  const fullUrl = url.startsWith("http") ? url : `http://localhost:3000${url}`;
  const reqHeaders: Record<string, string> = { ...headers };
  if (sandboxUserId) reqHeaders["x-sandbox-user-id"] = sandboxUserId;

  const init: { method: string; headers: Record<string, string>; body?: string } =
    { method, headers: reqHeaders };
  if (body) {
    init.body = JSON.stringify(body);
    reqHeaders["content-type"] = "application/json";
  }
  return new NextRequest(fullUrl, init);
}

export async function parseResponse(response: Response) {
  return { status: response.status, json: await response.json() };
}
```

Adapt the header name and base URL to the project; keep the shape —
tests should read as contract assertions, not request plumbing.

## Writing the regression test

Principle: **write tests for bugs that were found, not for code that
works.** Define the contract as an explicit required-fields list and
name the test after the bug it prevents:

```typescript
// __tests__/api/user/profile.test.ts
import { describe, it, expect } from "vitest";
import { createTestRequest, parseResponse } from "../../helpers";
import { GET, PATCH } from "@/app/api/user/profile/route";

const REQUIRED_FIELDS = [
  "id", "email", "full_name", "phone", "role",
  "created_at", "avatar_url",
  "notification_settings",   // added after a bug found it missing
];

describe("GET /api/user/profile", () => {
  it("returns all required fields", async () => {
    const res = await GET(createTestRequest("/api/user/profile"));
    const { status, json } = await parseResponse(res);
    expect(status).toBe(200);
    for (const field of REQUIRED_FIELDS) {
      expect(json.data).toHaveProperty(field);
    }
  });

  it("notification_settings is not undefined (BUG-R1 regression)", async () => {
    const res = await GET(createTestRequest("/api/user/profile"));
    const { json } = await parseResponse(res);
    expect("notification_settings" in json.data).toBe(true);
    const ns = json.data.notification_settings;
    expect(ns === null || typeof ns === "object").toBe(true);
  });
});
```

Note the two assertion styles: presence (`in` / `toHaveProperty`)
catches the field vanishing; the type check catches it arriving as
`undefined` through a cast. Assert the API response shape, not the
implementation — shape tests survive refactors, implementation
tests break on them and get deleted.

## Sandbox/production parity tests

Fixing one path and forgetting the other is the signature failure,
so test the sandbox response against the same contract (in the test
environment sandbox mode is forced on):

```typescript
describe("GET /api/user/messages (conversation list)", () => {
  it("includes partner_name in sandbox mode", async () => {
    const req = createTestRequest("/api/user/messages",
                                  { sandboxUserId: "user-001" });
    const { json } = await parseResponse(await GET(req));
    // Caught a bug where partner_name existed in production only.
    for (const conv of json.data) {
      expect("partner_name" in conv).toBe(true);
    }
  });
});
```

Guard against vacuous passes: if `json.data` can be empty, an
unguarded loop asserts nothing. Seed sandbox data so the list is
non-empty, or assert length first. A parity test that passes on an
empty array is worse than no test — it manufactures confidence.

## The bug-check workflow

Wire tests into the review command so they run *before* any AI
judgment is exercised:

```markdown
<!-- .claude/commands/bug-check.md -->
# Bug Check

## Step 1: Automated Tests (mandatory, cannot skip)
Run FIRST, before any code review:
    npm run test    # Vitest suite
    npm run build   # type check + build
- Tests fail → highest-priority bug
- Build fails → type errors are highest-priority
- Proceed to Step 2 only if both pass

## Step 2: Code Review (AI review)
1. Sandbox / production path consistency
2. API response shape vs frontend expectations
3. SELECT clause completeness
4. Error handling with rollback
5. Optimistic update race conditions

## Step 3: For each bug fixed, propose a regression test
```

Flow: test (mechanical) → build (mechanical) → AI review with known
blind spots in mind → a regression test per fix, so the next
bug-check catches the fix breaking. The order is the point: human or
model attention is spent only after the cheap mechanical gates pass.

## The four recurring patterns

### 1. Sandbox/production path mismatch (most common; 3 of 4 observed regressions)

```typescript
// Bad: field added to production path only
if (isSandboxMode()) return { data: { id, email, name } };
return { data: { id, email, name, notification_settings } };

// Good: both paths return the same shape (null is a value; missing is a bug)
if (isSandboxMode()) {
  return { data: { id, email, name, notification_settings: null } };
}
return { data: { id, email, name, notification_settings } };
```

Test: assert every required field in sandbox mode (above). Better
still, where architecture allows, build both paths from one shaping
function so parity is structural rather than remembered.

### 2. SELECT clause omission (common with Supabase/Prisma on new columns)

```typescript
// Bad: column read but never selected → always undefined
const { data } = await supabase.from("users")
  .select("id, email, name").single();
return { data: { ...data, notification_settings: data.notification_settings } };

// Fix: select the column explicitly (preferred) or select("*")
const { data } = await supabase.from("users")
  .select("id, email, name, notification_settings").single();
```

`SELECT *` fixes the symptom but couples the response to schema
growth; explicit lists plus the required-fields test catch the next
omission mechanically. Regenerate DB types after schema changes —
the type error in fix 2 of the story above was the system working.

### 3. Error state leakage (moderate; when adding error handling)

```typescript
// Bad: error set, stale data from previous tab still shown
catch (err) { setError("Failed to load"); }
// Good: clear related state on error
catch (err) { setReservations([]); setError("Failed to load"); }
```

Test: drive the component/store into a loaded state, force the next
fetch to fail, assert both the error *and* the cleared data.

### 4. Optimistic update without rollback

```typescript
// Bad: item vanishes from UI even if the API call fails
const handleRemove = async (id: string) => {
  setItems(prev => prev.filter(i => i.id !== id));
  await fetch(`/api/items/${id}`, { method: "DELETE" });
};

// Good: capture previous state, restore on failure, tell the user
const handleRemove = async (id: string) => {
  const prevItems = [...items];
  setItems(prev => prev.filter(i => i.id !== id));
  try {
    const res = await fetch(`/api/items/${id}`, { method: "DELETE" });
    if (!res.ok) throw new Error("API error");
  } catch {
    setItems(prevItems);
    alert("Delete failed");
  }
};
```

Race-condition edge case: two overlapping optimistic updates where
the first fails after the second succeeded — restoring the whole
snapshot clobbers the second change. Prefer per-item rollback
(reinsert the removed item) when operations can overlap, and test
that interleaving explicitly.

## Strategy: test where bugs were found

Do not aim for 100% coverage. Bug in `/api/user/profile` → test
profile. Bug in messages → test messages. No bug in notifications →
no test yet. Why this works with AI development: the model makes the
same *category* of mistake repeatedly; bugs cluster in complex areas
(auth, multi-path logic, state management); once tested, that exact
regression cannot recur silently; test count grows organically with
fixes, so no effort is wasted speculating.

| Pattern | Test strategy | Priority |
|---|---|---|
| Sandbox/production mismatch | Same response shape asserted in sandbox mode | High |
| SELECT clause omission | All required fields asserted present | High |
| Error state leakage | State cleanup asserted on error | Medium |
| Missing rollback | State restored on API failure | Medium |
| Type cast masking null | Field asserted not `undefined` | Medium |

## Do / don't

Do: write the test immediately after finding the bug (before fixing
if possible, so you watch it fail); test response shape, not
implementation; run tests first in every bug-check; keep the suite
fast (< 1 second total in sandbox mode) so it actually gets run;
name tests after the bug (`BUG-R1 regression`).

Don't: write tests for code that has never had a bug; trust AI
self-review as a substitute for automated tests; skip sandbox-path
testing because "it's just mock data" — mock data with the wrong
shape is how the bug shipped; write integration tests when unit
tests suffice; aim for a coverage percentage instead of regression
prevention.

## Verification gate

- New regression test fails on the pre-fix code and passes after.
- Suite runs DB-free in sandbox mode and stays under the time budget.
- Bug-check order preserved: tests, build, then review.
- No vacuous assertions (empty-list loops, `expect(true)`).
