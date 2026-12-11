---
name: doc-coauthoring
description: "Use when the user wants to write a document together with the assistant — a proposal, technical spec, decision doc, PRD, RFC, business plan section, application form narrative, or study notes — and wants it built in rounds: propose options, get feedback, revise, then test it with a fresh reader who has no prior context before delivery. Trigger phrases: write a doc, draft a proposal, create a spec, write up, help me write, co-author. Do NOT use for a one-paragraph message, a quick email, a single fact lookup, or a document the user wants written in one shot with no feedback rounds."
---

# Doc Co-Authoring (Muse)

Co-author a document with the user in rounds — propose, get feedback, revise, verify — so the finished document works for its real readers, not only for its authors. The spine is Anthropic's `doc-coauthoring` skill (anthropics/skills, read in full 2026-11-16, commit 1780c5e5a552fd4d1c9d6a7b0cab26b0c2bef064): three stages — context gathering, refinement and structure, reader testing — with a fresh-reader test before delivery. This version keeps that spine and adds what the original lacks: fixed budgets and exit conditions per phase, a verification gate (no factual claim without a source the user can check), Muse-native drafting (artifact documents, Google Docs connector, workspace files), a delivery phase that hands the finished document over in the right place and language, and structured return contracts between phases.

No performance number is claimed for this skill. It is built to be stronger by method — tighter contracts, a fact gate, and a reader test that runs on a fresh agent with no context bleed — not by a measured multiple.

## When to use

- The user wants to write a substantial document together: proposal, spec, decision doc, PRD, RFC, business-plan section, SME grant application narrative, HSC study notes, or any structured document that will be read by other people.
- The user says "write a doc", "draft a proposal", "create a spec", "write up", "help me write", or asks to co-author something.
- The document needs the user's own knowledge transferred into it before drafting starts.

## When NOT to use

- A one-paragraph message, a quick email, or a short reply — write it directly.
- A single fact lookup or a how-to question — answer directly.
- A document the user wants written in one shot with no feedback rounds — draft it directly with the documents skill or an artifact, and offer this workflow only if they want rounds.
- A document that already exists and needs only a proofread — edit it directly.

## Offer first, never force

When a trigger fires, offer the workflow in two sentences: the three rounds (gather context, draft section by section with feedback, test with a fresh reader) and the payoff (the doc works for readers who were not in the room). Ask whether the user wants the rounds or prefers freeform. If the user declines, work freeform. If the user accepts, run the phases below. The user may skip a phase at any point — record the skip in the run log and continue from the next phase.

## Effort tiers — scale to the document

| Tier | When | Context questions | Brainstorm options per section | Reader-test questions |
|---|---|---|---|---|
| light | Short doc (1–3 sections), user in a hurry, or an internal note | Up to 5 | 5–10 | 3–5 |
| standard | The default: a real proposal, spec, or decision doc | 5–10 | 5–20 | 5–10 |
| thorough | High-stakes: SME grant submission, investor-facing plan, exam notes that must be exact | 5–10, plus a source check per factual claim | 5–20 | 5–10, plus an ambiguity and contradiction check |

Never run a thorough tier on a light document. Never present a light tier as a verified document.

## Phases — one subagent per phase

