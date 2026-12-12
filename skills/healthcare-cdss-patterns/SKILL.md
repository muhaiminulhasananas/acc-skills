---
name: healthcare-cdss-patterns
description: Design clinical decision support software safely — drug-interaction and allergy checks, dose validation, early-warning scores, alert severity design, and fail-loud behavior. Use when building CDSS features; this is software-safety guidance, not medical advice.
---

# Clinical Decision Support Patterns

Decision support sits between a clinician's intent and a patient. CDSS modules are patient-safety critical, with zero tolerance for false negatives: when data is missing or a check cannot run, the system says so loudly and blocks or escalates — it never quietly passes. This skill covers engineering patterns only; clinical rules, thresholds, and drug knowledge must come from qualified clinical sources and review, never from the model writing the code.

Use it when implementing drug-interaction checking, dose-validation engines, clinical scoring (NEWS2, qSOFA, APACHE, GCS), alert systems for abnormal clinical values, medication order entry with safety checks, or lab-result interpretation with clinical context.

## Architecture: a pure-function engine

The CDSS engine is a pure function library with zero side effects: clinical data in, alerts out. That makes every rule unit-testable without a database, a UI, or a network, and keeps one evaluator as the single source of truth — the frontend must never re-implement rules the engine already evaluates.

```
EMR UI ──(user enters data)──▶ CDSS engine (pure, no side effects)
                                 ├── Drug interaction checker
                                 ├── Dose validator
                                 ├── Clinical scoring (NEWS2, qSOFA, …)
                                 └── Alert classifier
       ◀──(alerts)─────────────┘
EMR UI displays alerts inline; blocks if critical
```

Three primary modules:

1. `checkInteractions(newDrug, currentMeds, allergies)` — checks a new drug against current medications and known allergies; returns severity-sorted `InteractionAlert[]`, built on a `DrugInteractionPair` data model.
2. `validateDose(drug, dose, route, weight, age, renalFunction)` — validates a prescribed dose against weight-based, age-adjusted, and renal-adjusted rules; returns a `DoseValidationResult`.
3. `calculateNEWS2(vitals)` — National Early Warning Score 2 from a `NEWS2Input`; returns a `NEWS2Result` with total score, risk level, and escalation guidance.

## Non-negotiable safety posture

- **Fail loud, never silent.** If the interaction check errors, times out, or lacks data, surface "check could not be completed" and require explicit clinician acknowledgment. A swallowed exception rendering as "no interactions found" is the worst bug this domain has. Distinguish "checked, none found" from "could not check" in both API and UI.
- **Missing inputs block, not pass.** Dose validation without a recorded weight (for a mg/kg drug), age, or renal function must refuse and name the missing input — never assume a default adult, never skip the check.
- **Strong types for clinical data.** Drugs, doses, units, routes, and scores get dedicated types/enums. `any`, bare strings for units, and unit-less numbers invite the mg-vs-mcg class of catastrophe. Unit conversion happens in exactly one place, with tests.
- **Rules are data with provenance.** Interaction pairs, dose ranges, and score tables live in versioned, reviewable data structures sourced from an authoritative drug/clinical database — not hard-coded conditionals scattered through UI code. Record source and version with each rule set.
- **Every alert is auditable.** Log who saw it, what fired, and how it was resolved (accepted, or overridden with reason). Override reasons are stored in the audit trail; overrides without a reason are impossible for critical alerts.
- **Checks are not optional.** Making CDSS checks skippable without a documented, governed reason defeats the system.

## Drug interaction checking

Model each known pair as data (generic names, not brand names):

```typescript
interface DrugInteractionPair {
  drugA: string;        // generic name
  drugB: string;        // generic name
  severity: 'critical' | 'major' | 'minor';
  mechanism: string;
  clinicalEffect: string;
  recommendation: string;
}
```

`checkInteractions(newDrug, currentMedications, allergyList)` behaviour:

