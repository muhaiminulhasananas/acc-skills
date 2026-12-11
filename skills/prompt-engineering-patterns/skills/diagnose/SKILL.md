---
name: diagnose
description: "Use when starting a prompt-engineering run, before rewriting anything: classify the prompt's job, extract its role, task, constraints and output shape, name the exact failure mode, and pick the effort tier."
---

# Diagnose (Prompt Engineering Patterns, Phase 1)

Your job: understand the prompt before anyone touches it. You do not rewrite anything. You return a diagnosis the later phases build from.

## What you receive

The user's prompt (pasted text, or a file path to read with `muse.read`), what it is for, who will use it (Muse, Claude, Gemini in AI Studio, another LLM), and any example of bad output it produced.

## Steps

### 1. Check what is already known

- Run `muse.memory_search` for the prompt's job (e.g. ShopExample briefing prompts, HSC question prompts, AI Studio app prompts). If a working template already exists, say so and name its file — do not diagnose a fresh prompt when a proven one exists.
- Note anything already known in your return, so later phases don't re-invent it.

### 2. Classify the job

Pick one primary job (and at most one secondary):

| Job | Examples in the user's work |
|---|---|
| generate | Exam questions, ShopExample briefing, blog/product text |
| explain | HSC Chemistry concept in Bengali, AI Studio reply explained |
| transform | Summarise, translate, convert format |
| reason | Solve a chemistry numerical, debug Kotlin code |
| extract | Pull structured data from a form, a page, a chat |
| code | Write/fix ExampleApp Kotlin, Vercel/Supabase code |
| research | ShopExample competitor check, market research |

If the prompt tries to do two jobs at once (e.g. "research and write the report and make the slides"), flag it: split the prompt or pick the primary job and mark the rest out of scope.

### 3. Extract the skeleton slots

Score each slot present / missing / vague:

- **Role:** who the model is (e.g. "HSC Chemistry examiner", "senior Android developer").
- **Task:** the one verb — what to do.
- **Input:** the material, delimited (paste it between markers; never buried in prose).
- **Constraints:** format, length, language, tone, what NOT to do.
- **Output:** exact shape (numbered list, JSON keys, sections, word count).
- **Self-check:** any instruction to verify before answering.

A prompt with 2 or fewer slots filled is under-specified; with all 6 filled it is probably a different problem (bad examples, wrong model, or a task that needs splitting).

### 4. Name the failure mode (exactly one primary)

- **under-specified** — slots missing; output drifts each run.
- **wrong format** — content is fine, shape is wrong (wall of text, no headings, unparseable).
- **wrong reasoning** — multi-step answers are wrong; steps skipped or circular.
- **hallucination** — facts invented; no grounding instruction and no source requirement.
- **example pollution** — few-shot examples teach the wrong format or wrong task.
- **over-engineered** — a long complex prompt for a job the simple version already does; token bloat.
- **tone/language mismatch** — right answer, wrong register (English when Bengali was needed, formal when simple was needed).
- **no failure yet** — a new prompt with no bad output; the job is to build it right first time.

Quote the exact line(s) that cause the failure. A failure mode with no quoted evidence is a guess.

### 5. Pick the effort tier

- **quick** — one obvious fix, user wants it now, prompt is a one-off. No test phase.
- **standard** (default) — prompt worth reusing; needs a test set.
- **deep** — drives a recurring job (daily ShopExample briefing, exam packs, AI Studio app prompts); needs a versioned template file.

### 6. Set the pass bar (standard/deep only)

State in one line what "good enough" means for this prompt, e.g. "8/10 test cases return the right format with no invented facts". Test-and-iterate uses this bar and no other.

## Return contract

Return exactly this, nothing else:

- **prompt:** the original prompt, verbatim (or its file path).
- **job:** primary (+ secondary if any), with one line why.
- **slots:** each of the 6 slots — present / missing / vague, with a quote where present.
- **failure_mode:** the one primary mode, with the quoted lines that cause it.
- **already_known:** existing template or past rewrite found in memory, or "nothing".
- **effort_tier:** quick / standard / deep, with one line why.
- **pass_bar:** the one-line pass bar (standard/deep), or "n/a — quick tier".
- **out_of_scope:** anything the prompt asks for that belongs in a separate prompt.

## Rules

- Diagnose, don't rewrite. No improved wording in this phase — that is phase 2's job.
- One primary failure mode. If two seem equal, pick the one whose fix is cheapest to test and note the other as secondary.
- Bengali for study/exam work: if the prompt is for HSC or exam preparation, note the language requirement (Bengali script) in the constraints slot.
- Never put a password, token, or API key into the diagnosis or any prompt. If the prompt contains one, flag it and stop.
