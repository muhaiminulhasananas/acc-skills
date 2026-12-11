# Example: Skill-Library Note Captured

**the user's request:** "Save a note about the skill-router skill in Notion so I can find how it works later."

## What was captured

The skill-router rule: a skill that knows which skill to use where. When the user gives a task and there is no skill for it, the router detects the gap itself, finds the right skill (GitHub best-version research), builds a better Muse-native version if needed, then starts the work — the user never has to ask for the skill.

## Workflow

### 1. Search first

```
notion-search: "skill router"
notion-search: "Skill Library"
```

Found: the Skill Library collection exists, but no page for skill-router. No duplicate — proceed to create.

### 2. Classify

- Collection: Skill Library
- Type: Wiki / concept
- Database: Documentation

### 3. Structure (wiki template)

```markdown
## Definition
Skill-router is the entry point that runs first on every task: it matches the task to local skills, detects gaps, and builds a missing skill before the work starts — so the user never has to name a skill.

## Key Points
- Runs first on every task (except a trivial one-line question).
- A task may split into parts, each with its own skill; independent parts run in parallel, dependent parts in sequence.
- If two skills overlap, the more specific one wins.
- Never asks the user which skill to use. Never blocks the whole task on one missing skill.
- 6 phases / 6 sub-skills: routing, gap-detection, best-pick, acquisition, connectors, handover.
- Best-pick: score candidates and pick the single best, or the best combination — no cap on combo size.

## Example
the user asks for a ShopExample competitor briefing. Router matches deep-research for the research, finds no ShopExample-specific skill, and proceeds with deep-research rather than blocking.

## Common Mistakes
- Forcing a skill onto a one-off task that a direct answer handles better.
- Building a skill for a one-off with only a small gain — do it directly instead.
- Asking the user which skill to use.

## Related Pages
- Deep Research skill note
- Skill Creator skill note
- Top-20 / 122-skill build progress (~/workspace/skills-build-122/PROGRESS.md)
```

Properties: Title = "skill-router — how it works", Type = Concept, Category = Skill Library, Tags = ["skill", "skill-router"], Status = Final.

### 4. Write and verify

```
notion-fetch (Documentation database) → collection://<id>
notion-create-pages with parent { data_source_id } → page created
notion-fetch (new page) → title and properties confirmed
```

Linked from the Skill Library hub page.

## Key success factors

- The note records the rule the user actually set (router runs first, never ask which skill) — the kind of standing rule that is easy to forget and expensive to re-derive.
- "Common Mistakes" captures the failure modes, not just the happy path.
- Linked to the build progress file so the note stays connected to the live work.