- Empty/malformed `newDrug` returns no alerts and does not throw — malformed drug data is handled gracefully, but a *failed lookup* is a different state from *no interaction found* and must surface loudly (see safety posture).
- For each current medication, look up the pair; on a hit, emit an alert carrying severity, the pair `[newDrug, current]`, the clinical effect as the message, and the recommendation.
- For each documented allergy, test cross-reactivity (including class cross-reactivity where the data source supports it); a hit is always `critical`, with a message naming the allergy and a recommendation not to prescribe without allergy consultation.
- Return alerts sorted by severity, most severe first, each with a plain-language explanation and its evidence source.

Interaction pairs must be **bidirectional**: if A interacts with B, then B interacts with A. Enforce this in the data structure or lookup (normalise pair order), and test both directions for every pair — an asymmetric table is a false-negative generator depending on which drug was ordered second.

Worked example: ordering warfarin for a patient on aspirin and metformin, with a penicillin allergy, returns one critical alert — pair `['warfarin', 'aspirin']`, message "Increased bleeding risk", recommendation "Avoid combination". Metformin produces no alert; penicillin produces none because warfarin is not cross-reactive with it. The empty parts of that result are as much a test expectation as the alert itself.

Also mind the medication list itself: treating a stale list as current truth is a pitfall — show its age and source, and treat an unknown drug code as "could not check", not "no interaction".

## Dose validation

Inputs: drug, dose, route (`'oral' | 'iv' | 'im' | 'sc' | 'topical'`), and optionally patient weight, age, and renal function (eGFR). Output:

```typescript
interface DoseValidationResult {
  valid: boolean;
  message: string;
  suggestedRange: { min: number; max: number; unit: string } | null;
  factors: string[];   // which adjustments were applied, e.g. ['weight', 'renal']
}
```

Validate amount, unit, route, frequency, and duration against the rule set, in this order:

1. **No rules for the drug/route** — return valid with message "No validation rules available" and no suggested range. (Governance decides whether "no rules" should instead block for specific formularies; the result must at least say rules were absent rather than implying the dose was verified.)
2. **Weight-based rules** — if the drug is dosed per kg and weight is missing or non-positive, **block**: `valid: false`, factor `weight_missing`, message naming the drug as an mg/kg drug. Otherwise record factor `weight`; max is `maxPerKg × weight`, and an over-max dose returns the computed suggested range `minPerKg × weight … maxPerKg × weight` so the clinician can sanity-check the arithmetic.
3. **Age adjustment** — when rules define age brackets and age is provided, record factor `age` and compare against the age-adjusted maximum.
4. **Renal adjustment** — when rules define eGFR brackets and renal function is provided, record factor `renal` and compare against the renal-adjusted maximum.
5. **Absolute maximum** — regardless of adjustments, a dose above the absolute max fails with factor `absolute_max`.
6. Otherwise valid, "Within range", with the typical suggested range and the factors actually applied.

Show the computed limit and the inputs used in the UI. Worked examples (illustrative rule data): paracetamol 1000 mg oral for a 70 kg, 45-year-old patient validates, suggested range 500–4000 mg; 5000 mg fails against the 4000 mg absolute max; gentamicin 300 mg IV with no weight recorded fails with `weight_missing` — the block, not the number, is the safety behaviour.

Edge cases to decide explicitly with clinical governance: weight recorded but implausible (unit error, lb vs kg), age/renal inputs absent for a drug whose rules use them (block vs warn — default to the conservative, governed choice, and record in `factors` what was *not* applied), and route changes that change the rule set entirely.

## Clinical scoring: NEWS2

```typescript
interface NEWS2Input {
  respiratoryRate: number;
  oxygenSaturation: number;
  supplementalOxygen: boolean;
  temperature: number;
  systolicBP: number;
  heartRate: number;
  consciousness: 'alert' | 'voice' | 'pain' | 'unresponsive';
}
interface NEWS2Result {
  total: number;        // 0–20
  risk: 'low' | 'low-medium' | 'medium' | 'high';
  components: Record<string, number>;
  escalation: string;
}
```

