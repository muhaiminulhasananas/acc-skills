---
name: writing-skills-structure
description: "Use when a skill draft is taking shape or a bloated single file needs splitting — design the skill's anatomy: frontmatter, progressive disclosure, length budgets, one sub-skill per phase, and where references and scripts live. Phase 2 of writing-skills: name the skill, draft the trigger description, split the phases, and decide scripts versus prose. Do NOT use for writing the body prose itself (phase 3) or for reviewing a finished draft (phase 4)."
---

# Structure (Writing Skills, Phase 2)

Structure is what makes a skill loadable. A skill with the right structure triggers reliably and reads fast; a skill without it is a wall of text the agent skims and misuses.

## Anatomy

```
<skill-name>/
├── SKILL.md (required — main orchestrator, under ~150 lines)
├── skills/<phase>/SKILL.md (one focused sub-skill per phase, each under ~120 lines)
└── Bundled resources (only if needed)
    ├── scripts/    - executable code for deterministic/repetitive tasks
    ├── references/ - docs loaded into context only when needed
    └── assets/     - files used in output (templates, icons, fonts)
```

## Progressive disclosure — three loading levels

1. **Metadata** (name + description) — always in context, ~100 words. This is the trigger; put all "when to use" information here, never only in the body.
2. **SKILL.md body** — in context when the skill triggers. Main under ~150 lines; absolute ceiling 500 lines. If it approaches the ceiling, add a layer of hierarchy with clear pointers, not more bulk.
3. **Bundled resources** — loaded only when needed. Scripts can execute without being loaded into context. For a reference file over ~300 lines, include a table of contents at its top.

## Decisions to make in this phase

1. **Name.** Kebab-case, lowercase letters, digits, hyphens only, max 64 characters. It must match its folder name. A good name says the job, not the tool: `writing-skills`, not `skill-writer-tool-v2`.
2. **Description (the trigger).** 50+ words. Starts with "Use when". Names the specific contexts and user phrases that trigger it — including cases where the user doesn't name the skill. States what NOT to use it for. Make it a little pushy: skills undertrigger by default, so name the triggers explicitly rather than hinting at them.
3. **Phase split.** One sub-skill per real phase — one agent per phase, dispatched with `subagent.spawn` and the sub-skill file as its brief. Quality over count: a phase that adds nothing is not added. Never pad with filler agents; too many agents tangle the work.
4. **Domain variants.** When a skill supports multiple domains or frameworks, organise by variant under `references/` (one file per variant) and let the main skill select: the agent reads only the relevant file.
5. **Scripts vs prose.** If the same deterministic step would be reinvented on every run (a validator, a formatter, a checklist runner), it belongs in `scripts/` as code, not as prose the agent must re-derive. Prose describes judgement; scripts enforce determinism.

## Return contract

Return to the coordinator:

- `name:` the kebab-case name, with the folder path.
- `description:` the full frontmatter description draft (50+ words, trigger + negative boundary).
- `phases:` the phase table — phase name, sub-skill path, one-line job each.
- `resources:` which `scripts/`, `references/`, `assets/` files are needed, or "none".
- `budget_check:` line-count budget per file and the plan if a file threatens its ceiling.

## Rules

- Never write body prose in this phase — structure first, words second.
- Never create a sub-skill for a phase that does not genuinely improve output.
- Never let the description be a summary of the body. It is a trigger: what it does AND when to use it.
