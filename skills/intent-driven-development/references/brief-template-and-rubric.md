# Acceptance brief template, pass/fail rubric, quality check

Copy the skeleton, delete sections that genuinely do not apply (say why),
and keep every criterion observable. A brief that cannot fail is a wish.

## Template

```markdown
# Acceptance Brief: <Change Name>

## Revision Log
- v1 <date> — initial brief from <request/issue link>
- v2 <date> — <what changed and why; never silently rewrite criteria>

## Goal
<One sentence: observable outcome for a named actor. Not implementation.>

## Scope
In scope: <behaviour this change must deliver>
Out of scope: <tempting adjacent work explicitly excluded>
Assumptions: <claims not yet proven, each with how it will be checked>

## Context
<Existing behaviour, related files/interfaces, conventions, contracts,
migration history, verification infrastructure already present.>

## Risk Review
<Only dimensions that apply: security/privacy, persistent data,
compatibility/API, external effects (mail, payments, webhooks), cost,
performance, UX/accessibility. For each: failure consequence + mitigation
or explicit acceptance.>

## Acceptance Criteria
### AC-001: <observable behaviour>
- Scenario: <starting condition / actor / input>
- Expected: <observable result>
- Prohibited side effect: <what must NOT happen, when meaningful>
- Verification: <automated test | integration check | manual review |
  accessibility check | measurement> — named command or procedure
- Environment: <safe environment constraint for risky verification>
- Priority: required | important | optional

## Blocking Decisions
<Only choices that materially affect safety or behaviour. Each: options,
recommendation, who decides, what work can proceed meanwhile.>

## Verification Plan
<How the whole change is proven: test suites, environments, data fixtures,
rollback/backup behaviour, who signs off.>

## Handoff
<Next action, owner, prerequisites, acceptance check for the handoff
itself. State per phase: verified state, missing prerequisite/evidence.>
```

## Writing criteria that can fail

Replace vague terms with evidence or mark them human judgment:

| Vague | Observable replacement |
|---|---|
| "fast" | "p95 < 300 ms for list endpoint, 10k rows, staging dataset X" |
| "secure" | "non-owner receives 404 on read/update/delete; test names listed" |
| "correctly handles errors" | "invalid CSV row → 422 with row number, zero rows imported" |
| "robust" | "retry after network failure creates no duplicate (idempotency key)" |
| "user-friendly" | human judgment: reviewer walks flow; keyboard-only completion |

Each required criterion needs: scenario, observable expected result, named
verification method. If you cannot name the verification, the criterion
is not ready — that discovery is the point of the exercise.

## Boundary categories: include only what applies

| Category | Include when | Typical evidence |
|---|---|---|
| Happy path | New/changed user-visible behaviour | Successful workflow/state transition |
| Validation | Input accepted | Malformed/boundary value rejected, no mutation |
| Authorisation/privacy | Access boundaries exist | Denied access, no sensitive disclosure |
| Persistence/migration | Stored data/schema change | Backward read, migration + rollback/backup |
| Compatibility | Public APIs/files/events/clients may break | Existing contract/fixture remains valid |
| Failure recovery | Network/service/async failure exists | No partial state; clear retry/degraded behaviour |
| Idempotency/concurrency | Repeats/simultaneous writes plausible | No duplicate side effect or invalid final state |
| Performance | A user/service threshold matters | Measurement conditions + threshold |
| UX/accessibility | A person interacts with the result | Keyboard, feedback, error recovery, visual review |

Padding a brief with irrelevant categories teaches readers to skim; the
relevant boundary buried in boilerplate gets missed.

## Pass/fail rubric for reviewing a brief (or an existing spec)

Score each 0 (absent) / 1 (partial) / 2 (solid); required criteria below
2 block implementation handoff:

1. Goal is an outcome, not an implementation choice.
2. Scope in/out explicit; assumptions listed, none silently inferred from
   code (product constraints are supplied or assumed-and-flagged).
3. Every required criterion: scenario + observable result + verification.
4. Vague terms replaced or marked human judgment.
5. Risk dimensions considered only where relevant, with consequences.
6. Blocking decisions limited to safety/correctness choices, not taste.
7. Verification environments safe for the operations involved (no
   production data/secrets copied into the brief or tests).
8. Handoff states verified state vs missing evidence per phase — never
   claims completion from absence of records.

### The subset trap (worked example)

Reviewing an existing specification, evidence often arrives as partial
records. Keep three claims separate:

| Category | Verified state | Missing evidence | Next action |
|---|---|---|---|
| A | Records captured, not accepted | Acceptance review + validation results | Validate against agreed criteria |
| B | Source not established, total unknown | Authoritative source + coverage | Establish source and coverage |
| C | Limited subset returned zero records | Subset coverage; broader scope unknown | Determine coverage; do NOT infer global absence |

"Zero records in the subset we could query" is not "zero records exist".
Briefs and status reports must carry that distinction explicitly, with
the acceptance check that would close it.

## Quality check before presenting

- [ ] Every required criterion has scenario, observable result, named
      verification method.
- [ ] Vague terms replaced or marked human judgment.
- [ ] Product/business constraints supplied or flagged as assumptions.
- [ ] Scope explicit, out-of-scope named.
- [ ] Blocking decisions only where safety/correctness truly hinge.
- [ ] No secrets or production-sensitive data copied in.
- [ ] No repository mutation or implementation block imposed without
      justification or request.
- [ ] Depth matches risk (quick capture vs full brief — see main skill).
