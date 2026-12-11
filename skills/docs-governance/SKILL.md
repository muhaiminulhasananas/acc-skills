---
name: docs-governance
description: Govern project documentation without creating a parallel bureaucracy — assign each kind of information one canonical owner document, route requests to the narrowest docs workflow, and run a read-only audit of links, indexes, and role coverage. Use for documentation governance, project-knowledge organisation, or docs-integrity checks.
---

# Documentation Governance

Documentation rots by duplication: the same fact copied into five files, four of them stale. Governance here means one owner per kind of information, links instead of copies, and a deterministic audit that catches mechanical breakage — while humans judge whether prose is true.

## Role contract (adapt names to the repo)

| Role | Owns | Does not own |
|---|---|---|
| Constitution (`AGENTS.md`/`CLAUDE.md`) | Durable contributor/agent rules | Live status, duplicated detail |
| Map | Structure, entry points, ownership | Interface fields, history |
| Status | Current health, blockers | Schedules, historical narrative |
| History/log | Decisions, removals, incidents | Every commit or task event |
| Context | Domain vocabulary, concept boundaries | Plans, provisional discussion |
| Contract | Cross-boundary fields/types/errors | Work scheduling |
| ADR directory + index | Architecture decisions | Routine history |
| Issue tracker | Task status, assignees, acceptance | — (docs link to it, don't mirror it) |

Filenames are fallbacks, not mandates. Discover existing documents first; a small repo may let one file fill several roles if ownership stays clear. A mapping file (e.g. `.governance/docs-map.json`) can point roles at real paths — values must be repo-relative and resolve inside the root; unknown roles or traversal paths are invalid.

## Routing requests

Send each request to the narrowest workflow: writing/editing docs, organising knowledge, recording a decision (ADR), or auditing integrity. This skill coordinates; it does not replace those workflows or make docs authoritative over code, tests, and issues. When docs and code disagree, that's a finding to resolve, not a coin flip.

## Read-only audit

`scripts/audit_docs.py` in this skill checks, without modifying anything:

- role mapping validity and repo-contained paths,
- local Markdown links resolve (external URLs skipped, not fetched),
- ADR index lists every ADR file present,
- possible orphan documents (not linked from anywhere).

It deliberately does **not** judge prose truth, requirement satisfaction, or merge-worthiness. Warnings require human semantic review; history edits are warnings, since corrections and redactions are legitimate.

## Workflow

1. Inventory existing docs; map them to roles; note duplicates and orphans.
2. Propose the smallest change set: assign owners, replace copies with links, create a missing artifact only when a real owner is absent and the user approves.
3. Run the audit before and after; mechanical findings should go to zero or be waived with reasons.
4. Record governance decisions themselves in the history/ADR owner — meta, but it prevents relitigating.

## Verification gate

Audit exits clean or warnings are individually waived · every role has exactly one owner · no fact maintained in two places (spot-check the ones that changed recently) · links from constitution/map reach every governed doc.

## Pitfalls

Creating the full role set in a repo that needed two files · mirroring the issue tracker in Markdown · audit treated as truth-checker · governance docs that nobody links from the entry point.
