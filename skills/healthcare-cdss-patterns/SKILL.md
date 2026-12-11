---
name: healthcare-cdss-patterns
description: Design clinical decision support software safely — drug-interaction and allergy checks, dose validation, early-warning scores, alert severity design, and fail-loud behavior. Use when building CDSS features; this is software-safety guidance, not medical advice.
---

# Clinical Decision Support Patterns

Decision support sits between a clinician's intent and a patient. Software
here must be conservative: when data is missing or a check cannot run, the
system says so loudly and blocks or escalates — it never quietly passes.
This skill covers engineering patterns only; clinical rules, thresholds,
and drug knowledge must come from qualified clinical sources and review,
never from the model writing the code.

## Non-negotiable safety posture

- **Fail loud, never silent.** If the interaction service errors, times
  out, or lacks data, surface "check could not be completed" and require
  explicit clinician acknowledgment. A swallowed exception that renders
  as "no interactions found" is the worst bug this domain has.
- **Missing inputs block, not pass.** Dose validation without a recorded
  weight, age, or renal function must refuse to validate and say which
  input is missing — not assume a default adult.
- **Strong types for clinical data.** Drugs, doses, units, routes, and
  scores get dedicated types/enums. `any`, bare strings for units, and
  unit-less numbers invite the mg-vs-mcg class of catastrophe.
- **Rules are data with provenance.** Interaction pairs, dose ranges, and
  score tables live in versioned, reviewable data structures sourced from
  an authoritative drug/clinical database — not hard-coded conditionals
  scattered through UI code. Record source and version with each rule set.
- **Every alert is auditable.** Log who saw it, what fired, and how it was
  resolved (accepted, overridden with reason). Overrides without a reason
  should be impossible for high-severity alerts.

## Core checks

**Interaction and allergy checking.** Evaluate the new order against active
medications *and* recorded allergies (including class cross-reactivity
where the data source supports it). Return alerts sorted by severity with
a plain-language explanation and the evidence source. Distinguish
"checked, none found" from "could not check" in both API and UI.

**Dose validation.** Validate amount, unit, route, frequency, and duration
against weight-based, age-adjusted, and organ-function-adjusted limits
from the clinical data source. Show the computed limit and the inputs used
so a clinician can sanity-check the arithmetic. Unit conversion happens in
exactly one place, with tests.

**Scoring systems** (early-warning scores and similar). Implement the
published table exactly, as data, with boundary tests at every threshold
edge — scores change management at boundaries, so off-by-one is a safety
bug. Display component scores, not just the total, so clinicians can see
*why* the score is what it is. Do not invent or "improve" thresholds.

## Alert design

Severity tiers must mean something; if everything is red, nothing is.

| Tier | Behavior |
|---|---|
| Critical (contraindication, severe allergy) | Interruptive; hard stop or override with mandatory reason, per clinical governance |
| Major | Interruptive but overridable with reason |
| Moderate | Inline warning in the ordering flow |
| Minor / informational | Passive, in-context, no interruption |

Never deliver clinical alerts as auto-dismissing toasts. Pair color with
text and icon (color alone fails colorblind users and bad lighting).
Tune for alert fatigue with clinical governance: measure override rates;
a rule overridden 95% of the time is noise that trains clinicians to
dismiss the 5% that matter — fix or retire it through governance, not by
quietly lowering severity in code.

## Testing bar

- Golden cases from clinical reviewers for each rule type, including
  negative cases that must *not* alert.
- Boundary tests at every dose/score threshold (just below, at, just above).
- Failure-mode tests: data source down, missing weight, unknown drug code,
  stale medication list — each must produce the loud-block behavior.
- Zero tolerance for false negatives in the critical tier: a regression
  there blocks release (see `healthcare-eval-harness`).

## Workflow

1. Get the clinical rule and its source from qualified reviewers; record
   provenance and version.
2. Model inputs/outputs with strong types; define the "cannot check" state
   explicitly in the API.
3. Implement rules as data + a small evaluator; keep UI free of clinical logic.
4. Build the alert UX by severity tier with override-reason capture.
5. Test golden, boundary, and failure cases; wire audit logging.
6. Clinical review of behavior and wording before release; monitor override
   rates after.

## Verification gate

- [ ] No code path returns "safe" when a check did not actually run
- [ ] Missing weight/age/renal data blocks dose validation with a clear message
- [ ] Rules are versioned data with a cited clinical source, reviewed by clinicians
- [ ] Critical alerts require acknowledgment/override reason and are audit-logged
- [ ] Boundary and failure-mode tests pass; override-rate monitoring exists

## Pitfalls

- Making checks optional or skippable without a documented, governed reason.
- Hard-coding interaction pairs in components where they cannot be reviewed.
- Treating a stale medication list as current truth; show its age/source.
- Letting the frontend re-implement rules the backend already evaluates —
  one evaluator, one truth.
- Presenting model-generated clinical content as authoritative; generated
  text needs the same clinical review as any other rule.
