---
name: typescript-patterns
description: "TypeScript patterns for strict, maintainable code: strict compiler settings, discriminated unions, narrowing, branded types, generics, boundary validation, Result-style errors, async concurrency limits, module boundaries, and type-level tests. Use when writing or reviewing TypeScript or JavaScript."
---

# TypeScript Patterns

TypeScript pays off when the compiler is allowed to be strict and the types model the domain. It becomes expensive decoration when `any` leaks in and every boundary trusts its input. These patterns keep the compiler working for you.

## Baseline configuration

```jsonc
{
  "compilerOptions": {
    "strict": true,
    "noUncheckedIndexedAccess": true,
    "exactOptionalPropertyTypes": true,
    "noImplicitOverride": true,
    "verbatimModuleSyntax": true
  }
}
```

`strict` is non-negotiable for new code. `noUncheckedIndexedAccess` makes `arr[i]` honestly `T | undefined` — the source of a large class of runtime crashes. Turning a flag on in an existing codebase: do it per-flag, fix the fallout in its own PR, don't mix with feature work.

## Model states as discriminated unions

Boolean-flag soup (`isLoading`, `error`, `data` all optional) permits impossible states. A union doesn't:

```ts
type FetchState<T> =
  | { status: "loading" }
  | { status: "error"; error: Error }
  | { status: "ready"; data: T };
```

Switch on `status` and the compiler narrows each branch; add a `never` check in the default so new variants fail compilation until handled. This is the single highest-value pattern in the language.

## `any` is a bug with a deadline

`any` disables checking for everything it touches, transitively. Prefer `unknown` for untrusted values and narrow before use. Where `any` is genuinely unavoidable (untyped library, gradual migration), confine it to one adapter module with a comment saying why, and export typed signatures from there. Lint with `@typescript-eslint/no-explicit-any` so new leaks need justification.

## Validate at the boundary, trust inside

Types are erased at runtime; JSON from the network is `unknown` no matter what the annotation says. Parse external input once, at the edge, with a schema validator (zod, valibot, arktype) or hand-written type guards, and derive the static type from the schema (`z.infer<...>`) so runtime and compile-time can't drift. Inside the boundary, pass typed values and don't re-validate defensively at every function.

## Branded types for look-alike primitives

User IDs and order IDs are both strings until someone swaps them:

```ts
type UserId = string & { readonly __brand: "UserId" };
const asUserId = (s: string): UserId => s as UserId; // validate before branding
```

Brand at the boundary where the value is verified; the rest of the code gets swap-proof signatures for free. Same trick for money amounts, sanitized HTML, validated emails.

## Generics that earn their keep

A generic should relate two or more positions (`<T>(items: T[], pick: (item: T) => boolean): T[]`). A type parameter used once is usually just `unknown` or a concrete type in disguise. Constrain with `extends` to the minimum capability needed. Prefer inference at call sites; explicit type arguments everywhere signal the signature is fighting the caller.

Options objects over long positional parameter lists, especially with booleans: `resize(img, { width: 800, keepAspect: true })` reads correctly at the call site; `resize(img, 800, true, false)` doesn't.

## Errors: expected vs exceptional

Expected failures (not found, validation, conflict) are values, not exceptions:

```ts
type Result<T, E> = { ok: true; value: T } | { ok: false; error: E };
```

Callers must handle both branches — the compiler enforces it. Reserve `throw` for programmer errors and truly exceptional conditions. When rethrowing, preserve context: `throw new Error("loading user failed", { cause: err })`.

## Async discipline

- Independent work in parallel: `Promise.all` when all-or-nothing, `Promise.allSettled` when partial success is usable.
- Bound concurrency for fan-out over user-sized lists (a small semaphore or `p-limit`); `Promise.all(users.map(fetch))` with 10,000 users is a self-inflicted DoS.
- Every network call gets a timeout via `AbortSignal.timeout(ms)` and accepts a caller's signal where cancellation matters.
- No floating promises: `await`, `return`, or explicitly `void` with a `.catch`. Lint `no-floating-promises` (type-aware) catches these.

## Null discipline

Pick `null` or `undefined` for "absent" per codebase convention and stick to it; mixing forces `== null` checks everywhere. Prefer making absence unrepresentable (required fields, unions) over optional-everything. `readonly` by default on data structures; mutation should be a deliberate, visible act.

