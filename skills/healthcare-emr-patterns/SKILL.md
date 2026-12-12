---
name: healthcare-emr-patterns
description: Build EMR/EHR features with patient-safety-first patterns — encounter workflows, medication ordering with safety checks, locked records with addenda, lab display, audit trails, and accessible clinical UI. Use when designing or reviewing electronic medical record functionality.
---

# EMR/EHR Patterns

Clinical software is used by tired people under time pressure, and its
mistakes land on patients. Design for that reality: make the safe action
the easy action, make abnormal values impossible to miss, and make every
change attributable. This is engineering guidance, not medical advice;
clinical content and workflow rules need qualified clinical review.

## Safety invariants

- Medication orders pass interaction/allergy/dose checks before signing
  (see `healthcare-cdss-patterns`); a failed check blocks or escalates,
  never silently passes.
- Abnormal results are visually flagged with text + icon + color, and
  critical values trigger an acknowledgment workflow — not a toast that
  fades while the clinician is with another patient.
- No clinical record changes without an audit entry: who, when, what
  changed, previous value. Audit data is append-only.
- Patient context is always visible and unambiguous: name/identifier,
  age, allergies banner on every clinical screen. Wrong-patient errors
  thrive when context scrolls away or two charts look identical.
- Nothing clinical lives in browser local storage or URLs (see
  `healthcare-phi-compliance`).

## Encounter workflow

Keep one encounter on one coherent surface — complaint, history, exam,
assessment, plan, orders — in the order clinicians actually work, rather
than scattering it across tabs that fragment context and lose state.
Structured fields where data must be computable (vitals, diagnoses,
medications with coded values); free text where narrative matters; both
linked, neither forced. Templates and smart phrases speed documentation
but must never pre-fill findings the clinician did not make — default
"normal" exam text that nobody verified is a record-integrity hazard.
Autosave drafts with a visible saved state; a crash must not eat a note.

## Medication ordering

Order entry shows, inline and before signing: allergy banner, current
medication list, relevant labs/weight/renal function, and check results.
Dose fields carry explicit units with constrained choices, not free text.
Discontinuing or changing a medication records a reason. The signed order
is immutable; corrections are new orders that supersede, preserving the
chain.

## Signed records: lock and addendum

Once an encounter note is signed, it locks. Corrections happen as
addenda — separate, timestamped, attributed records linked to the
original, displayed together in the timeline. Editing signed content in
place destroys medico-legal trust in the whole record. The same rule
applies to results, orders, and consent records: supersede, never rewrite.

## Results display

Show value, unit, reference range, flag, trend (prior values/sparkline),
and specimen/collection time together. Reference ranges vary by age, sex,
and lab — display the range that applied to *this* result, from the
result itself, not a hard-coded table. Critical results require
acknowledgment with read-back where policy demands; unacknowledged
criticals escalate on a timer.

## Accessibility for clinical reality

WCAG AA contrast minimum (4.5:1), touch targets at least 44×44px for
gloved or hurried use, full keyboard navigation for rapid entry, screen
reader labels on every field, and no color-only meaning anywhere.
Dense data is fine; ambiguous data is not — align numbers, keep units
attached to values, and avoid truncating clinically meaningful text.

## Workflow for a new EMR feature

1. Map the clinical workflow with the people who do it; identify where
   errors historically occur.
2. Define data model with coded values and audit fields from the start.
3. Build the single-surface flow with patient context pinned.
4. Wire safety checks and acknowledgment/escalation paths.
5. Implement lock/addendum semantics before anyone can sign anything.
6. Test with realistic (synthetic) data, including failure modes: check
   service down, duplicate patient match, interrupted session.
7. Clinical review of wording, defaults, and alert behavior pre-release.

## Verification gate

- [ ] Patient identity + allergy banner visible on every clinical screen
- [ ] Orders cannot sign when safety checks fail to run
- [ ] Signed records are immutable; addenda link and display with originals
- [ ] Critical results require acknowledgment and escalate if ignored
- [ ] Every create/update/sign action writes an audit entry
- [ ] Keyboard-only completion of the core flow works; contrast AA or better

## Pitfalls

- Tab-fragmented encounters that hide allergies or current meds one click away.
- Template defaults that fabricate normal findings.
- `any`-typed clinical data and free-text dose/unit fields.
- Silent save failures — if it did not persist, the UI must say so in place.
- Optimistic UI on signing/orders: show confirmed state only after the
  server confirms.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
