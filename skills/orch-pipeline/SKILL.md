---
name: orch-pipeline
description: Shared gated pipeline behind the orch-* operations — size classification, Research → Plan → (Scaffold) → TDD Implement → Review → Commit phases, two human gates (plan approval, commit confirmation), agent delegation map, and security-review triggers. Use indirectly via orch-add-feature, orch-change-feature, orch-fix-defect, orch-refine-code, or orch-build-mvp; read directly when adding an operation or tuning phases/gates.
---

# The orch pipeline: one engine, five operations

The `orch-*` skills are deliberately thin. Each classifies a request, selects
which phases run, and sets a first-move rule; this file is the engine they
share. Invoke an operation skill, not this one — read this directly only to
extend the family or adjust the shared machinery.

| Operation | Trigger | First move |
|---|---|---|
| `orch-add-feature` | capability does not exist yet | research, then plan a new slice |
| `orch-change-feature` | works, but should behave differently | change the tests to the new spec first |
| `orch-fix-defect` | behavior is broken | reproduce as a failing regression test |
| `orch-refine-code` | behavior stays, structure improves | confirm green, then restructure |
| `orch-build-mvp` | spec/design doc must become running software | ingest doc, slice vertically |

These compose existing commands/agents (`/plan`, `/feature-dev`,
`/code-review`, `/build-fix`, refactor and TDD workflows) rather than
replacing them; the family's contribution is consistent right-sizing and the
two gates.

## Step 0 — Classify size, say it out loud

Ceremony scales with blast radius. Score files touched, new
dependencies/contracts, and design ambiguity; take the highest tier any
signal reaches, and state the tier in one line so the user can override.

| Tier | Signals | Phases |
|---|---|---|
| trivial | one file, few lines, obvious | Implement → Review → Commit |
| small | one function/file, clear after reading | (light research) → Implement → Review → Commit |
| standard | 2–5 files, one real design choice | Research → Plan → Implement → Review → Commit |
| large | cross-cutting, new external dep/public API/spec doc | Research → Plan → (Scaffold) → Implement → Review → Commit |

Intake always runs first. Anything touching a security trigger or a public
contract is at least standard, whatever the file count says — a one-line auth
change is not trivial.

## Phases

0. **Intake** — restate the request and the operation chosen; for MVP work,
   read the spec and extract scope, locked decisions, and feature list.
   Misclassification here (fix vs change vs add) poisons everything after, so
   confirm the distinguishing question: broken, different, or new?
1. **Research & reuse** — search existing code first, then proven libraries
   and vendor docs, then the wider web. Adopting a maintained implementation
   beats net-new code; record what was considered and rejected, briefly.
2. **Plan** — delegate to a planner/architect agent. Output an ordered task
   list of thin vertical slices, each independently verifiable. → **Gate 1.**
3. **Scaffold** — MVP only: stand up the first end-to-end slice so later work
   lands on a running skeleton.
4. **Implement (TDD)** — per task: red, green, refactor, honoring the
   operation's first-move rule. Build breaks escalate to a build-fix pass
   rather than being wrestled inline for hours.
5. **Review** — code review on the diff; add security review whenever a
   trigger (below) is touched. Critical/high findings block Gate 2.
6. **Commit** — conventional commits (`feat:`/`fix:`/`refactor:`…), one
   logical change each. → **Gate 2.**

## The two gates

This family is gated, not autonomous:

- **Gate 1, after Plan:** present the task list; write no implementation code
  until the user approves. (Skipped only when size classification legitimately
  produced no plan — trivial/small fix or tweak.)
- **Gate 2, before Commit:** present the diff summary and proposed messages;
  commit nothing until the user confirms.

Between gates, flow without stopping for permission on each step. Gates exist
to catch wrong direction and wrong history, not to narrate.

## Delegation map

| Phase | Primary | Escalation |
|---|---|---|
| Understand existing code | code-explorer | trace call paths before changing |
| Plan | planner | architect for structural decisions |
| Implement | TDD guide/workflow | build-error resolver on breakage |
| Review | code-reviewer | language-specific reviewer matching the repo |
| Security | security-reviewer | — |
| MVP inner loop | generator→evaluator harness | tune iterations/threshold per slice |

## Security-review triggers

Pull in security review when the diff touches authentication/authorization,
user-input handling, database queries, filesystem paths, external API calls,
cryptography, or secrets/credentials. When unsure, include it — a needless
review costs minutes; a missed one costs an incident.

## Handoff artifacts

No hidden state: the task list drives implementation; larger work keeps its
PRD/architecture notes in the repo's docs. If a phase's output cannot be
shown to the user at its gate, it is not done.

## Verification gate

Size tier stated and matched the work; both gates honored (or legitimately
absent at trivial size); security review ran iff a trigger was touched; new
or changed behavior has tests that failed before and pass now; commits are
conventional and singly scoped; review findings at critical/high are resolved
or explicitly accepted by the user.

## Pitfalls

- Running the full ceremony on a typo, or skipping the plan on a cross-cutting
  change because "it's just a feature".
- Treating Gate 1 approval of the plan as approval to commit whatever emerges.
- Letting implementation drift from the approved task list without returning
  to Gate 1 when scope materially changes.
- Reviewing your own diff with the same agent/context that wrote it and
  calling that independent.
