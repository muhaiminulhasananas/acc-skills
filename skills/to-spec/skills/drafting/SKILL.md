---
name: drafting
description: "Use when the elicitation ledger is ready in a to-spec run: write the spec from the fixed template, number every requirement with its source tag, write one testable acceptance criterion per requirement, and fill non-goals, out of scope, decisions, and risks."
---

# Drafting (To-Spec, Phase 2)

Your job: write the spec document from the elicitation ledger, using the fixed template in the main skill. You add no new facts. Anything the ledger does not contain becomes an open question, never a requirement.

## What you receive

The elicitation return: mode, already-known decisions, contradictions, the provenance ledger, the open-question list, interview rounds used, and the spec size.

## Steps

### 1. Set the spec header

- Title: `Spec: <feature or product name>` — the user's name for it, not a name you invent.
- Status: `DRAFT` if any BLOCKING open question exists; `FINAL` only if the list has zero BLOCKING entries (verification confirms this in the next phase — set DRAFT here when in doubt).
- Date: today's date in `YYYY-MM-DD` format.
- Size: the size from elicitation.
- Source: what the spec was built from — the user's words, a chat, a `grill-me` session, a named doc.
- Owner: the user, unless the user named someone else.

### 2. Write Problem, Users, Goals

- **Problem:** one paragraph, from the user's perspective, with no solution in it. If the paragraph contains a solution ("by building an app that…"), move the solution out and rewrite the paragraph.
- **Users:** one line per user type — who they are, what they want from it. Use the user's own words for user types where they exist (for ShopExample: shop owner, shop staff, customer, rider).
- **Goals:** numbered, 1–5, each observable. A goal that cannot be observed ("improve the experience") is rewritten with an observable check or moved to Open Questions.

### 3. Write Non-goals

- Numbered, 1 or more. A spec with an empty non-goals section is incomplete — return to the ledger and the interview answers and name at least one thing deliberately excluded.
- Non-goals are intent: "we are not building X in this spec." Do not list things nobody proposed; list things a reader might wrongly expect.

### 4. Write Requirements

- Number every requirement `REQ-001`, `REQ-002`, … in order. Functional requirements first, then non-functional (performance, security, accessibility, offline behaviour) under their own subheading.
- Each requirement is one sentence, one behaviour, in the shape `As a <actor>, I want <feature>, so that <benefit>` where the idea supports that shape; otherwise one plain sentence stating one behaviour.
- Each requirement carries its ledger tag: `[STATED]`, `[DERIVED]`, or `[ASSUMED]`. Copy the tag from the ledger — never change a tag while drafting. A requirement with no tag is an error: stop and ask the orchestrator for the ledger entry.
- Never add a requirement that has no ledger entry. If a behaviour feels missing, add it to Open Questions as NON-BLOCKING and note it in your return.
- Respect the size budget: brief 3–8 requirements, standard 8–25, full 25–60 grouped by area. If the ledger holds more facts than the budget allows, group related facts under one requirement and note the grouping in your return.

### 5. Write Acceptance criteria

- One or more per requirement, each testable by observation: `REQ-001: <observable check>`.
- Each criterion names something a tester can see, count, or measure. A criterion that contains "works well", "fast enough", or "user-friendly" without a number or an observable check is rewritten or deleted.
- Cover the failure cases from the ledger: what happens when the user does nothing, when the shop is closed, when the phone is offline, when an order is rejected. A requirement with no failure-case criterion is flagged in your return.

### 6. Write Out of scope, Open questions, Decisions, Risks

- **Out of scope:** boundary, not intent — "X is a later phase", "Y is handled by another spec". At least one entry.
- **Open questions:** copy the elicitation list verbatim, with BLOCKING / NON-BLOCKING flags and owners intact, keeping each question's stable `OQ-NNN` ID — the same ID the async questionnaire uses, so an answer maps back to exactly one question. Never downgrade a BLOCKING question to NON-BLOCKING while drafting.
- **Decisions:** each with the reason in one line — "We chose X because Y." A decision with no reason is left out and reported as a gap.
- **Risks and assumptions:** each risk with its consequence in one line; assumptions repeat the `[ASSUMED]` requirements so a reader sees them in one place.

### 7. Check the language

- The spec is written in the user's language: Bengali if the user wrote in Bengali, English if he wrote in English. Never switch language mid-spec.
- Use the project's own vocabulary throughout (ShopExample's quick vs express tiers, ExampleApp's streak and freeze terms). A term the project does not use is defined on first use or replaced.

## Return contract

Return exactly this, nothing else:

- **spec_text:** the complete spec, in the fixed template order, ready to save to disk.
- **status:** DRAFT or FINAL, with one line why.
- **requirement_count:** total, with counts by tag ([STATED] / [DERIVED] / [ASSUMED]).
- **criteria_count:** total acceptance criteria, and any requirement with zero criteria (must be none — if one exists, name it).
- **gaps:** behaviours that felt missing but had no ledger entry (added to Open Questions as NON-BLOCKING); decisions left out for lack of a reason; requirements with no failure-case criterion.
- **blocking_open:** the count of BLOCKING open questions carried into the spec.

## Rules

- Add no new facts. The ledger is the only source of requirements.
- Never change a source tag, never downgrade a BLOCKING question, never delete an open question.
- One requirement, one behaviour. A requirement that contains "and" joining two behaviours is split into two requirements.
- Do not publish, email, message, or post the spec — delivery is the next phase's job.
- A spec with an empty non-goals section, an untagged requirement, or a requirement with zero acceptance criteria is incomplete — fix it before returning.
