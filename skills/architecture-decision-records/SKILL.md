---
name: architecture-decision-records
description: Capture significant architectural decisions as short numbered ADR files (context, decision, alternatives, consequences) with an index, and answer "why is it built this way?" from existing ADRs. Use when a framework/database/pattern choice is made, trade-offs are debated, the user says "record this decision", or someone asks why the codebase looks the way it does.
---

# Architecture Decision Records

Code shows *what* was built; it rarely shows *why*, and never shows what
was rejected. Six months later that missing why turns into either fear
("don't touch it, there must be a reason") or churn ("let's redo this",
re-litigating a settled trade-off). An ADR is a two-minute read that
preserves the reasoning at the moment it was fresh.

## What Deserves an ADR

Record decisions that are significant, costly to reverse, or likely to be
questioned: framework/language/database choices, architecture patterns
(monolith vs services, REST vs GraphQL), data modeling and caching
strategy, auth approach, infrastructure, testing strategy, process rules
with real trade-offs. Skip trivia — naming, formatting, and anything a
linter enforces. If nobody will ever ask "why?", it doesn't need an ADR.

## The Format (Keep It Short)

```markdown
# ADR-0007: Use PostgreSQL for the primary datastore

**Date:** 2026-01-20
**Status:** accepted
**Deciders:** <names/roles involved>

## Context
The forces at play: requirements, constraints, scale, team experience.
2–5 sentences. What problem are we actually solving?

## Decision
We use PostgreSQL as the primary datastore. (Present tense, specific:
"Prisma ORM", not "an ORM".)

## Alternatives Considered
### MongoDB
- Pros: flexible schema for evolving product data.
- Cons: weak multi-document transactions; team has no production experience.
- Why not: order/payment integrity needs transactions more than schema freedom.

## Consequences
- Positive: ACID guarantees; one datastore to operate; strong tooling.
- Negative: schema migrations need discipline; horizontal write scaling is harder.
- Risks: reporting queries may load the primary → mitigate with a read replica when needed.
```

Rules of thumb: readable in two minutes; context under ~10 lines; rejected
alternatives always present ("we just picked it" is not a rationale);
consequences honest in both directions — an ADR with no downsides is
marketing, and future readers will discount all of it.

## Workflow: Recording

1. **Detect the moment.** Explicit: "let's go with X", "record this",
   "the trade-off is worth it because…". Implicit: a comparison that just
   concluded, a schema/auth/deployment choice with stated reasoning.
   For implicit signals, *suggest* an ADR — don't silently create files.
2. **Initialize once, with consent.** If `docs/adr/` doesn't exist, ask
   before creating it, an index `README.md`, and a `template.md`.
3. **Draft from the conversation:** context, decision, alternatives with
   rejection reasons, consequences. Mark anything you're inferring rather
   than inventing rationale the deciders never stated.
4. **Number sequentially** by scanning existing ADRs (`0008-…`), slug from
   the title: `docs/adr/0008-use-postgres.md`.
5. **Confirm before writing.** Show the draft; write only on approval. If
   declined, discard — no half-created files.
6. **Update the index** (`docs/adr/README.md` table: number, title,
   status, date) in the same change.

## Workflow: Answering "Why X?"

1. Check `docs/adr/` and its index for relevant entries.
2. Read the matching ADRs; answer from their Context + Decision, citing
   the ADR number so the asker can read the full reasoning.
3. If none exists, say so plainly and offer to record the decision now —
   noting the original decision date if it's being backfilled, and that
   reconstructed rationale is marked as such.

## Lifecycle

`proposed → accepted → deprecated | superseded by ADR-NNNN`

- ADRs are immutable once accepted. A changed mind is a *new* ADR that
  supersedes the old one; update the old one's status line to point at
  its replacement, and the index to match. Never quietly edit history —
  the trail of reversals is itself valuable information.
- `deprecated` when the decision no longer applies (feature removed);
  `superseded` when a newer decision replaces it. Always link forward.

## Worked Micro-Example

Weak: "ADR: Use Redis. Context: We need caching. Decision: Use Redis.
Consequences: Faster." — no forces, no alternatives, no downsides; useless
in six months.

Strong: context names the load (session lookups at 3k rps, DB at 80% CPU),
alternatives include in-process cache (rejected: multi-instance
inconsistency) and Memcached (rejected: no persistence for session
recovery), consequences admit a new operational dependency and a cache-
invalidation burden. A future engineer can now tell whether the original
forces still hold — which is the entire point.

## Verification Gate

An ADR is done when: the file follows the format with real alternatives
and two-sided consequences; status/date/deciders are set; the index links
it; any superseded ADR points forward; and the deciders have seen and
approved the text. Count check: index rows = ADR files.

## Pitfalls

- Recording every micro-choice until nobody reads any of them.
- Essay-length context; the decision gets lost.
- Omitting rejected alternatives or negative consequences.
- Backfilling old decisions with invented rationale, unmarked.
- Editing an accepted ADR instead of superseding it.
- Letting the index drift from the files on disk.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
