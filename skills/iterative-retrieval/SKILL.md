---
name: iterative-retrieval
description: Progressively refine context retrieval for a subagent or a fresh session that lacks needed background — dispatch, evaluate relevance, refine queries, and loop until context is sufficient. Use when first-pass search returns too much noise or misses the key files, decisions, or history.
---

# Iterative Retrieval

One search rarely lands the right context: too broad drowns the agent, too
narrow misses the deciding file. Loop deliberately instead of guessing.

## The loop
1. **Frame the need.** Write the concrete question the context must answer
   ("which module owns token refresh, and what broke last time?"), plus a
   budget: max files, max tokens, max rounds (default 3).
2. **Dispatch broad.** Search with 2–3 phrasings (code identifiers, error
   strings, domain synonyms) across code, docs, issues, and history. Prefer
   high-recall sources first: grep/ripgrep, symbol search, recent commits.
3. **Evaluate each hit.** Score: directly answers / useful background / noise.
   Note *why* — file role, recency, authority (source code > docs > comments
   > chat). Discard noise explicitly so it is not re-fetched.
4. **Refine from evidence.** Extract new identifiers from good hits (function
   names, config keys, ticket ids, authors) and search those. This is where
   the real context usually appears: the first pass finds the door, the
   second finds the room.
5. **Loop or stop.** Stop when the framing question is answerable with
   citations, or when a round adds <10% new relevant material. If stuck after
   budget, report what is known, what is missing, and the best next query —
   do not fabricate the missing context.

## Handoff format
Give the receiving agent a compact brief, not a dump:
- Answer-shaped summary (5–10 lines).
- Key sources with paths/links and one-line relevance each.
- Decisions and constraints already made (so they are not re-litigated).
- Known unknowns and dead ends already searched.

## Example
Bug: "exports time out." Round 1: grep `export` → 400 hits, noise. Evaluate:
`ExportJob` + timeout config look central. Round 2: search `ExportJob`,
`EXPORT_TIMEOUT`, recent commits touching both → find a chunk-size change last
week. Round 3: that PR's discussion reveals the intended batch limit. Brief
cites the job file, config, and PR; unknown: production chunk size value.

## Pitfalls
- Pasting entire files when 30 relevant lines suffice.
- Treating stale docs as truth over current code; check dates.
- Endless looping for completeness when the task only needs "good enough".
- Losing provenance: every claim in the brief should point at a source.

## Verification gate
Framing question answered or explicitly unanswered; each brief claim cited;
searched-and-rejected paths listed; context fits the stated budget; receiving
agent could act without re-running the same searches.

## Reference

See [references/retrieval-loop.md](references/retrieval-loop.md) — four-phase loop mechanics, relevance bands, refine/loop code shape, worked examples, handoff format. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
