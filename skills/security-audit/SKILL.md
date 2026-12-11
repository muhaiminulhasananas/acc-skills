---
name: security-audit
description: "Audit a codebase or app end-to-end for security issues — threat model, code review, config, secrets and dependencies — and produce a prioritised, evidence-backed report with confirmed, needs-validation and rejected findings. Use when the user asks for a full, comprehensive or end-to-end security audit, or a pen test (pen-test) of his own code, or report artifacts for a codebase. Do NOT use for a single quick code question (answer directly), a checklist review against the OWASP Top 10 (use owasp-security), a tool-backed SAST scan (use static-analysis), secure-coding help on new code (use security-best-practices), a pre-ship fix-and-ship pass (use vibesec-skill), or a diff/PR bug hunt (use find-bugs)."
---

# Security Audit (Muse)

Audit the user's **own** codebase end to end and report what is actually wrong, with
evidence — never a checklist of maybe-problems, never a guess about a live system.
Built from Cloudflare's `security-audit-skill` (MIT, ~70k stars, read in full
2026-11-16 from a research-only clone, deleted after reading): its six-phase
spine, adversarial verification, coverage ledger and three-verdict findings
contract are kept; its Claude Code / OS-sandbox machinery is replaced with
Muse-real mechanics below. One measured fact from Cloudflare's own write-up,
kept as theirs, not mine: a single run found roughly half of the
vulnerabilities repeated runs found in total — so runs are additive, and no
single run ever claims complete coverage.

## Hard gates — these stop the work, they do not bend

1. **Own code only.** The target must be the user's own code: a path under
   `~/workspace`, one of his own GitHub repositories, or a path he supplies
   that he owns. Third-party code, someone else's service, or a target he does
   not own → refuse that target and say so. Never audit code to attack it.
2. **No live probing, ever.** Never probe a deployed endpoint, test
   availability of a live or shared service, send requests to an external
   service, use a real credential, real account, or production data, publish
   anything, or spend paid API quota. Local checks use dummy principals,
   dummy data and fixtures only, run with `muse.exec` on the local copy, and
   stop at the minimum observed effect. If the decisive fact lives outside
   source or a bounded local check, the finding is `needs_validation` — never
   a guessed `confirmed`.
3. **Read-only audit.** The audit never modifies target source. Fixes appear
   in the report as proposed patches only. Applying a fix needs the user's
   explicit approval first, and then goes through `security-best-practices`
   (or `implement-spec` for a larger change) — never silently inside the audit.
4. **Secrets are never reproduced.** A secret scan reports the file, line and
   secret *type* only (e.g. "hardcoded API key, `config.py:42`"). Never copy a
   secret value into a finding, a report, chat, or any artifact. Redact
   before writing, every time.
5. **Guidance by default.** Loading this skill does not start an audit or
   create files. Full audit mode runs only when the user explicitly asks to audit
   or pen-test a codebase, asks for a full / comprehensive / end-to-end
   review, or requests report artifacts. Anything else (a security question,
   a focused review, triage of one finding) is guidance mode: use only the
   relevant phase, write no run directory, return the answer in chat.

## Modes and profiles

- **Guidance mode** (default): answer the question with the relevant
  sub-skill's method. No run directory, no `findings.json`.
- **Full audit mode**: all six phases below, run directory written outside
  the target (see Setup). If the request could mean either mode, ask one
  focused question before creating files.

Profiles (record in `run-metadata.json`, state in the report; default
`standard`):

| Profile | When | Waves | Verification |
|---|---|---|---|
| `quick` | Small target, re-run, fast first look | Exactly 1 hunter wave + 1 final critic | 1 fresh verifier per candidate |
| `standard` | Default | Hunter waves until a clean critic pass | 1 fresh verifier per candidate, then independent record verification |
| `deep` | High-stakes or large target | Critic waves to a clean pass; second pass over prior-covered units | Candidate validation and final verification by *separate* fresh agents |

A **scoped run** audits only named paths / one subsystem / one diff. Seed
ledger units only for in-scope surfaces; record everything else as
`out_of_scope` — never as `covered`. A scoped or `quick` run presents itself
as partial coverage, in the report's first section.

## Setup (full audit mode only)

Resolve before recon:

- **Target:** absolute repository root under review.
- **Repo name:** stable identifier from the directory or local Git remote.
- **Output directory:** a new directory outside the target, default
  `~/workspace/audits/<repo-name>/run-<N>` (`<N>` = next unused integer).
  A directory inside the target only if the user explicitly selects it and the
  parent verifies version control ignores the whole directory; otherwise stop
  and ask for an external path.
