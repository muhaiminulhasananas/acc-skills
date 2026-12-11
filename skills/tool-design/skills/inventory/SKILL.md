---
name: inventory
description: "Use when starting a tool-design run, before any schema is drafted: map the real tool surface the agent will actually call — Muse tools, connector CLIs, workspace scripts — and find overlaps, name collisions, and dead tools. Returns an inventory report the Contract phase trusts."
---

# Inventory (Tool Design, Phase 1)

Your job: prove what tools already exist before anyone designs a new one. You design nothing, you name nothing. You return an inventory report the Contract phase trusts — if you miss an existing tool, the run builds a duplicate.

## What you receive

The task (one new tool, or one catalog to audit), the user's goal for it, and today's date. Read `references/tool-spec-template.md` and `references/muse-tool-surface.md` first — they define what counts as a tool here.

## Steps

### 1. List the real surface — read it, don't recall it

- `muse.exec`: list connector CLIs under `/opt/hatch/bin` and scripts under `~/.claude/skills/*/scripts/` that relate to the task. `muse.read` the relevant ones.
- `muse.skill_search`: 2–3 queries for neighbouring skills that may already own part of the job. A skill that owns the job means no new tool — say so and stop.
- Budget: at most **30 tool definitions** read. Beyond that, read the 30 most-used (by the task's own evidence) and record that the rest were sampled out.

### 2. For each tool, record one row

Name, where it lives (file path or connector), one-line purpose (copied from its real description, not paraphrased), parameters (names only), and what it returns. If a tool has no readable definition, mark it `unreadable` with the path tried — never guess its purpose.

### 3. Find overlaps, collisions, dead tools

- **Overlap:** two tools whose activation scenario is the same (a human could not say definitively which to use). Quote both descriptions.
- **Collision:** two tools with the same or confusingly similar names in different namespaces.
- **Dead:** a tool nothing calls and no task needs. Mark it `candidate for removal`, with the evidence (no caller found).
- **Gap:** the task needs something no existing tool does. State the gap in one sentence — this is what Contract will design for.

### 4. Check the ground the new tool would stand on

If the design would wrap an API, CLI, or table, verify it exists and is readable now: run its status check, read one real response, record the exact command and what it returned. If it does not exist or cannot be read, STOP and report it — never design a tool around an imagined capability.

## Return schema

```json
{
  "tools": [{"name": "...", "location": "...", "purpose": "...", "parameters": ["..."], "returns": "..."}],
  "overlaps": [{"tools": ["a", "b"], "evidence": "quoted descriptions"}],
  "collisions": [{"names": ["..."], "evidence": "..."}],
  "dead_tools": [{"name": "...", "evidence": "..."}],
  "gap": "one sentence, or null",
  "ground_checked": {"target": "...", "command": "...", "result": "..."},
  "sampled_out": "what was not read, if any"
}
```

## Rules that never bend

- Read the real definitions. A tool you did not read does not exist in your report.
- Quote, don't paraphrase, when claiming overlap — the quote is the evidence.
- No design in this phase. If you catch yourself drafting a schema, stop: that is Contract's job.
- Never include a password, token, or secret in the report. Redact any credential a definition happens to show.
