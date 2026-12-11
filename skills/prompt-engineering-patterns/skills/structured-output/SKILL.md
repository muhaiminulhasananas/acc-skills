---
name: structured-output
description: "Use after pattern-pick (in parallel with few-shot-and-reasoning), when the rewrite needs a fixed output shape: define the schema, delimiters and self-check gate, and strip anything that breaks parsing."
---

# Structured Output (Prompt Engineering Patterns, Phase 4)

Your job: make the output machine-checkable. You receive the phase-2 rewrite (and, if it exists, the phase-3 version with examples); you do not change the task, the role, or the examples — you fix the shape and the verification gate.

## What you receive

The phase-2 rewrite (or phase-3's `rewritten_with_examples`), the job type, and what consumes the output (chat reply, a file, a next agent step, an app).

## Steps

### 1. Pick the output shape by consumer

| Consumer | Shape |
|---|---|
| Chat reply the user reads (exam pack, explanation, briefing) | Numbered/headed sections in plain text or Markdown; no JSON |
| A file or a next agent step (SME grant checklist, briefing template) | Fixed Markdown sections with fixed headings, in a fixed order |
| An app or a script (ExampleApp data, extracted form fields) | JSON object with named keys; no text outside the JSON |
| A comparison or decision (options, A/B) | A table with fixed columns, then a one-line recommendation |

Do not use JSON for a human-read answer — it is harder to read and invites the model to pad keys. Do not use free prose for an app-fed answer — it cannot be parsed.

### 2. Write the schema

- **Markdown shape:** list the exact headings in order, with what goes under each (e.g. `## Findings`, `## Confidence`, `## What I did not check`). State the count rule (e.g. "exactly 5 questions").
- **JSON shape:** list every key, its type, and whether it is required. One example object, with realistic values — not empty strings. Add: "Output ONLY the JSON object, no text before or after it."
- **Table shape:** list the columns and one example row.

Add a fallback line for every schema: "If you cannot fill a field from the input, write `unknown` / `জানা নেই` — do not invent a value." Invented values are the failure this phase exists to prevent.

### 3. Fix the delimiters

- Input goes between explicit markers (`--- INPUT ---` / `--- END INPUT ---`); examples between `--- EXAMPLE ---` markers. Never let input and instruction share a paragraph.
- If the input itself may contain the marker text, say so and pick a rarer marker.
- One instruction per line in Constraints. A paragraph of constraints gets half-read; a list gets followed.

### 4. Add the self-check gate (Pattern 4)

Append a verification block the model must run before answering. Pick the checks that fit the job (3–5 max):

- **Format check:** "Does the output match the schema exactly — same headings/keys, same counts?"
- **Coverage check:** "Does it answer every part of the task, and nothing outside it?"
- **Grounding check:** "Is every fact from the provided input or a named source? If not, mark it `unverified`."
- **Arithmetic check (reason/code jobs):** "Recompute each calculation; if it does not match, correct it."
- **Language check (exam work):** "Is the whole answer in Bengali script?"

End with: "If any check fails, revise the answer before responding. Do not explain the failure — fix it."

### 5. Strip parse-breakers

Remove from the rewrite anything that breaks the shape: "feel free to…", "you may also…", "in your own words", open-ended invitations, and any second output format. One shape, stated once.

## Return contract

Return exactly this, nothing else:

- **shape:** markdown sections / JSON / table, with the consumer it serves.
- **schema:** the exact headings/keys/columns, in order, with types and required flags.
- **example_output:** one complete example output in the schema, with realistic values.
- **delimiters:** the input/example markers used.
- **self_check:** the 3–5 verification checks, verbatim.
- **rewritten_final:** the full prompt (phase-2/3 text + this phase's schema, delimiters, and self-check) — copy-paste ready.
- **stripped:** anything removed as a parse-breaker, or "nothing".

## Rules

- Never change the task or the role to fit the schema. If the schema cannot express the task, the schema is wrong.
- Never claim JSON mode, function calling, or any model feature the target tool does not have. In plain chat (Muse, Gemini in AI Studio), "JSON mode" does not exist — the schema is enforced by instruction text alone, and the self-check is what makes it hold. Say so if the user asks why a structured answer still varies.
- Bengali for study/exam work: headings and field labels in Bengali where the answer is Bengali.
