---
name: writing-skills-drafting
description: "Use when writing or rewriting a skill's body text — write the SKILL.md prose: imperative instructions that explain why, concrete examples, exact output templates, and anti-patterns to avoid. Phase 3 of writing-skills: turn the approved structure into prose another agent can follow exactly, first time, without asking. Do NOT use for intent capture (phase 1), structure (phase 2), or review (phase 4)."
---

# Drafting (Writing Skills, Phase 3)

Write the skill so another agent can follow it exactly, first time, without asking. Good skill prose is specific, reasoned, and checkable.

## Writing patterns

- **Imperative form.** Write instructions as commands: "Read the file in full", not "The file should be read".
- **Explain why, not only MUST.** Models do better with reasons than with rigid rules. If you catch yourself writing ALWAYS/NEVER in caps everywhere, reframe with the reasoning — unless the rule is a genuine safety boundary, where the caps stay.
- **Define output formats with an exact template** that shows the shape instead of describing it:
  ```markdown
  ## Report structure
  ALWAYS use this exact template:
  # [Title]
  ## Executive summary
  ## Key findings
  ## Recommendations
  ```
- **Examples pattern.** Include 2+ concrete examples as input → output pairs, with real values — never placeholders like "do the thing":
  ```markdown
  **Example 1:**
  Input: Added user authentication with JWT tokens
  Output: feat(auth): implement JWT-based authentication
  ```
- **Generalise from examples.** A skill that works only for its examples is useless. State the principle behind each example so it transfers to unseen cases.
- **One action per numbered step.** A workflow step is one verb + one object. If a step needs "and" between two verbs, split it — one step per action. Bundled steps get misread or half-done. Example, from a SME grant form-check skill: bundled — "Re-add the Part-4B totals, compare them with the form, check the description, and verify the funding source" → split into four steps: (1) re-add the Part-4B totals, (2) compare the re-added total with the figure on the form, (3) check the description matches the total, (4) verify the funding source. Report-template section lists are not workflow steps and are not split.
- **Theory of mind.** Write for the agent that will read this: state what it cannot know (tool limits, user context, what "good" means here) instead of assuming it.

## What every SKILL.md body needs

1. **When to use / when NOT to use** — short lists, concrete, with the neighbouring skill named for each exclusion.
2. **Phases table** — phase, sub-skill path, one-line job. A phase with no file is a broken promise.
3. **Tool map** — every step mapped to a real Muse tool (`muse.read`, `muse.exec`, `subagent.spawn`, `browser.search`, `browser.open`, artifact tools, connectors). Never reference a tool Muse does not have.
4. **Return contract per phase** — what each phase hands back, in named fields, so the coordinator can verify it instead of trusting a "done" message.
5. **Rules that never bend** — the small set of genuine boundaries (safety, validation, no secrets). Keep it short: a list of twenty "never" rules is a list nobody reads.
6. **Worked examples** — at least one full input → output walkthrough, grounded in the user's real work where possible.

## Anti-patterns — cut these on sight

- Vague words with no definition: "appropriately", "properly", "effectively", "various", "etc.", "simply", "just", "as needed", "high-quality". Replace each with the exact action or the exact standard.
- Real personal identifiers printed verbatim (NID number, date of birth, phone number, home address, bank/account number) — in the skill body or in an example. Reference the source document instead ("NID copy (on file)") and re-read the value at run time; never print it. Where an example format is unavoidable, use a clearly fake placeholder (e.g. NID 0000000000) labelled as fake.
- Oppressively constrictive MUSTs with no reason given — they get ignored or over-applied.
- Overfitting: fiddly changes that fix one test case and break the general case. If a fix only helps one example, generalise it or drop it.
- Jargon without a short definition, unless the user clearly knows the term.
- Claims about tools, prices, availability, or account state that were not checked. Never claim what wasn't run or seen.

## Muse-native grounding

Map every step to a real Muse tool. Replacements for tools that do not exist in Muse: `subagent.spawn` for parallel or fresh-context work; `muse.skill_search` for discovery; `muse.read` / `muse.exec` for files and commands; artifact tools for deliverables. Never write `claude -p`, lifecycle hooks, slash commands, or `present_files` into a skill.

## Return contract

Return to the coordinator:

- `files_written:` the list of files written, with line counts.
- `examples:` the input → output examples included, and the principle each one teaches.
- `templates:` the exact output templates defined.
- `banned_words_found:` any vague word found in the draft and what replaced it (or "none").
- `ungrounded_claims:` any step that could not be mapped to a real Muse tool (must be "none" before review).

## Rules

- Never deliver a draft that contains a banned vague word or an unmapped tool.
- Never pad the body to look thorough. If a section is not pulling its weight, cut it.
- Write the draft, then read it with fresh eyes once before handing it on — the second read is where the vague lines surface.