## Modules

Small named modules, explicit exports, imports flowing one direction (domain ← application ← infrastructure). Barrel files (`index.ts` re-exporting everything) cause circular-import surprises and slow builds in large repos — import from the defining module. `import type` for type-only imports (enforced by `verbatimModuleSyntax`) keeps runtime graphs honest.

## Type-level tests

Where a type is the product (library APIs, complex generics), assert it:

```ts
import { expectTypeOf } from "expect-type";
expectTypeOf(parse(input)).toEqualTypeOf<Result<User, ParseError>>();
```

And use `satisfies` to check a value against a shape while keeping its literal inferred type: `const routes = {...} satisfies Record<string, Route>`.

## Verification gate

- `tsc --noEmit` clean under the project's strict settings; no new `any` without a justifying comment.
- Boundary inputs parsed, not asserted (`as User` on network JSON is a red flag in review).
- Tests pass; type-level assertions included where generics/unions changed.
- Lint (type-aware rules) clean, including floating promises.

## Pitfalls

- `as` casts to silence errors instead of narrowing — each cast is a place the compiler stopped protecting you.
- Enums where a union of string literals would do; unions serialize, narrow, and tree-shake better.
- Over-abstracting generics before a second use case exists.
- Trusting `JSON.parse` output because the variable has a type annotation.

## Deep reference

### Interfaces vs type aliases

Use `interface` for object shapes that may be extended/implemented (public APIs, class contracts) — declaration merging and better error messages. Use `type` for unions, intersections, tuples, mapped/conditional types, and aliases of primitives. Consistency within a codebase beats the distinction; pick a house rule (common: interface for objects, type for everything else) and lint it if the team cares. Extending: `interface Admin extends User {}` vs `type Admin = User & {}` — intersections of conflicting properties produce `never` silently; interfaces error loudly. Prefer interfaces where conflict should be an error.

### Narrowing toolbox

- `typeof`, `instanceof`, `in` operator, equality checks — built-in narrowing.
- Discriminant checks on unions (the workhorse).
- Type predicates: `function isUser(x: unknown): x is User` — you are asserting; the implementation must actually check every field you claim. A predicate that checks one field and claims the whole type is a lie the compiler believes.
- Assertion functions: `function assertUser(x: unknown): asserts x is User` — throws or narrows; good at boundaries.
- Exhaustiveness: `const _exhaustive: never = value` in default branches; adding a union member then breaks compilation at every unhandled site. This is a feature — it's your refactor checklist.

### Readonly and immutability

`readonly` properties, `ReadonlyArray<T>`/`readonly T[]`, `as const` for literal objects/tuples. `Readonly<T>` is shallow — nested objects remain mutable; deep-readonly mapped types exist but slow the compiler and complicate ergonomics; apply at API surfaces, not everywhere. Prefer returning new objects over mutating inputs; when mutation is the point (builders, performance hot paths), make it obvious in the name/signature.

### Generics in depth

- Constraints: `<T extends { id: string }>` — minimum capability.
- Defaults: `<T = string>` for optional type params.
- `keyof` + indexed access for type-safe property access: `function get<T, K extends keyof T>(obj: T, key: K): T[K]`.
- Conditional types for return-type branching: `type Unwrap<T> = T extends Promise<infer U> ? U : T`. Powerful, easily abused — if a conditional type needs a comment to explain, consider overloads instead.
- Mapped types for transformations: `{ [K in keyof T]: T[K] | null }`, with modifiers (`-readonly`, `?`/`-?`) and key remapping (`as`).
- Template literal types for string patterns: `` type EventName = `on${Capitalize<string>}` `` — great for event maps, dangerous for unbounded string math.
- Variance: function parameters are contravariant under `strictFunctionTypes`; method syntax is bivariant (unsound but convenient). Prefer function-type properties in strict APIs.

### Utility types worth knowing cold

`Partial`, `Required`, `Pick`, `Omit`, `Record`, `Exclude`, `Extract`, `NonNullable`, `ReturnType`, `Parameters`, `Awaited`, `NoInfer` (TS 5.4+, blocks inference from a position). Derive types from values where possible: `type Config = typeof defaultConfig` keeps one source of truth. `Omit` on unions distributes poorly — use a distributive omit (`type DistOmit<T, K> = T extends unknown ? Omit<T, K> : never`) when needed.

