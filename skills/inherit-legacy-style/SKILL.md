---
name: inherit-legacy-style
description: Extract a legacy codebase's implicit conventions into enforceable style rules — scanning for real patterns, resolving conflicts with the owner one at a time, and producing golden-file exemplars plus explicit don'ts. Use when onboarding an AI agent (or new developer) onto a hand-written codebase that must not drift.
---

# Inherit Legacy Style

Legacy codebases run on unwritten rules: where state lives, how errors
propagate, what a file looks like top to bottom. An AI agent (or a new
hire) that ignores them produces code that works but does not belong —
and review becomes a style argument on every diff. This skill measures
the conventions that actually exist and writes them down as checkable
rules, without relitigating the codebase's technology choices.

## First: measure scale, pick a mode

Count source files and announce the mode before scanning:

- **First-time (no rules file):** full scan, sampled proportionally.
  A 40-file project gets read nearly whole; a 5,000-file repo gets
  stratified sampling (by directory, age, and churn) plus `git log --stat`
  summaries. Sampling a tiny project starves the signal; reading a huge
  one whole blows the budget.
- **Incremental (rules file exists):** diff since the recorded commit
  fingerprint, inspect what changed, and check new code against existing
  rules. Append an evolution log; never silently overwrite prior rules.

## Scan four dimensions

Conventions hide in structure more than syntax:

1. **File anatomy** — declaration order (imports → types → main logic →
   helpers → exports), file size norms, one-component-per-file or grouped.
2. **State and control flow** — naming for async state, loading/error
   flags, pagination; where state lives (local, store, URL, server cache).
3. **Infrastructure placement** — where cross-cutting concerns sit:
   interceptors, formatters, middleware, shared utilities, and how new
   code is expected to plug into them.
4. **Error handling** — try/catch vs global handler vs result types,
   null-check habits, logging conventions, user-facing error shape.

Count what you find. Evidence ("312 of 340 components fetch via the
shared hook; 28 call the API directly") beats impressions.

## Resolve conflicts by signal strength

- **Weak minority** (a small fraction, low absolute count): majority wins;
  the minority pattern goes into the Don'ts so it stops spreading. No
  need to interrupt the owner.
- **Strong split** (near-even, or a semantic fork on a core dimension —
  two error-handling philosophies): ask the owner, **one question at a
  time**, with evidence and a recommendation. Stacked questionnaires get
  skimmed; single decisions get made.
- **Small projects:** 3-vs-2 is not a majority. Ask.

Never copy defects from exemplar files: inherit structure, flag bugs.
And never judge the stack — the goal is alignment with this codebase,
not migration to a better one.

## The rules file

Produce `.ai-style-rules.md` at the project root, headed with date,
commit fingerprint, and scale tier, containing:

- **Golden files** — real exemplar paths, each annotated with what it
  demonstrates ("`src/orders/OrderList.tsx` — canonical list page: hook
  usage, loading/error states, pagination naming").
- **Naming and state rules** — concrete and checkable ("async flags are
  `isLoading`/`isError`, never `loading`"), each traceable to evidence.
- **Don'ts** — anti-patterns present in the codebase that must not
  propagate, with the preferred alternative.
- **Evolution log** — dated entries appended on incremental runs.

Optionally hook it into agent instructions (`CLAUDE.md` referencing the
rules file) at a strength the owner chooses: a soft reference the agent
reads each session is usually enough; mechanical enforcement (lint rules,
CI checks) only where a rule is unambiguous and the owner wants it.
Do not default to the hard hook unasked.

## Enforcement in daily work

When the hook is active, code-writing tasks open with a one-line
compliance declaration: which golden file is being followed and which
Don'ts are being avoided. It costs a sentence and catches drift before
the diff exists. Reviewers (human or agent) check diffs against the
rules file, citing rule and exemplar rather than personal taste.

## Verification gate

- [ ] Mode and scale announced; sampling proportional to project size
- [ ] Every rule backed by counted evidence or an owner decision
- [ ] Conflicts resolved one at a time; weak minorities recorded as Don'ts
- [ ] Golden files are real, current, and annotated
- [ ] Rules file carries commit fingerprint; incremental runs append, not overwrite
- [ ] Enforcement strength chosen by the owner, not assumed

## Pitfalls

- Writing aspirational rules ("we use clean architecture") the codebase
  does not follow — agents then produce code alien to the project.
- Codifying the newest files only, when the bulk of the codebase (and
  its maintainers' habits) follow the older pattern. Surface the tension
  to the owner instead of picking silently.
- Rules so numerous or vague that none are checkable. Fewer, sharper rules win.
- Treating the rules file as write-once; conventions evolve, and the
  evolution log is how the file stays trustworthy.
