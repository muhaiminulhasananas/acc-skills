---
name: file-organizer
description: Sort a messy folder, find duplicate files, and rebuild a clean folder structure — with your approval before anything moves, and an independent check afterwards that the result matches the plan. Use whenever the user says a folder is a mess, they cannot find files, there are duplicates, or they want a better structure for downloads, documents, photos or a project. Do NOT use for a single file move or rename, for searching one file by name, or for anything outside the workspace and paths the user names.
---

# File Organizer (Muse)

Turn a messy folder into a clean structure, in five phases, each run by its own dedicated agent. The GitHub original (ComposioHQ/awesome-claude-skills, file-organizer) is one flat 433-line skill for Claude Code that moves files with raw shell commands and deletes on a verbal "yes". This version is better: one agent per phase, a written plan the user approves before anything moves, recoverable deletion — nothing is ever permanently deleted — and an independent verification pass at the end that checks the result against the plan instead of trusting the execution report.

## When to use

- A folder is a mess: Downloads, Documents, photos, a project directory.
- The user cannot find files because they are scattered.
- Duplicates are eating space.
- A folder structure no longer makes sense, or a new project needs a good structure.
- Cleaning up before archiving old work.
- Review only: the user wants suggestions for a folder, without moving anything yet.

## When NOT to use

- A single file move or rename — just do it and say so.
- Searching for one file by name — search the workspace directly.
- Any path the user did not name, and any path outside `~/workspace/`.

## Common jobs

- **Downloads cleanup:** documents → Documents, images → Pictures, installers kept separate, files older than 3 months → Archive.
- **Desktop cleanup:** everything off the desktop into its proper home.
- **Photos by date:** year/month folders from EXIF taken-date (modification date when no EXIF).
- **Work vs. personal:** separate the two across Documents.
- **Project restructure:** Active vs. Archive, one folder per project, duplicate project folders consolidated.
- **Duplicates only:** find and report duplicates, no moves.

## The workflow — one agent per phase

Dispatch one subagent per phase with `subagent.spawn`, giving it the phase's sub-skill file as its brief. Phases 1 and 2 are read-only and may run in parallel; phase 3 needs their outputs; phase 4 needs the user's approval of the plan; phase 5 needs the approved plan and the execution report.

1. **Scan** — `skills/scanning/SKILL.md`. Ask the scope questions, scan the target directory, and return a structured inventory with content-aware classification hints (real file types, text previews, photo dates). Read-only.
2. **Duplicates** — `skills/duplicates/SKILL.md`. Find exact duplicates by content hash and same-name sets, recommend which copy to keep, and report the space deleting the extras would free. Read-only.
3. **Plan** — `skills/planning/SKILL.md`. Combine the inventory and the duplicates into one written organization plan: the proposed structure, every move, rename and deletion, archive candidates, and the files that need a human decision. Present the plan to the user and wait for a yes, a no, or a modification. If the user asked only for a review, stop here.
4. **Execute** — `skills/executing/SKILL.md`. Only after approval: create folders, move files, rename with a consistent pattern, send deletions to the recoverable trash, log every move, verify each one landed, and report a summary with quick commands for keeping it tidy.
5. **Verify** — `skills/verifying/SKILL.md`. Independent check after execution: re-scan the folder, compare the real result against the approved plan, re-run the duplicate check, confirm the space freed and the undo log, and report before/after plus any drift. Read-only — it never fixes anything itself.

Do not poll for results. Subagent results arrive as handoffs; acknowledge the work and wait. Synthesize the outputs of phases 1 and 2 into the brief for phase 3, the approved plan into the brief for phase 4, and the approved plan plus the execution report into the brief for phase 5.

## Safety rules that never bend

- **Scope:** work only inside `~/workspace/` and paths the user names. Never touch system folders, `~/.ssh/`, `~/.aws/`, `~/.gnupg/`, or `~/memory/` — the user's memory files are never organized, moved or deleted by this skill.
- **No surprise moves:** nothing moves, renames or deletes before the user approves the written plan. A verbal "clean it up" is not approval — show the plan first.
- **No permanent deletion, ever:** deletions go to the recoverable trash with `trash.put`. Permanent `rm` is forbidden. Tell the user trashed files can be restored.
- **Sensitive files are untouchable:** any path the scanning agent flagged as sensitive is excluded from every move, rename and delete list automatically — the planner never overrides a flag. If a flagged file must move, it goes in "Files Needing Your Decision" instead.
- **Ask about the uncertain:** files the plan cannot classify go in a `To-Sort/` folder and are listed for the user to decide — never guessed into a category.
- **Keep an undo log:** every move and rename is recorded (old path → new path) so the whole job can be reversed. Preserve original modification dates.
- **Handle conflicts:** if the destination already has a file with the same name, stop and ask — never overwrite silently.
- **Start small:** if the folder is huge, organize one subfolder first and show the result before doing the rest.

## How the phases fit together

```
user names a folder
  → scanning agent: inventory + content hints (types, dates, issues)
  → duplicates agent: hash sets + keep recommendation + space to free
  → planning agent: one written plan (structure, moves, deletes, undecided)
  → USER approves / modifies / says no   (review-only jobs stop here)
  → executing agent: moves, renames, trash, verify, summary
  → verifying agent: independent re-scan, plan vs. reality, before/after
```

## Sub-skills

- `skills/scanning/SKILL.md` — scope questions, directory inventory, content-aware classification hints.
- `skills/duplicates/SKILL.md` — hash-based duplicate detection, keep recommendations, reclaimable space.
- `skills/planning/SKILL.md` — the written organization plan and how to present it.
- `skills/executing/SKILL.md` — approved execution, verification, undo log, summary and quick commands.
- `skills/verifying/SKILL.md` — independent post-job check against the approved plan.
