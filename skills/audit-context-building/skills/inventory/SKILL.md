---
name: audit-context-building-inventory
description: "Use first in any audit-context-building run: map the whole context surface for the task — static items, dynamic items, and dropped items — estimate each item's size with the basis stated, and pick the effort tier. You do no analysis of content and no fixing."
---

# Inventory (Audit Context Building, Phase 1)

Your job: map what the context is made of, before anyone judges it. You return
an inventory the later phases analyse. You do no content analysis, no verdicts,
no fixing.

## What you receive

The task as asked, the target mode (A — agent-task context, or B — code audit),
the scope (one task, one session, one repo, one codebase path), and today's date.

## Steps

### 1. List the static items

Static items are loaded for every turn or every session in this scope, whether
the task needs them or not. For Mode A, check each of these and record present /
absent, location, and size in lines:

- System prompt and injected identity files (`~/SOUL.md`, `~/USER.md`,
  `~/IDENTITY.md`, `~/AGENTS.md`, `~/TOOLS.md`).
- Durable memory (`~/MEMORY.md`, dated `~/memory/*.md` notes, people and group
  pages under `~/memory/people/` and `~/memory/groups/`).
- Always-loaded skills and their descriptions (the skill inventory the router
  sees), plus any goal files (`~/workspace/goals/<goal-slug>/GOAL.md`).
- Connector and tool schemas available in the session.

For Mode B, static items are the repo's always-read docs: root `README.md`,
`CLAUDE.md` / `AGENTS.md` files, contribution guides.

### 2. List the dynamic items

Dynamic items were loaded for this task only. For each one record: what it is,
where it lives (file path, message reference, URL), when it was loaded, and its
size.

- Files read (`muse.read` targets, whole or by section).
- Tool outputs already produced (search results, command output, connector
  results) — record the command or query that produced each, not only its
  content.
- Conversation history that matters: decisions, constraints, promises, and the
  most recent turn's observations.
- Web pages fetched (`browser.open` targets, copied verbatim from tool results).
- Sub-agent briefs sent and handoffs received, with the files each one read.

### 3. List the dropped items

Dropped items are context that was available and was not loaded, or was loaded
and then removed (masked, compacted, summarised). For each one record: what it
is, where the full content lives, and why it was dropped (never loaded, masked,
compacted away, summarised by the runtime). A dropped item with no recorded
reason is itself a finding for the next phase — record the reason as
`unknown, reason not recorded`.

### 4. Estimate sizes — with the basis stated

Muse has no exact token counter. Estimate, and always show the basis:

- Files: `muse.exec` with `wc -c <file>`, then divide: English ≈ 4 characters
  per token, Bengali script ≈ 2–3 characters per token.
- Conversation turns: count characters the same way, or estimate ~150 tokens
  per short turn, ~500 per long one.
- Tool outputs: use their actual character count when already produced.
- Never claim an exact count. Every number carries "≈" and its basis.

### 5. Pick the effort tier

- **light** — one short task, one suspect item, estimated total fits easily:
  inventory + item-analysis on the suspect items only + short report.
- **standard** (default) — a real multi-step task, or a conversation already
  long: all 5 phases, item-analysis fans out per high-weight item.
- **deep** — a long multi-agent run, a whole-repo context audit, or a codebase
  audit: all 5 phases + a second cross-cutting pass after fixes.
- **Weekly budget check (the user):** tokens restart weekly. If the estimate does
  not fit what is left this week, say so now and offer the choice: shrink the
  audit or wait for the restart. Never start a deep audit that cannot finish.

### 6. State the stop conditions

Write them down before analysis starts: inventory incomplete (a location cannot
be read), estimate exceeds the weekly remainder, a requested scope file does not
exist. When one hits, the run stops cleanly, reports where the work stands, and
says what is needed to continue.

## Return contract

Return exactly this, nothing else:

- **static[]:** each with `item`, `location`, `lines`, `est_tokens`, `basis`,
  `present`.
- **dynamic[]:** each with `item`, `location`, `loaded_when`, `chars`,
  `est_tokens`, `basis`.
- **dropped[]:** each with `item`, `location`, `reason`.
- **est_total_tokens:** the sum, with "≈" and the basis.
- **effort_tier:** light / standard / deep, with one line why.
- **weekly_fit:** fits this week's remaining tokens / does not fit — shrink or
  wait / unknown (and what would settle it).
- **stop_conditions:** the list from step 6.
- **out_of_scope:** anything the inventory does not cover, so later phases
  don't drift into it.

## Rules

- An estimate without a basis is a guess — show the basis or say "unknown".
- Never cut the task goal, a user constraint, a promise, or an active error
  from the inventory to make the numbers fit. If the essentials alone exceed
  the budget, say so and pick: shrink the audit, partition it, or wait.
- Never pad the inventory with items the task never touched. An item that was
  never loaded and never considered for loading does not belong here.
- No content analysis, no verdicts, no fixing — that is the next phases' job.
- Never write a secret, token, or password into the inventory. If an item
  contains one, record only that a credential exists and where it is stored.