### Error handling patterns

- Result type for expected failures (above); discriminated error unions for rich handling: `type ApiError = { kind: "not-found" } | { kind: "rate-limited"; retryAfter: number }`.
- Custom error classes: extend `Error`, set `name`, fix prototype chain if targeting ES5 (`Object.setPrototypeOf`). `instanceof` checks need the class, not just the name.
- Never throw strings/objects; always `Error` (or subclass) so stack traces exist.
- `cause` chaining for context preservation.
- At process boundaries (HTTP handler, queue consumer): catch, log with context, map to status/response. Inside: let unexpected errors propagate; catching to rethrow unchanged is noise.

### Async patterns in depth

- Sequential vs parallel: `for…of` with await = sequential (sometimes intended: rate limits, ordering); `Promise.all(map)` = parallel unbounded; bounded concurrency via semaphore/`p-limit` for large fan-out.
- Cancellation: `AbortController`/`AbortSignal` threaded through fetch and long operations; check `signal.aborted` in loops; `AbortSignal.timeout()` and `AbortSignal.any()` for composition.
- Retry with backoff+jitter for transient failures, only on idempotent operations, with a cap and a deadline.
- Race conditions: last-write-wins tokens for search-as-you-type (increment request id, ignore stale responses).
- Async iterators/generators for streaming; `for await…of` with cleanup in `finally`.

### Null/undefined discipline

`strictNullChecks` always. Optional chaining `?.` and nullish coalescing `??` — but `??` vs `||` matters: `0 || 10` is 10, `0 ?? 10` is 0. Non-null assertion `!` is a claim; each one needs to be obviously true or replaced by a check. Prefer `T | undefined` returns over throwing for "not found" in lookup functions; document which convention a module uses.

### Module boundaries and build

- `exports` map in package.json for libraries; `types` condition first.
- ESM vs CJS: know the project's module system; `.js` extensions in relative imports under Node ESM/`NodeNext` resolution; `verbatimModuleSyntax` forces `import type` correctness.
- Path aliases mirrored in tsconfig + bundler + test runner (three places, all must agree).
- Circular imports: symptoms are `undefined` at runtime for things that type-check. Fix by extracting shared types/constants to a leaf module or inverting the dependency; `import type` cycles are harmless (erased).
- `skipLibCheck`: pragmatic for speed, but it hides real conflicts; try turning it off in CI periodically.

### Dependencies and runtime validation

Adding a dependency: check maintenance, size, types included vs `@types/*`, ESM/CJS compatibility. DefinitelyTyped packages can lag the runtime version — pin compatibly. For runtime validation choose one schema library per codebase (zod/valibot/arktype) and derive types from schemas at boundaries. Environment variables: parse once at startup into a typed config object, fail fast with a readable message listing all missing vars.

### Performance notes

Types are erased — type complexity costs compile time, not runtime. Runtime costs hide in: object shape churn (adding properties in different orders defeats hidden classes), megamorphic call sites, unnecessary allocations in hot loops, `structuredClone`/JSON round-trips for copying. Memoize pure expensive functions with bounded caches. Profile before optimizing; TypeScript-specific perf work is usually just JavaScript perf work.

### Compiler speed

`incremental: true`, project references for monorepos, `skipLibCheck` where acceptable, avoid giant union types and deep conditional recursion, use `interface` over intersection chains for object composition (interfaces are cached better). `tsc --extendedDiagnostics` shows where time goes; `--generateTrace` for pathological cases.

### Tooling commands

```bash
npx tsc --noEmit                 # type-check
npx tsc --noEmit --watch         # watch
npx vitest run                   # tests
npx eslint . --ext .ts,.tsx      # type-aware lint (parserOptions.project)
npx prettier --check .           # formatting
```

Type-aware ESLint rules worth enabling: `no-floating-promises`, `no-misused-promises`, `await-thenable`, `no-unnecessary-type-assertion`, `restrict-template-expressions`, `switch-exhaustiveness-check`. They catch bug classes the compiler alone doesn't.

### Anti-pattern catalog

