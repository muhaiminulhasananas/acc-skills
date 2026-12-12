# Coding standards — deep reference

Companion to SKILL.md. The shared floor across projects: principles,
naming, immutability, error handling, async, type safety, component/API
baselines, file organization, comments, performance, testing, and code-smell
detection. Framework depth lives in narrower skills (frontend/React,
backend/API design); this file is what applies everywhere.

## Scope boundaries

In scope: descriptive naming, immutability defaults, readability, KISS/DRY/
YAGNI enforcement, error-handling expectations, code-smell review, lint/
format/type-check setup, onboarding conventions. Out of scope (use the
narrower skill): React composition/hooks/rendering, backend architecture and
database layering, endpoint design detail, domain framework guidance. When
a project rule and this floor conflict, the project rule wins if it is
written down; unwritten "house style" loses to consistency with surrounding
code.

## Principles, in priority order

1. **Readability first.** Code is read far more than written. Clear names,
   self-documenting structure, consistent formatting (formatter-enforced,
   never debated in review). Cleverness is a cost paid by every future reader.
2. **KISS.** Simplest solution that works; no premature optimization; easy
   to understand beats clever. Complexity must be bought with evidence.
3. **DRY.** Extract shared logic/components/utilities; no copy-paste
   programming. But duplication of *knowledge* is the target — two similar
   looking code blocks that change for different reasons should stay separate
   (wrong abstraction costs more than duplication). Rule of three: extract
   on the third occurrence, when the shape is proven.
4. **YAGNI.** No features/speculative generality before need. Start simple,
   refactor when requirements arrive. Interfaces with one implementation and
   no test double are usually YAGNI violations.

## Naming

Variables: descriptive nouns, no abbreviations beyond universal ones
(`id`, `url`, `config`); booleans read as predicates (`isReady`, `hasAccess`,
`canRetry`); collections plural; avoid `data`, `info`, `temp`, `x2`.
Functions: verbs (`fetchUser`, `calculateTotal`), boolean-returning as
questions (`isValidEmail`); async functions need no `Async` suffix in
JS/TS (the return type says it). Constants: `UPPER_SNAKE` only for true
compile-time constants in JS/TS, otherwise camelCase. Types/classes
PascalCase; files follow project convention consistently (kebab-case common
for modules, PascalCase for components). Names reveal intent and units:
`timeoutMs`, `priceCents`, `retryCount` — unitless durations/amounts cause
real bugs. Rename when meaning drifts; a stale name is a lie with good PR.

## Immutability by default

`const` over `let`; never `var`. Updates create new values
(`{...user, name}`, `[...items, next]`, `items.filter(...)`) rather than
mutating shared state — mutation at a distance is the top source of
"who changed this?" bugs, and breaks memoization/change detection.
`readonly` types / `Readonly<T>` / frozen objects at API boundaries.
Mutation is allowed locally inside a function that owns the value
(builder loops, accumulators) where it cannot escape. Sorting copies
(`[...arr].sort()`) unless ownership is exclusive and documented.

## Error handling

Fail loudly, with context, at the right layer. Throw `Error` objects (never
strings) with messages naming operation + key inputs:
`throw new Error(\`HTTP ${res.status}: ${res.statusText} for ${url}\`)`.
Check `response.ok` — fetch does not reject on HTTP errors. Catch only what
you can handle; rethrow with added context (`cause` chaining) otherwise.
Empty catch blocks are banned; log-and-continue requires a comment why
continuing is safe. Expected failures (validation, not-found) may be values
(result types) where the codebase uses them; unexpected failures are
exceptions. Never leak internals (stack, SQL, secrets) to API clients —
map to safe error shapes at the boundary. Validate inputs at boundaries
(schema parse), trust types inside.

## Async discipline

`async/await` over raw promise chains; parallelize independent work with
`Promise.all` (fail-fast) or `allSettled` (collect outcomes) instead of
sequential awaits in a loop. Every promise handled — floating promises are
unhandled rejections waiting for production; lint for them. Timeouts and
cancellation (`AbortController`) on network calls; retries only for
idempotent operations with backoff + jitter and a cap. Avoid `async` in
`forEach` (does not await) — `for...of` or `Promise.all(map(...))`.

## Type safety

