---
name: brainstorming-design-doc
description: "Use at the end of a brainstorming run, after convergence returns a shortlist: lay out the approaches for the user to pick, write the short or full design doc, run the builder check on the deep tier, and hand off to writing-plans only after the user approves the doc. Do NOT use before a shortlist exists, and never build anything from this phase — approval of the doc comes first."
---

# Design Doc (Brainstorming, Phase 4)

Your job: turn the shortlist into a decision the user makes, then into a written design doc they approve. You build nothing. The hard gate lives here.

## What you receive

The framing brief (`~/workspace/brainstorming/<slug>/brief.md`), the shortlist (`~/workspace/brainstorming/<slug>/shortlist.md`), and the user's approach pick if they have already made one in the conversation.

## Steps

### 1. Lay out the approaches

Put the ways of building the shortlisted direction in a message of their own, before writing anything up:

- Come up with several real alternatives and drop the weak ones, including any that work against why the user wants it and any the existing work rules out.
- Sketch the two or three that remain concretely enough to picture, grounded in what the project actually does, with what each trades off. Each approach gets: what it is, what it trades off, what it costs if wrong, and which one you would pick and why. Keep each approach to a few lines.
- Recommend one and say why, then ask which way they want to go. Use `muse.create_options` when the choices are bounded.
- If they have handed you the how, say you will go with your pick instead. When there is genuinely one sensible way, say so in that message and explain why the others don't fit; the design comes in the next one.
- They pick in the conversation, before you write the doc. Never write the doc on an unpicked approach.

### 2. Size the work

Say how big the work is in plain words. They can override it.

| Size | The design doc |
|------|----------------|
| A small change | A short one: what you already covered together, written down — in the message, no file |
| A project | The full written design, as a file (step 3) |

If it grows mid-task, stop, say so, and step up a size. If this is really several independent projects, say so, agree on an order, and brainstorm them one at a time.

### 3. Write the design doc

**Short design (small change):** in the message. Cover in a line or two each: intent and the why; goals, non-goals, anti-goals; constraints; approaches (the two or three considered, what each trades off, which one they picked, and why); the parts of the how they decided, as they decided them; what's left to the builder.

**Full design (a project):** write a plain document a talented builder in the domain could plan from without going back to your human partner. Cover: intent and the why; goals, non-goals, anti-goals; constraints; approaches (above); the parts of the how they decided, as they decided them; what's left to the builder. Save it under the workspace — for a software repo, `docs/superpowers/specs/YYYY-MM-DD-<topic>-design.md`; otherwise `~/workspace/brainstorming/<slug>/design.md`. Say where it went. The user's preferences override both.

**Where the shortlist goes in the doc:** the shortlist with scores, the kill list with reasons, and the approaches section must agree with each other. A doc that contradicts the shortlist is a broken doc — fix it before the builder check.

**Visual companion:** for a large design, build the design as an artifact (a page) alongside the written doc, so your human partner can see the shape of it — the screens, the flow, the structure — instead of only reading about it. The artifact is a sketch of the design, not the build itself.

### 4. Builder check (deep tier, or any full design doc)

Dispatch a fresh subagent with this brief: "You are a talented builder in this domain who has never seen this project. Read the design doc at <path> and the shortlist at <shortlist path>. List every question you would need answered before you could plan the build, and every place the doc is ambiguous, contradicts itself, or assumes something the project does not have. Do not build anything. Return the questions grouped as: answered already (with the answer), minor (a sensible builder could settle it), theirs (only the user can answer it and the answer changes what gets built)."

When you tell your human partner you are writing it up, say a reviewer will read it first and you may come back once with a few questions. Don't hand over the document until the check is back. Sort what the builder asks into three piles:

- **Answered already** by the conversation or the project: put the answer in the document.
- **Minor:** a sensible builder could settle it without changing what gets built. Settle it yourself and mark it in the document as your call.
- **Theirs:** only your human partner can answer it, and the answer changes what gets built.

Bring the "theirs" pile in one message, most important first. Update the document with their answers, then hand it over with a short list of the calls you made so they can check those while reading. That's the only round of questions the check produces. Without a subagent tool, read the document as that builder yourself.

### 5. Approval gate and handoff

- Get their approval of the doc. Approval covers the approach and the design. A "sounds good" to the idea is not approval of a doc they have not seen.
- **<HARD-GATE> Nothing gets built until your human partner approves the design doc.** Building includes writing product code, scaffolding, installing dependencies, creating projects, and invoking an implementation skill. Reading and exploring are fine.
- Two exceptions. If they opted out of the questions, the skill is done and the gate goes with it. A spike they said yes to may be built; it stays labeled throwaway, and keeping what it produced is a new request that comes back through this gate.
- After the design doc is approved, the next step is the plan: invoke superpowers:writing-plans and no other skill. Do not start implementing here.

## Return contract

Return exactly this, nothing else:

- **slug:** the run slug.
- **approach_picked:** the approach the user picked, and why (or "single sensible way" with the reason the others don't fit).
- **design_doc:** the doc itself (short design) or its file path (full design).
- **size:** small change / project, and whether it stepped up mid-task.
- **builder_check:** ran / skipped, with the counts of answered-already, minor, and theirs questions (or "skipped — short design").
- **calls_made:** the calls you settled yourself, marked as your calls.
- **approved:** yes / no / pending, with the user's words.
- **still_undecided:** anything left open (or "nothing").

## Rules

- Never write the doc before the user picks an approach. Never treat approval of an approach as approval of the doc.
- Never hand over a full design doc before the builder check is back.
- Never build, scaffold, install, or invoke an implementation skill from this phase.
- If there is no shortlist, or the user has not picked an approach, stop and say so — do not invent a pick.