- **Source ref:** reviewed commit + whether the worktree is dirty.
- **Budget:** maximum number of `subagent.spawn` calls across all phases.
  Reserve before hunting: 1 recon call (focused recon agents only if the
  budget gate allows each extra call), 1 post-wave critic per wave, 1
  final-clean critic, and ~1–2 verifier calls per expected candidate (when in
  doubt reserve 30% of the balance after critic reservation). If the budget
  cannot fund recon + reserves + at least one verifier, launch no agent: ask
  for a larger budget, narrower scope, or a coarser profile. If the user does not
  change the request, set `run_status: "incomplete"` with
  `incomplete_reason: "budget_cannot_fund_reconnaissance_and_reserves"` and
  report that no audit pass ran. Never silently exceed a user-set budget: if
  candidates outgrow the validation reserve, stop hunting, validate in
  fingerprint order while the budget permits, set `run_status: "incomplete"`
  with `incomplete_reason: "validation_budget_exhausted"`, and never present
  unvalidated candidates as findings.

The parent (this skill) owns the shared run files and is their only writer:
`run-metadata.json`, `architecture.md`, `coverage-ledger.json`,
`findings.json`, `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md`.
Phase agents return structured JSON to the parent; they never write shared
files, target source, or another agent's output.

## Core principles

- **Require a boundary and a result.** Every candidate names the lower-trust
  principal, the accepted input or action, the intended control, the crossed
  boundary, the affected principal or resource, and a concrete observed or
  owner-observable result. A missing best practice, a guessed deployment
  behaviour, a generic parser crash, or a self-impact effect is not a finding.
- **Bounded local evidence only.** Static analysis establishes the source
  path. A bounded local check (existing unit test, minimal harness, small
  fixture, dummy-tenant call, locally rendered config) resolves behaviour.
  Stop at the minimum effect: a wrong return value, an unauthorized dummy
  record, a sanitizer miss, a policy difference. Never extend a local check
  into persistence, post-fault, or concealment material.
- **Respect source visibility.** Deployment controls, proxy behaviour,
  provider settings, browser headers, identity policy and packaging are real
  controls. If the decisive one is absent from the repository, do not assume
  it present or absent — `needs_validation` with the exact missing fact and a
  safe owner-observed check.
- **Separate priority from certainty.** Only `confirmed` records get severity.
  `needs_validation` has no severity: it is a source-grounded hypothesis with
  a specific blocker, not a low-confidence vulnerability.
- **Severity anchors** (overall severity never exceeds demonstrated impact):
  - **critical** — unauthenticated code execution, full data-store access, or
    takeover of arbitrary accounts.
  - **high** — an actor fully defeats an explicit security control with real
    consequences: auth bypass, cross-tenant read/write, stored script
    execution affecting other users, authenticated code execution,
    unauthenticated remote stop of a shared service.
  - **medium** — a real boundary violation with limited blast radius, uncommon
    preconditions, or consequences confined to a narrow resource set.
  - **low** — disclosure of non-secret internals, or an effect needing
    sustained effort for minimal gain.
  - **informational** — confirmed but minimal-impact; useful mainly as a
    prerequisite inside a larger finding.
  - High vs medium: does the demonstrated result *fully defeat* an explicit
    control for an action with real consequences, or only weaken it? If the
    concrete damage cannot be stated, the severity is lower than it feels.
- **Smallest effective fix.** Each confirmed finding names the invariant the
  code must enforce and the narrowest source change enforcing it at the last
  trusted decision point, plus a regression test — as a *proposal* in the
  report, never an edit.
- **Adversarial verification.** The agent that checks a finding is never the
  agent that found it. A verifier's job is to *refute* the candidate.
