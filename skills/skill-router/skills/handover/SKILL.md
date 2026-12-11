---
name: skill-router-handover
description: Phase 6 of skill-router — run the task with the chosen or newly built skills and the connected apps, report in one line if a skill was built, and deliver the task result.
---

# Handover (Skill Router, Phase 6)

The router's job ends when the work starts. Run the task with the skills — the skill is never the deliverable, the task result is.

## Inputs

- The task, in the user's own words.
- Routing's verdict and best-pick's pick (chosen skills/combos, plan, or none), the connectors check (which apps are live, which are missing), and, if a skill was built, acquisition's report (skill name, path, validation result).

## Steps

1. **Read the skills.** Read each chosen skill's `SKILL.md` (and its dispatch table) before using it. A skill you have not read is a skill you are guessing about.
2. **Run each skill the way it asks.** If a skill has phases, dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context. If it is a single-phase skill, run it inline. Independent skills run in parallel; a skill whose input is another skill's output waits for it. Respect each skill's own gates and rules — the router does not overrule the skill it routed to.
3. **Deliver the finished parts, name the waiting ones.** If a part waits on a connection the user has not made yet, deliver everything that is done and say plainly what is waiting and on which app. Never promise the waiting part — it finishes when the connection is live and the status check passes.
4. **Report in one line — only if a skill was built.** "Built `<skill-name>` — <what it does in a few words>, validated." Nothing more. No narration of the search, the candidates, or the build steps. If no skill was built, say nothing about routing at all.
5. **Deliver the task result.** The work itself is the reply — the document, the answer, the fix, the plan. The routing is invisible unless something was built.

## Return contract

Return to the coordinator, in a few lines:

- `done:` what was delivered for the task.
- `skills used:` names (or plan), and whether each was newly built or already local.
- `waiting:` any part still waiting on a connection, and on which app — otherwise nothing.
- `follow-up:` anything the user still needs to decide or provide, if any — otherwise nothing.

## Rules

- Never make the user wait for a routing report before the work starts. Build, then work — in one breath.
- Never re-route mid-task unless the skill itself fails or turns out to be the wrong one. If it does, say so in one line and re-route once.
- After this phase, the new skill is local. The next time this kind of task arrives, routing finds it directly — no acquisition needed. That is the whole point.
- If the task fails for a reason the skill cannot fix (a missing account, a blocked site, a user decision), say what is missing plainly and stop — do not invent a workaround that changes the task.
