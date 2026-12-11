---
name: validate-data-verify
description: "Use in a validate-data run after intake, to execute check 1 (source) and check 2 (arithmetic): trace every inventoried number to the source actually read, and recompute every headline number independently in Python. You judge no methodology and no bias. You return a PASS/FAIL verdict per number with the evidence that decided it."
---

# Verify (Validate Data, Phase 2)

Your job: prove or disprove the numbers. Two checks, both mechanical: the source check (does each number trace to a source you actually read?) and the arithmetic re-check (does each number recompute from its raw inputs?). You judge no methodology and no bias — that is the challenge phase.

## What you receive

The intake inventory at `~/workspace/validation/<slug>/intake.md`: every checkable number, its claimed value, its inputs, and its cited source. Read it in full before touching anything else.

## Steps

### 1. Source check — one verdict per number

For each inventory row:

- Open the cited source and read the exact passage, cell, or query result the number comes from. Use `muse.read` for workspace files and the Google Drive/Docs/Sheets connectors for connected documents. Use `browser.open` for a cited public page, copying the URL verbatim from the inventory.
- Record: the source name, the location inside it (sheet and cell, doc section, page line), and the as-of date of the source.
- **PASS** when the number is found in the source at the stated location, with the same value.
- **FAIL** when any of these holds: the source cannot be read; the number is not in the source; the value in the source differs; the source is cited but its location is missing and you cannot find the number in it.
- A number whose source is "the user said so" passes only when the user is the legitimate source (their own scores, their own counts) — record "source: user" explicitly, never as a document.
- Cross-check public figures against the live page when the claim depends on a current fact (a rate, a market figure, a competitor claim). Record the date you checked it.

### 2. Arithmetic re-check — recompute, never trust

- Write one Python script at `~/workspace/validation/<slug>/recompute.py` that recomputes every derived number from its raw inputs: totals, subtotals, percentages, rates, margins, averages, growth rates.
- Run it with `muse.exec` (`python3 ~/workspace/validation/<slug>/recompute.py`) and save the output to `~/workspace/validation/<slug>/recompute-output.txt`.
- Rules for the script:
  - Recompute from the **raw inputs**, not from the analysis's intermediate numbers. If the analysis only gives intermediates, record that the recompute is limited to intermediates and say so.
  - Check subtotals sum to totals; percentages sum to 100% where they must; rates use the stated denominator and the denominator is non-zero; YoY/MoM comparisons use the correct base periods.
  - Compare each recomputed value to the claimed value with an explicit tolerance: exact match for counts and currency to the paisa/taka; 0.1 percentage points for percentages unless the analysis states a rounding rule — then use that rule.
  - Flag any value that is an exact round number, exactly 0%, or exactly 100% — these suggest a filter or default-value problem, not a real result.
- **PASS** when the recomputed value matches the claimed value within tolerance.
- **FAIL** when it does not match, when the inputs needed for the recompute are missing, or when a denominator is zero or unstated.

### 3. Write the per-number verdict table

Persist `~/workspace/validation/<slug>/verify.md`:

| # | Item | Claimed | Recomputed | Source verdict | Arithmetic verdict | Evidence |
|---|---|---|---|---|---|---|
| 1 | [item] | Tk 71 | Tk 71 | PASS | PASS | [source, location, as-of date] |
| 2 | [item] | Tk 49 | Tk 49 | PASS | PASS | [source, location, as-of date] |

One row per inventory item. The evidence column names the source and location for the source check, and the recomputed value for the arithmetic check. A FAIL row states the exact mismatch (claimed X, found Y) — never the single word "wrong" with no numbers.

## Return contract

Return to the orchestrator:

- `source_check:` PASS count, FAIL count, and the FAIL items with claimed vs found values.
- `arithmetic_check:` PASS count, FAIL count, and the FAIL items with claimed vs recomputed values.
- `uncheckable:` items that could not be checked at all (source unreadable, inputs missing) — these count as FAIL, with the reason.
- `recompute_file:` the script path and its output path.
- `verify_file:` the path of `verify.md`.

## Rules

- Never claim a number was verified unless the source was actually read and the recompute actually ran. A check with no evidence is FAIL ("not checked"), never PASS.
- Never do arithmetic in your head. If it is not in the script output, it did not happen.
- Never fix a number you find wrong. Record the mismatch; the verdict phase decides what happens.
- If the analysis's own numbers and the source disagree, report both values. Do not pick the one that looks right.
