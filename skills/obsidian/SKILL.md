---
name: obsidian
description: Capture, link, organise and retrieve notes in Obsidian Flavored Markdown — wikilinks, callouts, frontmatter, tags, index notes, Bases views, and visual canvases. Use whenever the user asks to take a note, save something for later, organise their notes or vault, link notes together, find a note they wrote, build a mind map or canvas, make a daily note, turn a web page or data into notes, or set up a Bases view. Do NOT use for a quick fact that needs no saving (just answer), for editing a Google Doc/Sheet/Slides file the user named (use the google-workspace skill), or for durable facts about the user themselves (those go in memory, not in a note).
---

# Obsidian (Muse)

Write notes the user can keep, find again, and open in Obsidian — using Muse's own note stores, one dedicated agent per aspect.

## Where notes live (be honest about this)

Muse does not run an Obsidian vault. Say where a note actually went; never claim it is "in Obsidian" when it is not.

- **Local notes:** Markdown files under `~/workspace/notes/`, organised by topic or project. These are Obsidian-compatible `.md` files — wikilinks, frontmatter and callouts all work when the folder is opened as a vault.
- **Google Docs / Drive:** notes the user already keeps as Docs, or notes they want in Drive. Find with the Drive connector, edit with the Docs connector (see the google-workspace skill).
- **Notion:** pages and databases in the user's Notion workspace, via the Notion connector.
- **Durable facts about the user** (preferences, decisions, people, commitments): these are memory, not notes — `muse.memory_search` first, and record them in `~/memory/` via the memory system, never as a loose note.

When the user names a notebook, note or document, look where they keep notes before creating anything. If several places are plausible, ask one short question. If a note cannot be found, say where you looked before offering to create one.

## How it works — one agent per aspect

Dispatch one `subagent.spawn` per aspect, brief = the sub-skill file path + full task context (subagents don't inherit context). A subagent's "success" report is never evidence on its own — read the note back before reporting it done.

| The user asks for | Dispatch | It does |
|---|---|---|
| Take a note, save something, write a note | `skills/note-writing/SKILL.md` | Capture in Obsidian Flavored Markdown, frontmatter, save to the right store, read back |
| Link notes, find a note, organise the graph | `skills/linking-graph/SKILL.md` | Wikilinks, backlinks, index notes, rename/move repair, retrieval |
| A table / board / view of notes | `skills/bases-views/SKILL.md` | Real `.base` YAML (filters, formulas, views) or an index note when working in Muse's stores |
| A mind map, flowchart, visual canvas | `skills/canvas/SKILL.md` | JSON Canvas: nodes, edges, groups, colours, layout, validation |
| A daily note, today's capture | `skills/daily-notes/SKILL.md` | Dated daily file, template, roll tasks forward, link the day's notes |
| Many notes from a table, or a web page into a note | `skills/batch-notes/SKILL.md` | CSV/JSON → notes via script (dry-run first); page → note via browser.open |
| Obsidian CLI, Sync or Publish | `skills/vault-ops/SKILL.md` | Exact commands for the USER to run in their own terminal; safety rules |

## When NOT to use

- A quick fact that needs no saving — just answer it.
- Editing a Google Doc, Sheet or Slides file the user named — use the google-workspace skill.
- Durable facts about the user — those go in memory (see above).
- A document, deck or spreadsheet deliverable — build it as an artifact, not a note.

## Rules that never bend

- Read before writing. Never change a note you have not read in this task.
- Notes are plain Markdown with Obsidian Flavored Markdown syntax — no proprietary formats, no tool that only exists in Obsidian.
- Never invent a note's location. Say where it actually lives.
- Keep quoted text apart from the user's own words, and keep sources attached to claims.
- Do not delete a note permanently without the user's explicit yes; prefer trash, and say it can be restored.
- Never ask for the user's Obsidian password, and never claim a sync happened.

## Related skills

- Knowledge organisation: `~/.claude/skills/knowledge-organization/SKILL.md`
- Google Workspace: `~/.claude/skills/google-workspace/SKILL.md`
- Deep research: `~/.claude/skills/deep-research/SKILL.md`
- Notion: `/opt/hatch/connectors/notion/CONNECTOR.md`
- Google Docs: `/opt/hatch/connectors/google_docs/CONNECTOR.md`
- Google Drive: `/opt/hatch/connectors/google_drive/CONNECTOR.md`
