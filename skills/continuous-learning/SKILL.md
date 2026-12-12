---
name: continuous-learning
description: Extract reusable lessons from a finished work session into small, reviewable skill notes — what worked, what to avoid, project-specific facts. Use at session end or when asked to capture patterns from recent work. For automated instinct-based learning, see continuous-learning-v2.
---

# Continuous Learning (Session Review)

> **DEPRECATED (2026-04-28) — route to `continuous-learning-v2`.** v2 is a
> strict superset (hook-based observation, atomic instincts with confidence,
> project-scoped storage with global promotion). This v1 skill is kept for
> archival reference and existing installs; the manual review workflow below
> is its surviving core. Legacy mechanics, config, hook gates, and migration:
> [references/legacy-v1-and-migration.md](references/legacy-v1-and-migration.md).

Sessions produce hard-won knowledge — a debugging trick, a project quirk, a user preference — that evaporates when the session ends. This skill turns a finished session into a few small, durable notes the next session can actually use. It is the manual, review-first variant; `continuous-learning-v2` covers automated observation with confidence scoring.

## When to run it

- At the end of a substantial session (rough rule: enough exchanges that real problem-solving happened; skip trivial Q&A).
- After a notable failure-and-fix, a user correction, or discovering undocumented project behavior.
- When the user says "remember this" / "learn from this" — capture it properly instead of just acknowledging.

## What is worth capturing

- **Error resolutions**: symptom → root cause → fix, where the cause wasn't obvious.
- **Workarounds** for tool/library/project quirks, with the conditions that trigger them.
- **User corrections**: preferences about style, workflow, or facts that should change future behavior.
- **Project facts**: conventions, commands, gotchas not written down anywhere else.
- **Debugging techniques** that cracked the problem and would generalize.

Not worth capturing: typos and one-off slips, transient outages, anything already documented in the project, or speculation presented as fact. A note that will never change future behavior is clutter that future sessions pay context to read.

## Workflow

1. **Review the session** for candidate patterns. List them briefly before writing anything.
2. **Filter** against the criteria above. Aim for a handful of high-value notes; ten mediocre ones are worse than three sharp ones.
3. **Write each note** in a consistent, scannable shape:

   ```markdown
   # <Short imperative title>
   **Trigger:** when this applies
   **Lesson:** what to do / avoid, concretely
   **Evidence:** what happened this session that proves it (one or two lines)
   **Scope:** this project only / general
   ```

4. **Place notes** where the harness will find them: a learned-skills directory, project memory, or wherever the user keeps such things. Project-specific notes stay with the project; only genuinely general lessons go global — cross-project contamination (React conventions leaking into a Python repo) is the classic failure.
5. **Show the user** what was captured, in one compact list, so they can veto or correct. Never silently install behavior-changing notes — a wrong lesson, faithfully applied forever, is worse than no lesson.

## Quality bar

- Each note is actionable by a future agent with no memory of this session: trigger, action, and evidence all present.
- No note duplicates existing documentation; if it does, link instead of copying.
- Preferences are recorded as the user's, with scope ("for this project", "always") as stated — don't generalize a one-time request into a permanent rule.
- Sensitive content (credentials, personal data, private communications) never enters a note, even if it appeared in the session.

## Example

Session: three failed attempts to run a test suite, fixed by discovering tests need a seeded database via `make seed-test` first — undocumented.

Note: title "Seed test DB before running integration tests", trigger "running integration tests in this repo", lesson "run `make seed-test` first; without it tests fail with misleading connection errors", evidence "2026-12 session: 3 failures, all resolved after seeding", scope "this project".

## Pitfalls

- **Capturing everything.** Volume destroys retrieval; the next session reads noise and misses signal.
- **Vague lessons.** "Be careful with async" changes nothing. Name the trigger and the concrete action.
- **No evidence.** Without what actually happened, a future reader can't judge whether the lesson still holds.
- **Auto-approving.** Review-first is the safety property of this variant; keep the human veto.
- **Stale notes.** When a note is contradicted by later experience, update or delete it in that session — don't let two opposing lessons coexist.
