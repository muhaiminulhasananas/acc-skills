---
name: api-connector-builder
description: Add a new API connector/provider to a codebase by faithfully matching its existing integration pattern — layout, config schema, auth model, error handling, pagination/retry conventions, registry wiring, and test style. Use when asked to build one more integration (Jira, Slack, a payments provider…) in a repo that already has connectors, without inventing a second architecture.
---

# API Connector Builder

The best new connector is the one that looks like it was always there.
Reviewers shouldn't be able to tell which integration was added last, and
maintainers shouldn't need a second mental model. That means the repo's
existing connectors — not the vendor's docs, not your favorite pattern —
are the specification.

## Step 1: Learn the House Style (Before Any Code)

Read at least **two** existing connectors end to end, preferring the most
recently added or most actively maintained (older ones may embody a
deprecated pattern — check git history / recent PRs if unsure). Map:

- **Layout:** directory shape, file naming, where types/models live.
  (`providers/<name>/{provider,config}.py`, `integrations/<name>/{client,
  models,connector}.ts`, or whatever this repo does.)
- **Boundaries:** what's transport vs mapping vs domain logic; what the
  connector exposes to the rest of the app.
- **Config:** schema/validation style, how secrets are referenced (env var
  names, secret store), defaults, required vs optional fields.
- **Auth:** API key header, OAuth flow, signing — and how token refresh /
  expiry is handled.
- **Errors:** the repo's error taxonomy; which vendor errors map to which
  internal types; what's retryable.
- **Pagination & rate limits:** cursor vs offset conventions, backoff
  policy, `Retry-After` handling.
- **Registration/discovery:** the registry, index, or plugin list a new
  connector must join to exist at runtime — the step most often forgotten.
- **Tests:** fixture style (recorded responses, fakes, mocks), naming,
  what's unit vs integration, how secrets are kept out of fixtures.
- **Docs:** README/index entries, example configs, capability matrices.

Write this map down briefly before building. If the two examples disagree,
the newer/more-maintained one wins; note the discrepancy rather than
averaging them.

## Step 2: Narrow the Target Surface

Define only what this repo needs from the vendor — not the vendor's whole
API:

- Auth flow required, and credential type the user must supply.
- Core entities and the read/write operations actually used.
- Pagination model, rate limits, webhook vs polling (if events matter).
- Idempotency: which writes need keys so retries don't duplicate.
- Anything explicitly out of scope for this iteration.

Check the vendor's current API docs for these endpoints (versions change);
but where vendor examples conflict with house style, house style wins for
structure and vendor docs win for wire format.

## Step 3: Build in the Repo's Layers

Mirror the mapped structure slice by slice, typically:

1. **Config/schema** with validation that fails fast and names the missing
   field — never a connector that starts half-configured.
2. **Client/transport** — base URL, auth injection, timeout, retry/backoff
   per house policy, rate-limit handling. Secrets come from config/secret
   store, never hardcoded, never logged.
3. **Mapping layer** — vendor payloads → internal models, defensively:
   unknown fields ignored, missing optional fields defaulted, enum values
   mapped with a safe fallback for values the vendor adds later.
4. **Connector/provider entrypoint** — the operations the app calls, in
   the repo's idiom, returning internal types and internal errors.
5. **Registration** — registry/discovery wiring, capability flags, docs
   index, example config. A connector that isn't registered doesn't exist.
6. **Tests** in the house style: mapping tests from recorded/fixture
   payloads, error-mapping tests (401, 429, 5xx, malformed body),
   pagination test across at least two pages, config-validation tests.

## Step 4: Validate Against the Pattern

Diff your connector's *shape* against the reference connector: same files,
same naming, same error types, same test layout. Then run the repo's
checks: test suite for the integration area, lint/typecheck, and any
registry/consistency test that enumerates connectors. If there's a
sandbox/test account for the vendor, one real read call proves auth and
mapping; never test writes against a production account.

## Quality Checklist

- [ ] Indistinguishable in structure from existing connectors
- [ ] Config validated; missing/invalid config fails with a clear message
- [ ] Auth explicit; secrets via config/secret store; nothing secret logged
- [ ] Vendor errors mapped to internal taxonomy; retryable vs terminal clear
- [ ] Pagination and rate-limit behavior follow house conventions
- [ ] Registry/discovery/docs wiring complete
- [ ] Tests mirror house style and cover mapping, errors, pagination
- [ ] Scope is what was asked — no speculative extra endpoints

## Pitfalls

- Starting from vendor SDK examples and importing a foreign architecture.
- Cargo-culting the oldest connector when the repo has since moved on.
- Stopping at transport code: no registry entry, no tests, no docs.
- Leaking vendor types/errors into the app's domain layer.
- Recording test fixtures containing real tokens or personal data —
  scrub fixtures before committing.
- Retrying non-idempotent writes without idempotency keys.
