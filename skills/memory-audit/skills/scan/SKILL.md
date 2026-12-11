---
name: memory-audit-scan
description: Phase 1 of memory-audit — inventory every memory file, extract discrete checkable claims with file:line anchors, collect cross-file conflicts, and find missing coverage.
---

# Scan (Memory Audit, Phase 1)

List everything there is to audit, then break it into claims small enough to check. A claim is any statement in a memory file that reality could confirm or deny.

## Inputs

- Scope: full audit (default), or a single topic — one person, one project, one date range.
- The memory system: `~/MEMORY.md`, `~/memory/<date>.md`, `~/memory/people/`, `~/memory/groups/`.

## Steps

1. **Inventory.** List every memory file in scope with path, section, and line count. `~/MEMORY.md` first, then the dated logs in scope, then the people/group pages. If zero files are found, say so and stop — do not invent memory to audit. Files under `~/memory/bank/` and `~/memory/index/` are runtime-managed: list them as present but out of scope, never audit-edited.
2. **Read every file in full before extracting anything.** Do not skim and pattern-match. Use `muse.read` for the files; use `muse.memory_search` only to find claims across files by topic, never as a substitute for reading the file.
3. **Extract claims.** Parse each file into discrete, individually-testable claims, numbered `C1…Cn` in file order, each with a `file:line` anchor. Split compound sentences ("exams on 30 November, targeting 90%") into one claim each. Keep the claim text as a faithful short quote, not a paraphrase. Do not manufacture claims from headings, code fences, or frontmatter.
4. **Type each claim** using the taxonomy (verify uses it for half-lives and recipes):
   - `PATH` — a file or directory exists ("forms under `~/workspace/user/files/`").
   - `STATE` — a project or task state ("still to check", "pending", "unanswered", "project finished").
   - `FACT` — another checkable assertion ("GitHub connected as example-owner", "no Supabase connector exists").
   - `PERSON` — a fact about a person (birthday, email, phone, relationship, nickname).
   - `DATE` — a deadline or event date ("exams on 30 November 2026", "request expires 20 Nov 2026").
   - `COMMITMENT` — an open promise, decision or follow-up ("signature still to check", "recalculate §12 first").
   - `PREFERENCE` — a user-stated preference or rule ("call him the user", "never use 👍"). Preferences are OPINION-like: never judged true or false, only flagged when a newer user statement contradicts them.
   - `SOURCE` — the claim's own cited source ("found 2026-11-11", "told 2026-11-13", "calendar event …"). A claim with no source parenthetical is flagged WEAK SOURCE; a claim with no source at all is flagged NO SOURCE.
5. **Collect cross-file conflicts during extraction.** The same fact asserted differently in two memory files (MEMORY.md says the partner email is X, a people page says Y) is automatically a finding, whichever one is right. Number them `X1…Xn`, outside the claim counts, each with both `file:line` citations.
6. **Find missing coverage.** Check for:
   - A durable fact in a dated log never promoted to `MEMORY.md` (it will be lost in the timeline).
   - A person named in `MEMORY.md` with no page under `~/memory/people/`.
   - An open `COMMITMENT` in `MEMORY.md` with no tracked item or goal entry behind it.
   - A `MEMORY.md` line that belongs in a dated log (raw detail) or a people page (pointer-not-copy bloat).

## Return contract

Return to the coordinator, in a few lines plus the claim list:

- `inventory:` one line per file — path, lines, in scope or out of scope.
- `claims:` `C1…Cn` — each: type, faithful quote, `file:line`, source note (cited / weak / none).
- `conflicts:` `X1…Xn` — each: the two assertions with both `file:line` citations.
- `missing:` each missing-coverage item with its location.
- `not_audited:` any file that failed to read, with the reason — never counted as clean.
- `counts:` claims by type, conflicts, missing items.

## Rules

- Read every file before reporting anything.
- A claim is one checkable thing. Split, never blend.
- Never extract claims from headings, code fences, or the audit's own notes.
- Preferences are never judged — only a newer user statement can contradict one.
