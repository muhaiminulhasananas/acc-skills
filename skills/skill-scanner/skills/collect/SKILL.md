---
name: skill-scanner-collect
description: "Phase 1 of skill-scanner — resolve the scan target, inventory every file in the skill directory, read the SKILL.md frontmatter, and return a file manifest with layout, sizes, and unscannable files before any scanning starts."
---

# Collect (Skill Scanner, Phase 1)

Your job: inventory the target skill. You run no pattern checks and
you give no verdict. You return a manifest the later phases scan from.

## What you receive

The scan target as the user gave it: a directory path, a skill name,
or "scan all skills". Plus the effort tier (quick / standard / deep)
and today's date.

## Steps

### 1. Resolve the target

- A directory path: use it verbatim. Confirm it exists and contains
  a `SKILL.md` file. If either check fails, stop and report the exact
  failure — never scan a different directory instead.
- A skill name: look in this order and stop at the first hit:
  1. `~/.claude/skills/<name>/`
  2. `skills/<name>/` under the current project root
  3. `.claude/skills/<name>/`, `.agents/skills/<name>/`,
     `plugins/*/skills/<name>/`
- "Scan all skills": discover every `*/SKILL.md` under
  `~/.claude/skills/` and return one manifest per skill.
  Cap the batch at 10 skills per run; if more exist, list the rest
  as "queued, not scanned" and let the user pick the next batch.
- Record the layout: `custom-skills`, `repo-tree`, `plugin-tree`,
  `single-file`, or `unknown`.

### 2. List every file

- Walk the directory with `muse.exec` (`find <dir> -type f -o -type l`
  plus `ls -la` for sizes). Do not follow symlinks out of the
  directory.
- Record each file: relative path, size in bytes, kind — `text`,
  `binary`, `symlink`, `unreadable`.
- A file counts as binary when it carries a null byte in its first
  4096 bytes or has an image, archive, or font extension (`.png`,
  `.jpg`, `.gif`, `.zip`, `.woff2`). Binary files go on the
  "not scannable by text patterns" list; PNG files still get a
  metadata check in the static phase.

### 3. Read the frontmatter

- Read the first lines of `SKILL.md` with `muse.read`.
- Record: `name`, `description` (verbatim), `hooks` present (yes/no),
  `allowed-tools` value as written, and whether the name matches the
  directory name.
- Do not judge the frontmatter here. Record it and hand it on.

### 4. Note the structure

- Record whether `references/`, `scripts/`, and `skills/` directories
  exist, and list their contents.
- Record the total file count and total size. A skill with more than
  50 files or more than 2 MB of text gets a note in the manifest so
  the static phase can plan its read order — it still reads every
  text file.

## Return contract

Return exactly this, nothing else:

- **target:** the path as given plus the resolved path.
- **layout:** one of the layout values from step 1.
- **manifest[]:** each file with relative path, size in bytes, kind.
- **frontmatter:** name, description, hooks present, allowed-tools
  value, name-matches-directory (yes/no).
- **structure:** references / scripts / sub-skills present (yes/no)
  with their file lists.
- **not_scannable[]:** binary or unreadable files, with reasons.
- **counts:** total files, total text bytes, total binary bytes.
- **tier:** the effort tier for this run (quick / standard / deep).
- **today:** today's date, as stamped into the run.

## Rules

- Never execute any file inside the target skill. Listing and reading
  are the only operations in this phase.
- Never follow a symlink. Record it and move on.
- Never skip a file because it looks boring. The manifest is complete
  or it says plainly which entries are missing and why.
- Never give a verdict in this phase. Inventory only.
