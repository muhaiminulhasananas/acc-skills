# ADR deep dive: format, index, detection, categories

## Detail checklist (all must be handled)

1. Activate on: "record this decision"/"ADR this"; choosing between
   significant alternatives (framework, library, pattern, database, API
   design); "we decided to…" / "the reason we're doing X instead of Y";
   "why did we choose X?" (read mode); planning-phase trade-off discussion.
2. Format: Nygard-style lightweight ADR — numbered title, date, status,
   deciders, context, decision, alternatives with pros/cons/why-not,
   consequences split positive/negative/risks.
3. Recording workflow: initialize once with consent; identify decision;
   gather context/constraints; document rejected alternatives; state
   consequences; assign next number by scanning; draft shown and approved
   before writing `docs/adr/NNNN-slug.md`; index updated in same change;
   declined draft discarded with no files written.
4. Reading workflow: no `docs/adr/` → say so and offer to start; scan index
   README; read matches; present context + decision; no match → say so and
   offer to record now.
5. Directory: `docs/adr/` with `README.md` index, `NNNN-*.md` records,
   `template.md` blank for manual use.
6. Detection signals explicit and implicit (below); implicit → suggest,
   never auto-create without confirmation.
7. Quality rules do/don't (below); lifecycle proposed→accepted→deprecated|
   superseded-by, always linking the replacement.
8. Categories worth recording (table below); integration: planner proposes
   architecture change → suggest ADR; reviewer flags architectural PRs
   lacking one.

## Format skeleton

```markdown
# ADR-NNNN: [Decision Title]
**Date**: YYYY-MM-DD
**Status**: proposed | accepted | deprecated | superseded by ADR-NNNN
**Deciders**: [who was involved]
## Context
[2–5 sentences: situation, constraints, forces]
## Decision
[1–3 sentences, present tense, specific]
## Alternatives Considered
### Alternative 1: [Name]
- **Pros** / **Cons** / **Why not**: [specific rejection reason]
## Consequences
### Positive / ### Negative / ### Risks (risk + mitigation)
```

Index `README.md`: table of ADR link, title, status, date — e.g.
`[0001](0001-use-nextjs.md) | Use Next.js… | accepted | 2026-01-15`,
`0002-postgres-over-mongo.md`, `0003-rest-over-graphql.md`. Index rows must
equal ADR files on disk; check mechanically.

## Detection signals

Explicit: "let's go with X", "we should use X instead of Y", "the trade-off
is worth it because…", "record this as an ADR". Implicit (suggest only): a
framework/library comparison reaching a conclusion; schema design with
stated rationale; pattern choice (monolith vs microservices, REST vs
GraphQL); authentication/authorization strategy; deployment infrastructure
chosen after evaluating alternatives.

## Do / don't

Do: be specific ("Prisma ORM", not "an ORM"); record why over what; include
rejected alternatives; honest two-sided consequences; two-minute read;
present tense ("we use X"). Don't: record trivia (naming/formatting);
essay context (>10 lines is too long); omit alternatives ("we just picked
it"); backfill without marking original date/reconstructed rationale; let
superseded records go stale without forward links.

## Categories

| Category | Examples |
|---|---|
| Technology | Framework, language, database, cloud provider |
| Architecture patterns | Monolith vs microservices, event-driven, CQRS |
| API design | REST vs GraphQL, versioning, auth mechanism |
| Data modeling | Schema, normalization, caching strategy |
| Infrastructure | Deployment model, CI/CD, monitoring stack |
| Security | Auth strategy, encryption, secret management |
| Testing | Framework, coverage targets, E2E vs integration balance |
| Process | Branching, review process, release cadence |

## Edge cases and verification

Two decisions in one discussion → two ADRs, cross-linked. Decision reversed
before acceptance → edit the proposed ADR; after acceptance → new ADR
superseding it, old status line updated. Numbering collision from parallel
branches → renumber the later-merged record and fix index + links. Verify:
format complete, alternatives real, consequences two-sided, status/date/
deciders set, index matches files, superseded records point forward,
deciders approved the text. A decision nobody can find in the index does
not exist for the next engineer — that is the failure this skill prevents.