Every phase reads its sub-skill file and follows it exactly. Every agent brief carries WHO (the user, the user), WHY (the document's purpose and audience), WHAT (the document, with boundaries), TODAY's date, and HOW (the sub-skill file).

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Context gathering | `skills/context-gathering/SKILL.md` | Meta-context (type, audience, impact, template, constraints), info dump, clarifying questions, exit condition |
| 2. Refinement | `skills/refinement/SKILL.md` | Section structure, scaffold, per-section clarify → brainstorm → curate → gap check → draft → revise, whole-doc coherence pass |
| 3. Reader testing | `skills/reader-testing/SKILL.md` | Predict reader questions, test with a fresh agent that has only the document, ambiguity and contradiction checks, fix loop |
| 4. Final delivery | `skills/final-delivery/SKILL.md` | Fact gate, final read-through, deliver in the right place and language, run log and handoff |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Phase 3 is the exception: the reader-test agent is spawned fresh with ONLY the document content and the test questions — no conversation history, no context from phases 1–2. A subagent's "success" report is never evidence on its own — verify the files and the document on disk before the next phase starts.

## Worked examples

**Example 1 — standard tier, ShopExample business-plan section.** the user: "Help me write the market section of the ShopExample plan." Context gathering establishes: type = business-plan section, audience = SME grant reviewers, impact = show demand in example-city, language = English, template = the existing plan. Refinement brainstorms 12 angles (competitor gaps, delivery radius, fashion-first ordering); the user keeps 7, drops 3, combines 2. Drafting writes the section into the plan artifact. Reader testing: a fresh agent, given only the section, is asked "Which areas does ShopExample launch in first, and why?" — it answers "Gulshan first", which contradicts the plan. The fix loop corrects the launch order to example-city first. Final delivery runs the fact gate: the claim "Alfamart targets 100+ stores by end-2027" carries its source; the claim "no competitor offers 10-minute fashion delivery" has no source and is labelled UNVERIFIED until the user confirms it.

**Example 2 — light tier, Bengali HSC chemistry notes.** the user: "Write notes on periodic properties for tomorrow." Context gathering is one round: audience = the user himself, language = Bengali, purpose = exam revision. Refinement drafts 3 short sections in a Bengali artifact, with 5 brainstormed angles per section. Reader testing is 3 questions from a fresh agent with only the notes. Final delivery saves the notes as a Bengali Markdown file in the workspace and reports the one fact that stayed UNVERIFIED.

## Rules that never bend

- The user owns the document. Every factual claim in it either carries a source the user can check, or is labelled UNVERIFIED, or is marked as the user's own statement. Never invent a citation, a figure, a date, or a source.
- A search snippet is not a fact. A single weak source is not proof. A claim that fails the fact gate stays out of the finished document — it goes in the unverified list.
- Never present a price, deadline, rate, or schedule as current unless the live source was checked for it. Say when each live fact was checked.
- Draft in an artifact document or a workspace file so both sides work from one scaffold. Never reprint the whole document in chat after an edit — confirm the edit and point at the document.
- Brainstorming lists stay in conversation, never in the document. Placeholder text (`[To be written]`) never survives into the delivered document.
- The user may edit the document directly at any time. When they do, read the change, note what it reveals about their preferences, and carry that preference into later sections.
- Language: Bengali for HSC study material and for any document the user will submit or study in Bengali (SME grant paperwork where the form is Bengali); English for business documents aimed at English readers. Confirm the language in phase 1 and never switch it mid-document without asking.
- Approval before any outward action: this skill never emails, messages, posts, or submits anything. Delivery means handing the finished document to the user, in the place they chose.
- No passwords, tokens, or secrets in the document or in chat, ever.
- Say what was not checked. Every delivery ends with a run log: sections done, reader-test result, verified vs unverified claims, and what was not checked.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; the reader-test agent in phase 3 receives only the document and the questions.
- Artifact tools — create the document scaffold, edit sections in place, share the link after each change.
- Google Docs connector (`/opt/hatch/connectors/google_docs/CONNECTOR.md`) — read a template or an existing shared document, and write the finished document into Google Docs when the user asks for that destination. Read the connector doc before running its commands.
- `muse.read` / `muse.write` / `muse.edit` — workspace Markdown files when the document lives in `~/workspace/` (study notes, plan drafts).
- `browser.search` / `browser.open` — fact checks in phase 4 and when a claim needs a source; copy URLs verbatim from tool results, never guess them.
- `muse.memory_search` — check what is already known (ShopExample model, SME grant form state, exam plan) before asking the user to repeat it.
- `muse.create_options` — offer the workflow choice and the keep/remove/combine curation choices as tappable replies when the user is on a device where that helps.