`any` leaks · `as` casts to silence · enum where union fits · optional-everything interfaces · boolean flag parameters · throwing strings · floating promises · barrel-file cycles · types duplicated instead of derived · `Function`/`Object`/`{}` types · index signatures where a Record of known keys fits · generics used once · conditional-type cleverness nobody can maintain.

## Worked examples and edge cases

### Example: state machine with discriminated union + exhaustiveness

```ts
type Order =
  | { state: "draft"; items: Item[] }
  | { state: "paid"; items: Item[]; paymentId: string }
  | { state: "shipped"; items: Item[]; paymentId: string; tracking: string }
  | { state: "cancelled"; reason: string };

function nextAction(order: Order): string {
  switch (order.state) {
    case "draft": return "Pay";
    case "paid": return "Ship";
    case "shipped": return `Track ${order.tracking}`;
    case "cancelled": return "—";
    default: { const _exhaustive: never = order; return _exhaustive; }
  }
}
```

Adding a `refunded` state breaks compilation here and everywhere else handling orders — the compiler produces the work list. Transition functions take the narrow type (`pay(order: Extract<Order, {state:"draft"}>)`) so illegal transitions don't compile.

### Example: boundary validation with schema-derived types

```ts
import { z } from "zod";
const CreateUser = z.object({
  email: z.string().email(),
  age: z.number().int().min(0).max(150),
  role: z.enum(["admin", "member"]).default("member"),
});
type CreateUserInput = z.infer<typeof CreateUser>;

export function handler(raw: unknown): Result<User, string> {
  const parsed = CreateUser.safeParse(raw);
  if (!parsed.success) return { ok: false, error: parsed.error.issues[0].message };
  return { ok: true, value: createUser(parsed.data) };
}
```

One definition, runtime + static. Schema evolution: add fields optional-first for backward compatibility; version external APIs explicitly.

### Example: branded IDs end-to-end

```ts
type Brand<T, B> = T & { readonly __brand: B };
type UserId = Brand<string, "UserId">;
type OrderId = Brand<string, "OrderId">;
declare function getOrder(id: OrderId): Promise<Order>;
// getOrder(userId) // compile error — the bug class is gone
```

