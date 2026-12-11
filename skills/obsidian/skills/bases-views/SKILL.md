---
name: bases-views
description: Build database-like views of notes — real Obsidian Bases (.base) files with filters, formulas and views, or a plain-Markdown index note when working in Muse's stores. Use when the user asks for a table, board or view of their notes, mentions Bases, filters or formulas, or wants a task tracker or reading list. Do NOT use for writing a single note (use note-writing) or for a visual canvas (use canvas).
---

# Bases & Views (Obsidian)

A `.base` file is valid YAML the user drops into a vault — Obsidian renders it as a table, cards, list, map or kanban board. Write it correctly here; the user opens it in Obsidian to see it. When the notes live in Muse's stores (not a vault), build an index note instead (see bottom).

## Schema

```yaml
filters:            # global filters, apply to ALL views
  and:
    - 'status == "active"'
    - not:
        - 'file.hasTag("archived")'

formulas:           # computed properties, usable across views
  days_until_due: 'if(due, (date(due) - today()).days, "")'

properties:         # display names — note props need the `note.` prefix here
  note.status:
    displayName: Status
  formula.days_until_due:
    displayName: "Days Until Due"

views:
  - type: table | cards | list | map | kanban
    name: "View Name"
    limit: 10
    filters:          # view-specific filters, same rules as global
      and:
        - 'status != "done"'
    groupBy:
      property: status
      direction: ASC
    groupOrder: [Planned, In progress, Done, null]
    sort:
      - property: due
        direction: ASC
    order:            # properties to display, in order
      - file.name
      - status
      - formula.days_until_due
    summaries:
      price: Sum
```

## Filters

Single string, or an object with exactly ONE key: `and`, `or`, `not` — nestable. Operators: `== != > < >= <= && || !`. Common: `file.hasTag("book")`, `file.inFolder("Daily Notes")`, `file.hasLink("Textbook")`, `'/^\d{4}-\d{2}-\d{2}$/.matches(file.basename)'`.

## Properties

- **Note properties** (frontmatter): `note.author` or bare `author` in filters/order — but always `note.author` in the top-level `properties:` section, or the displayName is ignored.
- **File properties**: `file.name`, `file.basename`, `file.path`, `file.folder`, `file.ext`, `file.size`, `file.ctime`, `file.mtime`, `file.tags`, `file.links`, `file.embeds`. Avoid `file.backlinks` in large vaults (slow, stale) — reverse the lookup with `file.links` instead.
- **Formula properties**: `formula.my_formula`.

## Formulas

```yaml
formulas:
  total: "price * quantity"
  status_icon: 'if(done, "✅", "⏳")'
  created: 'file.ctime.format("YYYY-MM-DD")'
  days_old: '(now() - file.ctime).days'
  days_until_due: 'if(due, (date(due) - today()).days, "")'
```

Key functions: `date()`, `now()`, `today()`, `if(cond, a, b?)`, `link(path, display?)`. Date subtraction returns a **Duration**, not a number — always access `.days` / `.hours` before `.round()`: `(date(due) - today()).days.round(0)` is correct, `(now() - file.ctime).round(0)` errors. Guard missing properties with `if()`: `'if(due, (date(due) - today()).days, "")'`.

## Views

- **table** — rows with `order` columns and `summaries` (Average, Min, Max, Sum, Range, Median, Stddev, Earliest, Latest, Checked, Unchecked, Empty, Filled, Unique).
- **cards** — gallery; put a cover image property first in `order`.
- **list** — simple list.
- **kanban** — needs Obsidian 1.14+ and a `groupBy`; `groupOrder` sets the columns (`null` = files with no value). Dragging a card updates that property. Grouping by a formula or a non-folder file property disables moving.
- **map** — needs latitude/longitude properties and the Maps community plugin.

Sort entries need `property` + uppercase `ASC`/`DESC`; anything else is silently ignored. Multiple sorts apply in order.

## Embedding a base

```markdown
![[MyBase.base]]
![[MyBase.base#View Name]]
```

Or inline in a note with a ```base fenced block — then `this` refers to the containing note, so you can build per-note views (e.g. all notes linked from this file).

## YAML quoting rules (the usual failures)

- Formulas containing double quotes go in single quotes: `'if(done, "Yes", "No")'`.
- Strings with `: { } [ ] , & * # ? | - < > = % @ \`` must be quoted: `displayName: "Status: Active"`.
- Every `formula.X` in `order`/`properties` must have a matching `formulas:` entry, or it fails silently.
- `displayName: ""` does not hide a header — it falls back to the property name.

## Validate, then report

- Parse the YAML (python `yaml.safe_load` via `muse.exec`) — no syntax errors, all referenced properties and formulas exist. Save as `<name>.base` next to the notes it views.
- Tell the user to open it in Obsidian (Bases on under Settings → Core plugins) to confirm it renders. If it shows a YAML error, check quoting first.

## Index-note fallback (when notes live in Muse's stores)

Bases only render inside Obsidian. When the notes live under `~/workspace/notes/`, in Drive or in Notion, build an index note instead (see linking-graph): one per topic, grouped headings, `[[links]]` with dates — same job, plain Markdown, works everywhere.

## Return contract

Return: the `.base` file path (or index note title + location), the views it contains, and the one-line check to run in Obsidian. If YAML validation failed, say what failed — never deliver an unvalidated base.
