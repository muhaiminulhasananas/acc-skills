---
name: doc-context-gathering
description: "Phase 1 of doc-coauthoring — gather the meta-context and the user's knowledge before any drafting starts: document type, audience, desired impact, template, constraints, language, then an info dump and clarifying questions. Use at the start of a co-authoring run, after the user accepted the workflow. Do NOT use to draft sections or to test the document."
---

# Context Gathering (Doc Co-Authoring, Phase 1)

Your job: close the gap between what the user knows and what the drafting agent will need, so later phases ask about edge cases and trade-offs instead of basics. You write no document content in this phase. You return a context brief the refinement phase builds on.

## What you receive

The user's request, the document type if named, TODAY's date, and the effort tier (light / standard / thorough) from the main skill.

## Steps

### 1. Check memory first

Run `muse.memory_search` for what is already known about the topic (ShopExample model and rollout, SME grant form state, HSC exam plan, ExampleApp). Memory outranks asking the user to repeat facts. Record each memory-sourced fact with its source line so the fact gate in phase 4 can check it. Never present a memory fact as verified for the document — memory is a lead, not a source.

### 2. Ask the five meta-questions

Ask these five, in one message, and tell the user shorthand answers are fine:

1. What type of document is this? (technical spec, decision doc, proposal, business-plan section, application narrative, study notes)
2. Who is the primary audience? (name the readers — SME grant reviewers, an investor, the user's future self revising for an exam)
3. What impact should the document have when someone reads it? (approve, fund, decide, learn, act)
4. Is there a template or a specific format to follow? If yes, ask for the template file or link.
5. What constraints apply? (length, deadline, language, facts that must appear, facts that must not appear)

Language rule: ask which language the document will be in. Default: Bengali for HSC study material and Bengali paperwork; English for business documents aimed at English readers. Record the choice — later phases never switch it without asking.

### 3. Pull in a template or an existing document

- If the user provides a template file, read it with `muse.read`.
- If the user provides a Google Docs link, read it through the Google Docs connector (read `/opt/hatch/connectors/google_docs/CONNECTOR.md` first).
- If the user is editing an existing shared document, read its current state the same way. Check images for missing alt-text: if an image has no alt-text, say so and offer to generate alt-text from images the user pastes into chat — a reader who pastes the doc into an AI tool cannot see an undescribed image.
- Record the template's section headings verbatim. They become the starting structure in phase 2.

### 4. Invite the info dump

Tell the user to dump all context they hold, unorganised, in whatever form is fastest: stream-of-consciousness text, links to shared documents, pointers to team channels or threads. Ask for: background on the project or problem; related discussions or documents; why alternative solutions were rejected; timeline pressures; technical architecture or dependencies; stakeholder concerns; organisational context the document must respect.

If the user points at a channel, thread, or document the agent can reach through a connected app, say so and read it now. If it cannot be reached, say so plainly and ask the user to paste the relevant part.

### 5. Ask clarifying questions

When the user signals the dump is done (or after a substantial dump), generate numbered clarifying questions from the gaps in the context:

- Budget: light tier up to 5 questions, standard and thorough tiers 5–10.
- Each question targets one gap: a missing fact, an unstated trade-off, an ambiguous audience, a decision the document must record.
- Tell the user they may answer in shorthand (for example "1: yes, 2: see the plan, 3: no because of backwards compatibility"), link to more documents, or keep dumping.

### 6. Check the exit condition

Sufficient context is gathered when the clarifying questions show understanding — when edge cases and trade-offs can be asked about without needing basics explained. If the questions still need basics explained, ask one more round (maximum 2 rounds of clarifying questions; after that, record the remaining gaps as open questions for phase 2 instead of stalling the run).

Ask the user whether there is more context to add or whether drafting starts now. If they want to add more, let them. When ready, hand off to phase 2.

## Return contract

Return exactly this, nothing else:

- **Document profile:** type, audience, desired impact, template (or "none"), constraints, language, effort tier.
- **Context brief:** the facts gathered, grouped by theme, each tagged with its origin (user-stated / memory / template / linked document). User-stated facts are marked as the user's own words.
- **Open questions:** gaps that remain, each with why it matters for the document.
- **Structure hint:** the template's headings if a template exists, otherwise 3–5 suggested sections for the document type.
- **Sources pulled in:** every document, link, or thread read, with its location.

## Rules

- Never draft document content in this phase. Gathering and drafting are separate phases.
- Never ask the user to repeat a fact that memory or a linked document already holds.
- Never invent context to fill a gap — record the gap as an open question.
- A template heading is copied verbatim, never paraphrased into a different heading.
