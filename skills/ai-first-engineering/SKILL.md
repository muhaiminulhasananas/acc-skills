---
name: ai-first-engineering
description: Set up team process for a codebase where AI agents generate a large share of the implementation — planning and eval discipline, agent-friendly architecture, review gates aimed at behavior and risk, and ownership rules. Use when adopting agent-heavy development, redesigning review/CI for generated code, or defining what engineers are accountable for when they didn't type the code.
---

# AI-First Engineering

When agents produce most of the implementation, the scarce resource stops
being typing and becomes *specification and verification*. Teams that keep
human-era process — vague tickets, review-as-style-police, anecdotal
confidence — get agent-speed output with human-speed quality control, and
the gap fills with defects. This skill is the operating model that closes it.

## What Actually Changes

1. **Planning quality dominates.** An agent amplifies the spec it's given,
   including its ambiguities. A ticket that a human would have clarified
   with a question becomes a confident wrong implementation. Invest in
   acceptance criteria, constraints, and examples *before* generation.
2. **Evals replace anecdotes.** "It worked when I tried it" doesn't scale
   to dozens of agent runs a day. Capability + regression evals, run
   mechanically, are how the team knows anything.
3. **Review moves from syntax to system behavior.** Generated code is
   usually well-formatted and plausible. The failures live in invariants,
   edge cases, auth assumptions, data integrity, and rollout safety —
   review there, and let formatters/linters own style entirely.

## Architecture That Agents Can Work In

Prefer structures that make correct generation easy and incorrect
generation detectable:

- **Explicit boundaries** — modules with clear ownership; an agent editing
  one shouldn't need to understand five others.
- **Stable, typed contracts** — interfaces, schemas, and types that fail
  loudly at compile/test time when violated.
- **Deterministic tests** — fast, hermetic, no flaky ordering or network
  dependence; agents (and CI) must trust a red result.
- **Discoverable conventions** — the house style written down where agents
  read it (repo instructions, examples), not tribal knowledge.
- **Small blast radii** — feature flags, migrations with backfill plans,
  and reversible changes as defaults.

Avoid implicit behavior smeared across hidden conventions, magic globals,
and "everyone knows" invariants. Humans absorb those by osmosis; agents
guess, and guess differently each run.

## Process Design

**Intake.** Work arrives as: goal, acceptance criteria, constraints
(non-goals included), relevant context pointers, and the eval/test that
will prove it. If the eval can't be stated, the work isn't ready for an
agent — it's ready for a design conversation.

**Execution.** Small, independently verifiable units; model tier matched
to difficulty; parallel where independent. Humans supervise exceptions and
risk, not keystrokes.

**Review gates, in order:**
1. Mechanical: build, typecheck, lint, unit/integration tests, evals.
   Failure here never reaches a human reviewer.
2. Agent/self review against a checklist (invariants, error paths, auth,
   data handling) — useful, but never the only review of its own work.
3. Human review focused on behavior, security assumptions, failure
   handling, and rollout — with the diff, eval results, and risk notes
   in front of them.

**Ownership.** The engineer who ships agent-generated code owns it exactly
as if they'd typed it: they can explain it, defend its trade-offs, and
answer for its incidents. "The agent wrote it" is never an acceptable
postmortem line. If nobody can explain a change, it doesn't merge.

## Testing Standard for Generated Code

Raise the bar, because generation volume outruns human reading:

- Regression coverage required for every touched domain.
- Explicit edge-case assertions (empty, boundary, error, concurrent) —
  agents write happy-path tests unless directed otherwise.
- Integration checks at interface boundaries, where generated code most
  often mismatches reality.
- Tests are reviewed for *meaning*: a test that asserts the implementation
  rather than the requirement is worse than none, because it locks in bugs.
  Watch for quietly weakened or deleted tests in agent diffs.

## Roles and Hiring Signals

Strong AI-first engineers: decompose ambiguous work cleanly; write
measurable acceptance criteria; produce high-signal specs and evals;
review generated code skeptically and efficiently; hold risk controls
under delivery pressure instead of waving agent output through. Evaluate
candidates on these directly — give them an agent, a vague task, and watch
how they specify, verify, and review.

## Metrics Worth Watching

- Eval pass rate and regression escapes per release.
- Review findings by category (behavior vs style — style should trend to
  zero as automation absorbs it).
- Cost and time per *accepted* change, by model tier.
- Percentage of changes with a named human owner who can explain them
  (target: 100%).

## Verification Gate

The operating model is in place when: work can't start without acceptance
criteria + eval; mechanical gates run before human review; reviewers
comment on behavior/risk, not formatting; and every merged change has an
owner. Audit a week of merged PRs against those four claims.

## Pitfalls

- Keeping vague tickets and compensating with heroic review.
- Letting the generating agent be the only reviewer of its output.
- Measuring lines generated or PRs opened instead of outcomes verified.
- Architecture that only works if you already know the unwritten rules.
- Accountability diffusion: everyone supervised, nobody owned.
