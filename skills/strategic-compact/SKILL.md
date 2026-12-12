---
name: strategic-compact
description: Compact a long agent session deliberately at task-phase boundaries — after research, planning, or a milestone — instead of letting automatic compaction strike mid-implementation, preserving decisions and next steps in a written handoff. Use when context is filling, a phase is ending, or switching to unrelated work in the same session.
---

# Strategic Compact

Context compaction is lossy summarization. Automatic compaction chooses the
moment by token count, which is usually mid-task — exactly when variable
names, file paths, and half-finished reasoning matter most. Strategic
compaction chooses the moment by *task structure*: at a boundary where the
work so far compresses naturally into a plan, a decision, or a result.

## When to compact

Good moments:

- **Research to planning:** exploration is bulky; its distilled output is a
  short set of findings. Compact the bulk away, keep the findings.
- **Planning to implementation:** the plan is written down (see below);
  implementation deserves a clean window for code.
- **Milestone complete:** a feature merged, a bug fixed and verified. The
  next phase rarely needs the previous phase's tool output.
- **After a failed approach:** clear the dead-end reasoning so it stops
  anchoring the next attempt — but record *why* it failed first.
- **Switching to unrelated work** in the same session.

Bad moments: mid-implementation, mid-debug with live hypotheses, or right
before a step that needs details currently only in conversation. If the next
action needs something you cannot point to in a file, either write it down
or do not compact yet.

Signals that compaction is due soon: the host reports high context usage,
responses slow or start contradicting earlier decisions, or a long session
has accumulated large file reads and tool outputs whose conclusions are
already extracted. Tool-call count alone is a weak signal — a few huge reads
fill a window faster than fifty small calls.

## The handoff note — write before compacting

Never rely on the summary alone, and never rely on a task list surviving:
host features change between versions, files do not. Before compacting,
write a short handoff (a scratch file in the workspace, or the project's
notes location) containing:

```markdown
# Handoff — <task> — <date>
Goal: one sentence. Current phase: implementing step 3 of the plan in docs/plan.md
Decisions made: (with reasons, especially rejected alternatives)
State: branch, files changed, tests passing/failing right now
Next actions: numbered, first one concrete enough to start cold
Watch out: gotchas, flaky tests, things that look done but are not
Key paths: the 3–6 files that matter
```

Then compact with a focus instruction naming what the summary must preserve,
for example: "Focus on the auth refactor plan, decisions, and next step;
drop exploration detail." After compaction, re-read the handoff and the plan
file before acting — and verify one or two facts (branch, test status)
rather than trusting the summary's version of them.

## What survives and what does not

| Survives | Lost or degraded |
| --- | --- |
| Files on disk, git state | Intermediate reasoning and dead ends |
| Standing instruction files | File contents read earlier (re-read them) |
| Memory/notes systems the host reloads | Nuanced preferences stated once in chat |
| Your handoff note | Tool-call history and exact error text |

The practical rule: anything whose loss would hurt goes in a file *before*
compaction. Decisions and their reasons are the most commonly lost and the
most expensive to re-derive.

## Reducing pressure so compaction can wait

- Load skills and references on demand (trigger-based) instead of front-
  loading everything at session start.
- Keep standing instruction files lean; deduplicate rules repeated across
  global and project files.
- Summarize large tool outputs into notes promptly, so the raw bulk becomes
  disposable.
- Split genuinely independent work into separate sessions/subagents with
  written briefs and reports, instead of one ever-growing context.

## Example

A session spent 60% of its window researching three payment providers. The
findings fit in a table; the raw docs do not need to survive. Write the
comparison and the chosen provider with reasons to `docs/payments-decision.md`,
compact with focus on that decision, then implement against a clean window
with the decision file as the reference. Contrast with compacting halfway
through wiring the webhook handler, when the summary must somehow preserve
which signature check was half-written — it will not, faithfully.

## Pitfalls

- Compacting on a schedule or token threshold with no regard to phase.
- Writing the handoff *after* compaction from the summary — the detail is
  already gone.
- Handoff notes that record what was done but not decisions, reasons, or the
  next concrete action.
- Trusting the post-compaction summary over files and git when they disagree.
- Compacting repeatedly in small increments, each time losing a little more
  nuance, instead of once at a clean boundary.

## Verification gate

- [ ] Compaction point is a phase boundary, not mid-implementation
- [ ] Handoff note written first: goal, decisions+reasons, state, next actions
- [ ] Plan/decisions exist in files, not only in conversation
- [ ] Compact instruction names what to preserve
- [ ] After compaction: handoff re-read, branch/test state verified from source

## Reference

Detailed material: `references/compaction-mechanics.md` — read it when implementing or reviewing in depth.
