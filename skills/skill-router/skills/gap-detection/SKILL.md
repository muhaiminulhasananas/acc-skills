---
name: skill-router-gap-detection
description: Phase 3 of skill-router — decide whether a task with no local skill is a reusable workflow worth building a skill for, or a one-off to just do directly.
---

# Gap Detection (Skill Router, Phase 3)

A task with no local skill is either a gap worth filling or a one-off to just do. Tell them apart — building a skill for a one-off is waste; doing a reusable workflow without a skill is waste repeated.

## Inputs

- The task, and routing's verdict plus best-pick's pick (`gap: yes`, low confidence, or a shaky match).
- The user's history: `muse.memory_search` for whether this kind of task has come up before.

## Steps

1. **Quality test first.** Ask: would a skill make this output clearly better — a rubric, a verification pass, a domain checklist, a tested workflow? If yes and no local skill covers it, that alone can justify BUILD, even for a one-off: the goal is the best output, better than Claude AI / Claude Code. If the gain is small or unclear, fall through to the signals below.
2. **Check history.** Search memory for the same kind of task. Asked for before, or clearly the kind of thing that recurs (weekly, per project, per exam, per client)? That is the strongest signal — a repeat is a workflow.
3. **Score the task against the reusable signals** (any two = build):
   - **Repeats** — the user will need this again, or has needed it before.
   - **Multi-step shape** — 3+ steps in a fixed order, the same shape every time.
   - **Domain knowledge** — needs specialised know-how general tools lack (a named method, a format, a checklist, a domain's rules).
   - **Named capability** — the task has a name ("find skills", "plan a trip", "review a contract") rather than being a single question.
   - **Quality bar** — doing it well needs a repeatable procedure, not just effort (a rubric, a verification pass, a template).
4. **Score against the one-off signals** (any one strong signal = do it directly — unless the quality test in step 1 already justified BUILD):
   - Single instance, no reason it would repeat.
   - Trivial — one search, one read, one short answer.
   - Already 80%+ covered by a local skill — use that skill and note the gap in one line instead of building.
   - The task is really a question, not a workflow ("what is X?").

## Return contract

Return to the coordinator, in a few lines:

- `decision:` `BUILD` or `DO-IT-DIRECTLY`.
- `why:` the two strongest signals, in one line each.
- `if BUILD:` a one-line skill brief — what the skill should be called, what it must do, what "done well" looks like.
- `if DO-IT-DIRECTLY:` which local skill or plain tool to use instead.

## Rules

- When in doubt between BUILD and DO-IT-DIRECTLY, check memory once more. A task the user has asked for twice is never a one-off.
- Never build a skill just because a task is hard. Hard once is still once — unless a skill would make the output clearly better; then the gain, not the difficulty, justifies the build.
- Never build a skill the user explicitly asked NOT to build, or for a task they said is finished.
- A gap the user will hit again tomorrow is worth building today — say so in the report, in one line.
- In a multi-skill plan, judge each gap on its own — a BUILD for one part never blocks the DO-IT-DIRECTLY parts; they proceed while acquisition builds.