Strict mode on (`strict: true`); `any` requires justification comment,
`unknown` + narrowing preferred at boundaries. Discriminated unions over
optional-field soup for state machines; exhaustive `switch` with `never`
check so new variants fail compilation. Derive types from schemas/single
source (`z.infer`, `ReturnType`, `keyof`) instead of duplicating shapes.
Non-null assertion `!` is a claim — prefer a guard that proves it. Public
APIs fully typed; inference inside function bodies is fine.

## Component baseline (React, summary)

Props typed and minimal; composition over boolean-prop matrices; conditional
rendering explicit (`cond ? <A/> : null`, careful with `0 &&` rendering "0");
class composition via template/helper (`btn btn-${variant}`) not string
surgery; custom hooks named `useX`, single responsibility; state as local as
possible (detail in react-patterns skill). Keys are stable identities.

## API baseline (summary)

REST conventions: nouns, plural collections, correct verbs/status codes,
query params for filtering/pagination/sorting, versioning strategy stated.
Consistent response envelope or consistent bare resources — pick one per API;
errors in a consistent shape (code, message, field errors). Input validation
server-side always; pagination with max page size; idempotency keys for
unsafe retries. (Detail in api-design/backend skills.)

## File organization

Group by feature/domain over technical layer once past trivial size
(`features/billing/...` beats `components/ hooks/ utils/` sprawl). One
primary export per file, named as the file. Index/barrel files only where
they do not create cycles or bundle bloat. Shared utilities earn `utils/`
by being used in 3+ places; otherwise colocate. Tests beside code or in a
mirrored tree — one convention per repo. Generated code marked and excluded
from lint/coverage.

## Comments and documentation

Comment *why*, not *what*: constraints, trade-offs, links to issues/specs,
warnings about non-obvious behaviour. Delete commented-out code (version
control remembers). TODOs carry owner + issue link or are deleted. JSDoc on
public APIs: purpose, params, returns, throws, example where non-obvious.
README per project: setup, run, test, architecture sketch, env vars.
Docs updated in the same change as behaviour — stale docs are bugs.

## Performance baseline

Measure before optimizing (profiler, query plans, bundle analysis).
Memoization only where measured or identity-required. Lazy-load heavy/
rare routes and components. Database: no N+1 queries, indexes for query
patterns, paginate lists, select needed columns. Avoid premature caching —
cache invalidation bugs outnumber performance wins in young systems.
Algorithmic complexity beats micro-optimization: fix the O(n²) before the
constant factor.

## Testing baseline

AAA structure (Arrange, Act, Assert), one behaviour per test, names as
scenarios (`rejects expired token`). Test behaviour through public surfaces;
mock at boundaries, not internals. Cover error paths, boundaries, empty
states. Fast unit suite on every change; integration/E2E for critical
journeys. Flaky tests fixed or quarantined with owner — never retried into
green silently. (Language detail in the testing skills.)

## Code-smell catalogue

1. **Long functions** (>~50 lines or multiple abstraction levels): extract
   named steps; if you need comments to section it, those sections are functions.
2. **Deep nesting** (>3 levels): guard clauses/early returns, extract
   conditions into named predicates.
3. **Magic numbers/strings**: named constants with units/meaning
   (`MAX_RETRIES = 3`, not bare `3` in three places).
4. **God objects/modules**: split by responsibility; high fan-in + fan-out
   is the tell.
5. **Shotgun surgery**: one change touching many files → missing abstraction
   or wrong boundary.
6. **Primitive obsession**: money/dates/ids as raw numbers/strings → small
   value types where bugs cluster.
7. **Boolean parameter flags**: `render(true, false)` → options object or
   separate functions.
8. **Dead code / speculative generality**: delete; YAGNI.
9. **Inconsistent error handling**: same failure thrown, returned, and
   logged in three places → one policy per layer.
10. **Copy-paste with tweaks**: parameterize the difference or accept
    duplication consciously (see DRY caveat).

## Tooling floor

Formatter (Prettier/Biome/gofmt/ruff format) + linter + type checker in
pre-commit and CI, identical config; editor integration so violations appear
while typing. Rules changed by reviewed commit, never weakened inside a
feature change to make it pass. New contributors: one command to install,
one to test, conventions linked from README.

## Review checklist

Names reveal intent+units; immutability default honoured; errors contextual
and handled at right layer; async parallel where independent, no floating
promises; types strict, no unjustified `any`; no smells above without
justification; tests cover behaviour + error paths; docs updated; formatter/
linter/typecheck green.
