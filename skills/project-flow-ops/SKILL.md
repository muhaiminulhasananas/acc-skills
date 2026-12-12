---
name: project-flow-ops
description: Coordinate execution across GitHub and Linear — triage issue/PR backlogs into merge, port/rebuild, close, or park; decide what earns a Linear item versus staying GitHub-only; keep public status and internal ownership in sync. Use for backlog control, PR triage, or GitHub-to-Linear coordination. Coordination only; it does not replace code review.
---

# Project Flow Ops

Two systems, two truths: GitHub is the public/community record, Linear is
the internal execution record for work that is actually scheduled, owned,
or cross-functional. The failure mode this skill prevents is mirroring
everything into both until neither is trusted.

## Workflow

1. **Read the public surface first.** For each issue/PR: state, author,
   branch freshness, review comments, CI status, linked issues, and the
   full diff for anything near a merge decision. Never classify from title
   or summary alone.
2. **Classify every item** into exactly one state:
   - **Merge** — self-contained, policy-compliant, CI green, reviewable as-is.
   - **Port/Rebuild** — valuable idea, but the contribution isn't landable
     as-is (wrong shape, missing tests, tangled scope); re-land it
     deliberately inside the codebase with credit.
   - **Close** — wrong direction, stale, unsafe, or duplicate; close with a
     courteous, specific reason and a pointer if a better thread exists.
   - **Park** — potentially useful, not scheduled; label it and state what
     would unpark it, so parking isn't a euphemism for forgetting.
3. **Decide Linear-worthiness.** Create/update a Linear item only when work
   is active, delegated, scheduled, cross-repo/cross-functional, or needs
   internal sequencing/ownership. Everything else stays GitHub-only.
4. **Keep both sides honest.** Active work: GitHub shows public status,
   Linear shows owner/priority/lane. Shipped or rejected: post the public
   resolution on GitHub and close/annotate the Linear item in the same
   pass — stale internal items are how teams re-litigate finished work.

## Review rules

- CI red means classify-and-fix or block; never describe it as merge-ready.
- If the real blocker is product direction, say that; hiding behind
  tooling or process language wastes contributor goodwill.
- External contributions that are valuable but not self-contained get
  rebuilt, not force-merged and not silently dropped.
- Batch triage in priority order (blocking releases → stale-but-valuable →
  new), and cap a session so classifications stay careful.

## Example

> PR adds a caching layer, CI green, but bypasses the existing cache
> abstraction and ships no invalidation tests.
> Classification: Port/Rebuild — idea is right, landing shape isn't.
> Linear: create item (scheduled, needs owner for invalidation design).
> GitHub: thank author, explain the abstraction constraint, link the
> internal tracking note, close PR as superseded-by-rebuild.
> Next action: owner drafts invalidation approach this week.

## Output per item / batch

Public status (issue/PR, CI, review) → classification with one-paragraph
rationale → Linear action (create/update/none, project/lane) → exact next
operator action with owner. For batches, add counts by classification and
the top blockers.

## Pitfalls

- Mechanical mirroring: a Linear item for every GitHub issue.
- Merging on trust, reputation, or summary without reading the diff.
- Closing without a reason a contributor can act on.
- Internal decisions that never reach the public thread (or vice versa).

## Verification gate

- [ ] Every item classified; merge candidates have green CI + full-diff read.
- [ ] Linear items exist only for active/owned/scheduled work.
- [ ] Public and internal states agree; resolutions posted both sides.
