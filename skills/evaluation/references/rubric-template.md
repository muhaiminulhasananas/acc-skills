# Rubric Template

Copy this file into a run directory as `rubric.json` (see `rubric-sample.json` for the JSON shape) and re-weight it for the task before scoring. Weights must sum to 1.0.

## Default dimensions

| Dimension | Weight | What it measures | Raise it when |
|---|---|---|---|
| factual_accuracy | 0.30 | Claims in the output match ground truth | Knowledge tasks, ShopExample briefings, exam packs → 0.40 |
| completeness | 0.25 | The output covers all requested aspects | Research tasks, reports → 0.35 |
| citation_accuracy | 0.15 | Citations match the sources claimed | Trust-sensitive contexts, sourced reports |
| source_quality | 0.10 | Primary authoritative sources used | Authoritative outputs |
| tool_efficiency | 0.20 | Right tools used a reasonable number of times | Cost-sensitive systems → 0.30 |

## Level descriptions (same for every dimension unless the rubric says otherwise)

| Level | Score | Meaning | Observable signs (examples) |
|---|---|---|---|
| excellent | 1.0 | All checks pass, no errors | Every required claim present and correct; every citation resolves |
| good | 0.8 | Minor errors that do not affect main conclusions | One minor gap or one wrong minor detail |
| acceptable | 0.6 | Major points correct, minor inaccuracies present | Key points covered; 2–3 minor errors |
| poor | 0.3 | Significant errors in key points | A key claim wrong; a requested section missing |
| failed | 0.0 | Fundamental errors that invalidate the output | The answer contradicts the golden answer; required output absent |

## Thresholds

- `pass_overall`: 0.70 general use, 0.90 high-stakes (SME grant submission, HSC exam packs).
- `per_dimension_minima`: 0.60 general, 0.80 high-stakes. A run fails when any dimension falls below its minimum, even when the overall score passes.

## the user presets

**ShopExample briefing (weekly):** factual_accuracy 0.40, completeness 0.25, citation_accuracy 0.15, source_quality 0.10, tool_efficiency 0.10. Pass 0.70, factual_accuracy minimum 0.85 — a wrong competitor fact is worse than a dull sentence.

**HSC Chemistry pack (Bengali):** factual_accuracy 0.40, completeness 0.30, citation_accuracy 0.05, source_quality 0.05, tool_efficiency 0.20. Pass 0.90 (high-stakes). Add a language check to `must_not_contain`: Roman Bengali in an exam pack fails the case.

**Skill audit (10/10):** factual_accuracy 0.20, completeness 0.30, citation_accuracy 0.20, source_quality 0.10, tool_efficiency 0.20. The audit score itself is the output under test; evidence quotes are the ground truth.

## Anti-patterns this template prevents

- One aggregate number hiding failure → per-dimension minima.
- A dimension scored on vibes → every level needs observable signs (see `run-contract.md`).
- Length rewarded → completeness level descriptions state that padding counts against completeness.
- Default scores → there are none. A dimension with no evidence is UNMEASURED.