- **Never claim what was not run or seen.** A single source is not proof of a
  live fact; a search snippet is not a fact; an unrun check is not evidence.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`; brief = the sub-skill file path + full task
context (subagents do not inherit context). Sequential phases wait for the
previous handoff. A subagent's "success" report is never evidence on its own
— verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Reconnaissance | `skills/recon/SKILL.md` | Threat model (principals, boundaries, assets), entry surfaces, secrets + dependency + config inventory, deterministic coverage ledger, prior-run input |
| 2. Hunting | `skills/hunting/SKILL.md` | Coverage-led hunter waves from the ledger, attack classes from `references/attack-classes.md`, coverage-critic waves until clean (or profile stop) |
| 3. Candidate validation | `skills/validation/SKILL.md` | Every unique candidate to a fresh verifier that tries to refute it; verdict `confirmed` / `needs_validation` / `rejected` |
| 4. Structured output | (orchestrator — this skill) | Parent writes `findings.json` from validation returns; validate with `scripts/validate-findings.py`; fix every error before continuing |
| 5. Independent verification | `skills/verification/SKILL.md` | Fresh agents verify final source claims; material replacements get another independent verifier |
| 6. Reporting | `skills/reporting/SKILL.md` | Derive `REPORT.md`, `FINDINGS-DETAIL.md`, `NEEDS-VALIDATION.md` from verified records + ledger; prioritised, target-neutral, no live-probe instructions |

Phase 4 (orchestrator) contract — `findings.json` is an array of records,
one per fingerprint, sorted by fingerprint, matching
`references/finding-schema.json`:

- `confirmed`: `fingerprint`, title, description, `root_cause`,
  `intended_behavior`, ordered `trace` (entrypoint → propagation → sink),
  `evidence`, `conditions`, target-neutral `execution` (the bounded local
  check already performed, never a live-probe recipe), `remediation`,
  `severity`, `confidence`. No `claimed_root_cause`, `blockers`,
  `validation_plan`, or `reason`.
- `needs_validation`: `fingerprint`, title, description,
  `claimed_root_cause`, `trace`, `evidence`, non-empty `blockers`, and
  `validation_plan` with at least one applicable `local` or `deployment`
  step (deployment = owner-observed check, never a probe). No severity,
  execution, remediation, reason, or confirmed `root_cause`.
- `rejected`: `fingerprint`, title, description, `claimed_root_cause`,
  `trace`, `evidence`, `reason`. Kept so future runs do not repeat the
  unsupported claim without changed evidence.

Validate after writing and after every Phase 5 replacement:

```sh
python3 <skill-dir>/scripts/validate-findings.py <output-dir>/findings.json
```

Validator success proves format and ledger consistency only — never that a
finding is true. That is what Phases 3 and 5 are for.

## Prior runs

If prior runs exist in `~/workspace/audits/<repo-name>/`, read every
compatible `coverage-ledger.json` and `findings.json` before planning:

1. Compare current source with each prior record and unit — a prior source
   ref alone is not evidence a path is unchanged.
2. Carry a prior `confirmed` record forward only when its source and
   conditions are unchanged and its evidence still meets the contract; link
   it to a current ledger unit seeded `planned`, keep its fingerprint, and
   send it through current final verification.
3. Changed source for a prior `confirmed` record → a current planned
   revalidation unit; it stays confirmed only if current independent
   validation establishes it.
4. Prior `needs_validation`, `deferred`, `blocked`, `out_of_scope`, and
   changed-source units become current work. They never suppress a current unit.
5. A prior `rejected` record suppresses only the unchanged failed claim, not
   coverage of its unit; changed evidence creates current work.
6. A prior `quick` or scoped ledger contributes only its recorded evidence
   and gaps, never an implied "rest is fine."

If no prior ledger exists, say so in the final coverage statement.

## Boundaries — which skill does what

| Ask | Skill |
|---|---|
| Full end-to-end audit of my own codebase, prioritised report | **security-audit (this skill)** |
| Check code against the OWASP Top 10 / ASVS checklist | `owasp-security` |
| Run a SAST tool (CodeQL, Semgrep), parse SARIF | `static-analysis` — may be *called* as one input to a hunt, never a substitute for it |
| Secure-coding help / concrete fixes for new code | `security-best-practices` |
| Pre-ship check: prove a hole, patch it, ship verdict | `vibesec-skill` |
| Hunt bugs in a diff / branch / PR | `find-bugs` |
| A security question, one finding triaged | This skill, guidance mode |

## Anti-patterns (never do these)

1. Checklist deviations presented as vulnerabilities.
2. Defense-in-depth advice with no reachable boundary violation.
3. Live or shared-environment testing where bounded local evidence is insufficient.
4. Guessing provider, proxy, browser, identity, or deployment behaviour not in source.
5. Treating intended same-principal authority or self-impact as a cross-boundary result.
6. Reporting a parser or runtime effect stronger than observed.
7. Prose-only hunter results that cannot be deduplicated or verified.
8. Re-reporting carried same-source prior confirmed records as new findings.
9. Assigning severity to `needs_validation` records.
10. Writing the report before independent verification, or letting prose and JSON disagree.
11. Reproducing a secret value anywhere — file, line and type only.
12. Editing target source, or applying a fix without the user's explicit approval.

## Run contract

- End in exactly one of two terminal states: (a) all Phase 6 artifacts written
  and the validator passing, or (b) `run_status: "incomplete"` recorded with
  its exact reason and the gap disclosed in the report. Never stop mid-phase.
- Report language: the user's language for the request — Bengali when he asks in
  Bengali (Bengali script), English otherwise. Finding titles, file paths and
  fingerprints stay in English in both cases so they stay greppable.
- Every report ends with run stats (units covered / deferred / blocked,
  candidates by verdict, budget spent) and a "what was not checked" section.
