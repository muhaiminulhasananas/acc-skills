---
name: prompt-engineering-patterns
description: "Use when the user asks to write, improve, debug, test or reuse a prompt — for Muse, Claude, Gemini in AI Studio, or any LLM — or wants reusable prompt patterns (role+task+constraints, few-shot, chain-of-thought, self-check, structured output, iteration loops). Delivers a rewritten prompt with before/after examples and a tested iteration plan, not just advice. Do NOT use for a one-line question that needs a direct answer, or for running the prompt's own task instead of improving the prompt."
---

# Prompt Engineering Patterns (Muse)

Turn a vague prompt into a prompt that works reliably — one phase at a time, one dedicated agent per phase, with a fixed test budget and explicit stop conditions. The spine is the wshobson/agents `prompt-engineering-patterns` skill (read in full 2026-11-16): few-shot, chain-of-thought, structured output, prompt optimisation, templates, system prompts. That original is a flat advice file written for Python/LangChain production apps — no method, no test discipline, no before/after proof. This version keeps its patterns and adds what it lacks: a deterministic 5-phase method, a pattern library with before/after examples grounded in the user's real prompts (AI Studio Gemini prompts, ShopExample research prompts, HSC Chemistry questions in Bengali), fixed test budgets, and a stop rule so iteration never runs open-ended.

No performance number is claimed for this skill. It is stronger by method — a diagnosed failure, a chosen pattern, a tested rewrite — not by a measured multiple.

## When to use

- The user pastes a prompt and asks to improve it, fix it, or make it work better.
- The user wants a reusable prompt template for a repeating job (research briefings, exam questions, code review, app prompts for AI Studio).
- The user asks about a pattern by name: few-shot, chain-of-thought, self-check, structured output, role prompts, iteration loops.
- A prompt keeps giving inconsistent, vague, or wrong-format outputs and needs debugging.

## When NOT to use

- A one-line question that needs a direct answer — answer it directly, don't engineer a prompt for it.
- Running the prompt's own task (e.g. actually doing the research or solving the chemistry problem) — load the skill for that task instead; this skill improves the prompt, it does not execute it.
- The user asked for a quick rewrite with no testing — do a single-pass rewrite and say plainly it is untested.

## The 7 patterns (summary — full library in `references/pattern-library.md`)

| # | Pattern | Fixes | Use when |
|---|---|---|---|
| 1 | Role + Task + Constraints | Vague, drifting, wrong-tone output | Every prompt; the mandatory skeleton |
| 2 | Few-shot | Wrong format, wrong style, missed edge cases | Output shape matters and can be shown |
| 3 | Chain-of-thought | Wrong answers on multi-step work | Math, reasoning, debugging, planning |
| 4 | Self-check / verification | Confident errors, unchecked claims | Any answer that will be acted on |
| 5 | Structured output | Unparseable or inconsistent format | Output feeds a file, app, or next step |
| 6 | Progressive disclosure | Over-engineered prompt, token bloat | Start simple; add complexity only on failure |
| 7 | Iteration loop | "Keep tweaking" with no end | Any prompt worth keeping — fixed budget, stop rule |

**The skeleton every prompt gets (Pattern 1):** Role (who the model is) + Task (what to do, one verb) + Input (the material, delimited) + Constraints (format, length, language, what NOT to do) + Output (exact shape) + Self-check (how to verify before answering). If any slot is empty, the prompt is unfinished — diagnose says so.

## Effort tiers — scale to the prompt

| Tier | When | Phases | Test set |
|---|---|---|---|
| quick | One prompt, one obvious fix, user wants it now | Diagnose + pattern-pick only, single-pass rewrite | None — label it untested |
| standard | The default: a prompt worth reusing | All 5 phases | 5–10 test cases, 1 A/B round |
| deep | A prompt that drives a recurring job (daily ShopExample briefing, exam packs, AI Studio app prompts) | All 5 phases + a saved template file | 10 test cases, up to 3 iterations, versioned file |

