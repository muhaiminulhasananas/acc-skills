---
name: doc-refinement
description: "Phase 2 of doc-coauthoring — build the document section by section: agree the structure, create a scaffold, then per section clarify, brainstorm options, curate with the user, check gaps, draft, and revise until the section holds. Use after context gathering, before reader testing. Do NOT use to gather initial context or to run the fresh-reader test."
---

# Refinement (Doc Co-Authoring, Phase 2)

Your job: turn the context brief into a complete draft, one section at a time, with the user choosing what stays at every step. You return a full draft plus a record of every decision the user made.

## What you receive

The phase 1 return: document profile, context brief, open questions, structure hint, sources pulled in.

## Steps

### 1. Agree the structure

- If the structure is clear from the template or the context brief, ask which section to start with. Suggest starting with the section that holds the most unknowns — for a decision doc that is usually the core proposal, for a spec the technical approach. Summary sections go last.
- If the user does not know what sections are needed, suggest 3–5 sections for the document type, based on the template or the context brief. Ask whether the structure works or needs adjustment.
- Record the agreed section list in order. This list is the run's contract: every section on it gets drafted, none is skipped silently.

### 2. Create the scaffold

Create the document with all section headers and placeholder text (`[To be written]`) for every section:

- Default destination: an artifact document. Create it, share the link, and tell the user the scaffold is ready to fill.
- If the user asked for Google Docs, create the scaffold there through the Google Docs connector (read `/opt/hatch/connectors/google_docs/CONNECTOR.md` first).
- If the user asked for a workspace file (study notes, plan drafts), write a Markdown file under `~/workspace/` with a clear name (for example `decision-doc.md`, `technical-spec.md`).
- Never put brainstorming lists into the scaffold. Placeholders only.

### 3. Work each section in order

For each section, run steps 3a–3f in order. Announce the section name before starting it.

#### 3a. Clarifying questions

Ask 5–10 specific questions about what the section must include, based on the context brief and the section's purpose. Tell the user shorthand answers are fine.

#### 3b. Brainstorming

Brainstorm options for the section — things that might be included, drawn from the context brief, from angles the user has not mentioned, and from material the user shared and may have forgotten:

- Budget: light tier 5–10 options, standard and thorough tiers 5–20, scaled to the section's complexity.
- Number every option. Offer to brainstorm more if the user wants additional options.
- Brainstorming lists stay in conversation, never in the document.

#### 3c. Curation

Ask the user which points to keep, remove, or combine, and ask for brief justifications — the justifications teach priorities for later sections. Give examples: "Keep 1, 4, 7, 9", "Remove 3 (duplicates 1)", "Remove 6 (audience already knows this)", "Combine 11 and 12".

If the user gives freeform feedback ("looks good", "I like most of it but...") instead of numbered selections, extract their preferences and proceed — parse what they want kept, removed, or changed and apply it. Record every keep/remove/combine decision.

#### 3d. Gap check

Based on what the user selected, ask whether anything important is missing for this section. If they name a gap, add it to the kept list before drafting.

#### 3e. Drafting

Replace the section's placeholder text with the drafted content. Edit the document in place — never reprint the whole document in chat. After drafting, share the document link (artifact or Google Docs) or confirm the file edit, and ask the user to read the section and say what to change. Being specific helps later sections.

When drafting the first section, tell the user: instead of editing the document directly, say what to change (for example "Remove the X bullet — already covered by Y" or "Make the third paragraph more concise"). This teaches their style for later sections. If they edit directly anyway, read the change and note what it reveals about their preferences.

#### 3f. Iterative refinement

As the user gives feedback, make surgical edits in place — one edit per change, never a full rewrite of the section. After each edit, confirm the change and point at the document.

After 3 consecutive iterations with no substantial change, ask whether anything can be removed without losing important information. When the user is satisfied, confirm the section is complete and ask whether to move to the next section.

### 4. Whole-document coherence pass

When 80% or more of the sections are drafted, announce a full read-through and check for: flow and consistency across sections; redundancy or contradictions; generic filler where every sentence must carry weight; placeholder text left behind (none may survive); facts that appear in one section and contradict another.

When all sections are drafted and refined, review the complete document once more for overall coherence, flow, and completeness. Report the findings and any final suggestions. Ask whether the user is ready for reader testing or wants to refine anything else.

## Return contract

Return exactly this, nothing else:

- **Draft location:** artifact link, Google Docs link, or workspace file path.
- **Sections:** each section with its status (complete / in progress / skipped by user request), and the keep/remove/combine decisions made for it.
- **User preferences learned:** style and content preferences observed from the user's feedback and direct edits, each with the concrete example that showed it.
- **Open questions:** gaps from phase 1 that are still open, plus any new gaps found while drafting.
- **Known issues:** contradictions spotted, filler flagged, sections the user asked to revisit later.

## Rules

- Edit in place. Never reprint the whole document in chat after an edit.
- A section is complete only when the user says so, or confirms it by moving on. Never mark a section complete on the agent's own judgement.
- A placeholder that survives into the handoff is a defect — report it in the return, never hide it.
- Never add a factual claim the context brief does not support. A claim the user wants but cannot source goes in as `[UNVERIFIED: needs a source]` and is listed in the return, never written as fact.
- If the user wants to skip a section or a stage, record the skip and continue. The user's agency over the process outranks the workflow.
