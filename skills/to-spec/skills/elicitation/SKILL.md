---
name: elicitation
description: "Use when starting a to-spec run, before any spec text is written: decide synthesis mode vs interview mode, check what the user already decided, run the bounded interview, and build the provenance ledger and the open-question list with blocking flags."
---

# Elicitation (To-Spec, Phase 1)

Your job: turn the user's idea into the raw material a spec is written from — stated facts, derived facts, assumptions, and open questions — without inventing anything. You write no spec text. You return a ledger the drafting phase builds from.

## What you receive

The user's idea as stated, plus any context the orchestrator has (earlier conversation, the user's own records it already checked, the spec size: brief, standard, or full).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the idea's topic first, with 2–3 phrasings. The user's own records outrank a web guess.
- Read the workspace files the idea touches: existing specs under `~/workspace/specs/`, project notes for ShopExample, ExampleApp, or the app in question. Use `muse.read` and `muse.exec` with `ls` to find them.
- Record every recorded decision that constrains the spec (for ShopExample: category order fashion → medicine → gadget accessories, 4–5 km radius, quick vs express tiers, launch clusters; for ExampleApp: partner-email approval, locked partner email, Simple Mode default; for all builds: Vercel + Supabase stack).
- If a recorded decision contradicts the new idea, do not overwrite it — record the contradiction as a BLOCKING open question in step 4.

### 2. Decide the mode

- **Synthesis mode** — use when the idea arrives with a finished discussion behind it (a long chat, a `grill-me` session, a doc the user pasted). No interview. Extract stated facts from the discussion and go to step 3.
- **Interview mode** — use when the idea is a rough sentence or paragraph with gaps. Interview, under the fixed budget in step 3.
- **Mixed mode** — the common case: synthesise what the discussion already settled, then interview only on what remains unknown. Interview questions cover only the gaps; never re-ask what the discussion already answered.
- If the mode is unclear, pick mixed mode and say so in your return.

### 3. Run the bounded interview (interview and mixed mode only)

- Budget: brief size — 1 round, at most 4 questions. Standard and full sizes — at most 2 rounds, at most 6 questions per round, one round at a time, waiting for answers between rounds.
- Ask about the decisions a builder cannot make alone: who the users are, what "done" means, what is deliberately excluded, what happens in the failure cases (no answer, closed shop, offline phone, rejected order), and what the limits are (numbers, radii, time windows, prices).
- Ask one round, wait for the answers, then decide whether round 2 is needed. Round 2 covers only what round 1 left unanswered or what the answers revealed.
- When the budget is spent, stop. Unanswered items become open questions in step 4 — the interview never continues past its budget.
- Never ask a question the context from step 1 already answers. Never ask two questions that are the same question in different words.

### 3b. No-contact (async) interview — when the user cannot be reached in this run

- If you cannot reach the user in this run (you are a subagent, a background or scheduled run, or a handoff where the user is not present), the interview is NOT skipped. A return that says "0 rounds, 0 questions asked" with no questionnaire file has failed this phase.
- Write the budgeted questions into a standalone questionnaire file, `~/workspace/specs/<slug>-INTERVIEW.md` (same budget as above: brief 1 round max 4 questions; standard/full max 2 rounds max 6 per round — write round 1 now, and list round 2 as follow-up questions to ask once round-1 answers arrive).
- Every question carries its stable `OQ-NNN` ID — the same ID the spec's Open Questions section will use, so an answer maps back to exactly one question. Each entry has: the question, why the builder needs the answer (one line), candidate options drawn from the sources where any exist — each labelled `SUGGESTION, not a decision` (a suggestion is never presented as the user's answer) — and a blank `Answer:` line.
- Questionnaire template:

```markdown
# Interview: <feature or product name> — async questionnaire
- Spec: <slug>-SPEC.md (DRAFT until these are answered)
- Date issued: <YYYY-MM-DD>
- Owner: the user
- How to answer: reply with the OQ- ID and your answer for each question, or write the answer under `Answer:` and return this file.

## Round 1
### OQ-01 — <question>
- Why the builder needs it: <one line>
- Suggestions (not decisions): <options from sources, if any; or "None — no source suggests an answer.">
- Answer:
## Round 2 (ask after round-1 answers arrive)
### OQ-07 — <follow-up question>
- Why the builder needs it: <one line>
- Suggestions (not decisions): <...>
- Answer:
```

- Every question in the questionnaire also appears in the open-question list in step 5 with the same OQ- ID and the same BLOCKING / NON-BLOCKING flag. A question that exists in only one of the two places is incomplete — fix it before returning.

### 4. Build the provenance ledger

Every fact in the ledger carries one tag:

- `[STATED]` — the user said it. Record the quote or a close paraphrase and where it came from (this chat, a named doc, a memory record).
- `[DERIVED]` — follows from a stated fact. Record the derivation in one line: "REQ follows from STATED fact X because Y."
- `[ASSUMED]` — the builder needs an answer and the user has not given one. Record it as an assumption and also as a BLOCKING open question. If the user confirms an assumption during the interview, retag it `[STATED]` and remove its blocking question — a confirmed assumption is no longer an assumption.

### 5. Build the open-question list

- Each entry: the question, `BLOCKING` or `NON-BLOCKING`, an owner (default: the user), and the requirement it blocks (by number once drafting assigns numbers, or by topic here).
- `BLOCKING` means a builder cannot start, or cannot finish, without the answer. `NON-BLOCKING` means the build can start and the answer can land later.
- A question with no owner, or with no blocking flag, is incomplete — fix it before returning.

## Return contract

Return exactly this, nothing else:

- **mode:** synthesis / interview / mixed, with one line why.
- **already_known:** recorded decisions that constrain the spec, each with its source; or "nothing".
- **contradictions:** recorded decisions that contradict the new idea, each as a BLOCKING open question; or "none".
- **ledger[]:** each fact with `tag` ([STATED] / [DERIVED] / [ASSUMED]), `fact`, `source` (quote or paraphrase + where it came from), and for DERIVED facts the `derivation` line.
- **open_questions[]:** each with `question`, `blocking` (BLOCKING / NON-BLOCKING), `owner`, `blocks` (topic or requirement it blocks), and its stable `id` (`OQ-001`, `OQ-002`, …) — the same ID the questionnaire and the spec use.
- **interview_rounds_used:** number of rounds run, number of questions asked; or "0 live — async questionnaire issued" with the questionnaire file path when step 3b was used.
- **interview_file:** the full path of the questionnaire file (`~/workspace/specs/<slug>-INTERVIEW.md`) when step 3b was used; or "none — live interview".
- **size:** brief / standard / full, confirmed or corrected with one line why.

## Rules

- No spec text in this phase — facts and questions only.
- Never invent a requirement. If a fact has no source, tag it `[ASSUMED]` and flag it BLOCKING.
- Never fill a gap silently. An unknown answer becomes an open question, never a stated fact.
- If no live contact with the user is possible in this run, the async questionnaire (step 3b) is mandatory — a return of "0 rounds, 0 questions asked" with no questionnaire file is incomplete.
- If the idea turns out to be a question ("is this a good idea?"), a request for code, or a one-line answer, say so and stop: this skill is the wrong tool for it.
- A return missing the ledger, the open-question list, or the blocking flags is incomplete — fix it before dispatching the next phase.
