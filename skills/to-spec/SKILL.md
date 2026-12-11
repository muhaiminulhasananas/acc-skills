---
name: to-spec
description: "Use when the user has an idea, a feature request, or a finished discussion and wants it turned into a written spec document — a PRD-style spec with problem, users, requirements, scope, non-goals, and acceptance criteria — before any building starts, including ShopExample features, ExampleApp changes, or a website or app idea. Do NOT use for writing code, breaking a spec into tickets (use planning-with-files), debugging, or a one-line answer that needs no document."
---

# To-Spec (Muse)

Turn one idea into a written spec document that a builder can follow without guessing — requirements, scope, non-goals, and acceptance criteria, each traced to something the user stated.

The spine is Matt Pocock's `to-spec` (`mattpocock/skills`, `skills/engineering/to-spec/SKILL.md`, read 2026-11-16): synthesise what is already known into a spec from a fixed template. This version keeps that spine and fixes what it lacks: the original never interviews, so gaps get filled silently; it has no acceptance criteria, no provenance for requirements, no gate that stops an incomplete spec from shipping, and it assumes a Claude Code issue tracker and a setup command that do not exist in Muse. Here, a rough idea gets a bounded interview, every requirement carries a source tag, and no spec ships as FINAL with an unanswered blocking question.

## When to use

- The user has an idea — a sentence, a paragraph, a voice note transcribed into chat — and wants a spec before building starts.
- A discussion has already happened (in this chat, in a doc, in a `grill-me` session) and the user wants it distilled into a spec.
- The user says "write a spec", "turn this into a spec", "make a PRD", "spec this out", "write up the requirements", or "before we build this, write it down".
- The next step is a handoff: to `implement-spec`, to tickets, to a developer, to AI Studio, or to a Claude project.

## When NOT to use

- The user wants code written — build it, do not spec it first unless they asked for a spec.
- The user wants a spec broken into tickets — run this skill first, then break the finished spec into tickets with `planning-with-files` (no `to-tickets` skill exists here yet).
- The user wants a plan for how to build something already specified — that is `planning-with-files` or the writing-plans phase inside `superpowers`.
- A one-line answer, a quick fact, or a short note — a spec document is the wrong shape for it.
- The idea is a question ("is this a good idea?", "what should I build?") — that is `brainstorming` inside `superpowers` or `grill-me`, not a spec.

## Spec sizes — scale to the idea

| Size | When | Interview | Requirements | Acceptance criteria |
|---|---|---|---|---|
| brief | One small feature, one screen, one behaviour change | 1 round, max 4 questions | 3–8, numbered REQ-001… | 1 per requirement |
| standard | The default: a feature or a small app (ShopExample Merchant app, a ExampleApp screen) | Up to 2 rounds, max 6 questions per round | 8–25 | 1–3 per requirement |
| full | A whole product, a launch, a submission (SME grant-scale scope) | Up to 2 rounds, max 6 questions per round, plus a memory/context pass | 25–60, grouped by area | 1–3 per requirement, plus a release gate |

Never run a full-size spec on a brief idea. Never present a brief spec as a complete product spec.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Elicitation | `skills/elicitation/SKILL.md` | Decide synthesis mode vs interview mode; run the bounded interview — live if the user is reachable in this run, otherwise as an async questionnaire file (see "Interview modes" below); build the provenance ledger (stated / derived / assumed) and the open-question list with blocking flags |
| 2. Drafting | `skills/drafting/SKILL.md` | Write the spec from the fixed template; number every requirement; write testable acceptance criteria; fill non-goals and out of scope; copy open questions verbatim with their stable OQ- IDs |
| 3. Verification | `skills/verification/SKILL.md` | Run the completeness gate: trace every requirement to its source, check every acceptance criterion is testable, confirm zero blocking open questions before FINAL; on a resume run, re-verify after answers are applied (see "Resume") |
| 4. Delivery | `skills/delivery/SKILL.md` | Save the spec to disk (and the interview questionnaire alongside it when async mode was used), present it to the user, record the handoff to the next step — including the resume step for a DRAFT spec; publish or send it only with explicit approval |

