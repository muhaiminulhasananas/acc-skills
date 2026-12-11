---
name: note-writing
description: Capture a note worth keeping in Obsidian Flavored Markdown — frontmatter, wikilinks, callouts, highlights, math, diagrams, footnotes — and save it to the right store. Use whenever the user asks to take a note, save something for later, or write something down. Do NOT use for finding or linking existing notes (use linking-graph), for a Bases view (use bases-views), or for a quick fact that needs no saving (just answer).
---

# Note Writing (Obsidian)

Write the note, save it where it belongs, read it back to prove it saved.

## 1. Find the note's home first

- Check `muse.memory_search` first when the note is about the user, their projects, or something already discussed — the answer may already exist.
- Search the likely store by title and likely words (Drive search, Notion search, `muse.exec` grep over `~/workspace/notes/`). Try variants and other locations if the first search misses.
- Read the current note before changing it, and follow its structure. Add to the record the user named — a new file does not fulfil a request to update an existing notebook.
- Stores: local notes live under `~/workspace/notes/` (plain `.md`, Obsidian-compatible); Docs/Drive via the google-workspace skill; Notion via the Notion connector. Say where the note actually went — never claim it is "in Obsidian" when it is not.

## 2. Write it in Obsidian Flavored Markdown

Start every note with frontmatter:

```yaml
---
title: My Note
date: 2026-11-15
tags:
  - project
  - active
aliases:
  - Alternative Name
cssclasses:
  - custom-class
---
```

`tags` are searchable labels; `aliases` are alternative names for link suggestions (links still use the file name); `cssclasses` styles the note in Obsidian.

**Wikilinks** — `[[Note Name]]`, `[[Note|Display Text]]`, `[[Note#Heading]]`, `[[Note#^block-id]]`, `[[#Heading in same note]]`. Links resolve by file name, not by `aliases`; a bare `[[Alias]]` stays unresolved. In tables, escape alias pipes: `[[Note\|Alias]]`. Define a block ID by appending `^block-id` to a paragraph.

**Embeds** — `![[Note Name]]`, `![[Note#Heading]]`, `![[image.png]]`, `![[image.png|300]]`, `![[document.pdf#page=3]]`.

**Callouts** — `> [!note]`, `> [!warning] Custom Title`, `> [!faq]-` (collapsed). Types: `note`, `tip`, `warning`, `info`, `example`, `quote`, `bug`, `danger`, `success`, `failure`, `question`, `abstract`, `todo`.

**Comments** — hidden in reading view: `%%hidden text%%`, or a whole block between `%%` lines.

**Highlights** — `==highlighted text==`; coloured (Obsidian 1.14.1+): `==🔴red==` with 🔴 🟠 🟡 🟢 🔵 🟣.

**Tags** — `#tag`, `#nested/tag` in the body; prefer frontmatter tags. Tags need at least one non-numerical character (`#1984` is invalid, `#1984book` is valid); a space ends a tag.

**Math** — inline `$e^{i\pi} + 1 = 0$`, block `$$...$$` (LaTeX).

**Diagrams** — Mermaid fenced block; link a node to a note with `class NodeName internal-link;`.

**Footnotes** — `Text[^1]` with `[^1]: Footnote content.` at the bottom; inline: `Text.^[Inline note.]`

## 3. Capture well

- Clear title, the date, a short summary, links to sources. Keep quoted text apart from the user's own words. Put action items where the user tracks tasks.
- After writing, read the note back and confirm it saved. A write that returned success is not proof it reads correctly.
- Report by the note's title and where it lives. Keep file IDs and raw JSON out of replies unless the user asks.

## Return contract

Return: the note's title, where it lives (exact path or store + title), and one line on what it contains. If the note could not be saved, say where you tried and what failed — never claim it saved.
