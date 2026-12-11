---
name: subagent-driven-development
description: "Execute an implementation plan by dispatching a fresh subagent per task, reviewing each task, and a broad final review at the end. Use when executing a plan whose tasks are mostly independent. Do NOT use when tasks are tightly coupled, when your partner chose inline execution, or when no subagent tool is available - use executing-plans instead."
---

# Subagent-Driven Development (Muse)

Execute a plan by dispatching a fresh implementer subagent per task, a task review (spec compliance + code quality) after each, and a broad whole-change review at the end.

**Why subagents:** you delegate tasks to specialised agents with isolated context. By precisely crafting their instructions and context, you ensure they stay focused and succeed at their task. They never inherit your session's context or history — you construct exactly what they need. This also preserves your own context for coordination work.

**Core principle:** fresh subagent per task + task review (spec + quality) + broad final review = high quality, fast iteration.

## When to use

- You have an implementation plan from writing-plans.
- Tasks are mostly independent.
- Subagents are available and your partner did not choose inline execution.

**vs. executing-plans (inline):** fresh subagent per task (no context pollution) instead of one context doing every task; review after each task instead of only at the end. It costs a fresh context per task and per review; inline costs one context plus one final reviewer. Both run in this session, share the same plan and ledger, and never pause between tasks.

## Before you start

- Read the plan file and the spec it points to, in full. Keep the plan's task list in `todo.write` — one item per task.
- Keep a ledger: a short running record (in the plan file or a `ledger.md` beside it) of what each task changed, each test run and its result, and every ruling (below).

## The process, per task

1. **Dispatch the implementer.** Spawn one subagent with `subagent.spawn`. Its brief is self-contained: the task (exact files, names, signatures, values from the spec), the exact test that proves it, and the constraints (don't touch other code, follow test-driven-development). Never hand it your session's history — construct exactly what it needs.
2. **Answer questions, provide context.** If the implementer asks a question, answer it and keep going.
3. **Implementer implements, tests, commits, self-reviews.** Its result arrives as a handoff. Read it fully.
4. **Review the task.** Check spec compliance (does it do what the plan asked?) and quality (is it clean, minimal, consistent?). Do this yourself for small tasks; for large ones, dispatch a reviewer subagent with the diff and the plan task. Grade what the reviewer returns by severity and act on it: **Critical** issues get fixed immediately; **Important** issues get fixed before proceeding; **Minor** issues get noted for later. Never proceed with an unfixed Important issue, and never argue with valid technical feedback — push back only with technical reasoning and evidence. If it fails, send it back with the specific failures — a fix loop with a cap (three rounds, then park it and move on).
5. **Append completion to the ledger and mark the task complete** in `todo.write`.

## Dispatching in parallel

Independent tasks dispatch in the same turn — multiple `subagent.spawn` calls in one response run in parallel; one per response runs sequentially.

**Group by problem domain first.** When several things are broken or several tasks are independent, group them by what is broken (one test file, one subsystem, one bug) and give each group its own agent. Fixing one group's problem must not affect another's — if it might, they are not independent; run them sequentially.

**Each brief is self-contained and specific:** one clear problem domain, all the context needed to understand it (exact files, error messages, test names), the constraints (don't touch other code, follow test-driven-development), and the exact expected output (a summary of root cause and changes). Never hand an agent your session's history — construct exactly what it needs.

**Common mistakes:** too broad ("fix all the tests" — the agent gets lost) instead of specific ("fix agent-tool-abort.test.ts"); no context ("fix the race condition") instead of the error messages and test names; no constraints (the agent refactors everything) instead of "fix tests only"; vague output ("fix it") instead of "return the root cause and the changes".

Never dispatch agents whose work would interfere with each other (shared files, shared state) — run those sequentially.

## Common rationalizations

- "I'll just review the diff myself instead of dispatching a reviewer" — you are the coordinator; reviewing inline burns the context you need to keep driving the work. Dispatch the reviewer: the diff and the evaluation live in its context, only the findings come back.
- "The reviewer needs my whole session history" — hand it precisely crafted context, never your history. That keeps the reviewer on the work product, not your thought process.
- "This task is simple, skip the review" — never skip review because something looks simple.

## Continuous execution

Do not pause to check in between tasks. Execute all tasks from the plan without stopping. The only reasons to stop are the four named below, or all tasks complete. "Should I continue?" prompts and progress summaries waste your partner's time — they asked you to execute the plan, so execute it.

## Rulings, not stalls

A running plan does not wait on a human. Conflicts, ambiguities, plan defects, a cap you would have asked to exceed — decide them. The spec is the binding authority, the plan is its argument, and your judgment settles what neither answers. Record every decision in the ledger as `Ruling: <what you decided> — <why> — <what it costs if wrong>`, and keep going. A wrong ruling costs rework your partner can see and undo; a session parked on a question costs their whole day and buys nothing.

Four things stop you, and only these: an irreversible or destructive operation; a security-sensitive action; a side effect outside this work (a merge, a push to a shared branch, a publish); and a plan so broken that every path forward is a guess. For those, stop and ask.

## Finish

- Final review of the whole change: does it do what the plan asked, and nothing extra? Run the full test suite and open any artifact to check it reads correctly.
- Run verification-before-completion (`skills/verification-before-completion/SKILL.md`) before claiming anything is done.
- Mark every task complete in `todo.write`. Report what was built, what was verified and how, in the user's language. Lead with the result.
