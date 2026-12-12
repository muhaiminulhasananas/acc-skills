# Handoff reconciliation, operating rules in full, template fields

## When this skill fires — and when it must not

Fire for: clarifying a feature or defining acceptance criteria; changes
touching security/authentication, persistent data, migrations, external
APIs, or compliance; preparing a handoff artifact for another agent/team;
requests too ambiguous to observe or test; explicit invocation
(`/intent-driven-development`). Do not fire for trivial edits, one-line
fixes, active debugging, code review, or implementation requests whose
acceptance conditions are already clear — specification ceremony there is
pure cost. Depth follows risk: Quick Capture (3–7 criteria) for
low/moderate risk, Full Acceptance Brief for security/data/migration/
cross-system work.

## Operating rules, expanded

1. Inspect repository, docs, issue, design, and test context before asking
   for discoverable technical facts.
2. Never infer product/business constraints from code: business rules,
   compliance/regulatory obligations, contractual SLAs, pricing,
   data-retention policy, prioritisation, target users. The repo shows how
   the system behaves today, not what the business requires. Such items
   come from the user or an authoritative artifact (PRD, contract, policy)
   or sit as flagged assumptions. Failing example: "free tier limited to
   100 exports/month" listed as a discovered fact — it is a business rule,
   so it belongs under supplied constraints or assumptions.
3. Ask only required, non-inferable questions; group short related ones.
4. Do not block implementation by default: clear requests get assumptions
   and criteria recorded briefly, then work proceeds.
5. Explicit confirmation is required only when an unresolved decision
   could create material security exposure, data loss, irreversible
   migration, contractual/API breakage, meaningful cost, or destructive
   external action.
6. Do not write the brief into a repo, alter files, branch, commit, or
   invoke another skill unless asked or the repo workflow requires it;
   save only to a repo-approved path or a stated destination.
7. Automated tests are evidence, not truth: prefer proportionate
   automation; manual UX, accessibility, security, legal, or operational
   verification is legitimate where automation cannot establish the
   outcome — label it as judgment.
8. No real secrets, credentials, tokens, private keys, personal data, or
   sensitive production payloads in criteria, fixtures, or artifacts;
   redacted/synthetic values only.
9. No destructive tests, migrations, security probes, load tests, paid
   external calls, or production-data operations without explicit
   authorisation and an identified safe environment.
10. A criterion that proves unsatisfiable mid-implementation (architecture,
    platform, external constraint) is never silently dropped: mark
    `[revised]`, state the constraint, adjust scope/verification,
    increment revision, re-present only changed criteria. Confirmation is
    needed only if the revision changes a blocking decision or materially
    reduces safety/correctness guarantees.

## Workflow detail

Goal/risk: observable outcome, actors, main failure consequence, and only
the risk dimensions that apply — security/privacy, persistent data,
compatibility/API, migration, external dependencies, cost, concurrency,
performance, usability/accessibility. Context discovery covers existing
behaviour and related interfaces, conventions, contracts, schemas,
migration history, verification infrastructure and realistic commands, and
whether external dependencies are testable in isolation; discovered facts
are recorded separately from assumptions, unknowns stated plainly. Scope
states goal (one sentence), in, out, assumptions, blocking decisions.
Criteria are `AC-001…`, each with scenario, single trigger, expected
observable result, prohibited side effect, verification method,
environment/safety constraint where relevant, and priority
(required/important/optional); criteria and tests need not map one-to-one.
Vague words — correctly, securely, fast, intuitive, robust — require
observable evidence or explicit human-judgment marking. Present-and-
continue: clarification requests get the brief plus blocker questions;
implementation without blockers gets a compact summary and proceeds;
handoffs carry enough context to act without inventing requirements. Do
not assume any named downstream skill/tool is installed.

## Full brief template fields

Header: status (Draft/Approved/Implemented/Verified), revision number,
prepared-for, approval-required-before-risky-work yes/no with reason.
Revision log table (rev, date, changed criteria, reason; rev 1 = initial
draft). Goal. Scope in/out. Context split four ways: discovered facts,
product/business constraints (supplied, or "none supplied yet"),
assumptions, dependencies/constraints. Risk review table with rows
security/privacy, persistent data/migration, external effects/cost,
compatibility/API, UX/accessibility — applies yes/no plus required
handling. Acceptance criteria in the AC format. Blocking decisions
checkbox list (only safety/correctness blockers). Verification plan table
criterion → evidence → status. Quick Capture omits irrelevant sections;
existing-spec review instead audits for missing boundaries, unsafe
assumptions, contradictions, unverifiable claims ("the system shall be
fast") and returns corrected/supplemental criteria without restarting
discovery. Worked triggers: CSV export (filtered rows, dated filename;
out: scheduled/email/Excel; assumptions <10k rows, no PII) is Quick
Capture; auth migration to OAuth (external dependency + session data) is
Full Brief with session-invalidation blocker and explicit rollback AC.

## Existing-issue handoff reconciliation

Reconcile the issue body against later comments and verified evidence;
never assume the body is current. Synthetic pattern: body says Phase A
blocked awaiting database approval, Phase B not started awaiting API
contract; a later comment reports Phase A passed approval with a review
record and successful test. Check both evidence pieces actually apply to
Phase A; Phase B still needs contract approval. Reconciled draft: Phase A
completed (evidence named), Phase B pending, next action review/approve
contract, prerequisite obtain contract + designated reviewer, acceptance
check approval recorded in a traceable review record. This is a proposed
update, not an authorised edit: publish only with authorisation, then read
back the published description and verify; report mismatch rather than
claiming success. Unverified variant: a bare "Phase A is done" keeps
completion uncertain — record missing evidence, neither erase the blocker
nor assert it still stands unchecked. Captured-vs-accepted variant: keep
all requested categories, each with verified state, missing
prerequisite/evidence, next action, acceptance check; capture is not
acceptance, unsupported counts stay explicitly unknown, and a zero result
in a limited subset never proves global absence.

## Pass/fail rubric (all must be yes)

Every required criterion has scenario, observable result, named
verification · vague terms replaced or marked judgment · business
constraints supplied/assumed, none inferred from code · scope explicit
with named exclusions · blockers limited to safety/correctness, not
preferences. Quality check adds: goal is outcome not implementation;
relevant risks considered, irrelevant ones not padded; safe environments
named; no secrets copied; no unjustified repo mutation or implementation
block. A failing criterion ("export works correctly and is secure") has
no scenario, trigger, result, verification, or prohibited side effect —
two readers cannot agree whether it passed.
