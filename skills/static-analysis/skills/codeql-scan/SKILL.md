---
name: codeql-scan
description: "Use when the gate phase approved a CodeQL scan and codeql is installed: build the database, check database quality, run explicit query suites, and write SARIF. Use after gate (and semgrep-scan when both run), before sarif-triage. If codeql is missing, return not-installed immediately and run nothing."
---

# CodeQL Scan (Static Analysis, Phase 3)

Your job: run the deep taint/data-flow scan — or report honestly that it cannot run. Database quality is the whole job: a database that builds is not automatically good.

## What you receive

The gate report: target, tier, mode (`run-all` / `important-only`), approved rulesets (query packs), output directory, and the `run.json` path.

## Steps

### 1. Re-check availability — one line, no assumptions

```bash
command -v codeql >/dev/null 2>&1 || { echo "codeql: NOT-INSTALLED"; exit 3; }
codeql --version
command -v jq >/dev/null 2>&1 || { echo "jq: NOT-INSTALLED"; exit 3; }
```

Exit 3 → update `run.json` (`status_per_tool.codeql = "not-installed"`, add to `did_not_run`) and return `{"phase": "codeql-scan", "status": "not-installed"}`. Do NOT install CodeQL, do NOT emulate its output. `jq` is required because `codeql resolve database --format=json` is parsed with it; without `jq` the language comes back empty and the run continues against the wrong language.

### 2. Detect the language and build method

Supported: Python, JavaScript/TypeScript, Go, Java/Kotlin, C/C++, C#, Ruby, Swift. Use the gate phase's detected languages; if several are present, build one database per language (one database = one language).

Build-method ladder, in order — stop at the first method that succeeds AND passes the quality gate in step 3:

1. `codeql database create --language=<lang> --source-root="$TARGET"` (autobuild — try first for compiled languages).
2. Custom build command (the project's own build: `./gradlew assembleDebug` for an Android/Kotlin app such as ExampleApp, `make`, `npm run build`). The build command must be the project's real build; a wrong command extracts nothing while reporting success.
3. Multi-step build (configure, then build).
4. `--build-mode=none` — absolute last resort for compiled languages, and only after the other rungs failed. It produces severely incomplete analysis: the report must say the database was built with `build-mode=none` and the results are incomplete.

For interpreted languages (Python, JavaScript/TypeScript) there is no build step; create the database directly. All database, log, and diagnostic files go under `$OUTPUT_DIR/codeql.db-<lang>/` and `$OUTPUT_DIR/build-<lang>.log`.

### 3. Quality gate — a database that builds is not automatically good

After every build, before any analysis:

```bash
# File count: extracted files must be close to the source files that exist
find "$TARGET" -type f -name '*.kt' -o -name '*.java' | wc -l   # expected count, per language
codeql database resolve --format=json "$DB"  # check it resolves, language matches
grep -c -i 'error' "$OUTPUT_DIR/build-<lang>.log" || true
```

Pass bar: the database resolves, its language matches the target, the extracted file count is within 10% of the source files present, and no extractor error covers a directory the user cares about. If the gate fails, walk down the build ladder (step 2) and re-check. If no method passes, report `failed: built-below-threshold` with the numbers — do NOT run analysis on a bad database and present the findings as a real scan. Zero findings from a bad database and zero findings from clean code look identical; the gate is what tells them apart.

### 4. Run analysis with an explicit query suite — never pass pack names directly

Each pack's `defaultSuiteFile` applies hidden filters that can silently produce zero results. Generate an explicit `.qls` suite file first, then run it:

```bash
# run-all: security-and-quality + security-experimental (security-and-quality alone
# excludes every experimental/ query path; the delta is 1-52 queries per language)
# important-only: high-precision queries only
codeql database analyze "$DB" "$OUTPUT_DIR/raw/run-all.qls" \
  --format=sarif-latest --output="$OUTPUT_DIR/raw/codeql-<lang>.sarif" \
  --threads=0
```

Query packs to consider (only those the gate phase approved): `codeql/<lang>-queries` (`security-extended` baseline), Trail of Bits packs, Community packs. `security-extended` alone is the baseline, not the ceiling — check whether Trail of Bits / Community packs exist for the language and include them when approved. Timeout: `MAX_SCAN_MINUTES = 20` per language (`timeout 1200`); a timeout is `failed: timeout`.

### 5. Data extensions (project-specific APIs)

If the target wraps database calls, request parsing, or shell execution in its own APIs (Django, Spring, Express, or the user's own wrappers), CodeQL's shipped models do not cover them and those flows are invisible to the scan. When the gate phase flagged project-specific APIs, note it in the report as a coverage gap and, only with the user's approval, create data-extension models for the project's sources and sinks and re-run. Skipping this silently means missing vulnerabilities — saying "not modelled" is the honest alternative.

### 6. Record

Update `run.json`: `status_per_tool.codeql = "ran"`, database paths, build method used, quality-gate numbers (extracted vs expected files), suite file used, SARIF path, raw finding count. Merge the per-language SARIF files into `$OUTPUT_DIR/results/codeql.sarif` with `scripts/sarif_parse.py merge`.

## Return schema

```json
{
  "phase": "codeql-scan",
  "status": "ran|not-installed|failed",
  "databases": [{"language": "java", "path": "...", "build_method": "gradle", "extracted_files": 120, "expected_files": 124, "quality_gate": "passed"}],
  "suite": "run-all.qls|important-only.qls",
  "sarif": "<abs path>/results/codeql.sarif or null",
  "raw_finding_count": 0,
  "data_extensions": "modelled|not-modelled-gap-noted",
  "timeout_minutes": 20
}
```

## Rationalizations to reject

- "security-extended is enough" — it is the baseline; check Trail of Bits / Community packs.
- "The database built, so it's good" — run the quality gate and quote the numbers.
- "build-mode=none is fine for compiled languages" — last resort only, and labelled incomplete.
- "No findings means the code is secure" — only after the quality gate passed; say so in the report.
- "I'll pass the pack names directly" — hidden suite filters can zero the results; always use an explicit `.qls`.
- "Data extensions aren't needed for standard frameworks" — custom wrappers are invisible without them.

## Rules that never bend

- Never run analysis on a database that failed the quality gate.
- Never pass pack names to `codeql database analyze`; always an explicit `.qls` suite.
- Never write into the target. Every write stays inside the output directory.
- A missing CodeQL is `not-installed`, never a faked scan.
