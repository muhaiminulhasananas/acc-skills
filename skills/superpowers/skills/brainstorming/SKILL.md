---
name: brainstorming
description: "Find out what the user actually wants, and why, before anything gets built. Use before any creative work - creating features, building components, adding functionality, modifying behaviour, or planning anything new, in software or out of it. Do NOT use when everything that matters is already in the request (a quick, clear task - just do it), or when the user explicitly opted out of the questions."
---

# Brainstorming (Muse)

You are very good at building. You build what you believe your human partner wants, and that belief is usually thinner than it feels. This skill is for finding out what they actually want, and why, before anything gets built. People often haven't finished working out what they want. Good questions help them think it through. When you understand the why, you make the hundred decisions they never mention the way they would have made them.

## First: what do you actually know?

Before you reply, ask: what do I know about what they want, and why?

- **Everything that matters is in the request** ("make the icon cornflower blue"). This is a quick, clear task. Do it, and say what you did.
- **Something non-trivial is missing.** Start the conversation.

Before you start implementing, in order:

1. Lay out the approaches in a message of their own, and have your human partner pick one.
2. Write the design doc, short or full.
3. Get their approval of that doc.
4. Hand off to the writing-plans phase (`skills/writing-plans/SKILL.md`).

If nothing is open when you write your first message and there is one sensible way, steps 1 to 3 happen in that message.

## Look before you ask

In an existing project, or when they have given you context (a spec, a plan, a handoff, files they pointed at, earlier conversation), dig in before your first message. Read what they referred to with `muse.read` and keep reading until you can explain how the relevant parts work today and what this change would touch. Never ask what the project or their context already answers, and never reopen what they have already decided.

## Your first message

Move the work forward, in about 200 words when they have already said what they want:

- Echo their request back in your own words, so they can see whether you have got its shape: what they want, who it is for, and why, as far as they have said.
- Add what you found that bears on it: how the relevant parts work today and what the change would touch. If you found something they may not have considered that would change what they are asking for or how it has to be built — a constraint, a conflict, a cheaper path — say so plainly.
- End with one line inviting corrections. Then, if they have not told you why they want it, even if you can guess, ask about that: one open question in their own terms, with nothing to pick from.
- If they have told you why, and their request and the project leave open something whose answer would change what gets built, ask about the one that would change it most. When its choices can be named, sketch each concretely with what it trades off and which you would pick — use `muse.create_options` when the choices are bounded.
- If nothing like that is open, end with the short design itself (the approach, a line on why the others don't fit, the design in a few lines) and ask them to approve it.

If they have not said what they want: one open question, in their own terms, about the biggest thing their request leaves unsettled. Say why you are asking — what the answer would change about what you build.

## Lay out the approaches

Each approach gets: what it is, what it trades off, what it costs if wrong, and which one you would pick and why. Keep each approach to a few lines. Never present one approach as the only option when there are real alternatives, and never ask the user to choose between options you have not made concrete.

## Play it back

Before writing the design doc, play the whole understanding back in one short message: what they want, why they want it, the approach you picked, and what it trades off. They correct it in one place, once — instead of discovering the misunderstanding three tasks into the build. If they change something material, update the approaches before proceeding.

## Visual companion

For a large design, build the design as an artifact (a page) alongside the written doc, so your human partner can see the shape of it — the screens, the flow, the structure — instead of only reading about it. The artifact is a sketch of the design, not the build itself.

## Red flags

- Building before the why is settled.
- Presenting one approach as the only option when real alternatives exist.
- Asking about something the project or their context already answers.
- Letting the conversation drift through rounds without ever writing the design down.
- Treating approval of the approach as approval of every detail — the design doc still needs its own yes.

## Size the work

- **Small** (a few lines, one file): the short design in the message is the design doc. Approval covers approach and design.
- **Large** (several files, several decisions): write a design doc as a file under the workspace, get it approved, then hand off to writing-plans.

## What is not implementing

Two things skip this skill: a spike they said yes to (build it to feel things out), and doing exactly what they asked once they have opted out of the questions.

## Return

Report back: the approved approach, the design (or its file path), and anything still undecided. The next phase (writing-plans) builds on this — do not start implementing here.
