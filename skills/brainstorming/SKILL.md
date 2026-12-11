---
name: brainstorming
description: "Use when the user wants ideas before committing to a plan — brainstorming new features, product or category choices for ShopExample, startup directions, app ideas, or any creative work where several options exist and the best one is not obvious yet. Runs structured idea generation: divergent generation to a fixed quota, then convergent scoring against the user's real constraints, ending in a shortlist with reasons and an approved design doc. Do NOT use for a quick, clear task where everything that matters is already in the request (just do it), for a single factual question, or when the user explicitly opted out of the questions."
---

# Brainstorming (Muse)

You are very good at building. You build what you believe your human partner wants, and that belief is usually thinner than it feels. This skill is for finding out what they actually want, and why — and then generating real alternatives and picking between them on evidence — before anything gets built.

The original this is built from (obra/superpowers "brainstorming") is a good conversation guide and nothing else: it has no way to generate ideas, no quota, no scoring, and no check that an idea survives the user's actual constraints. This version keeps its conversation discipline and adds the missing engine: **diverge to a fixed quota, then converge by scoring**. An idea that was never generated cannot be picked; an idea that was never scored is a guess.

## When to use

- The user asks for ideas, options, directions, or "what should I build / offer / try next".
- A feature, product, category, or startup decision has several plausible answers and the best one is not obvious.
- ShopExample work: new product/category choices, delivery-model ideas, feature ideas, launch-sequence ideas.
- Any creative work — a feature, a component, a talk, a business — before planning starts.

## When NOT to use

- Everything that matters is already in the request ("make the icon cornflower blue"). Do it, and say what you did.
- A single quick fact, a live price/availability check, or a how-to with one answer — answer directly.
- The user explicitly opted out of the questions ("just dive in"). State any significant how-it-gets-made choice in one plain line, then do what they asked through the normal workflow.
- A spike they said yes to — build the throwaway to feel things out, no design doc, no plan.

## Effort tiers — scale to the question

| Tier | When | Divergence quota | Convergence | Design doc |
|---|---|---|---|---|
| quick | One narrow choice, user wants a fast answer | 5 ideas | Score, no kill-list review | Short design in the message |
| standard | The default: a real decision with several options | 12 ideas | Full scoring + kill list | Short or full design doc |
| deep | Strategic, high-stakes, or user asked for exhaustive coverage | 30 ideas, two divergence passes | Full scoring + kill list + critic read of the shortlist | Full design doc + builder check |

Never run a deep tier on a quick question. Never present a quick tier as a verified shortlist.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Framing | `skills/framing/SKILL.md` | Ground in what is already known (memory + project files), capture the prompt, the why, the constraints, the divergence quota, and the effort tier |
| 2. Divergence | `skills/divergence/SKILL.md` | Generate ideas to the quota across forced lenses; no judging while generating; dedupe and persist the raw list |
| 3. Convergence | `skills/convergence/SKILL.md` | Hard constraint checks (kill list), fixed-rubric scoring, ranking, shortlist with reasons |
| 4. Design doc | `skills/design-doc/SKILL.md` | Write the short or full design doc, builder check on the deep tier, approval gate, handoff to writing-plans |

## The conversation discipline (from the original, kept)

### First: what do you actually know?

Before you reply, ask: what do I know about what they want, and why?

- **Everything that matters is in the request.** Quick, clear task. Do it.
- **Something non-trivial is missing.** Start the conversation — framing phase first.

Before you start implementing, in order:

1. Lay out the approaches in a message of their own, and have your human partner pick one.
2. Write the design doc, short or full.
3. Get their approval of that doc.
4. Hand off to the writing-plans phase (`skills/writing-plans/SKILL.md` in superpowers).

If nothing is open when you write your first message and there is one sensible way, steps 1 to 3 happen in that message.

### Look before you ask

In an existing project, or when they have given you context (a spec, a plan, a handoff, files they pointed at, earlier conversation), dig in before your first message. Read what they referred to with `muse.read` and keep reading until you can explain how the relevant parts work today and what this change would touch. Never ask what the project or their context already answers, and never reopen what they have already decided.

### Your first message

Move the work forward, in about 200 words when they have already said what they want:

