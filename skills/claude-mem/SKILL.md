---
name: claude-mem
description: Search your persistent memory and remember across sessions — recall what was decided, done and promised in past sessions, and save what matters before it is forgotten. Use whenever the user asks about past work, a previous decision, something they told you before, a person or group, a deadline, a commitment, or "do you remember…?" — and whenever a turn produces a durable fact, preference, decision, correction or commitment. Do NOT use for a one-off question with no history, a live fact that changes (prices, availability, account state — check the live source), or as a substitute for reading the file, message or record the user pointed at — memory is a recall aid, not the source.
---

# Claude-Mem (Muse)

Persistent memory across sessions — Muse's own version of what claude-mem does for Claude Code. The GitHub original runs an observer service that watches sessions and writes observations into a local SQLite database behind an MCP server. None of that exists here, and none of it is needed: Muse already keeps durable memory in `~/MEMORY.md` and `~/memory/`, searchable with `muse.memory_search`. This skill teaches how to use that memory well: recall before answering, save before forgetting, and never invent from a vague recollection.

The original's best ideas, kept and translated: every session starts from a short **index** of what matters and pulls in details only on demand; recall is **layered** (search → timeline → details); observations are **typed** so the needles surface first; and memory has **strength** — what gets reused stays, what goes stale fades.

## Dispatch — one agent per aspect

| Aspect | Sub-skill | Run when |
|---|---|---|
| Recall | `skills/recall/SKILL.md` | Anything about prior work, decisions, dates, people, preferences, or "do you remember…?" |
| Capturing | `skills/capturing/SKILL.md` | A turn produces a durable fact, preference, decision, correction or commitment |
| Reconciling | `skills/reconciling/SKILL.md` | Memory and the current conversation disagree, or the user asks "how do you know that?" |
| People | `skills/people/SKILL.md` | Before acting or writing about a person or group |
| Pruning | `skills/pruning/SKILL.md` | Memory looks stale, thin, or conflicted — or the user asks to forget something |

Dispatch with `subagent.spawn`, brief = the sub-skill file path + the full task context (subagents don't inherit context). Sequential aspects wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify against the cited memory lines before acting on it.

## The memory system (what exists, where it lives)

- `~/MEMORY.md` — curated long-term memory: durable facts, preferences, commitments. Tight, not a diary.
- `~/memory/<date>.md` — daily logs: what happened, in date order. Raw detail lives here — this is the timeline.
- `~/memory/people/<name>.md` and `~/memory/groups/<name>.md` — one page per person or group, with an `INDEX.md` in each directory listing them closest to the user first.
- Tools: `muse.memory_search` (search snippets with paths and line numbers — the compact index), `muse.memory_get` (read the full lines — the details, only for filtered results), `muse.memory_explain` (where a claim came from, what replaced what).
- Memory files are read-only for you through these tools. If work turns up something worth recording, note it in your final report — do not edit the memory files directly.

## When to use

- The user asks about past work, a previous decision, something they told you before, a person or group, a deadline, a commitment, or "do you remember…?"
- A turn produces a durable fact, preference, decision, correction or commitment — save it before the turn ends.
- A fact in the conversation conflicts with what memory says — reconcile before answering.
- Before acting or writing about a person or group — read their page first.

## When NOT to use

- A one-off question with no history — just answer it.
- A live fact that changes (price, stock, availability, account state, schedule) — check the live source; memory is a recall aid, not live data.
- As a substitute for reading the actual source: if the user points at a file, a message, or a record, read that — do not quote memory about it.

## Rules that never bend

- Search memory before answering anything about prior work, decisions, dates, people, preferences, todos or the user's history. Never answer from what you merely seem to remember.
- A single memory hit is not proof. Check the cited source before acting on it.
- Never present a new inference as what happened. If memory doesn't have it, say so — don't fill the gap from a vague recollection.
- Memory is personal to the user. Keep it out of anything shared — never volunteer private details into a search query, a form field, a file, or a message to anyone else.
- Never save passwords, tokens, PINs, OTPs, verification codes, or any secret — to memory, a file, or a log. If a turn involved a secret, record only that the step happened, never the value.
- When the user explicitly asks you to forget something, follow the forget skill — remove it from memory, its copies, and any work that could bring it back.

## Tool map (Muse)

- `muse.memory_search` — recall: search first, 2–3 phrasings, first one closest to the user's wording.
- `muse.memory_get` — read the full cited lines.
- `muse.memory_explain` — provenance: where a claim came from, what replaced what.
- `~/MEMORY.md`, `~/memory/*.md`, `~/memory/people/`, `~/memory/groups/` — the memory itself.
