# Knowledge layers, ingestion, and sync in detail

## The live-workspace model

Code lives in real cloned repos; active execution context lives where the
work is tracked (GitHub, Linear, repo-local working-context files); broader
human-facing notes live in a non-repo context/archive folder; durable
cross-machine memory belongs in the knowledge base — not in a shadow repo
workspace that pretends to be the code. Most knowledge messes start by
violating one of those four placements.

Trigger phrases that mean "run this skill", not "answer from memory":
"save this to KB", "sync knowledge", "what do I know about X", "ingest this",
"update the knowledge base", plus any save/organise/sync/dedupe/search task
that spans more than one store.

## Six layers and what each is for

| # | Layer | Typical home | Holds | Rule |
|---|---|---|---|---|
| 1 | Active execution truth | GitHub issues/PRs/discussions/release notes; Linear issues/projects/docs | current operational state of the work | if it changes a plan, roadmap, rollout, or release, it goes here first |
| 2 | Agent quick memory | `~/.claude/projects/*/memory/` (markdown + frontmatter; user/feedback/project/reference types) | preferences, feedback, project context | auto-loaded at session start; keep concise |
| 3 | Structured graph | MCP memory server (`create_entities`, `create_relations`, `add_observations`, `search_nodes`) | entities and relationships, semantic search | cross-session, queryable; facts about named things |
| 4 | Durable document store | knowledge-base git repo | curated notes, session exports, synthesised research, operator memory, long-form docs | preferred cross-machine home for non-repo-owned content |
| 5 | External data store | Supabase / PostgreSQL | structured data, large documents, full-text search | when it needs SQL or is too large for memory files |
| 6 | Local context/archive | plain folder outside repos | human notes, archived gameplans, local media, temporary non-code docs | writable for storage; never a shadow code workspace, never repo truth |

Short/medium/long shorthand: in-session task list (TodoWrite) for the
session; project memory files for cross-session recall; GitHub/Linear/KB for
the long term; MCP graph (`mcp__memory__create_entities` etc.) as the
semantic layer over all of it.

## Classification table (ingestion step 1)

| Knowledge type | Primary home | Also |
|---|---|---|
| Business decision | memory file (project) | MCP entity/observation |
| Roadmap / release / implementation state | GitHub + Linear first | local note only if it still adds value |
| Personal preference | memory file (user/feedback) | — |
| Reference info | memory file (reference) | MCP memory |
| Large document | external store | summary + pointer in memory |
| Conversation/session | KB repo | short summary in memory |

Worked example: a 40-page vendor security whitepaper → PDF/text in the
external store (or KB repo if no DB), a five-line reference memory ("Vendor X
SOC 2 Type II, report dated …, stored at …"), and, only if it changes an
active rollout, a comment on the tracking issue. Three pointers, one body.

Counter-example: pasting the same roadmap paragraph into a memory file, a KB
note, and a Linear doc. Within a month they disagree and nobody knows which
is live. One canonical home per fact set; everywhere else a link.

## Dedupe before writing (step 2)

Search memory files for the key terms; query MCP memory; check GitHub/Linear
before creating a local note about active work. Match on identifiers (issue
number, URL, entity name) as well as words — titles drift, identifiers don't.
Near-duplicate found → update it and note what superseded what; never create
a rival copy. Then store (step 3: quick memory always updated for recall,
MCP for searchability/relations, tracker first for live truth, KB commit for
durable long-form) and index (step 4: summary/index files, tags).

Frontmatter discipline for knowledge files:

```yaml
---
name: billing-db-decision
type: project            # user | feedback | project | reference
description: Postgres chosen for billing; rationale and revisit trigger
updated: 2026-01-15
tags: [billing, database]
source: https://…        # provenance, where applicable
---
```

Naming: lowercase-kebab-case filenames; tags drawn from the existing
vocabulary (inventing `db`, `database`, and `datastore` as three tags makes
all three useless). Archive rather than letting files grow unbounded —
a 3,000-line memory file is loaded every session and read by nobody.

## Sync operations

- **Conversation sync:** periodically export Claude/Codex/other agent session
  files into the KB repo, generate a session index for browsing, commit and
  push. Index entries carry date, project, and one-line topic so retrieval
  doesn't require opening transcripts.
- **Workspace state sync:** mirror important config/scripts to the KB with
  directory maps; redact sensitive config *before* committing; track changes
  over time. The KB/archive is not the live code workspace — sync is a
  mirror, not a move.
- **GitHub/Linear sync:** when information affects active execution, update
  the issue/PR/discussion/release notes or attach docs to Linear first;
  mirror locally afterwards only if the mirror adds value.
- **Cross-source sync:** pull Claude/ChatGPT/Grok conversation exports,
  browser bookmarks, and GitHub activity events into one place; write a
  status summary; commit and push.

Sync safety rules beyond the basics: dry-run and report
creates/updates/conflicts before applying; make re-runs idempotent via stable
IDs or content hashes; deletions tombstone by default and propagate only with
explicit approval; "newest wins" is wrong for decisions — flag conflicts for
a human. Verify a sync by re-running it and expecting zero changes.

## Retrieval and contradiction handling

Search across layers, rank by authority then recency (tracker > KB >
quick memory for project state; quick memory first for preferences), cite
layer + date, and surface contradictions instead of silently picking one:
"Memory says Postgres (Jan); the March ADR says CockroachDB — the ADR wins
for current state." If nothing is found, name the layers searched so the
user knows whether to look elsewhere or supply the fact.

## Redaction checklist before anything reaches git

API keys, passwords, tokens, session cookies, private URLs with embedded
credentials, personal data not needed for the note, customer data. Scan the
diff, not just the new file — syncs move old content into new places.
Secrets never enter any layer, including the vector/graph store: indexing a
secret makes it retrievable by every future query.

## Quality gate (all must hold)

No duplicates created · sensitive data redacted from git-tracked files ·
indexes/summaries updated · correct layer chosen for the data type ·
cross-references added where relevant · retrieval test: one realistic query
finds the item by the words a future searcher would use.
