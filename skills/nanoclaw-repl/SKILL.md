---
name: nanoclaw-repl
description: Operate and extend NanoClaw, a zero-dependency session-aware REPL with persistent markdown-backed sessions — model switching, skill loading, branching, cross-session search, compaction, metrics, and export via slash commands. Use when running scripts/claw.js or resuming, branching, compacting, searching, or exporting a NanoClaw session.
---

# NanoClaw REPL

NanoClaw is a small, zero-dependency REPL (`scripts/claw.js`) whose sessions persist as markdown files. That design is the point: sessions are readable, diffable, and portable without a database. Operate it in ways that preserve those properties.

> Command details below describe the intended surface; confirm exact syntax with the REPL's own help command in the version you're running before scripting against it.

## Command surface

| Command | Purpose |
|---|---|
| `/model` | Switch the active model for the session |
| `/load` | Load a skill into the session |
| `/branch` | Fork the session at the current point |
| `/search` | Search across past sessions |
| `/compact` | Summarise history to reclaim context |
| `/metrics` | Session usage/size metrics |
| `/export` | Export the session (md/json/txt) |

## Operating workflow

1. **One session, one task.** Start (or resume) a session scoped to a single piece of work; mixed-topic sessions compact badly and search poorly. Name/identify sessions so `/search` results are recognisable later.
2. **Branch before risk.** Before a high-risk change of direction — a destructive refactor plan, an experiment that may pollute context — `/branch` so the clean line survives. Note in the branch why it exists.
3. **Load skills deliberately.** `/load` only what the task needs; every loaded skill spends context. Unload/restart rather than accumulating.
4. **Compact at milestones, not mid-thought.** After a decision is settled or a phase completes, `/compact` and verify the summary preserved decisions, open questions, and file references before continuing. Compaction is lossy — export first if the full history matters.
5. **Export before sharing or archiving.** `/export` to md for humans, json for tooling. Review exports for secrets/personal data before they leave your machine — session files contain whatever was pasted into them.
6. **Check `/metrics`** when responses slow or context feels crowded; size growth usually means it's time to compact or branch.

## Extending NanoClaw

- **Zero external runtime dependencies** is a hard constraint: use Node built-ins only. A feature needing a package is a design discussion, not a quick add.
- **Markdown-as-database compatibility:** session files must stay human-readable and parseable by the existing format; new metadata goes in clearly delimited sections, and old session files must still load (test with a pre-change session).
- **Deterministic, local command handlers:** slash commands do the same thing every time, without network calls or hidden state. Anything model-dependent belongs in the conversation, not the command layer.
- **Fail visibly:** unknown commands, bad arguments, and corrupt session files produce clear errors and leave the session file untouched — never truncate or "repair" silently.
- Write changes so a crashed process can't corrupt the session: append/atomically replace rather than rewriting in place where feasible.

## Verification gate

- [ ] Session resumed/branched/compacted as intended; summary checked against decisions made.
- [ ] Export reviewed for secrets before sharing.
- [ ] Extension keeps zero dependencies and loads old session files.
- [ ] New/changed commands behave deterministically and error clearly on bad input.
- [ ] Session file intact after a simulated crash/interrupt during write.

## Pitfalls

- One mega-session for everything, then compaction that loses the thread.
- Branching without noting why — a folder of mystery forks.
- Loading every skill "just in case" and starving the context.
- Adding a dependency for a small convenience and breaking the portability premise.
- Sharing a raw session/export without scanning it for credentials or personal data.