Brand at creation/parse boundaries only; serialization unwraps naturally (it's still a string at runtime).

### Example: bounded concurrency + timeout + cancellation

```ts
async function fetchAll(urls: string[], signal: AbortSignal): Promise<Settled[]> {
  const limit = pLimit(8);
  return Promise.allSettled(urls.map(url => limit(() =>
    fetch(url, { signal: AbortSignal.any([signal, AbortSignal.timeout(5000)]) })
      .then(r => { if (!r.ok) throw new Error(`HTTP ${r.status}`); return r.json(); })
  )));
}
```

Caller cancellation and per-request timeout compose; partial failures are data, not exceptions.

### Generics: inference pitfalls

Inference from multiple positions can widen unexpectedly (`<T>(a: T, b: T)` with different literals → union). `NoInfer<T>` pins inference to one position. Const type parameters (`<const T extends readonly string[]>`, TS 5.0+) preserve literal tuples without `as const` at call sites. Default type parameters must satisfy constraints. Overloads vs conditional return types: overloads read better for 2–3 shapes; conditionals scale but debug worse. Declaration merging surprises with interfaces in libraries — namespace your augmentations.

### tsconfig decision table

| Option | Recommendation | Why |
|---|---|---|
| `strict` | true | baseline safety |
| `noUncheckedIndexedAccess` | true | honest array/record access |
| `exactOptionalPropertyTypes` | true for new code | distinguishes missing vs undefined |
| `noImplicitOverride` | true | refactor safety in class hierarchies |
| `noFallthroughCasesInSwitch` | true | classic bug |
| `verbatimModuleSyntax` | true | import type correctness, ESM honesty |
| `erasableSyntaxOnly` | consider (newer TS) | Node type-stripping compatibility |
| `skipLibCheck` | true for speed, audit periodically | hides lib conflicts |
| `moduleResolution` | `bundler` for apps, `nodenext` for Node libs | match runtime |
| `target`/`lib` | match runtime baseline | avoid polyfill surprises |

### Monorepo and project references

`composite: true` + `references` for buildable packages, `tsc -b` incremental builds, path aliases per package. Type-check time is a developer-experience metric; measure with `--extendedDiagnostics` when it regresses. Shared tsconfig bases (`@acme/tsconfig`) versioned like code.

### Migration strategies

JS→TS: allowJs, checkJs on leaf modules first, rename + type boundaries inward. Enabling strict flags: one flag per PR, fix fallout mechanically, no behavior changes mixed in. `any` burn-down: lint ratchet (no new any), type the public surfaces first. Library type upgrades: read changelog, expect inference changes to surface latent bugs — that's the value, budget time for it.

### Testing types

`expectTypeOf`/`tsd` for library APIs; negative tests (`@ts-expect-error` — which itself errors if the line stops erroring, keeping tests honest). Runtime tests still required: types don't validate data. Type-level tests in CI via `tsc --noEmit` including test files.

### Anti-patterns (expanded)

`as unknown as T` double casts · `// @ts-ignore` without issue link (prefer `@ts-expect-error` with reason) · enum + string union mixing · optional chaining hiding real null bugs (`a?.b?.c?.d` everywhere) · `Promise<any>` returns · catch `(e: any)` instead of `unknown` + narrowing · index signatures swallowing typos (`config.usrname` compiles) · Date objects in JSON-typed interfaces.

### Decision tables

**Type or interface?** Object contract that may extend/merge → interface. Union/intersection/tuple/mapped → type. Either works for plain objects; house consistency wins.

**Enum, union, or const object?** String literal union default. Const object (`as const` + `typeof X[keyof typeof X]`) when runtime iteration/values needed. Enum only for interop with existing enum APIs.

**Throw, Result, or null?** Expected domain failure caller must handle → Result. Not-found lookup → `T | undefined` (documented). Programmer error / invariant violation → throw. Infrastructure failure → throw with cause, handled at edge.

**Class or functions+types?** Functions + plain data default. Class when identity/lifecycle/encapsulated mutable state is real (connections, editors). Avoid class-as-namespace and inheritance hierarchies for code reuse — composition + interfaces.

### Edge cases

- `exactOptionalPropertyTypes`: `{a?: string}` vs `{a: string | undefined}` differ; spreading optionals needs care.
- JSON round-trip loses Date/Map/Set/undefined — types must model wire format, revive explicitly.
- `Object.keys` returns `string[]`, not `keyof T[]` — cast deliberately or use typed helper.
- Array `includes` on literal unions needs widening care.
- `satisfies` + `as const` combo for config objects with literal preservation and shape checking.
- Declaration files for untyped deps: minimal `declare module` with real signatures, not `any` blanket.

### Worked example: options object + generics

```ts
interface PaginateOptions<T> {
  items: readonly T[];
  page: number;
  pageSize?: number;
  key?: (item: T) => string;
}
function paginate<T>({ items, page, pageSize = 20 }: PaginateOptions<T>) {
  const start = (page - 1) * pageSize;
  return { page, pageSize, total: items.length, data: items.slice(start, start + pageSize) };
}
```

Caller-dependent return type, readonly input, defaults in destructuring, no positional booleans. Validate page/pageSize ranges at runtime if they come from users — types don't stop `page = -3` from JSON.

### satisfies example

```ts
const routes = {
  home: { path: "/", auth: false },
  admin: { path: "/admin", auth: true },
} satisfies Record<string, { path: string; auth: boolean }>;
// routes.home.path is "/" literal; routes.nope is a compile error
```

### Decorators and metadata

Stage-3 decorators (TS 5+) vs legacy `experimentalDecorators` (Nest/Angular-era): know which the codebase uses; they are not interchangeable. `emitDecoratorMetadata` + reflect-metadata for DI frameworks. Decorator order and typing (`ClassDecorator`, method decorator contexts) differ between proposals — check framework docs before writing custom decorators.

### Declaration merging and augmentation

Augmenting library types (Express Request, Vue RouteMeta, global Window) via `declare module` in a types file included by tsconfig. Augmentation is global — namespace carefully, document why, prefer wrapper types where augmentation would leak across the codebase.

### Runtime performance patterns

Avoid hidden-class churn in hot objects (consistent property order), megamorphic call sites, and allocation in loops; use typed arrays for numeric bulk data; structuredClone for deep copies over JSON round-trip (preserves Date/Map). Profile with node --prof / browser profiler before micro-optimizing; types don't change runtime cost, data structures do.
