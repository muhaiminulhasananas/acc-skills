---
name: rules-distill
description: Find principles that recur across many skills and distill them into shared rule files — inventory skills and existing rules, extract cross-cutting candidates, judge append vs revise vs create vs reject, and apply only after user review. Use when the same guidance keeps being repeated across skills.
---

# Rules Distillation

## Idea
When the same principle (e.g. "verify before claiming done") is copy-pasted into a dozen skills, it belongs in one rule file that skills reference. Distillation finds those repeats, proves they are the same principle, and proposes the smallest rule change that captures them.

## Phase 1 — Inventory (deterministic, no judgment yet)
Run the bundled scripts (own implementations in `scripts/`):
- `scripts/inventory-skills.py <skills-dir>` — JSON list of skill name, description, path.
- `scripts/inventory-rules.py <rules-dir>` — JSON list of rule files with their headings.
Present counts and scope to the user before reading everything: how many skills, how many existing rule files, what will be compared.

## Phase 2 — Extract and judge
Read skills in batches; for each candidate principle record: the principle in one sentence, the skills expressing it (with short quotes), and whether an existing rule already covers it. Then verdict per candidate:
- **Append** — existing rule file is the right home; add a section.
- **Revise** — existing rule covers it but wording is weaker/conflicting; propose replacement text.
- **Create** — no home exists and the principle is genuinely cross-cutting (appears in ≥3 skills or governs a whole category).
- **Reject** — domain-specific, already covered, or too vague to act on ("be careful" is not a rule).
Merge candidates across batches before verdicts; the same principle phrased five ways is one candidate. A good verdict cites evidence and shows exact proposed text; a bad one asserts similarity without quotes.

## Extraction criteria
Keep: actionable, checkable principles that change behavior in multiple domains. Exclude: tool-specific steps, one-skill trivia, style preferences with no consequence, and anything that would make a rule file so broad it is never read.

## Phase 3 — Review, then apply
Present a summary table (candidate, evidence count, verdict, target file) plus full proposed text. Apply nothing until the user approves item by item or in bulk. When applying: edit rule files, then optionally trim the duplicated passages in skills to a reference — only where the user approved, since skills must remain usable standalone if rules are not loaded. Save the report with decisions for audit.

## Example
"Measure before optimizing" appears in performance, database, and build skills → verdict Create `rules/measure-first.md` with the shared workflow, skills keep their domain-specific metrics. "Use `cargo clippy`" appears once → Reject as domain-specific.

## Pitfalls
- Distilling so aggressively that skills become hollow pointers.
- Creating a rule from two similar sentences that mean different things in context — check quotes, not vibes.
- Editing rules and skills in the same unreviewed sweep; stage it.

## Verification gate
- Every candidate has quoted evidence from the skills named.
- Approved changes applied exactly as shown; unapproved ones untouched.
- Rule files remain coherent (no duplicated sections) and skills still read sensibly on their own.
