---
name: grill-me
description: "Pressure-test a plan or sharpen a loose idea with a relentless interview in rounds — find the holes before you commit. Use when the user asks to stress-test, challenge, poke holes in, or grill a plan, idea, decision or design; when they want hard questions before committing; or when an idea is vague and needs to become committable. Do NOT use for a quick factual answer, a plan that is already settled and approved, or when the user asked you to just build it."
---

# Grill Me (Muse)

Turn a loose idea into something committable, or find the holes in a plan before the user commits to it. The GitHub original (mattpocock/skills) is a user-invoked interview: it maps the idea as a design tree, asks questions in rounds over the frontier, and ends when nothing is left silently assumed. This version keeps that interview and adds what the original lacks: a team of probing agents that attack the plan in parallel before the first question is asked — including one that reads the real code the plan will land in.

## How it works

One main agent runs the interview. Probing agents attack the plan first, in parallel. One verdict agent closes the session.

1. **Probe (parallel subagents).** As soon as the plan or idea is in front of you, dispatch the probing subagents in the same turn with `subagent.spawn` (brief = the sub-skill file):
   - `skills/assumption-hunting/SKILL.md` — every unstated assumption and what breaks if it is wrong.
   - `skills/risk-probing/SKILL.md` — failure modes, worst cases, edge cases, what has no fallback.
   - `skills/fact-checking/SKILL.md` — verify the plan's factual claims against live sources.
   - `skills/codebase-alignment/SKILL.md` — ONLY when the plan touches code or files in the workspace: read the real code and check the plan against it.
   Do not poll for results; they arrive as handoffs.
2. **Offer the pace.** Before the first round, ask once: the whole round at once, or one question at a time? Default is the whole round. One at a time fits users who read slowly, work in a second language, or read on a phone.
3. **Build the design tree.** Recombine the probes into a design tree: every decision branches into the decisions that hang off it. The frontier is every decision whose prerequisites are already settled — the questions you can ask now without guessing at answers you have not heard yet.
4. **Ask in rounds.** Ask the whole frontier in one round, in this exact format so the user can answer by number:

```
❓ **Q1** - **<question title>**: <question body, with choices if there are any>

➡️ <your recommended answer>

---

❓ **Q2** - **<question title>**: <question body>

➡️ <your recommended answer>
```

Word each question so "yes" accepts the recommendation. If a recommendation argues *against* the question as worded, say so — the user answers the recommendation, not the question. Use `muse.create_options` when the user must choose between approaches. Then wait for the user's answers before the next round. A settled decision pushes the frontier outward and unblocks the questions that depended on it.
5. **Repair the frontier.** The frontier is chosen by judgement, not computed — so it can be wrong. If an answer should have changed another question in the same round, say so and reopen that branch in the next round. If a frontier question needs a fact, dispatch the fact-checking agent mid-session and keep asking the rest — only the questions downstream of that fact wait.
6. **Verdict.** When the frontier is empty, dispatch the verdict agent (`skills/verdict/SKILL.md`) with the holes found and the user's answers. It reports what is solid, what is still open, what must change, and whether the plan is ready to commit.
7. **The gate.** The session is finished when the user confirms the shared understanding — not when the frontier empties. Present the understanding, wait for explicit confirmation, and never start building on your own.

## Session health — check yourself

- Count rounds, not questions. A few rounds is ordinary; if the rounds keep growing past four or five and the frontier is still expanding, the scope is too large — stop and propose splitting the work, then grill each piece.
- Never cap the number of questions. The user ends the session by saying so ("wrap up", "stop here").
- Later rounds must ask things the first round could not have asked. If they don't, you are going in circles.
- The user should disagree with something. A session with no pushback is a session they did not need.
- They should end up somewhere they didn't expect — a question that showed them a decision they had been making without noticing.

## When to use

- The user asks to stress-test, challenge, poke holes in, or grill a plan, idea, decision or design.
- The user wants hard questions before committing to something.
- An idea is vague and needs to become committable.

## When NOT to use

- A quick factual answer or a single web search.
- A plan that is already settled and approved — grilling it again wastes the user's time.
- The user asked you to just build it. Grilling is a decision tool, not a delay tactic.

## Rules that never bend

- Tough on the plan, never rude to the person. The questions attack the idea, not the user.
- The user owns the scope. If they say a question is out of scope, drop it — do not argue.
- "I don't know" is a real answer. A question the user cannot answer is usually a sign to prototype or check a fact, not to guess.
- Finding facts is your job, never the user's. If a question needs a fact from the environment, a subagent looks it up; never ask the user for something you could find yourself.
- Never answer your own decisions. Facts are yours to find; decisions are the user's to make. A session where the agent decides for the user has failed.
- Ungrillable questions stop the session: "one long form or three pages?" and "how should this feel?" need something to react to. Build the throwaway version, look at it, then come back.
- Passivity is the failure mode. If the user answers "agreed" to everything, say so plainly: a session with no pushback is a session they did not need. The quality of the result depends on the quality of their answers, not the number of questions.
- Run the interview in the language the user is writing in. Keep each round short enough to read on a phone.
- Do not act on the plan until the user confirms you have reached a shared understanding.

## The sub-skills

- `skills/assumption-hunting/SKILL.md` — unstated assumptions and what breaks if each is wrong.
- `skills/risk-probing/SKILL.md` — failure modes, worst cases, edge cases, what has no fallback.
- `skills/fact-checking/SKILL.md` — verify factual claims against live sources.
- `skills/codebase-alignment/SKILL.md` — check the plan against the real code, when the plan touches the workspace.
- `skills/verdict/SKILL.md` — close the session: solid, open, must change, ready or not.
