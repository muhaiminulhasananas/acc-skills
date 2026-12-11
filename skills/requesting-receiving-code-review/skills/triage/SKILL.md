---
name: requesting-receiving-code-review-triage
description: Phase 3 of requesting-receiving-code-review — read all review feedback without reacting, classify each item must-fix / question / nit, verify it against the codebase, and stop and ask on anything unclear before any fix is made.
---

# Triage (Requesting & Receiving Code Review, Phase 3)

Read the feedback, understand it, verify it — before a single line changes. This is the phase that stops performative agreement and blind implementation.

## Inputs

- The reviewer's verdict and issue list from phase 2 (or feedback forwarded by the user from a human reviewer / PR).
- The codebase at the reviewed range, plus `muse.memory_search` for prior decisions behind the code.

## Steps

1. **Read all of it first.** Read the complete feedback without reacting and without starting any fix. Restate each item in your own words in the triage list — if you cannot restate it, you do not understand it yet.
2. **Classify every item** (one label each, no item unlabelled):
   - `must-fix` — breaks, security, data loss, wrong behaviour, missing planned functionality.
   - `question` — the reviewer asks why, or the item needs an answer rather than a code change.
   - `nit` — style, naming, polish; fix it, but never let it block a merge on its own.
   - `out-of-scope` — belongs to another PR, asks for a new feature, or is really a CI failure; record where it belongs, do not fix it quietly and do not drop it.
   - `unclear` — you cannot pin down what the reviewer wants, or two plausible fixes exist.
3. **Verify each item against the codebase** (the core of this phase — these checks for external feedback, all of them for any item that smells wrong):
   - Technically correct for THIS codebase and stack?
   - Breaks existing functionality or tests?
   - Is there a reason for the current implementation (prior decision, compatibility, legacy support)? Check memory and the code before assuming the reviewer knows.
   - Works on all platforms/versions the code supports?
   - Does the reviewer understand the full context, or is the feedback based on a partial read?
   - **YAGNI check:** if the reviewer suggests "implementing it fully" for a feature, grep the codebase for actual usage. If unused, the triage note is "not called anywhere — remove it (YAGNI)?" not a fix.
4. **Decide the disposition of each item:**
   - `fix` — verified correct; goes to phase 4.
   - `push-back` — verified wrong or YAGNI or conflicts with the user's prior architectural decision; record the technical reasoning and the code/test that proves it.
   - `answer` — a question; no code change, goes to the reply draft in phase 5.
   - `ask-the user` — unclear, or conflicts with the user's prior decision, or the fix needs his call (e.g. drop legacy support?). Nothing in this state is fixed in phase 4.
5. **The unclear rule — STOP.** If ANY item is `unclear`, stop the whole phase and ask the user about those items before anything is implemented. Items may be related; partial understanding is wrong implementation. Never implement the clear items first and ask about the rest later. Present the triage list with the unclear items marked and the exact question for each.
6. **Present the triage list to the user** (when feedback came from a human/PR, or when any item is `push-back` / `ask-the user` / `out-of-scope`): numbered, one line per item — label, disposition, and the one-line verification result. His pick of what to fix is approval to fix those in the working copy only — not approval to push or post replies.

## Rules

- **No performative agreement.** Never "You're absolutely right!", "Great point!", or "Let me implement that now" before verification. Restate the technical requirement, or start the verification directly.
- **No blind implementation.** A suggestion is not a fact until it survives the five checks.
- **Technical correctness over social comfort.** Pushing back on a wrong suggestion is the job; avoiding pushback is the failure. Push back with reasoning and evidence, never defensively.
- **No silent drops.** The triage list must account for 100% of the feedback items. An item in the review and nowhere in triage is a failure of the phase.

## Return

Return to the coordinator:

- `triage:` the numbered list — item, reviewer, label, disposition, one-line verification result (with file:line or grep evidence where it decided the disposition).
- `to_fix:` the items going to phase 4, in order.
- `push_back:` items with technical reasoning + proving code/test.
- `to_answer:` questions for the phase-5 reply draft.
- `ask_anas:` unclear / decision-needed items with the exact question for each — if non-empty, the run stops here until the user answers.
- `out_of_scope:` items with where they belong.