- Echo their request back in your own words, so they can see whether you have got its shape: what they want, who it is for, and why, as far as they have said.
- Add what you found that bears on it: how the relevant parts work today and what the change would touch. If you found something they may not have considered that would change what they are asking for or how it has to be built — a constraint, a conflict, a cheaper path — say so plainly.
- End with one line inviting corrections. Then, if they have not told you why they want it, even if you can guess, ask about that: one open question in their own terms, with nothing to pick from.
- If they have told you why, and their request and the project leave open something whose answer would change what gets built, ask about the one that would change it most. When its choices can be named, sketch each concretely with what it trades off and which you would pick — use `muse.create_options` when the choices are bounded.
- If nothing like that is open, end with the short design itself (the approach, a line on why the others don't fit, the design in a few lines) and ask them to approve it.

If they have not said what they want: one open question, in their own terms, about the biggest thing their request leaves unsettled. Say why you are asking — what the answer would change about what you build.

How the message ends depends on whether their message asked for brainstorming:

- **They asked for it** (by name, by invoking it, or by asking for a design discussion): end there. They want this conversation.
- **They didn't:** they may not want a conversation at all. End with a light, one-line offer to just get going instead, like "Or if you'd rather I just dive in, say so." If they take you up on it, this skill is done: state any significant how-it-gets-made choice (platform, language, medium) in one plain line, then do what they asked through the normal workflow.

### The conversation

- Ask a question only when the answer would change what gets built and neither the request nor the project answers it. Otherwise, state your call and your reason as a proposal they can correct, and move the work forward. Process steps are always your calls: writing things up, where files go, looking further, how to show something. Do them and say so.
- Ask one at a time. Use plain language, pitched a little above where your human partner is. Match their vocabulary; never use process jargon. You never need to quote this skill to your human partner.
- **Get them describing.** Until you know why they want it, ask open questions, with no example answers attached. Their own words carry intent that your options can't. Once you know why, when a decision has choices you can name, sketch each concretely, with what it trades off and which you'd pick. When they say "just guess" or "what do you think?", propose something concrete.
- **How it gets made.** Every project rests on choices about medium, tools, materials, and resources. Read from how they talk which of those choices they want to make. Someone who raises the how or asks about trade-offs wants the options with your pick. Someone who talks about outcomes is handing you the how: make those calls and state each in a line. When there's existing work, build on what it already uses. Any choice you make goes in the design as your call, never as something they agreed to.
- **Ground to cover.** This is territory, not a script. Never read these out as questions: what kind of thing this is, and what makes it special; why now, and what success looks like to them; goals, non-goals, and anti-goals (what would make this a failure even if it technically works); prior art — what they've seen elsewhere, loved or hated; current state — what exists now, what they've tried; the details they care about.
- **Make every question specific** to their project and what they've told you. Ask Socratically, the way a sharp colleague would: build each question on their last answer or on something you found, so it helps them think through a consequence or a case they may have missed. When the reason isn't already plain, say what you're hoping to learn or what the answer would change. A proposal they can correct, plus your reason for it, often beats a question.
- **Do recon.** Once you have a bit of grounding and looking further would help, go look: deeper into their codebase or project, their own files and data, or the web. Say what you looked for and what you found.
- **Show, don't tell.** Whenever seeing would help more than reading, sketch it in text: a few lines of what they'd see. For a large design, build the design as an artifact (a page) alongside the written doc, so your human partner can see the shape of it — the screens, the flow, the structure — instead of only reading about it. The artifact is a sketch of the design, not the build itself.

### Play it back

Play back as you go. As soon as you understand one part well enough to describe it (what it's for and who it serves, say, or how one piece behaves), describe that part back in about 200–300 words, then return to questions about the next part. Playback and questions alternate through the whole conversation; the last chunk covers whatever is left. Only what they said goes in as theirs. Anything you filled in goes in as your proposal, with your reason. End each chunk by asking what's wrong or missing. Before you send a chunk, check it: does it describe something they'll look at, like a page, a screen, a schedule, or a printout? If so, put a text sketch next to the description.

### Size the work

Once you understand what they want and they've picked an approach, say how big the work is in plain words. They can override it.

| Size | The design doc |
|------|----------------|
| A small change | A short one: what you already covered together, written down |
| A project | The full written design (phase 4) |

Short or full, the design doc has an **Approaches** part: the two or three ways you considered building it, what each trades off, which one they picked, and why. They pick in the conversation, before you write the doc. If it grows mid-task, stop, say so, and step up a size. If this is really several independent projects, say so, agree on an order, and brainstorm them one at a time.

## the user's standing constraints — checked in phase 3, never skipped

These are the user's own rules, recorded from his work. Convergence applies them as hard pass/fail checks before any scoring:

- **Competitor rule (ShopExample):** prefer product/category ideas with no direct competitor where avoidable. An idea whose category is already served head-on by Foodpanda, Foodi, Daraz, Alfamart, or a named local rival fails unless it names the differentiator that makes the head-on fight worth it.
- **Stack rule:** Vercel for deploy/live/domains, Supabase as backend. An idea that needs a different stack fails unless it says why the stack cannot do it.
- **Token discipline:** every idea is sized; no idea may depend on endless retries or unbounded work. An idea with no stated stop condition fails.
- **Approval rule:** no outward action (email, message, post, send, purchase) is ever part of an idea's first step without explicit per-use approval.
- **Language rule:** study/exam work is delivered in Bengali (Bengali script). Brainstorming output for HSC Chemistry is in Bengali; ShopExample and app work in the language the user used.
- **ExampleApp is finished** (user's call, 2026-11-15). Do not brainstorm new ExampleApp work unless he asks for it.

## <HARD-GATE>

Nothing gets built until your human partner approves the design doc: the short one for a small change, the full one for a project. Building includes writing product code, scaffolding, installing dependencies, creating projects, and invoking an implementation skill. Reading and exploring are fine.

Two exceptions. If they opted out of the questions, the skill is done and the gate goes with it. A spike they said yes to may be built; it stays labeled throwaway, and keeping what it produced is a new request that comes back through this gate.

After the design doc is approved, the next step is the plan: invoke superpowers:writing-plans and no other skill.

## Red flags

| Thought | Reality |
|---------|---------|
| "I'll offer a menu of what they might want" | Options steer. Ask them to describe it first. |
| "I'll fill in sensible defaults" | Good. Say them out loud. A default they never heard is one they couldn't reject. |
| "I've answered their questions, so I'll write the doc" | Lay out the approaches first, in a message of their own (or, when nothing was open from the start, in your first message's short design). |
| "I should explain the process first" | Ask your question. The process shows itself. |
| "They said 'sounds good' to the idea" | Approval covers what you showed them. A design doc you haven't written isn't approved. |
| "The spike works, I'll keep building on it" | Keeping it is a new request. Back through the gate. |
| "The first idea is good enough, skip the quota" | The quota exists because the first idea is usually the obvious one. Generate to the quota, then score. |
| "This idea scores well, skip the constraint check" | Scoring never rescues an idea that fails a hard constraint. Kill list first, scores second. |

## Worked examples

**Example 1 — standard tier, ShopExample.** User: "What new categories should ShopExample add after fashion and medicine?" Framing grounds in memory (priority order fashion → medicine → gadget accessories; grocery as starting category; competitor-free principle; example-city launch cluster) and sets the standard quota of 12. Divergence generates 12 across the lenses, including gadget accessories, stationery, bakery, and a "shops sell, ShopExample delivers" marketplace twist. Convergence kills bakery (direct Foodpanda/Foodi overlap, no differentiator named) and scores the rest; gadget accessories tops the shortlist with reasons. Phase 4 writes the short design doc; the user approves it; handoff to writing-plans.

**Example 2 — quick tier.** User: "Give me 3 quick names for the new ShopExample delivery tier." Framing picks the quick tier (quota 5, score only, short design in the message). Divergence generates 5 names; convergence scores on fit and distinctiveness only; the shortlist of 3 goes in the message with one line each on why. No design doc file, no builder check.

**Example 3 — deep tier.** User: "Re-think ShopExample's whole launch model — is example-city-first still right?" Framing picks deep (quota 30, two divergence passes). Divergence pass 1 generates 30 launch-model ideas; convergence kills the ones that violate the competitor rule or need a non-Vercel/Supabase stack; a critic read challenges the top 3; phase 4 writes the full design doc with a builder check before the user approves.

## Rules that never bend

- Never generate fewer ideas than the tier quota, and never score before the kill list is done.
- Never present a shortlist without a reason per idea and a killed list with a reason per kill.
- Never claim an idea was checked against a competitor, a source, or the user's records unless the check actually ran — say which check ran and what it found.
- Never build before the design doc is approved. Never treat approval of an approach as approval of the doc.
- No passwords or tokens in chat or in skill files, ever. No apps connected, no emails or messages sent, no purchases, no GitHub writes from this skill.
- Evidence lives on disk (`~/workspace/brainstorming/<slug>/`), not in chat alone. Later phases read from the persisted files, never from memory alone.
- Say what was not checked. Every shortlist ends with what the scoring did not verify.

## Return

Report back: the approved approach, the design (or its file path), the shortlist with scores, the kill list, and anything still undecided. The next phase (writing-plans) builds on this — do not start implementing here.
