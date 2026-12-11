---
name: superpowers
description: "Build things the disciplined way - one dedicated agent per phase: brainstorm what the user actually wants, plan it, build it test-first, verify with fresh evidence, debug by root cause, and finish cleanly. Use whenever the user asks to build, create, add, fix or change something non-trivial - an app, a feature, code, a document, a plan - or when a bug, test failure or unexpected behaviour appears. Do NOT use for a single quick question, a read-only lookup, or a one-line fix with nothing at stake."
---

# Superpowers (Muse) — multi-agent

A disciplined way to build: plan first, then build with tests, verify before claiming done. The original (obra/superpowers, ~318K stars on GitHub) is 15 separate skills for Claude Code. This version is the same method rebuilt for Muse as a main skill plus 10 focused sub-skills — one dedicated agent per phase — deliberately fewer than 15: the five left out were folded into these (parallel dispatch and review-severity live inside subagent-driven-development) or belong elsewhere (worktree isolation doesn't fit Muse's workspace; skill-writing belongs to skill-creator; the meta invocation skill's coercive language doesn't fit Muse's routing). Each phase gets a dedicated agent, so each part gets full attention and a better result.

## When to use

- The user asks to build, create, add, modify or fix something non-trivial: an app, a feature, code, a document, a deck, a plan.
- A bug, test failure or unexpected behaviour appears.
- A multi-step task with several decisions.

## When NOT to use

- A single quick question or a read-only lookup.
- A one-line fix with nothing at stake — just do it and say what you did.
- The user explicitly asked to skip the questions and just build.

## The workflow — one agent per phase

| Phase | Sub-skill | Dispatch when |
|---|---|---|
| 1. Brainstorm | `skills/brainstorming/SKILL.md` | Before any build, when something non-trivial is unclear |
| 2. Plan | `skills/writing-plans/SKILL.md` | After the design is approved |
| 3. Execute (inline) | `skills/executing-plans/SKILL.md` | Running the plan yourself, or no subagent available |
| 3. Execute (agents) | `skills/subagent-driven-development/SKILL.md` | Plan with mostly independent tasks |
| 4. Test-first | `skills/test-driven-development/SKILL.md` | Inside every implementation task |
| 5. Verify | `skills/verification-before-completion/SKILL.md` | Before claiming anything is done |
| 6. Debug | `skills/systematic-debugging/SKILL.md` | Any bug, test failure, unexpected behaviour |
| 7. Finish | `skills/finishing-work/SKILL.md` | Tests green, decide merge / PR / keep |
| — Receive feedback | `skills/receiving-feedback/SKILL.md` | Feedback arrives on built work |
| — Review a build | `skills/reviewing-a-build/SKILL.md` | A build went wrong, find out why with evidence |

Phases run in order: brainstorm → plan → execute → verify → finish. Debugging and test-first run inside execution whenever they are needed. Receiving-feedback runs whenever feedback arrives on built work; reviewing-a-build runs when a build went wrong and your partner wants to know why. A phase's result arrives as a handoff — read it before dispatching the next phase.

## How to dispatch

- Spawn one subagent per phase with `subagent.spawn`. The brief is: "Read `~/.claude/skills/superpowers/skills/<phase>/SKILL.md` and follow it" plus the task's full context — what to build, the spec or design, the plan file path, the repo paths. Subagents do not inherit your context, so put everything they need in the brief.
- Independent work dispatches in the same turn (parallel). Sequential phases wait for the previous handoff.
- A subagent's job is one phase only — no synthesis, no conclusions about other phases.
- Never trust a subagent's "success" report as evidence. Verify each phase's output yourself before the next phase (see verification-before-completion).

## Finish

- One fresh review of the whole change at the end: does it do what the user asked, and nothing extra?
- Clean up scratch files. Update memory when the work changes something durable (a decision, a preference, a fact the user will need later).
- Report what was built, what was verified and how, in the user's language. Lead with the result.

## Rules that never bend

- Understand before building. Plan before coding. Test before claiming. Evidence before assertions.
- A skill applies whenever the task matches it — using it is not optional, and "I remember how it works" is not a reason to skip reading the current version.
- User instructions take precedence over this skill. Only skip these steps when the user explicitly told you to.
