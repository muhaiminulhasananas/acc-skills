---
name: skill-creator-drafting
description: "Drafting phase of skill-creator: write a Muse-native SKILL.md with a pushy frontmatter description, when-to-use and when-NOT-to-use, and a main skill plus one focused sub-skill per phase. Use whenever writing or rewriting a skill. Do NOT use for testing or grading it (later phases)."
---

# Drafting (skill-creator phase 2)

Write the Muse-native skill.

## Anatomy

```
<skill-name>/
├── SKILL.md (required — main orchestrator, under ~150 lines)
├── skills/<phase>/SKILL.md (one focused sub-skill per phase, each under ~120 lines)
└── Bundled resources (only if needed)
    ├── scripts/    - deterministic/repetitive tasks
    ├── references/ - docs loaded as needed
    └── assets/     - templates, icons, fonts
```

## Frontmatter — the trigger

- `name`: skill identifier. `description`: when to trigger + what it does. The description is the primary triggering mechanism — put ALL "when to use" info here, not in the body.
- Make descriptions a little "pushy": name the specific contexts and user phrases that should trigger it, including cases where the user doesn't name the skill.
- Always include **when NOT to use** (adjacent skills, out-of-scope work).

## Progressive disclosure

1. Metadata (name + description) — always in context (~100 words).
2. SKILL.md body — in context when the skill triggers (main under ~150 lines, sub-skills under ~120).
3. Bundled resources — only as needed; scripts can run without loading.

Keep SKILL.md lean. If it approaches the limit, add another layer with clear pointers, not more bulk.

## Muse-native grounding

Map every step to a real Muse tool. Never reference Claude Code tools (`claude -p`, lifecycle hooks, slash commands, `present_files`). Replacements: `subagent.spawn` for parallel/fresh-context work, `todo.write` for checklists, artifact tools for deliverables, `muse.skill_search` for discovery, `muse.read`/`muse.exec` for files and commands.

## Writing patterns

- Imperative form. Explain WHY, not just MUST — models do better with reasons than with rigid rules. If you catch yourself writing ALWAYS/NEVER in caps everywhere, reframe with the reasoning.
- Define output formats with an exact template; show input/output examples.
- Generalise from examples — don't overfit the skill to one test case.
- **Quality over count:** one sub-agent per real phase. Never pad with filler agents.
