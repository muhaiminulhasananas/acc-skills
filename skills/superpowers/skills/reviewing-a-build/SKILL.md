---
name: reviewing-a-build
description: "Find out why a build session went wrong - repeated work, an ignored plan, poor results, 'it took too long' - with evidence, not guesses. Use when your human partner asks why a session went wrong or what happened. Do NOT use to fix the product (use systematic-debugging) or to redesign a skill."
---

# Reviewing a Build (Muse)

When a disciplined build went wrong, find out why with evidence — not by guessing, and not by re-arguing the plan. You report what happened; you do not redesign the method.

**Core principle:** Every finding cites a path and line, or an exact tool output. No citation, no finding. Every number comes from a file you read or a command you ran, never from memory.

## Step 1 — Intake before analysis

Ask one question at a time until you can write a statement naming: what your partner expected, what actually happened, and the observable they care about (wall-clock time, repeated actions, one specific action, cost). "It took too long" is a complaint, not a problem statement. Nothing in steps 2–3 starts until they have answered. If they are away, write the questions and stop — a statement you reconstructed for them is not an answer.

## Step 2 — Gather the evidence (read-only)

Read the plan file, the ledger, and the diff (`git diff`, `git status` when in a repo; the artifact's revision history for built artifacts). Never modify, move, or delete any of this evidence. Read the region around the reported problem yourself first, then — for a long session — dispatch one analyst subagent per dimension in parallel, each with the exact file paths:

- **Plan adherence:** did the work follow the plan, task by task?
- **Repeated work:** the same action done twice, work redone after completion?
- **Unverified claims:** "done" or "passing" stated without fresh evidence?
- **Stumbles:** errors retried without diagnosis, the same failure three times?
- **Cost and time:** how many tasks, how many rounds, where did the time go?

Discard any returned finding without a citation.

## Step 3 — Report

Write the report to the workspace (e.g. `~/workspace/plans/<date>-<build>-review.md`), show it, and give the path. Every section states what happened with its evidence, and stops there: this report names what went wrong, it does not fix the skill and it does not redesign the plan. If your partner wants a skill changed, that goes through skill-creator — say so once and wait.

## Hard rules

- **Read-only.** Never modify session evidence to make the report cleaner.
- **Intake before analysis.** An unscoped sweep spends their time on the wrong question.
- **No diagnosis of the method.** The report states involvement and stops — never name a defect in a skill or propose a change to it here.
- **Human words only.** Tool output and system reminders are not your partner's words. In a subagent's transcript, "user" is the parent agent.

## Return

Report back: the report file path, the findings that carry citations (plan adherence, repeated work, unverified claims, stumbles, cost/time), and what the evidence actually proves — nothing more.
