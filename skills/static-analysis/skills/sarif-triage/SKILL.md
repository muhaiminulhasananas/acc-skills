---
name: sarif-triage
description: "Use when SARIF output exists (from a scan in this run or a file the user supplied): parse it with scripts/sarif_parse.py, resolve severity from the rule when the result omits it, dedupe, rank findings with file and line evidence, write the report, and verify fixes by re-scan diff. Use after semgrep-scan/codeql-scan, or directly after gate for parse-only runs."
---

# SARIF Triage (Static Analysis, Phase 4)

Your job: turn SARIF into a ranked, evidenced report — and prove whether a fix worked. You run no scanner. You write the report the user acts on.

## What you receive

The gate + scan reports: SARIF paths (merged results, or the user-supplied file), `run.json`, output directory, tier and mode.

## Steps

### 1. Parse with the script — never hand-roll severity

```bash
python3 ~/.claude/skills/static-analysis/scripts/sarif_parse.py summarize \
  "$OUTPUT_DIR/results/results.sarif" "$OUTPUT_DIR/results/codeql.sarif" \
  --out "$OUTPUT_DIR/report.json"
```

`scripts/sarif_parse.py` uses only the Python standard library (no `uv`, no `pysarif`, no `sarif-tools` — none of those are installed in this VM). It implements the one rule that matters:

**Severity resolution (SARIF 2.1.0 §3.27.10), in order:** (1) `kind` other than `"fail"` → `"none"`; (2) `result.level` when present; (3) the matched rule's `defaultConfiguration.level`, joining `ruleIndex` into `runs[].tool.driver.rules[]`, or matching `ruleId` against `rules[].id` when `ruleIndex` is absent; (4) `"warning"`, the SARIF default.

CodeQL omits `level` on every result and records severity on the rule — reading `result.level` alone scores a CodeQL error run as clean. `pysarif` has the same trap (it fills a missing level with `"warning"`). The script's resolver is the only severity source for the report.

The script also normalizes paths (strip `file://`, percent-decode, resolve against the target, normalize separators) and dedupes on (rule, full normalized path, line, message hash). Basename-only dedup is forbidden: the same rule at the same line in `auth/login.py` and `admin/login.py` is two findings.

### 2. Rank — severity first, evidence always attached

Sort: `error` → `warning` → `note` → `none`; within a level, by rule, then file, then line. `MAX_REPORT_FINDINGS = 200` in the full report body — the rest are counted by rule in a "beyond the cap" table, never silently dropped. Every finding in the report carries: severity, rule ID, message, `file:line` (relative to the target), and the exact source lines read from the file (read them with `muse.read` — a finding whose lines you have not seen is marked `evidence-not-read`, never quoted as confirmed).

### 3. Apply the ExampleApp focus checklist (when the target is ExampleApp)

Kotlin/Java Android checks to weight `error` findings first and to call out explicitly when a category has zero findings (zero is a claim about coverage, not safety):

- Hardcoded secrets / API keys / tokens (also `p/secrets` rules) — PINs and partner emails must never be hardcoded.
- Insecure storage: PIN or partner data in `SharedPreferences` without encryption, cleartext files, logs that print the PIN or tokens.
- Exported components: activities/services/receivers with `exported=true` that accept intents controlling blocking or the PIN.
- WebView settings: JavaScript enabled with `addJavascriptInterface`, cleartext traffic, mixed content.
- Crypto misuse: hardcoded IV/key, ECB mode, `SecureRandom` replaced by `Random`.
- Accessibility / Device Admin: code paths that silently disable blocking without partner approval.

For ShopExample (backend/API) targets instead: auth checks, SQL/noSQL injection sinks, SSRF in URL fetching, secrets in config, and mass-assignment on order/user objects.

### 4. Write the report

`$OUTPUT_DIR/REPORT.md`, in the user's language (Bengali for the user when the work is study/exam-adjacent; the scan report itself is in plain English with Bengali summary when the user asks — default: English findings, one-paragraph Bengali summary at the top for the user). Sections, in order:

1. **Verdict first** — counts by severity (error/warning/note), per tool.
2. **What ran, what did not run and why** — copied from `run.json`: per-tool status, versions, rulesets, `failed`/`skipped` with reasons. A `not-installed` tool is listed here, visibly.
3. **Findings** — ranked, each with severity, rule, message, `file:line`, and the source lines.
4. **Beyond the cap** — counts by rule for findings past `MAX_REPORT_FINDINGS`.
5. **Coverage gaps** — unmodelled project APIs, `build-mode=none` builds, OSS-only Semgrep (no cross-file taint), languages with no ruleset, directories excluded.
6. **What was not checked** — anything out of scope (binary analysis, runtime testing, dependencies — a SARIF scan does not audit dependencies unless a dependency ruleset ran).
7. **Next steps** — fixes ordered by severity, each naming the file+line; then the fix-verification step below.

Update `run.json` with the final counts and the report path.

### 5. Fix verification — prove the fix, do not assert it

When the user says a finding is fixed (or asks to verify):

1. Re-run the SAME scan (same tool, same rulesets, same mode) over the same target — or, if he supplies a new SARIF file, parse that instead. Never compare a `run-all` SARIF against an `important-only` SARIF and call the difference a fix.
2. Diff by fingerprint: `python3 scripts/sarif_parse.py diff baseline.sarif current.sarif` — outputs `fixed` (in baseline, not in current), `still-open`, `new`.
3. Report the three lists with file+line. A finding is `fixed` only when the diff says so; a code change the user describes is `claimed-fixed, unverified` until the re-scan confirms it.
4. If the re-scan cannot run (tool still missing), say so — do not mark anything fixed.

## Return schema

```json
{
  "phase": "sarif-triage",
  "status": "done",
  "counts": {"error": 0, "warning": 0, "note": 0, "none": 0},
  "counts_by_tool": {"semgrep": {"error": 0}, "codeql": {"error": 0}},
  "counts_by_rule": {"rule-id": 0},
  "report": "<abs path>/REPORT.md",
  "report_json": "<abs path>/report.json",
  "did_not_run": ["codeql: not-installed"],
  "coverage_gaps": ["..."],
  "not_checked": ["..."],
  "verification": {"fixed": [], "still_open": [], "new": []} 
}
```

(`verification` is present only on a fix-verification run.)

## Rules that never bend

- Severity comes from the script's resolver, never from reading `result.level` alone.
- Dedup key includes the full normalized path. Never basename-only.
- A finding without source lines read is `evidence-not-read`, never confirmed.
- A fix is proven by a re-scan diff, never by a description of the change.
- Zero findings is reported with the quality checks that passed — never as "the code is secure" on its own.
- SARIF files can contain code snippets: treat them as the user's own code, never share them outside the run.
