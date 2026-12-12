---
name: coding-standards
description: Baseline cross-project coding conventions — descriptive naming, immutability by default, readability over cleverness, error handling, type safety, and code-smell review — for when no framework-specific skill applies. Use when starting a module, reviewing code quality, refactoring for consistency, or setting up lint/format/type rules.
---

# Coding Standards

The shared floor under framework-specific guidance. When a narrower skill exists (frontend patterns, backend/API design), it wins on its turf; this skill governs the habits that apply everywhere. Project conventions already in force beat this document — consistency with the codebase outranks importing a new style mid-file.

## Principles, in priority order

1. **Readability** — code is read far more than written; optimise for the next reader.
2. **Simplicity (KISS)** — the simplest solution that works; cleverness must pay rent.
3. **No speculative generality (YAGNI)** — build what's needed; abstraction for a hypothetical second use usually fits neither use.
4. **DRY, carefully** — extract when the same *knowledge* repeats, not when two lines merely look alike. Wrong abstraction costs more than duplication.

## Naming

Names carry intent: `marketSearchQuery`, `isUserAuthenticated`, `totalRevenue` — not `q`, `flag`, `x`. Functions are verb phrases (`fetchMarketData`, `calculateSimilarity`, `isValidEmail`); booleans read as predicates (`is/has/can/should`); units live in names where ambiguity bites (`timeoutMs`, `sizeBytes`). Abbreviations only where the domain universally uses them.

## Immutability by default

Prefer creating new values over mutating shared ones — spread/copy for objects and arrays, functional state updates (`setCount(prev => prev + 1)`) over captured values. Mutation is acceptable when it's local, deliberate, and commented where non-obvious (hot loops, builder patterns); shared-state mutation is where aliasing bugs breed. Copy before in-place operations like `sort`.

## Errors and async

- Validate at boundaries (schema validation for external input); trust types inside.
- Handle failure explicitly: check response status, propagate with context, never swallow silently. Distinguish user-facing messages from diagnostic detail; don't leak internals to clients.
- Independent async work runs concurrently (`Promise.all` and equivalents); sequential awaits need a dependency reason. Mind partial failure: `all` rejects fast — use settled semantics when every result matters.
- Timeouts, retries with backoff, and cancellation are part of calling anything over a network, not enhancements.

## Type safety

Model states as discriminated unions / enums instead of stringly-typed flags; make illegal states unrepresentable where the language allows. `any`/`unknown` escapes need a comment and a narrowing plan. Public APIs get explicit types and, where the ecosystem expects it, doc comments covering parameters, returns, and thrown errors.

## Structure

- Functions do one thing; length is a smell trigger (~50 lines), not a law — a linear 70-line function can beat five fragmented helpers.
- Guard clauses and early returns over deep nesting.
- Magic numbers become named constants with units.
- Files organised by feature/domain where the project allows; naming conventions consistent per kind (components, hooks, utilities, tests).
- Comments explain **why** (constraints, trade-offs, workarounds with links), never restate the code. Delete commented-out code; version control remembers.

## APIs and data (baseline)

Resource-oriented routes, correct verbs/status codes, consistent response envelope, pagination on list endpoints, validation errors that name fields. Select only needed columns/fields; N+1 query patterns are defects. Framework skills refine all of this — don't improvise a second convention beside theirs.

## Tests as documentation

Arrange–Act–Assert shape; names state behaviour and condition ("returns empty array when no markets match"), never "works". Test the contract and edge cases, not implementation trivia. A bug fix lands with the test that would have caught it.

## Review checklist

- [ ] Names reveal intent; no unexplained abbreviations or magic values
- [ ] No shared-state mutation; async concurrency/partial-failure handled
- [ ] Errors explicit, contextual, and safe to surface
- [ ] Types model the domain; escapes justified
- [ ] Duplication is knowledge-level, abstraction earns its keep
- [ ] Comments explain why; dead code removed
- [ ] Tests name behaviours and cover the changed paths

## Pitfalls

Premature abstraction; memoisation/lazy-loading sprinkled without measurement (profile first, then optimise the proven hot spot); style churn in unrelated files; enforcing personal preference as "standards" against an established codebase convention.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