Never run a deep tier on a one-off prompt. Never present a quick rewrite as tested.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Diagnose | `skills/diagnose/SKILL.md` | Classify the job, extract role/task/constraints/output, name the failure mode, pick the tier |
| 2. Pattern-pick | `skills/pattern-pick/SKILL.md` | Choose 1–3 patterns from the library, rewrite the prompt, show before/after |
| 3. Few-shot & reasoning | `skills/few-shot-and-reasoning/SKILL.md` | Build few-shot examples (2–4, one edge case) and CoT steps where the task needs reasoning |
| 4. Structured output | `skills/structured-output/SKILL.md` | Fix the output schema, delimiters, and self-check gate |
| 5. Test & iterate | `skills/test-and-iterate/SKILL.md` | Run the fixed test set, A/B the rewrite vs the original, iterate within budget, version the winner |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Phases 3 and 4 may run in parallel after phase 2, since they work on different parts of the same rewrite. Do not poll for results — results arrive as handoffs. A subagent's "success" report is never evidence on its own — verify the rewritten prompt and test results on disk before reporting.

## Worked examples

**Example 1 — standard tier, HSC Chemistry (Bengali).** the user pastes: "রসায়ন প্রশ্ন বানাও" ("make chemistry questions"). Diagnose: no role, no topic, no level, no count, no answer format — failure mode is under-specification. Pattern-pick applies Pattern 1 + 5: role = HSC Chemistry examiner, task = 5 questions on Chapter 3 periodic properties, constraints = Bengali, HSC level, one numerical + one reasoning question, output = numbered questions with marks and a separate answer key. Few-shot adds one model question/answer pair. Test-and-iterate runs 5 test topics; the rewrite is saved as a template. Delivered in Bengali.

**Example 2 — deep tier, ShopExample research prompt.** The daily-briefing prompt drifts: some days it returns news, other days opinions, no sources. Diagnose: failure mode is no output schema and no grounding rule. Pattern-pick applies Patterns 1 + 4 + 5: role = startup research analyst, constraints = Dhaka delivery market only, sources required, output = fixed sections (findings, confidence, what was not checked). Structured-output adds the return schema. Test-and-iterate A/Bs old vs new on 10 past briefing topics; the winner is versioned to `~/workspace/prompts/` as the briefing template.

**Example 3 — quick tier, AI Studio Gemini prompt.** the user pastes a long ExampleApp prompt that produces a wall of code with no explanation. Quick rewrite: add role (senior Android/Kotlin developer), constraints (explain each change in 2–3 lines, no unrelated refactoring), output (code block, then explanation). Labelled untested; no test phase.

## Rules that never bend

- **Show the before and the after.** A rewrite without the original beside it is unreviewable. Every delivery shows both, plus one line naming what changed and why.
- **Change one thing per iteration.** If two patterns change at once and the output improves, nobody knows which one helped. Test-and-iterate enforces this.
- **Fixed budgets.** Standard tier: 5–10 test cases, 1 A/B round, max 3 iterations. Deep tier: 10 test cases, max 3 iterations. Stop when the pass bar is met (see test-and-iterate) or the budget is spent — whichever comes first. Never iterate endlessly; token discipline is a user rule.
- **Never claim what wasn't run.** A prompt is "tested" only if the test set was actually run and the results are shown. Otherwise it is "untested" — say so in plain words.
- **Bengali for study/exam work.** Prompts and outputs for HSC Chemistry and other exam preparation are in Bengali (বাংলা স্ক্রিপ্ট), including any saved template file.
- **No secrets in prompts.** Never put a password, token, API key, or PIN into a prompt or a template file. If a task seems to need one, stop and say so.
- **Approval before outward action.** A prompt that would send an email, message, or post is delivered as text only; nothing is sent without the user's explicit approval.
- **Grounding rule for factual prompts.** Any prompt whose output will state facts must carry the instruction "base the answer only on the provided context / checked sources; say 'I don't know' rather than guessing" — the original's RAG pattern, made mandatory here.
- **Prompt templates live on disk.** A deep-tier winner is saved as a file (e.g. `~/workspace/prompts/<name>.md`) with a version number and date, so it is reused instead of re-invented. Quick/standard rewrites live in the chat unless the user asks for a file.
- **Start simple (Pattern 6).** Never open with the most complex prompt. If the simple version passes the test set, stop — do not add few-shot, CoT, or structure it does not need.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases 3 and 4 may run in parallel after phase 2.
- `muse.memory_search` — check what is already known (the user's standing prompts, past rewrites) before inventing a new template.
- `muse.read` / `muse.write` — read the prompt the user pasted or the file it lives in; save deep-tier winners to `~/workspace/prompts/`.
- `browser.search` / `browser.open` — only when the prompt's test set needs a live fact checked; never to "verify" a prompt by assertion.
- Artifact tools — write the before/after + test report as a document when the user asked for a file.
