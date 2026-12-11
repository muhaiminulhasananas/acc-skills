---
name: linking-graph
description: Link notes together and find notes again — wikilinks, backlinks, index notes, rename/move repair, and retrieval across local notes, Drive, Notion and memory. Use whenever the user asks to link notes together, find a note they wrote, organise their notes or vault, or see what connects to a note. Do NOT use for writing a new note (use note-writing), for a Bases view (use bases-views), or for durable facts about the user (those go in memory).
---

# Linking & Graph (Obsidian)

Notes are only useful if they can be found again and if they point at each other. This phase makes the graph work.

## 1. Retrieve — find it again

Search in this order, and say where you looked before offering to create a note:

- `muse.memory_search` for facts about the user, their projects, or things already discussed.
- Drive search / Notion search for notes in connected stores.
- Local notes: `grep -ri "words" ~/workspace/notes/` by title, tag, or words. Try title variants and other locations if the first search misses.
- An index note for the topic, or a few consistent titles and tags, often fixes retrieval without a large migration. An export can be enough for analysis without moving the originals.

## 2. Link — connect notes to each other

- Link related notes with `[[wikilinks]]`. Use the file name as the link target, never an alias alone.
- When a note is created, link it from an index note for its topic, so it is findable later. Keep the link both ways: the index lists the note, and the note links back to its index.
- Embeds (`![[Note]]`, `![[Note#Heading]]`) pull another note's content inline — use them for a section the user wants to see in place, not for a passing reference.

## 3. Index notes — one per topic

```markdown
---
title: ShopExample — Index
date: 2026-11-15
tags:
  - shop-example
  - index
---

# ShopExample — Index

## Decisions
- [[SME grant form verified]] — 2026-11-15

## Open questions
- [[Gazipur buffer amount]] — undecided

## Sources
- [[Claude import 2026-11-15]]
```

Rules: one per topic, kept current when a note is added or a decision changes, and linked from the notes it lists so the graph works in both directions.

## 4. Rename / move — repair the links

- When renaming or moving a note, update the links that point to it: grep the notes folder for `[[Old Name]]` and fix each one.
- Prefer Obsidian's own rename/move (see vault-ops) when the user runs the desktop app, so Obsidian updates links automatically. When working on files directly here, do the grep-and-fix pass yourself and verify no `[[Old Name]]` references remain.
- Keep moving, copying, trashing and permanent deletion distinct. Never delete a note permanently without the user's explicit yes; prefer trash, and say it can be restored.

## 5. Organise — structure that survives

- Organise around how the notes will be used: by project, topic, or decision. Keep current guidance apart from history and unresolved ideas.
- Use folders for broad topics, tags for cross-cutting labels, and one index note per topic.
- Look at a few representative notes before reorganising, and keep a structure that already works. Show the proposed structure first for a large change.
- After an interrupted change, check what was saved before repeating it, then verify the main links.

## Return contract

Return: what was linked or found (note titles + where they live), the index note updated if any, and any links repaired. If a note could not be found, list every place you searched.
