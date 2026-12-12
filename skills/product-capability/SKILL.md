---
name: product-capability
description: Convert PRD intent, roadmap asks, or product discussions into an implementation-ready capability contract — invariants, interfaces, states, trust boundaries, non-goals, and open decisions — before multi-service or multi-team work starts. Use when the why is settled but what exactly must be true before coding is still implicit. For validating whether to build at all, use product-lens instead.
---

# Product Capability

This skill exists for the gap between "we agreed to build X" and an
engineer asking, mid-PR, "wait — who owns this data, and what happens on
retry?" It turns product intent into explicit, durable constraints so
hidden assumptions surface in a document, not in code review.

## When it fits / doesn't

Fits: a PRD or founder note exists but constraints are implicit; work
crosses services, repos, or teams; reviewers keep restating the same
assumptions; the artifact must survive across sessions and tools.
Doesn't: deciding whether the product should exist (that's product-lens),
or a small single-owner change whose constraints fit in the ticket.

## Rules

- Never invent product truth. Unknowns become named open questions with an
  owner, not plausible-sounding filler.
- Separate user-visible promises from implementation choices.
- Label every statement: fixed policy, architecture preference, or still
  open. Conflicts with existing repo constraints are called out, not
  smoothed over.
- One reusable capability artifact in the repo's existing product-context
  home (e.g. `PRODUCT.md`, `docs/product/`) beats scattered notes. Update
  it there; don't start a parallel planning stack.

## Workflow

1. **Restate the capability in one paragraph**: who the actor is, what new
   ability exists after shipping, what outcome changes. If this paragraph
   is mushy, everything downstream drifts — fix it first.
2. **Extract constraints** by interrogating the intent:
   - Business rules and invariants (what must always/never hold)
   - Scope boundary and explicit non-goals
   - Trust boundaries: who can do what, where auth/billing/compliance bite
   - Data ownership: source of truth, retention, deletion, tenancy
   - Lifecycle: states and allowed transitions, including failure states
   - Rollout/migration: compatibility, backfill, feature-flag plan
   - Failure and recovery: retries, idempotency, partial completion
3. **Write the implementation-facing contract**: actors and surfaces,
   states/transitions, interface inputs/outputs and error shapes, data
   model implications, security/billing/policy constraints, observability
   and operator needs (dashboards, alerts, runbook hooks).
4. **Hand off explicitly** — exactly one of: ready for direct
   implementation; needs architecture review first; needs product
   clarification first (list the blocking questions). Name the next lane
   (execution tracking, API building, TDD, verification) rather than
   ending with "someone should build this".

## Example (compressed)

> CAPABILITY: Workspace admins can export audit logs for a date range as
> CSV; exports complete asynchronously and notify by email.
> CONSTRAINTS: admin role only; 90-day max range; export reflects data at
> request time (snapshot semantics); PII fields redacted per policy X.
> CONTRACT: POST creates export job (idempotent on client key); states
> queued→running→ready/failed/expired; download link signed, 24h TTL.
> NON-GOALS: real-time streaming, non-admin self-export, PDF format.
> OPEN: retention of generated files? (owner: product, blocks storage design)
> HANDOFF: architecture review for snapshot storage, then implement.

## Pitfalls

- Restating the PRD in longer words without adding constraints.
- Burying a policy decision inside an "implementation detail".
- Open questions with no owner or no statement of what they block.
- Specifying UI pixels while leaving idempotency undefined.

## Verification gate

- [ ] One-paragraph capability a new engineer could repeat back.
- [ ] Invariants, states, interfaces, and non-goals all explicit.
- [ ] Every unknown is an owned open question; handoff verdict is one of
      the three, with blockers named.
