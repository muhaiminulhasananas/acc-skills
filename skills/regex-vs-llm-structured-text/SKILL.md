---
name: regex-vs-llm-structured-text
description: "Parse structured text — invoices, receipts, forms, quizzes, tables, logs — with a regex-first hybrid pipeline: deterministic extraction for the regular majority, confidence scoring to flag doubtful items, and an LLM only for flagged edge cases. Use when choosing between regex and LLM extraction or cutting parsing cost while holding accuracy."
---

# Regex vs LLM for Structured Text

## Decide by regularity, not fashion
Ask three questions about the corpus:
1. Does the format have stable anchors (labels, delimiters, fixed columns)? → regex/parser territory.
2. How bad is a wrong field, and can errors be detected mechanically (checksums, totals, valid ranges)? Detectable errors make cheap extraction safe.
3. What is the volume × per-call cost, and the latency budget? LLM-per-document rarely survives real volume.
Pure LLM extraction fits low-volume, wildly variable documents. Pure regex fits rigid formats. Most real corpora are 90%+ regular with a messy tail — build the hybrid.

## Hybrid architecture
1. **Deterministic pass.** Regex/grammar extraction into a typed schema. Anchor on labels, not positions; tolerate whitespace/case variation; normalize numbers, dates, and units at extraction time.
2. **Confidence scoring.** Score each field/document from mechanical signals: anchor found vs inferred, format validity, cross-field consistency (line items sum to total, end date after start), coverage (expected fields present). No signal, no confidence — default low.
3. **Route by score.** High confidence → accept. Low → LLM with the document, the schema, and the deterministic attempt, asked to correct/complete specific fields, returning structured output validated against the schema. Still failing validation → human queue, never silent acceptance.
4. **Learn from the tail.** Log every LLM correction; recurring patterns become new regex rules, shrinking LLM traffic over time.

## Implementation notes
- Define the schema first (types, required fields, enums, ranges); both passes target it, and validation is shared code.
- Keep regexes readable: named groups, `re.VERBOSE`-style layout, one pattern per field with unit tests from real samples.
- Preserve provenance: store source span/offsets for each extracted value so errors are auditable and corrections are reviewable.
- LLM prompt includes only the needed excerpt where possible; request JSON matching the schema; validate and retry once with the validation error, then escalate.
- Never let the LLM invent missing values: instruct "null if absent," and treat nulls on required fields as low confidence.

## Measuring honestly
Build a labeled sample (even 100–200 documents) spanning the messy tail. Report per-field accuracy for regex-only, LLM-only, and hybrid, plus cost and latency per 1,000 documents. Tune the confidence threshold on this set; a threshold chosen by vibes either wastes money or leaks errors.

## Example routing
Invoice with printed labels and a total that matches line items → regex, accepted. Same invoice scanned crookedly, total mismatched → LLM re-reads the totals region; if its numbers now reconcile, accept with provenance marked `llm-corrected`; if not, human review with both attempts shown.

## Pitfalls
- Regexes fitted to the five samples you looked at; test against the tail.
- Confidence scores that are always high because signals are missing, not satisfied.
- Sending whole documents (and personal data) to an LLM when a redacted excerpt suffices — minimize and redact before any external call.
- No feedback loop, so the same edge case pays LLM prices forever.

## Verification gate
- Labeled-set accuracy per field meets the target for the hybrid, with the threshold and costs recorded.
- Every accepted value has provenance; every low-confidence item has a recorded disposition.
- Adversarial samples (missing fields, swapped columns, OCR noise) route to LLM/human, not to silent wrong answers.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
