---
name: handoff
description: "Use when a long session is ending, context is about to compact, or work must travel to a new session, a subagent, a side chat, a colleague, or a different harness — write a handoff document so the next session picks up exactly where this one left off, with decisions and evidence, done vs open work, blockers and what unblocks them, and the exact next action, in one tight file. Do NOT use for a trivial task, when the same session is continuing, or as a substitute for saving durable facts to memory or tracking an open commitment."
---

# Handoff (Muse)

A handoff document is a **portable file**, not a summary pasted into chat. It exists for one reason: the work has to *travel* — to a fresh session, a subagent, a side chat, a colleague, or a different harness — and the next agent cannot see this conversation. If nothing is travelling, you do not need a handoff: staying in the session, the todo list, and memory already cover it, and this environment compacts long conversations on its own.

The document carries the **live thread only**: what is in flight, why, what is decided, what is open, and what happens next. It never copies what already lives somewhere durable. It references specs, plans, decisions, issues, commits, and files by path or URL instead of duplicating them — a second copy drifts, and a drifting copy becomes a false premise for the next session.

## The loop

1. **Collect** — gather the raw material: decisions, completed work, open work, blockers, next step, file paths, and the stated purpose of the next session.
2. **Distill** — sort it into decided / done / open / blocked, downgrade anything unverified, cut anything already recorded elsewhere.
3. **Write** — write the tight document to the workspace handoffs directory and give the next session its purpose, suggested skills, and exact next action.
4. **Verify** — read the document back, check every identifier against its source, confirm no secret leaked, confirm it is shorter than the work it summarizes.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order where one needs the previous result. A subagent's "success" report is never evidence on its own — verify the written file on disk before handing it over.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Collect | `skills/collect/SKILL.md` | Gather decisions, done/open work, blockers, next step, paths, next-session purpose |
| 2. Distill | `skills/distill/SKILL.md` | Sort decided/done/open/blocked, downgrade unverified claims, cut duplicates |
| 3. Write | `skills/write/SKILL.md` | Write the tight document, suggested skills, exact next action |
| 4. Verify | `skills/verify/SKILL.md` | Read-back check, identifier check, secret check, length check |

## Where the document lives

`~/workspace/handoffs/<slug>-<YYYY-MM-DD>.md` — in the workspace, durable, findable. **Never `/tmp`.** The original skill's most-reported problem was writing to the temp directory and the file vanishing between sessions or on reboot. A handoff is a document in transit, but transit here means "until the next session starts" — and the next session may start tomorrow. If the handoff is for a colleague or a different machine, upload or send the file; do not paste its contents into a shell command, which mangles backticks and `$(...)`.

## What a handoff is not

- **Not memory.** Durable facts, preferences, decisions that stay true, people, and standing rules belong in `~/MEMORY.md` via memory-curator — not in a handoff. A handoff is about one piece of work in flight and is useless once that work lands. If a fact will still be true next month, it belongs in memory, not here.
- **Not a task list.** Open commitments with deadlines belong in the todo/tracking system. A handoff *points at* the tracked item; it does not replace it.
- **Not a compact.** Compaction compresses this context and continues in a fresh window in the same session. A handoff is for when the work leaves this session entirely.
- **Not a fork.** A fork or a fresh subagent inherits an exact copy of the context; a handoff is a *targeted* compression aimed at a stated next task. Where a fork will do (same machine, same harness, same directory), a fork is less work. The file is the better choice when the destination is somewhere the fork cannot go.

## Rules that never bend

- **Never invent progress.** A step is done only when a result said it finished, not when it was started or queued. Unfinished work stays open, with the exact next action named.
- **Downgrade the unverified.** A confident claim the session never verified ("X isn't built", "Y is done") is written as an assumption, with what would confirm it. The next agent trusts the document and does not re-check it — a belief written as a fact becomes a false premise for everything that follows.
- **Reference, never copy.** Specs, plans, decisions, issues, commits, diffs, and files are referenced by path or URL. Copying them makes two versions that drift.
- **Redact secrets, always.** Passwords, tokens, PINs, OTPs, verification codes, card details, government IDs, and personal identifiers never go in the document. If a step involved a secret, record only that the step happened, never the value.
- **Shorter than the work it summarizes.** A handoff longer than the conversation it came from has failed. Cut ruthlessly: if the next session does not need it to act, it does not go in.
- **Tailor to the next session's purpose.** The user (or the situation) states what the next session is for; the document keeps the reasoning that bears on *that* and drops the rest.
- **Identifiers are copied, never recalled.** Names, paths, IDs, numbers, and URLs are copied character-for-character from the source — a tool result, a file, or the conversation — never written from memory.

## Example

The user ends a long evening session after approving 14 skill builds; 10 are built, 4 are still running as subagents, and the next session must report the last 4 and update the total. The handoff says: decided — all 14 approved, batch order 5/5/4; done — batches 1 and 2 (10 skills, names listed, each validated); open — batch 3, 4 named skills, agent IDs listed, todo item named; blocked — nothing; next action — when each batch-3 handoff arrives, verify the files on disk, run the validator, report one Bengali message per skill, then update the total to 50. It references `~/.claude/skills/` by path and does not re-paste any skill content.

## Example 2 — forking a side task mid-work

Deep in a design conversation about ShopExample's launch sequence, the user asks a question only running code will settle: how long does a rider actually take from example-city to Mohammadpur at 6pm? The session stays live; a second agent takes the fork. The handoff for the fork says: purpose — measure the rider travel time, nothing else; decided — the route, the time window, the measurement method; done — nothing yet; open — run the measurement and report the time with the method; suggested skills — none, it is a measurement task; next action — return one number (minutes) plus how it was measured. The fork returns the answer, the original thread references the handoff file, and nothing is re-explained.

## Communicating with the user

Tell the user the file path when the document is written, in one line, in the user's language. Do not paste the whole document into chat — the file IS the delivery. If something in the session was unverified or contradictory, say so when handing over, not buried in the file.
