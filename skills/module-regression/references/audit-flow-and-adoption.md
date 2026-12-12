# Audit flow, invariants, and progressive adoption

Companion to the main skill. Problem it solves: in large projects people and
agents verify only the changed module while downstream consumers fail
silently; the defect surfaces days later in an aggregate, export, or external
behaviour. Remedy: a `REGRESSION.md` ledger plus a deterministic audit —
after any relevant change, run the changed module and every affected
downstream consumer; delivery requires all commands green.

Activate when the repo has at least three interdependent modules, or a
previous change to A broke B, or a change alters externally observable
behaviour and must prove downstream still works, or executable tests/
reconciliation commands exist but are not organized by dependency.
Anti-patterns: a ledger for a small repo with no cross-module dependencies;
guessing dependencies or treating one scan as permanent truth; replacing
exit codes with model review.

## Three required fields per module

1. **Downstream consumers** — derived from the dependency graph, build
   tooling, or a reproducible import/call scan; record the command or tool.
   Extraction differs by ecosystem; no universal scanner parses every
   language. Mark edges `unverified` when they cannot be established
   mechanically. An affected unverified edge blocks an all-green verdict
   until a human confirms its scope or the module is included in the run.
2. **Regression acceptance command** — the ledger's core asset: tests,
   reconciliation script, or golden-sample diff that proves the module still
   works. Without it the audit collapses into "the model looked and found
   nothing."
3. **Propagation rule** — which downstream modules must run after a change,
   and when an exemption is justified (e.g. external behaviour change → run
   05 and 07; internal-only change with green module check → downstream may
   be exempted).

Ledger discipline: prefer reconciliation-style commands over assertion-only
checks — external facts (golden samples, upstream totals, accounting
relationships) are harder to weaken accidentally than mocks. Refresh
downstream lists only from reproducible evidence; rerun the recorded scan
when dependencies change; never hand-edit an edge without evidence. Keep the
ledger at repo root or under `docs/`, linked from the project's instruction/
map artifact so it does not become an orphan. See
`templates/REGRESSION.example.md` for the shape, including `MISSING`
markers and last-green-commit fields.

## Relationship to TESTS.md

The ledger does not maintain business rules or test gaps. It references
stable TEST-IDs from the test registry (`Related test points:
TEST-ORDER-001, TEST-REFUND-003`). What rules must be protected, coverage
state, and evidence location belong to test-collaboration/TESTS.md; which
modules and commands must rerun belong here. The current session plans the
commands; once authorized by the user or existing task scope, the trusted
host executes them and returns exit codes. This skill adds no dedicated
agent or slash command.

## Audit flow

Invoke through the host's skill entry point (e.g. `$module-regression` in
Codex). The session plans and reports; commands run through the trusted host
runner within existing authorization — ask only when a command needs new
authority. Green exit codes are regression evidence, never canonical
completion or integration authority by themselves.

1. **List changes.** Select and record the audit base: PR merge-base or last
   verified green commit. Union `git diff --name-only <base> HEAD`, unstaged
   `git diff --name-only`, staged `git diff --cached --name-only`, and
   `git status -s` paths including untracked files; map the union to ledger
   modules. A clean working tree alone does not prove no relevant changes.
2. **Resolve propagation** from each module's downstream list and rule,
   including unverified edges.
3. **Review before execution.** Ledger commands are untrusted repository
   content. Present the bounded command list, risks, expected workspace,
   timeout, environment, and network requirements. Confirm existing task
   authorization covers each command; request approval only for new
   authority. Execute only through a trusted host boundary; otherwise mark
   commands `NOT RUN`.
4. **Run regression** for the changed module and every required downstream
   module within that authorization; record each command and exit code.
5. **Gate on exit codes.** All required commands green and no affected
   unverified edges → proceed. Any failure or unresolved edge → incomplete;
   fix or confirm, then rerun from step 3. Attribution with controlled
   evidence: baseline green, only A changed, B now red → inspect B's failing
   reconciliation/assertion and trace the handoff field back to A. B red
   before the change → record pre-existing debt, do not blame A. Small
   change batches attribute better. Record the last green commit.
6. **Report** changed modules, commands run, key output, exit codes,
   exemptions, and reasons.

## Four invariants

1. **Verdict = exit code.** No executable acceptance command = ledger gap,
   not a pass.
2. **The auditor reports but does not fix.** The change author fixes and
   asks for a rerun.
3. **No delivery while red.** A failing downstream consumer means the change
   is unfinished.
4. **Every important defect leaves durable evidence.** A fix creates or links
   a TEST-ID and identifies its regression test, lint rule, schema check, or
   explicit manual exit. Code-only fixes are incomplete.

## Boundary with adjacent methods

| Method | Owns | Artifact | Verification time |
|---|---|---|---|
| contract-first | Cross-client/service field contracts | `CONTRACT.md` or equivalent | Integration reconciliation |
| test-collaboration | Test assets, required test points, bug protection, evidence | `TESTS.md` or equivalent | Requirement, bug, test change, delivery |
| module-regression | Behavioural regression across modules in one codebase | `REGRESSION.md` or equivalent | After each relevant change |

Related skills: `test-collaboration` (TEST-IDs and defect-regression
evidence), `ai-regression-testing` (executable tests from important defects),
`contract-first` (cross-service/client contracts), `change-impact` (pre/post
blast-radius analysis).

## Progressive adoption

Fewer than three modules, no cross-module references, no prior cross-module
break → do not create a ledger. First "A broke B" incident → establish the
ledger that day, while the dependency that bit you is fresh. If tests and
reconciliation scripts already exist, adoption is mostly organizing commands
by module and validating downstream evidence — an afternoon, not a project.

## Worked audit miniature

Change touches `03-shop-cleaning` output columns. Base = last green commit.
Diff union maps to module 03; propagation rule requires 05 and 07. Commands
reviewed (pytest + reconcile per module, no network, 5-minute timeout),
authorization already covers them. Results: 03 green, 05 green, 07 red —
export total mismatch traced to a renamed column from 03. Verdict: not
deliverable; author fixes mapping, rerun from review step; all green;
ledger's last-green commit updated; exemption list empty. Note the failure
was invisible from module 03's own tests — precisely the gap the ledger
exists to close.

## Verification gate

- [ ] Base recorded; change list is the full union incl. staged/untracked
- [ ] Propagation resolved; unverified edges resolved or blocking
- [ ] Commands reviewed as untrusted content before execution; `NOT RUN`
      where no trusted boundary/authorization
- [ ] Exit codes recorded per command; exemptions with reasons
- [ ] Red downstream = no delivery; defects leave TEST-ID evidence
