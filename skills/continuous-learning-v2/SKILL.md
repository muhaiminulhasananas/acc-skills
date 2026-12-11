---
name: continuous-learning-v2
description: Automated, instinct-based learning for agent sessions — observe work via hooks, distill small atomic lessons with confidence scores, scope them per project, and promote proven ones into skills or rules. Use when setting up or managing self-improving agent memory.
---

# Continuous Learning v2 — Instincts

The manual variant (`continuous-learning`) reviews a session after the fact. This system observes continuously: hooks note what happens during work, recurring patterns become small atomic "instincts" with confidence scores, and instincts that keep proving themselves graduate into full skills, commands, or rules. It is harness-agnostic in design — any setup with session/tool hooks and a writable store can implement it.

## Core idea: the instinct

An instinct is one learned behavior, small enough to be obviously right or wrong:

```markdown
---
id: prefer-result-types
trigger: writing error handling in this codebase
confidence: 0.8
scope: project
evidence_count: 6
---
Return Result<T, E> instead of throwing; callers here don't use try/catch.
Evidence: user corrected thrown errors 3 times; codebase has 40+ Result usages, 2 throws.
```

Atomicity matters: "write good error handling" can't be scored; the above can. Each instinct carries its trigger, the action, evidence, scope, and a confidence that moves with experience.

## How the loop runs

1. **Observe.** Lightweight hooks on tool use / session events append compact observations (what was attempted, what the user corrected, what failed then succeeded) to a local log. Observation must be cheap and must never block or slow the actual work; if logging fails, work continues.
2. **Distill.** Periodically (session end, or a background pass), cluster observations into candidate instincts. A single occurrence is an anecdote; repetition or an explicit user correction is a signal.
3. **Score.** New instincts start low-confidence. Each confirming observation raises confidence; each contradiction lowers it. Below a threshold, an instinct is a suggestion the agent may mention; above it, it applies by default. Explicit user statements ("always do X") start high — the user outranks inference.
4. **Scope.** Default every instinct to the project where it was learned. Promote to global only when it recurs across projects or is plainly universal ("validate input at boundaries"). Project scoping prevents the classic contamination: one repo's conventions haunting every other repo.
5. **Promote.** High-confidence, frequently-triggered instincts graduate: into a skill (multi-step workflow), a rule (always-on constraint), or a command (repeatable procedure). Promotion is a human-reviewed step, not automatic — it changes default behavior.
6. **Retire.** Instincts contradicted repeatedly, or untouched for a long time, decay and are archived. Memory that only grows becomes noise.

## Managing instincts

Provide the user simple operations, whatever the underlying store:

- **List** instincts by scope/confidence, with evidence counts.
- **Inspect** one: trigger, action, evidence trail, history of confidence changes.
- **Promote/demote** scope (project ↔ global), **edit** wording, **delete** outright. User edits pin confidence — don't let the scorer override a human correction.
- **Export/import** as plain files (markdown/YAML) so learning is portable and auditable, never locked in a binary blob.

## Privacy and safety

- Observations stay local by default. Nothing is uploaded, shared, or sent to a model provider beyond the session's normal operation without explicit consent.
- Never record secrets, credentials, personal data, or private message content as observations. Redact aggressively; when in doubt, don't store.
- Instincts influence style and approach; they must never override safety rules, user instructions in the current session, or project documentation. Current explicit instruction > instinct, always.
- Make the store inspectable: the user can read, grep, and delete everything the system believes. Opaque memory is untrustworthy memory.

## Setup checklist

- [ ] Observation hooks installed and verified firing (check the log after a real session).
- [ ] Store initialized with separate global and per-project areas; project identity derived from repo root, not folder name alone.
- [ ] Distillation trigger chosen (session-end is the sane default) and tested on one real session.
- [ ] Confidence thresholds set: suggest-only vs. apply-by-default.
- [ ] User shown where instincts live and how to list/delete them.

## Pitfalls

- **Learning from noise.** One-off fixes and typos becoming instincts. Require repetition or explicit correction.
- **Confidence inflation.** If everything reaches 0.9, the score means nothing. Contradictions must actually hurt.
- **Global-by-default.** Cross-project contamination is the fastest way to make users disable the whole system.
- **Heavy observation.** Hooks that add latency or break tool calls get removed; keep them tiny and failure-proof.
- **Silent behavior change.** When an instinct first starts applying by default, that's visible in a summary — never a surprise.
- **No retirement.** Stale instincts about removed tools or old conventions actively mislead. Decay is a feature.