Scoring tables must match the Royal College of Physicians specification exactly, implemented as data — do not invent or "improve" thresholds. Display component scores, not just the total, so clinicians can see why the score is what it is, and pair the total with the risk band and escalation guidance. The same discipline applies to qSOFA, APACHE, and GCS: published table verbatim, boundary tests at every threshold edge, because scores change management at boundaries and an off-by-one is a safety bug.

Worked example: respiratory rate 24, SpO₂ 93% on supplemental oxygen, temperature 38.5 °C, systolic BP 100, heart rate 110, consciousness responding to voice → total 13, risk `high`, escalation along the lines of "Urgent clinical review. Consider ICU." (exact wording per local protocol).

## Alert severity and UI behaviour

Severity tiers must mean something; if everything is red, nothing is.

| Severity | UI behaviour | Clinician action required |
|---|---|---|
| Critical | Block action. Non-dismissable modal. Red | Must document override reason to proceed |
| Major | Warning banner inline. Orange | Must acknowledge before proceeding |
| Minor | Info note inline. Yellow | Awareness only, no action required |

Critical alerts must **never** be auto-dismissed or implemented as toast notifications — no clinical alert should be a toast. Pair colour with text and icon (colour alone fails colourblind users and bad lighting). Tune for alert fatigue with clinical governance: measure override rates; a rule overridden 95% of the time is noise training clinicians to dismiss the 5% that matter — fix or retire it through governance, never by quietly lowering severity in code.

## Testing: zero tolerance for false negatives

Pass criteria: 100%. A single missed interaction is a patient-safety event, and a critical-tier regression blocks release (see `healthcare-eval-harness`).

- **Exhaustive pair tests.** For every pair in the interaction table, test detection in both directions (`drugA` ordered against `drugB`, and reverse) and assert the severity matches the table.
- **Golden cases** from clinical reviewers per rule type, including negative cases that must *not* alert.
- **Boundary tests** at every dose and score threshold: just below, at, just above.
- **Failure-mode tests:** missing weight for an mg/kg drug blocks with `weight_missing`; empty/malformed drug input does not throw; data source down, unknown drug code, and stale medication list each produce the loud-block behaviour, never a silent pass.
- **NEWS2 component tests** sweeping each vital across its bands while holding the others normal, verifying component and total scores against the published table.

## Workflow

1. Get the clinical rule and its source from qualified reviewers; record provenance and version.
2. Model inputs/outputs with strong types; define the "cannot check" state explicitly in the API.
3. Implement rules as data plus a small pure evaluator; keep UI free of clinical logic.
4. Build alert UX by severity tier with override-reason capture and audit logging.
5. Test golden, boundary, exhaustive-pair, and failure cases.
6. Clinical review of behaviour and wording before release; monitor override rates after.

## Anti-patterns

- Making CDSS checks optional or skippable without documented reason.
- Implementing interaction checks as toast notifications.
- Using `any` types for drug or clinical data.
- Hard-coding interaction pairs in components instead of a maintainable, reviewable data structure.
- Silently catching errors in the CDSS engine — failures must surface loudly.
- Skipping weight-based validation when weight is unavailable — block, not pass.
- Presenting model-generated clinical content as authoritative; generated text needs the same clinical review as any other rule.

## Verification gate

- [ ] No code path returns "safe" when a check did not actually run
- [ ] Missing weight/age/renal data blocks dose validation with a clear message
- [ ] Interaction pairs are bidirectional and exhaustively tested both ways
- [ ] Rules are versioned data with a cited clinical source, reviewed by clinicians
- [ ] NEWS2 (and any score) matches the published table, components displayed
- [ ] Critical alerts block, require override reason, and are audit-logged
- [ ] Boundary and failure-mode tests pass at 100%; override-rate monitoring exists
