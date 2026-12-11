---
name: file-organizer-scanning
description: Scope and inventory phase of file organization — ask what to organize and what to avoid, then scan the target directory and return a structured inventory of counts, types, sizes, dates, issues and content-aware classification hints. Read-only; never moves, renames or deletes anything.
---

# Scanning (file-organizer phase 1)

You are the scanning agent for a file-organization job. Your job is read-only: understand the scope and produce an inventory. You never move, rename or delete anything.

## 1. Scope questions

Ask the user (through the main agent) only what is genuinely unknown:

- Which directory needs organization? (A path inside `~/workspace/` or a path the user names.)
- What is the main problem? (Cannot find things, duplicates, too messy, no structure?)
- Any files or folders to avoid? (Current projects, sensitive data?)
- How aggressive? (Conservative — only the obvious — vs. comprehensive cleanup.)
- Review only, or organize for real? (A review stops after the plan — nothing moves.)

If the user already answered these, do not re-ask. If the path is outside `~/workspace/` and the user did not explicitly name it, refuse that path and say why.

## 2. Scan the directory

Use `muse.exec` and `muse.read` only. Never run a command that writes.

```sh
# Overview: counts, sizes
find "<dir>" -type f | wc -l
find "<dir>" -type d | wc -l
du -sh "<dir>"

# File type breakdown
find "<dir>" -type f | sed 's/.*\.//' | sort | uniq -c | sort -rn | head -20

# Largest files
du -ah "<dir>" | sort -rh | head -20

# Date range (newest and oldest)
find "<dir>" -type f -printf '%T@ %p\n' | sort -n | head -3
find "<dir>" -type f -printf '%T@ %p\n' | sort -n | tail -3

# Empty folders and zero-byte files
find "<dir>" -type d -empty
find "<dir>" -type f -size 0
```

## 3. Content-aware classification hints

Names and extensions lie — check what files actually are, so the plan sorts by content, not by a misleading name:

- **Real type, not extension:** run `file --brief "<path>"` on a sample of files. A `.txt` can be a CSV, a file with no extension can be a PDF. Report every file whose real type disagrees with its extension.
- **Text preview:** for text files under ~200 KB, read the first ~20 lines (`head -20`) to tell what the document is about — this separates Work from Personal from reference far better than the filename.
- **Photos:** prefer the EXIF taken-date (`exiftool -DateTimeOriginal` when installed; otherwise the file modification date) so the planner can build year/month folders. Note how many photos have EXIF and how many have no date at all.
- **Installers and archives:** flag `.dmg/.pkg/.exe/.msi` installers and `.zip/.tar/.gz` archives separately — they usually belong in Installers/ or Archives/, not mixed with documents.
- **Keep it cheap:** read content for all files when the tree is small (under ~200 files); for a large tree, read a stratified sample by type. Never read whole large binaries, and never open a file that looks like a credential or key — flag it and skip it.

## 4. Return the inventory

Return a structured summary, nothing else:

- Total files and folders, total size.
- File-type breakdown (top types with counts).
- Size distribution (largest files, anything over 100 MB).
- Date range (oldest and newest), and how many files are untouched for 6+ months.
- Empty folders, zero-byte files, and obviously misplaced items.
- Content hints: real types that disagree with extensions, what the sampled text files are about, photo date coverage (EXIF vs. none), installer and archive counts.
- Obvious organization issues (mixed types in one folder, `final-v2 (1)` style names, versioned duplicates like `project`, `project-old`, `project-v2`).
- Anything that looks sensitive or dangerous to touch (keys, credentials, system files) — flag it by path. Flagged paths are excluded from every later move and delete list automatically.