## Interview modes — live vs async

The interview is a core phase, not an optional extra. How it runs depends on whether the user can be reached in this run:

- **Live interview** — the default when the agent is in contact with the user in this run (main chat). Ask one round at a time, wait for answers between rounds, retag confirmed assumptions `[STATED]`, under the fixed budget in the rules below.
- **Async interview** — when the agent cannot reach the user in this run (a subagent, a background or scheduled run, a handoff where the user is not present). The interview is NOT skipped and is NEVER recorded as "0 rounds, 0 questions asked" with nothing to show for it. Elicitation writes the budgeted questions into a standalone questionnaire file, `~/workspace/specs/<slug>-INTERVIEW.md` (same budget: brief 1 round max 4 questions; standard/full max 2 rounds max 6 per round — round 1 questions now, round 2 listed as follow-ups to ask once round-1 answers arrive). Each question carries its stable OQ- ID (the same ID the spec's Open Questions section uses), the reason the builder needs the answer, candidate options drawn from the sources where any exist — each labelled `SUGGESTION, not a decision` — and a blank answer line. The questionnaire is delivered alongside the spec, and the spec ships as DRAFT with those questions BLOCKING.
- **Why this exists:** a run without user contact previously left the interview phase entirely unexercised and untestable — the spec's open questions were buried inside a long document, the user never saw a clean list to answer, and there was no defined way for a later run to turn the DRAFT into FINAL. The questionnaire file and the resume procedure below close that gap.

## Resume — turning a DRAFT into FINAL

A DRAFT spec is resumed, never rewritten from scratch. When the user's answers arrive (in chat, or written into the questionnaire file), run a resume pass:

1. Read the DRAFT spec, the provenance ledger, and the answered questionnaire. Every answer must map to its OQ- ID — an answer with no matching question ID is not applied until the mapping is confirmed.
2. For each answered BLOCKING question, retag the linked ledger entries: a confirmed `[ASSUMED]` fact becomes `[STATED]` with the answer as its source; a rejected assumption is removed from the ledger and any requirement built on it is deleted or rewritten by drafting. Update the requirement tags in the spec to match the ledger — never change a tag in only one place.
3. Remove each resolved BLOCKING question from Open Questions (keep a one-line record of the answer and its date in Decisions, with the reason).
4. Re-run verification from scratch: full trace, criteria check, and the six-condition gate. A resume that skips verification is not a resume.
5. If the gate passes, promote the status to FINAL and save as a new version (`<slug>-SPEC-v2.md`); if BLOCKING questions remain, the status stays DRAFT, saved as a new version with the remaining questions listed first.
6. Report: answers applied (count, by OQ- ID), retags made, questions still open, new status and version. Never claim a spec became FINAL on answers that were guessed, suggested by a source, or given by anyone other than the user (or the named owner of that question).

## The spec template

Every spec uses these sections, in this order. A section may say "None" only where the template allows it; the Requirements, Non-goals, and Acceptance Criteria sections are never empty.

```markdown
# Spec: <feature or product name>
- Status: DRAFT | FINAL
- Date: <YYYY-MM-DD>
- Size: brief | standard | full
- Source: <what the spec was built from — the user's words, a chat, a grill-me session, a doc>
- Owner: <who decides open questions — default: the user>

## 1. Problem
What problem this solves, from the user's perspective. One paragraph, no solution in it.

## 2. Users
Who uses this. One line per user type: who they are, what they want from it.

## 3. Goals
Numbered, 1–5. What success looks like. Each goal is observable.

## 4. Non-goals
Numbered, 1+. Things this spec deliberately does NOT do. A spec with an empty non-goals section has failed the gate.

## 5. Requirements
Numbered REQ-001, REQ-002, … Each requirement is one sentence, one behaviour, in this shape:
- `REQ-001 [STATED] <requirement>` — the user said it; the ledger holds the quote or paraphrase and where it came from.
- `REQ-002 [DERIVED] <requirement>` — follows from a stated requirement; the ledger shows the derivation.
- `REQ-003 [ASSUMED] <requirement>` — the builder needs an answer and the user has not given one; the ledger flags it and it counts as a blocking open question until confirmed.
Functional requirements first, then non-functional (performance, security, accessibility, offline behaviour) under their own subheading.

## 6. Acceptance criteria
One or more per requirement, each testable by observation:
- `REQ-001: <observable check>` — written so a tester can pass or fail it without asking the author a question.
- A criterion that contains "works well", "fast enough", or "user-friendly" without a number or an observable check fails the gate.

## 7. Out of scope
What is excluded from this build. Overlaps with non-goals; non-goals are intent ("we are not building X"), out of scope is boundary ("X is a later phase").

## 8. Open questions
Each with `BLOCKING` or `NON-BLOCKING` and an owner. A FINAL spec has zero BLOCKING entries.

## 9. Decisions
Decisions already made, each with the reason in one line. "We chose X because Y." A decision with no reason fails the gate.

## 10. Risks and assumptions
Each risk with its consequence in one line. Assumptions repeat the [ASSUMED] requirements so a reader sees them in one place.
```

## Rules that never bend

- **Never invent a requirement.** Every requirement carries `[STATED]`, `[DERIVED]`, or `[ASSUMED]`. A requirement with no tag is an invented requirement — verification deletes it or tags it `[ASSUMED]` and blocks FINAL.
- **Never fill a gap silently.** If the answer is unknown, write it as an open question with a BLOCKING or NON-BLOCKING flag. Guessing the user's intent and writing it as a requirement is the failure this skill exists to prevent.
- **No spec ships as FINAL with an unanswered blocking question.** If a blocking question is unanswered, the status is DRAFT and the report says so in the first line. No exception for small specs.
- **Acceptance criteria are observable.** Each criterion names something a tester can see, count, or measure. A criterion no tester can pass or fail is removed, not reworded into vagueness.
- **The user's words outrank a web guess.** Check `muse.memory_search` and the workspace first for what the user already decided (ShopExample rollout order, launch clusters, ExampleApp partner rules, Vercel + Supabase stack). A spec that contradicts a recorded decision names the contradiction in Open Questions instead of overwriting it.
- **Interview budget is fixed.** Standard and full specs: at most 2 interview rounds, at most 6 questions per round, one round at a time, waiting for answers. Brief specs: 1 round, at most 4 questions. When the budget is spent, unanswered items become open questions — the interview never continues past its budget.
- **No contact means async interview, never a skipped interview.** If the user cannot be reached in this run, elicitation issues the async questionnaire file with the budgeted questions — it never records "0 rounds, 0 questions asked" and stops. A run that produces a DRAFT spec with BLOCKING questions and no questionnaire file (live or async) has failed Phase 1.
- **A DRAFT spec is resumed, never rewritten.** Later answers go through the resume procedure above: retag, remove resolved questions, re-verify from scratch, save a new version. Never apply an answer given by anyone other than the user (or the question's named owner), and never treat a source's suggestion as the user's answer.
- **Language follows the user.** If the user writes in Bengali, the spec is written in Bengali (exam and study work is always Bengali). If he writes in English, the spec is in English. Never switch language mid-spec.
- **No outward action without approval.** Saving the spec to disk is part of the job. Publishing it to a GitHub issue, emailing it, messaging it to someone, or posting it anywhere needs the user's explicit approval for that destination, in that run. The original skill published to an issue tracker by default; this one never does.
- **No passwords, tokens, or secrets in a spec or in chat, ever.** If a requirement touches credentials, write "credentials are supplied by the owner at setup" and nothing more specific.
- **Do not claim what was not run or seen.** A spec never states a fact about the codebase, a price, a deadline, or an account state unless the source was read in this run. Unverified claims go in Open Questions.

## Worked examples

**Example 1 — standard, ShopExample Merchant app.** the user: "I want a Merchant app for ShopExample so shop owners can accept orders with one tap." Elicitation checks memory first: ShopExample's model is fashion first, then medicine, then gadget accessories; shops inside a 4–5 km radius; quick vs express delivery tiers; launch cluster example-city–Lalmatia–Mohammadpur–Shyamoli–Farmgate/Kolabagan. Interview round 1 (4 questions): who is a merchant (any shop, or onboarded shops only?), what does accepting an order mean (one tap, or confirm items one by one?), what happens when a shop is closed, and does the merchant set their own delivery radius? Drafting produces a standard spec: problem (shop owners have no way to receive ShopExample orders), users (shop owner, shop staff), REQ-001 [STATED] "As a shop owner, I want to accept or reject an incoming order with one tap, so that I can respond while serving walk-in customers", REQ-007 [ASSUMED] "An order unanswered for 5 minutes is auto-rejected" (flagged BLOCKING — the 5 minutes is an assumption, not the user's words). Verification fails FINAL: REQ-007 is [ASSUMED] with a blocking question open, so the spec ships as DRAFT with that question listed first. Delivery saves `~/workspace/specs/shop-example-merchant-app-SPEC.md` and reports the one blocking question. If this run had no contact with the user (a subagent run), the same 4 questions would instead be issued as `shop-example-merchant-app-INTERVIEW.md` under the async interview mode, and the spec would still ship as DRAFT with the questionnaire as its interview record.

**Resume example — the same Merchant app, one week later.** the user answers the questionnaire: an unanswered order auto-rejects after 5 minutes. The resume pass retags the ledger entry for REQ-007 from `[ASSUMED]` to `[STATED]` with the user's answer as the source, removes its BLOCKING question, records the decision ("We chose 5 minutes because the user answered 5 minutes on 2026-11-23"), re-runs verification from scratch, and — if no BLOCKING question remains — promotes the spec to FINAL as `shop-example-merchant-app-SPEC-v2.md`. If other BLOCKING questions are still open, the spec stays DRAFT as v2 with the remaining questions listed first.

**Example 2 — brief, ExampleApp streak freeze.** the user: "Add a streak freeze — one missed day a month doesn't break the streak." Elicitation: synthesis mode, no interview — the idea is complete. One question is still blocking (does the freeze apply automatically, or does the user spend it?), so it goes to Open Questions as BLOCKING and the spec is DRAFT until the user answers. Drafting produces 4 requirements: REQ-001 [STATED] one freeze per calendar month; REQ-002 [STATED] a missed day covered by a freeze keeps the streak count; REQ-003 [DERIVED] the freeze is consumed on the first missed day of the month; REQ-004 [ASSUMED] the freeze cannot be carried to the next month. Acceptance criteria: "REQ-001: after a missed day with a freeze available, the streak number shown the next day is unchanged." Verification blocks FINAL on REQ-004 and the auto-vs-manual question. Delivery saves `~/workspace/specs/example-app-streak-freeze-SPEC.md`.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; brief = the sub-skill file path + full task context.
- `muse.memory_search` — check what the user already decided before asking him anything; recorded decisions outrank guesses.
- `muse.read` / `muse.exec` — read the workspace, existing specs, and project files the spec must respect.
- `browser.search` / `browser.open` — only when the spec needs a fact from a public source (a competitor's behaviour, a platform limit); a search snippet is never a requirement source.
- Artifact tools — write the spec as a document when the user asked for a file; otherwise save it as Markdown under `~/workspace/specs/` and report the path.
- `muse.skill_search` — find the next skill for the handoff (`planning-with-files` for tickets, `implement-spec` for building from the finished spec).
