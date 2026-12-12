# EMR patterns deep dive: encounter anatomy, templates, examples

## Detail checklist (all must be handled)

1. Use cases: encounter workflows (complaint→exam→diagnosis→prescription),
   structured + free-text + voice-to-text notes, prescription modules with
   interaction checking, CDSS integration, lab displays with reference-range
   highlighting, audit trails, accessible clinical data-entry UI.
2. Patient-safety test for every decision: "Could this harm a patient?"
   Interactions alert (never silent pass), abnormal labs flagged, critical
   vitals escalate, no clinical modification without audit trail.
3. Single-page vertical encounter, sticky patient header (demographics,
   allergies, active medications), no tab switching.
4. Smart templates: id, name, clickable symptom chips, required fields,
   red flags, pre-mapped ICD suggestions; red flag = visible non-dismissable
   alert, never a toast.
5. Medication sequence: current-meds check → encounter-meds check → allergy
   check → dose validation vs weight/age/renal function → CRITICAL blocks
   prescribing, override needs documented reason → MAJOR warns, requires
   acknowledgment → all alerts/overrides audit-logged.
6. Signed encounter locks; addendum is a separate linked record; original +
   addendum both in timeline; audit captures signer, time, addenda.
7. Vitals: current value, normal-range highlighting (green/yellow/red plus
   text/icon), trend arrows vs previous, auto clinical scores (NEWS2,
   qSOFA), inline escalation guidance.
8. Labs: range highlighting, previous-value comparison, critical values
   non-dismissable, collection/analysis timestamps, pending orders with
   expected turnaround.
9. Prescription PDF one click: demographics, allergies, diagnosis, drug
   generic + brand, dose, route, frequency, duration, signature block.
10. Accessibility: WCAG AA 4.5:1, ≥44×44px targets (gloved/rushed use),
    keyboard navigation, no colour-only meaning, screen-reader labels, no
    auto-dismissing clinical toasts.
11. Anti-patterns: clinical data in localStorage, silent interaction-check
    failure, dismissable critical toasts, tab-fragmented encounters,
    editing signed records, display without audit trail, `any`-typed
    clinical structures.

## Encounter anatomy (order clinicians work in)

Sticky header → 1 chief complaint (templates + free text) → 2 history of
present illness → 3 physical examination (system-wise) → 4 vitals (triggers
scoring) → 5 diagnosis (ICD-10/SNOMED search) → 6 medications (drug DB +
interaction check) → 7 investigations (lab/radiology orders) → 8 plan &
follow-up → 9 sign / lock / print.

Template shape worth modelling explicitly:

```ts
interface ClinicalTemplate {
  id: string; name: string;            // e.g. "Chest Pain"
  chips: string[];                     // clickable symptom chips
  requiredFields: string[];            // mandatory data points
  redFlags: string[];                  // non-dismissable alert triggers
  icdSuggestions: string[];            // pre-mapped diagnosis codes
}
```

## Worked examples

**Encounter.** Header: "Rajesh M, 58M, Allergies: Penicillin, Active:
Metformin 500mg". Chest-pain template; chips substernal / radiating to left
arm / crushing → red-flag alert stays on screen. CVS exam recorded. Vitals
HR 110, BP 90/60, SpO2 94% → NEWS2 auto-score 8, HIGH, escalation shown.
Diagnosis search "ACS" → ICD-10 I21.9. Aspirin 300mg checked against
metformin: no interaction. Sign → locked, addendum-only thereafter.

**Medication block.** Warfarin ordered; CDSS finds warfarin + aspirin
CRITICAL → red modal blocks prescribing. Override path requires typed
reason ("benefits outweigh risks — monitored INR protocol"); alert + reason
enter the audit trail before the prescription proceeds.

**Addendum.** Encounter signed 14:30; fields lock, no edit buttons;
"Add Addendum" creates linked record (…-A1) "Troponin elevated"; timeline
shows both with timestamps.

## Decision table: alert severity → behaviour

| Level | Behaviour | Dismissal |
|---|---|---|
| Critical interaction / critical value | Block or hard-stop modal | Override with documented reason only |
| Major interaction | Warning inline | Explicit acknowledgment, logged |
| Red-flag symptom | Persistent banner in encounter | Cannot dismiss; resolves by documentation |
| Abnormal (non-critical) result | Flag + trend | Acknowledgment per local policy |

## Verification steps

Synthetic-patient walkthrough of all three examples; CDSS-down drill (orders
must not sign unchecked); keyboard-only encounter completion; contrast and
target-size audit; signed-record edit attempt must be impossible via UI and
API; audit log reconstructs who did what, when, with prior values.
