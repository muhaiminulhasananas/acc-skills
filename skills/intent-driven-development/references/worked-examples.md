# Worked examples: depth choice, handoffs, existing-issue review

## Choosing depth

| Depth | When | Contents | Time shape |
|---|---|---|---|
| Quick capture | Small, reversible, single-actor change; outcome already observable | Goal, in/out scope, 3–7 criteria with verification, blocking questions if any | Minutes; inline in chat/PR |
| Full acceptance brief | Security/auth, persistent data, migrations, external APIs, compliance, multi-team | Full template incl. risk review, boundary categories, verification plan, revision log | Before implementation; reviewed by decider |
| Existing specification review | Spec/issue already written by someone else | Rubric scoring, gaps as questions, subset/coverage analysis, criteria extracted or repaired | Review output, not a rewrite by stealth |

Depth is chosen by risk and ambiguity, not by request length. A one-line
request touching payments gets a full brief; a long request for a static
page copy change gets quick capture. State the chosen depth and why in
one line so the requester can override.

## Operating rules (the non-negotiables)

1. **Discover before defining**: existing behaviour, related files,
   contracts, schemas, migration history, test infrastructure. Criteria
   written against imagined systems fail on contact.
2. **Goal and risk first**: observable outcome, actors affected, main
   failure consequence, applicable risk dimensions.
3. **Present and continue**: for clarification requests, present the
   brief and ask only blocking decisions. For implementation requests
   with no blocker, present a compact criteria summary and proceed —
   the brief is a steering tool, not a permission gate. For handoff,
   include enough context that the receiver needs no archaeology.
4. **Save only when asked**: brief lives in chat/PR unless a file is
   requested; then use a repository-approved path.
5. **Revision log honesty**: when criteria change mid-flight, log what
   and why; never quietly edit a criterion to match what was built.
6. **No silent inference**: product constraints come from the requester
   or are flagged assumptions. Code shows what *is*, not what *should be*.

## Example A: quick capture (CSV export)

Goal: account owners export their own invoices as CSV.
In scope: date-range filter, own rows only. Out: scheduled exports, PDF.
- AC-001: export contains only caller's rows (two-account fixture; test).
- AC-002: empty range → header-only CSV, 200, no error toast (test).
- AC-003: 50k rows stream without loading all in memory (manual check
  with generated fixture; memory observed).
Blocking: none. Proceed.

Note AC-001 is the authorisation boundary — the criterion most likely to
be forgotten and most expensive to miss.

## Example B: full brief trigger (password reset rework)

Touches authentication + email (external effect) + token storage
(persistent data): full brief. Criteria include: token single-use and
expiry (clock-controlled test), enumeration resistance (identical
response for unknown email), session invalidation after reset, rate
limiting per account+IP, audit log entry without token material,
rollback = feature flag off with old flow intact. Blocking decision:
token lifetime (1h vs 24h) — security owner decides; work proceeds with
1h default flagged as assumption.

## Example C: existing-issue handoff

An issue arrives: "Phase A blocked awaiting database approval; Phase B
not started awaiting API contract." The handoff brief restates verifiably:

- Phase A: completed, supported by the verified approval record
  (link/id) — or still blocked, with the approver named. The brief
  distinguishes "approval requested" from "approval recorded".
- Phase B: pending API contract approval. Next action: review and
  approve the contract. Prerequisite: obtain contract + designated
  reviewer. Acceptance check: approval recorded in the tracker of record.

The value added is converting status prose into states, prerequisites,
and checks a third party can verify without asking the author.

## Example D: criteria repair

Before: "The import should be robust and handle errors gracefully."
After:
- AC-010: file with 3 valid + 2 invalid rows imports 3, reports rows
  4–5 with reasons, exit status partial (integration test, fixture file).
- AC-011: re-running the same file imports 0 new rows (idempotency key
  on source row id; test runs import twice).
- AC-012: file > 20 MB rejected before parsing, no rows written (test).
Each can fail; each names its evidence.

## Anti-patterns

- Brief as implementation plan: prescribing classes/functions instead of
  observable behaviour (constrains the implementer, verifies nothing).
- Criteria copied from the eventual test names after building (rubber
  stamp; revision log exposes it).
- Blocking-decision inflation: taste questions dressed as blockers stall
  work; decide, flag assumption, proceed.
- Verification theatre: "manual testing" with no procedure, environment,
  or fixture named.
- Scope creep by assumption: adjacent features absorbed silently instead
  of listed out-of-scope and negotiated.
- Secret leakage: real tokens/production rows pasted as examples.

## Verification gate for this skill's output

Brief passes the rubric (no required item at 0), depth justified in one
line, blocking decisions have owners, and the requester can point at any
criterion and say how they will know it passed.
