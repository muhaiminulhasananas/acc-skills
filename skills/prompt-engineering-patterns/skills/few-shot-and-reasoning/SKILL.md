---
name: few-shot-and-reasoning
description: "Use after pattern-pick, when the rewrite needs examples or step-by-step reasoning: build 2-4 few-shot examples (including one edge case) and chain-of-thought steps, in the exact output format."
---

# Few-Shot & Reasoning (Prompt Engineering Patterns, Phase 3)

Your job: give the model something to copy (examples) and a path to follow (reasoning steps). You receive the phase-2 rewrite; you do not change its skeleton or its output schema — that is phase 4's job.

## What you receive

The phase-2 rewrite, the patterns applied, and the job type (generate / explain / transform / reason / extract / code / research).

## Steps

### 1. Decide whether examples are needed

- **Needed:** output shape matters (exam questions, JSON extraction, briefing format, code style) — or the task has edge cases the model keeps missing.
- **Not needed:** open-ended explanation, brainstorming, or a task where examples would over-constrain the answer. If not needed, say so in one line and return without examples. Do not pad.

### 2. Build the example set (when needed)

Fixed budget: **2–4 examples, never more.** Each example is an input/output pair in the exact format the rewrite demands.

- **Example 1 — the simple case:** the most common input, answered exactly as wanted.
- **Example 2 — the typical case:** a realistic input from the user's actual work (e.g. a real HSC chapter, a real ShopExample competitor, a real ExampleApp feature).
- **Example 3 — the edge case (mandatory if a third example exists):** the input the model gets wrong — empty input, ambiguous input, a boundary value, a trick question. Show the correct handling, not just the happy path.
- **Example 4 — only if a second edge case or a second format exists.** Never a fourth "more of the same".

Rules for every example:

- **Identical format.** Same markers, same headings, same field order in every example. Inconsistent formatting teaches inconsistency — the original's few-shot guide proves this and it is the most common failure in practice.
- **Real, not generic.** Use the user's material: HSC Chemistry Chapter 3, ShopExample's example-city launch cluster, ExampleApp Kotlin code. Generic "sentiment: positive" examples teach nothing about his jobs.
- **Short.** An example longer than the real input wastes tokens and dilutes focus. Trim each example to the smallest input that still shows the pattern.
- **Label the edge case.** Write one line above it: "Edge case: …" so the reader (and the model) sees why it is there.

### 3. Build the reasoning steps (when the job needs reasoning)

Apply to reason / code / research jobs and multi-step generate jobs (e.g. a chemistry numerical, a debugging task, a rollout plan). Skip for simple generate/transform jobs.

- **Zero-shot CoT first:** add the trigger line "ধাপে ধাপে চিন্তা করো" / "Think step by step:" and a numbered-step output shape. Do not add few-shot reasoning traces unless the zero-shot version fails in testing — progressive disclosure (pattern 6).
- **Few-shot CoT only on failure:** if phase 5 reports wrong reasoning, add one worked trace (worked example with explicit steps, then the answer, then a verification line) — the classic Roger-tennis-balls shape from the original, rebuilt with the user's material (e.g. a mole-calculation or a per-order-profit calculation for ShopExample).
- **Verification step (always with CoT):** end the reasoning block with "Verify: re-check each step against the question; if a step is wrong, correct it before giving the final answer." A reasoning chain without a verification step is how confident wrong answers happen.
- **Least-to-most for complex jobs:** if the task decomposes (e.g. "plan the ShopExample example-port-city launch"), split it in the prompt: 1) list sub-problems, 2) solve each in order, 3) combine. Do not ask for the final answer in the same breath as the decomposition.

### 4. Token check

Count roughly: examples + reasoning instructions must leave room for the real input and the answer. If the example set is longer than the expected input, cut the longest example first. State the rough token share in your return (e.g. "examples ≈ 300 tokens, input ≈ 200").

## Return contract

Return exactly this, nothing else:

- **examples_needed:** yes / no, with one line why.
- **examples:** the 2–4 pairs, verbatim, in the exact output format, each labelled simple / typical / edge.
- **reasoning:** the CoT block to insert (zero-shot trigger + step shape + verification line), or "none needed".
- **insertion_point:** exactly where in the phase-2 rewrite these go (e.g. "after the Constraints section, before Input").
- **token_note:** rough token share of examples + reasoning vs input.
- **rewritten_with_examples:** the full phase-2 prompt with examples and reasoning inserted — copy-paste ready.

## Rules

- Never change the output schema. If an example disagrees with the phase-2 output shape, the example is wrong — fix the example.
- Never invent facts inside examples. Every example input must be real (the user's material) or clearly labelled hypothetical.
- Bengali for study/exam work, including example questions and reasoning steps.
