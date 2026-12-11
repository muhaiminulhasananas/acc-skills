---
name: n8n-validation-false-positive-triage
description: Phase 4 of n8n-validation-expert — separate real warnings from known false positives and blind spots, apply the should-I-fix-this decision framework, and log accepted advisories. Use when errors are fixed and warnings remain to be judged. Do NOT use to fix errors or to approve activation — other phases own those.
---

# False-Positive Triage (n8n Validation Expert, Phase 4)

Not every warning is a defect. Judge each one against evidence, not against habit.

## Inputs

- Warnings from phase 2, context (dev vs production, side effects) from phase 1.
- `references/false-positives.md` — the known false-positive table, the blind-spot list, and the decision framework.

## Steps

1. **Check every warning against the known false-positive table first.** Match on the exact message text, not on a paraphrase. The documented cases (n8n-mcp 2.85.0, verified against a live n8n instance, reported upstream) are: the "Incorrect error output configuration … appear to be error handlers but are in main[0]" error on a fan-out where a target is Respond to Webhook, Send Email, or has error/fail/catch/exception in its name; the "Possible missing $ prefix" warning on `json`/`items` inside a string literal; `validate_node` reporting "Code cannot be empty" on a `language: "pythonNative"` Code node; and the Python "Return value must be a list of dicts" warning for a single-dict return in all-items mode. A match counts as a false positive only when the table's conditions hold — for the error-output case, only after inspecting `connections` and confirming the named node sits on the success path by design. When it matches, keep the wiring, say plainly which upstream issue is being ignored and why, and never run an auto-fix that would rewire the success path.
2. **Treat security and deprecation warnings as always real.** They surface under every profile. A hardcoded credential, an injection risk, or a deprecated node is never a false positive and never acceptable to ignore.
3. **Apply the decision framework to every remaining warning, in order:**
   - Is it a security warning? Yes → fix it.
   - Is this a production workflow? No → probably acceptable if documented.
   - Does it handle critical data? Yes → fix it.
   - Is there a known workaround? Yes → acceptable if documented. No → fix it.
   - Record the answer at each step for every warning; a warning with no recorded reasoning is unjudged, not accepted.
4. **Weigh the common advisories by context.** Missing error handling: acceptable in dev and for non-critical notifications, fix for production handling important data. No retry logic: acceptable for idempotent operations and APIs with their own retry, fix for flaky external services. Rate-limit notes: acceptable for internal or low-volume APIs, fix for public high-volume APIs. Unbounded queries: acceptable for small known datasets and dev, fix for production queries on large tables.
5. **Name the blind spots.** Validation passing is not proof the workflow is correct. Flag these explicitly when they apply: any JavaScript error inside `{{ }}` resolves to `null` while the execution stays green; `$jmespath` syntax or quoting mistakes inside expressions are not checked; native-Python mistakes (legacy `_input`/`_json`, dot access, blocked imports, classes) are not checked. For each blind spot that applies, require a real test execution with inspected output values in phase 5 — do not clear it on validation alone.
6. **Log accepted advisories.** For each warning the user accepts, record node, warning text, reason, reviewer, and date in `~/workspace/n8n-validation/<slug>/accepted-advisories.md`, using the documentation template in `references/false-positives.md`. An accepted advisory carries forward to a later run only if the workflow JSON is unchanged.

## Return contract

Return to the coordinator:

- `false_positives:` list, each with warning text, matched table entry, evidence (what was inspected), and the upstream issue reference.
- `real_warnings:` list, each with node, warning, framework outcome (fix / accept), and the reasoning at each framework step.
- `blind_spots:` list of blind spots that apply, each marked "requires test-run inspection".
- `accepted_advisories:` list written to the log file, with node, reason, reviewer, and date.
- `unjudged:` warnings with no recorded reasoning — must be zero before phase 5 starts.
