---
name: daily-notes
description: Keep a daily note — one dated file per day for capture, tasks and links — with a template, task roll-forward and a weekly review. Use whenever the user asks for a daily note, today's note, what they did today, or to roll unfinished tasks to tomorrow. Do NOT use for a one-off note on a topic (use note-writing) or for a project tracker (use bases-views).
---

# Daily Notes (Obsidian)

One file per day, named `YYYY-MM-DD.md`, under `Daily Notes/` in `~/workspace/notes/` (or the store the user chose). The daily note is the inbox: capture first, organise later.

## Template

```markdown
---
title: 2026-11-15
date: 2026-11-15
tags:
  - daily
---

# 2026-11-15 — Sunday

## Captured
- 

## Tasks
- [ ] 
- [x] Done task

## Notes
- [[Linked note]] — why it mattered today

## Tomorrow
- 
```

Keep the same headings every day so the notes stay searchable and a Bases view or index note can read them.

## 1. Capture during the day

- Append to the **Captured** section, one line per item, with a time if it matters (`14:30 — ...`). Don't polish — capture now, write the real note later (dispatch note-writing for anything that grows into a full note, and link it from the daily file).
- Tasks go under **Tasks** as `- [ ]` items. Mark done with `- [x]` — never delete a finished task from the day it happened.

## 2. End of day — close it out

- Read the day's file back. Move anything that became a real note or decision to its own note/index and link it.
- Roll unfinished tasks forward: copy open `- [ ]` items into tomorrow's **Tomorrow** section (or tomorrow's Tasks), and mark them in today's file as moved (`- [ ] task → 2026-11-16`) so nothing is silently lost.

## 3. Find a day again

- By date: the file name is the date — open `Daily Notes/2026-11-15.md` directly.
- By topic: search the daily folder (`grep -ri "words" ~/workspace/notes/"Daily Notes"/`), or keep a weekly index note listing each day with its one-line summary.
- A Bases view over the folder (see bases-views) gives a table of recent days with a word-count formula (`(file.size / 5).round(0)`).

## 4. Weekly review (when the user asks)

- Read the last 7 daily files. Summarise: what got done, what is still open, what keeps rolling forward (that is the thing to decide on, not re-roll).
- Report as a short note linked from the week's index — not by rewriting the daily files.

## Return contract

Return: the daily file path, what was captured or rolled forward, and tomorrow's open items if any. Never backdate a daily note without saying so.
