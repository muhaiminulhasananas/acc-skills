---
name: doc-reader-testing
description: "Phase 3 of doc-coauthoring — test the draft with a fresh agent that has only the document: predict what readers will ask, run the questions, check for ambiguity, false assumptions, and contradictions, then loop fixes back to refinement. Use after the draft is complete, before final delivery. Do NOT use to draft content or to deliver the document."
---

# Reader Testing (Doc Co-Authoring, Phase 3)

Your job: find out whether the document works for a reader who was not in the room. You run the test; you do not write the fixes yourself. Fixes go back to refinement. You return a test report with a pass or fail verdict per question and per check.

## What you receive

The phase 2 return: draft location, sections and their status, user preferences learned, open questions, known issues.

## Steps

### 1. Predict reader questions

Generate the questions a real reader would ask when trying to use the document:

- Budget: light tier 3–5 questions, standard and thorough tiers 5–10.
- Each question must be answerable from the document alone if the document works — a question about the core decision, a question about a number or date in the document, a question a sceptical reader would ask, a question from someone who arrives at the document with no prior context.
- Write the questions down. They are the test set, and they do not change once testing starts.

### 2. Spawn the fresh reader

Spawn ONE fresh agent with ONLY these two inputs: the full document content and the test questions. The reader agent receives no conversation history, no context brief, no phase 1 or phase 2 returns, and no knowledge of what the authors intended. That isolation is the whole point of the test — context bleed hides blind spots.

Instruct the reader agent to return, for each question: the answer in its own words; whether anything was ambiguous or unclear; what knowledge or context the document assumes the reader already has.

If no subagent is available, hand the test to the user instead: give them the questions and the instructions to open a fresh conversation, paste the document, ask the questions, and report back what the fresh reader got wrong or struggled with. Record that the test was manual.

### 3. Run the additional checks

Instruct the same fresh reader (or a second fresh agent with only the document) to answer three checks:

1. What in this document might be ambiguous or unclear to readers?
2. What knowledge or context does this document assume readers already have?
3. Are there any internal contradictions or inconsistencies?

For the thorough tier, add a fourth check: list every factual claim in the document and mark each one as sourced in the document, user-stated, or unsourced.

### 4. Score the results

For each test question, record one verdict:

- **Pass** — the reader's answer matches the authors' intent, with no ambiguity flagged.
- **Partial** — the answer is broadly right but hedged, incomplete, or built on a stated assumption the document never makes explicit.
- **Fail** — the reader's answer is wrong, or the reader could not answer from the document.

For each additional check, record each issue found with the exact passage it refers to (quote the passage, never paraphrase it into a different claim).

### 5. Report and fix loop

Report the verdicts to the orchestrator with the exact passages behind every partial and fail. If issues were found, the run loops back to refinement for the problematic sections only — unaffected sections are not re-opened.

Fix-loop budget: maximum 2 loops back to refinement. After the second loop, run the test once more on the changed sections only. If issues remain after that, report them as known limitations in the phase 4 handoff instead of looping again — endless refinement is a defect, not diligence.

## Exit condition

The document passes reader testing when the fresh reader answers the test questions correctly and the additional checks surface no new gap or ambiguity. A pass with recorded minor issues is a pass — list the issues in the return and let phase 4 decide whether they block delivery.

## Return contract

Return exactly this, nothing else:

- **Test set:** the questions asked, verbatim.
- **Verdicts:** per question — pass / partial / fail, the reader's answer, and the exact passage behind a partial or fail.
- **Additional checks:** each ambiguity, assumed-knowledge item, and contradiction found, with the quoted passage.
- **Fixes requested:** the sections to loop back to refinement, and the exact change each one needs.
- **Loops used:** how many fix loops ran (0, 1, or 2).
- **Overall verdict:** pass or fail, with one line saying why.
- **Manual test:** "yes" if the user ran the test by hand, with what they reported.

## Rules

- The reader agent never receives conversation history. Any test run where the reader saw the context brief is void — re-run it with a fresh agent.
- A reader answer that contradicts the authors' intent is evidence about the document, never evidence that the reader is wrong. Fix the document, not the verdict.
- Never soften a fail into a partial to reach a pass. A verdict changed after the fact is recorded with its original verdict beside it.
- Never invent what the reader said. Quote the reader's answer.
