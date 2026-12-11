---
name: writing-skills
description: "Use when writing, rewriting, or reviewing an agent skill's SKILL.md — authoring a new skill file from scratch, fixing a skill that undertriggers or reads vague, tightening a frontmatter description, or structuring sub-skills and references. Covers naming, trigger descriptions, progressive disclosure, imperative style, examples, and output templates, grounded in Muse's real tools. Do NOT use for the full build-test-grade-package loop (use skill-creator), for auditing and improving an existing skill's scores (use skill-improver), or for running a skill's own task (load that skill instead)."
---

# Writing Skills (Muse)

Write agent skills that trigger at the right moment and read clearly enough that another agent follows them exactly. This skill is the **authoring craft**: the words on the page. It is not the build-and-test loop — that is `skill-creator`'s job.

## Boundary — writing-skills vs skill-creator vs skill-improver

| Skill | Job |
|---|---|
| **writing-skills** (this one) | Author the SKILL.md text: name, description, anatomy, style, examples, templates. Use it when the words themselves are the work. |
| **skill-creator** | The workflow around the words: research originals, draft, run test prompts with and without the skill, grade, benchmark, package. Use it when the user wants a skill built end to end. |
| **skill-improver** | Audit an existing skill, rank weaknesses, apply safe fixes. Use it when a skill already exists and needs to get better. |

Rule of thumb: if the user says "write me a skill", start here for the text, then hand the draft to skill-creator's testing phase when they want it proven. If they say "make this skill better", that is skill-improver. Never blur the three — a skill that tries to do all of them is the first thing this skill would rewrite.

## Standing rules (always, no exceptions)

1. **GitHub is research-only.** Clone to `/tmp`, read and safety-scan the code, then delete the clone. Never install or copy anything from GitHub into `~/.claude/skills/`.
2. **Write my OWN Muse-native version.** Ground every step in Muse's real tools (`subagent.spawn`, `muse.read`, `muse.write`, `muse.exec`, `muse.skill_search`, `muse.memory_search`, artifact tools). Never reference Claude Code tools (`claude -p`, lifecycle hooks, slash commands, `present_files`) — they do not exist in Muse.
3. **The description is the trigger.** All "when to use" information goes in the frontmatter `description`, not the body. Make it a little pushy: name the exact phrases and contexts that should trigger it.
4. **Explain why, not only MUST.** Models do better with reasons than with rigid rules. If a line reads ALWAYS/NEVER in caps, reframe it with the reasoning unless the rule is a genuine safety boundary.
5. **Safety scan first.** A skill must never contain credentials, tokens, network exfiltration, deletion, or anything that would surprise the user if its intent were described plainly (principle of lack of surprise). Suspicious content stops the work — report it, never install it.
6. **No passwords or tokens** in chat or in skill files, ever. No apps connected, no emails or messages sent, no GitHub writes.
7. **No real personal identifiers in skill files.** Never print a real NID number, date of birth, phone number, home address, or bank/account number in a skill or its examples — reference the source document ("NID copy (on file)") and re-read the value at run time. Review check 9 enforces this; a skill that hardcodes identifiers fails review even if everything else scores 10.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intent | `skills/intent/SKILL.md` | Capture what the skill must enable, when it triggers and when it must not, the expected output |
| 2. Structure | `skills/structure/SKILL.md` | Anatomy, progressive disclosure, length budgets, where sub-skills and references live |
| 3. Drafting | `skills/drafting/SKILL.md` | Write the SKILL.md prose: imperative style, why-not-MUSTs, examples, output templates |
| 4. Review | `skills/review/SKILL.md` | Self-review checklist, safety scan, overlap and discoverability check, validator run |
| 5. Iterate | `skills/iterate/SKILL.md` | Revise from reader or test feedback: generalise, cut dead weight, stop when it is good |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Budgets

- Main `SKILL.md`: under ~150 lines. Sub-skills: under ~120 lines each.
- Steps are atomic: one numbered workflow step = one imperative action (one verb, one object); split any step that joins two actions with "and". Report-template section lists are not workflow steps.
- Frontmatter `description`: 50+ words, starts with a trigger ("Use when"), names trigger phrases, states a negative boundary. **Every** description in the package — main and each sub-skill — must start with "Use when"; a sub-skill that opens with "Phase N of …" fails review check 2 the same way a main skill would.
- Three loading levels: metadata (name + description, ~100 words, always in context) → SKILL.md body (<500 lines absolute ceiling) → bundled resources (read only when needed).
- If the draft approaches the ceiling, add a layer of hierarchy with clear pointers — never more bulk in the same file.

## Worked examples

**Example 1 — a vague skill, rewritten.** Draft: "Helps with PDFs." Intent phase asks what it enables (fill forms? extract tables?), when it triggers ("user mentions a PDF form"), and when it must not (a quick one-page read — answer directly). Drafting rewrites the description to name those triggers and adds an input → output example. Review catches the banned word "appropriately" and replaces it with the exact steps.

**Example 2 — a skill that tries to do everything.** Draft: one file covering research, writing, testing, grading, packaging, and deployment. Structure phase splits it: main skill routes, one sub-skill per phase, references for schemas. The result triggers more reliably because each file has one job.

## Rules that never bend

- Never claim a skill is validated without running `quick_validate.py` — it must say "Skill is valid!".
- Never present a draft as finished before the review phase has run its checklist against the actual files.
- Never overfit the skill to one example: generalise from feedback, or the skill works once and fails everywhere else.
- Keep the skill lean: remove anything that is not pulling its weight. A tight skill beats a bloated one.
- Write in the user's language for user-facing text. For the user: Bengali for study and exam work.

## Communicating with the user

Explain in plain language, in the user's language. Don't use jargon ("progressive disclosure", "frontmatter", "triggering") without a short explanation unless the user clearly knows it. Report one skill at a time: what it does, when it triggers, validation result. Never claim a skill is validated without running the validator.
