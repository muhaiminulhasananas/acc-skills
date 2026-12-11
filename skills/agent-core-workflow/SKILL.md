---
name: agent-core-workflow
description: The core operating loop for every non-trivial task — plan, test, implement, review, verify, remember, improve. Use at the start of any multi-step coding, research, writing, or business task to pick the right skills from this library, sequence the work, and prove the result before reporting done.
---

# Agent Core Workflow

One loop for every serious task. Skills in this library are the tools;
this loop is how they get used together. Skip stages only for trivial
one-line work — and say so.

```
plan -> test -> implement -> review -> verify -> remember -> improve
```

## 1. Plan

- Restate the goal in one sentence: what "done" looks like, for whom.
- Split the task into parts. For each part, pick the most specific skill
  in this library that fits; independent parts run in parallel, dependent
  parts in sequence.
- Name the risks and unknowns up front. Never silently fill a missing
  given — state the assumption or ask.
- If no skill fits and the workflow will repeat, build the skill first,
  then do the task with it.

## 2. Test (define proof before building)

- Decide how success will be checked *before* producing output: a test,
  a source to verify against, a checklist, a before/after comparison.
- For code: write or identify the failing test first. For research:
  name the primary sources. For documents: name the facts that must be
  exact (names, numbers, dates).

## 3. Implement

- Smallest working version first, then extend. Keep changes scoped to
  the task; preserve unrelated work.
- Ground every identifier — names, addresses, numbers, links — by copying
  from the source, never from memory.
- Prefer the purpose-built tool/skill over improvising.

## 4. Review

- Re-read the output as a hostile reviewer: wrong facts, broken links,
  edge cases, security holes, leaked personal data.
- For code, run the relevant review/security skill. For prose, check
  tone, claims, and anything promised but not delivered.

## 5. Verify

- Run the proof defined in stage 2. Read the result back from the real
  target (the pushed repo, the sent file, the live page) — a success
  message from a tool is not verification.
- Report only what the evidence shows. Partial or failed work is
  reported as partial or failed, with what happens next.

## 6. Remember

- Save durable facts, decisions, and lessons where the next session will
  find them. Record what changed and why, not just what exists.
- Never store secrets, credentials, or personal data in skill files,
  repos, or shared documents.

## 7. Improve

- If a skill was weak, missing, or wrong during the task, fix or extend
  it while the lesson is fresh — small, validated changes.
- Turn repeated wins into reusable skills so the next run starts ahead.

## Rules that never bend

- Safety gates before publishing or sending: scan for secrets and
  personal data on the exact artifact that will leave the machine.
- Irreversible actions (sending, paying, deleting, publishing) need the
  user's explicit go-ahead with the exact content shown first.
- Honesty over polish: never fabricate data, results, or verification.
