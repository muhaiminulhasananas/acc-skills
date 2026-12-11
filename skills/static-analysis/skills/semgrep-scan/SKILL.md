---
name: semgrep-scan
description: "Use when the gate phase approved a Semgrep scan and semgrep is installed: run the fast pattern-based scan with --metrics=off, the approved rulesets only, and write SARIF plus a run record. Use after gate, before sarif-triage. If semgrep is missing, return not-installed immediately and run nothing."
---

# Semgrep Scan (Static Analysis, Phase 2)

Your job: run the fast pattern-based scan — or report honestly that it cannot run. You write SARIF and a run record; you do not triage findings (that is phase 4).

## What you receive

The gate report: target, tier, mode (`run-all` / `important-only`), approved rulesets, output directory, and the `run.json` path.

## Steps

### 1. Re-check availability — one line, no assumptions

```bash
command -v semgrep >/dev/null 2>&1 || { echo "semgrep: NOT-INSTALLED"; exit 3; }
semgrep --version
```

If the exit code is 3, update `run.json` (`status_per_tool.semgrep = "not-installed"`, add to `did_not_run`) and return `{"phase": "semgrep-scan", "status": "not-installed"}`. Do NOT install Semgrep, do NOT emulate its output, do NOT proceed to triage pretending a scan happened. If the user already approved installing it, that is a separate step outside this phase — this phase only runs an installed Semgrep.

### 2. Check Semgrep Pro (downgrade is reported, never silent)

```bash
if PRO_ERR=$(semgrep --pro --validate --metrics=off --config p/default 2>&1); then
  echo "Pro available"
else
  echo "OSS only"
  echo "  reason: $(printf '%s' "$PRO_ERR" | tail -n 3)"
fi
```

OSS mode cannot track data flow across files. Record `pro: true|false` in `run.json`. Never claim cross-file taint results from an OSS run.

### 3. Build the scan commands from the approved rulesets only

- Read the rulesets from `run.json` (`rulesets_approved`). Never add a ruleset that is not on that list.
- Language-scoped rulesets get `--include` for their extensions (from `references/rulesets.md`); cross-language rulesets (`p/security-audit`, `p/secrets`, third-party repos) run once over the whole target, unscoped — running them once per language repeats the identical command and leaves the merge to dedupe copies.
- Every command includes `--metrics=off` (telemetry is on by default; `--config auto` also phones home — never use it), `--sarif --output <file>`, and `--exclude "$OUTPUT_DIR"`. Never use `--autofix` — the scan is read-only.
- Mode flags: `important-only` adds `--severity WARNING --severity ERROR` (pre-filter; the JSON post-filter runs in phase 4). `run-all` adds no severity flag.
- Timeout: `MAX_SCAN_MINUTES = 20` per ruleset batch (`timeout 1200 semgrep ...`). A timeout is `failed: timeout`, not a partial result.

Example (one ruleset; repeat per approved ruleset, batching independent rulesets):

```bash
semgrep --metrics=off --config p/kotlin --include='*.kt' --include='*.java' \
  --sarif --output "$OUTPUT_DIR/raw/kotlin-p-kotlin.sarif" \
  --exclude "$OUTPUT_DIR" "$TARGET"
```

### 4. Run, record every exit code

- Run each command; record per-ruleset exit code in `$OUTPUT_DIR/scans.json`: `{"scans": [{"ruleset": "p/kotlin", "exit": 0, "sarif": "..."}], "failed": [...], "skipped": [...]}`.
- Semgrep exits non-zero when findings are found — exit code 1 with findings is a SUCCESS with findings, not a failure. Distinguish: exit 0 = clean, exit 1 = findings, exit ≥ 2 = error (record stderr's last 5 lines).
- A ruleset that fails does not block the others, and its SARIF (if any partial file exists) is EXCLUDED from the merge — a dead scan must not poison the merged result, and it must appear in the report under "did not run".
- Third-party rule repos (Trail of Bits, 0xdea, Decurity) are cloned once into `$OUTPUT_DIR/repos/` with `git clone --depth 1`, only for rulesets on the approved list, and deleted after the merge in step 5. A repo that will not clone goes in `skipped` with the git error.

### 5. Merge per-scan SARIF, clean up

```bash
python3 ~/.claude/skills/static-analysis/scripts/sarif_parse.py merge \
  "$OUTPUT_DIR/raw" "$OUTPUT_DIR/results/results.sarif"
```

The merge script drops results from scans listed under `failed` in `scans.json` and dedupes by (rule, full normalized path, line, message hash). Then delete `$OUTPUT_DIR/repos/`. Update `run.json`: `status_per_tool.semgrep = "ran"`, `sarif_paths`, finding counts (raw, before triage), `failed`/`skipped` lists.

## Return schema

```json
{
  "phase": "semgrep-scan",
  "status": "ran|not-installed|failed",
  "pro": true | false,
  "rulesets_run": ["p/kotlin"],
  "failed": [{"ruleset": "p/secrets", "exit": 2, "stderr_tail": "..."}],
  "skipped": [],
  "sarif": "<abs path>/results/results.sarif or null",
  "raw_finding_count": 0,
  "scans_json": "<abs path>/scans.json",
  "timeout_minutes": 20
}
```

## Rules that never bend

- `--metrics=off` on every `semgrep` command. No exceptions, including the Pro check.
- Only approved rulesets run. Adding one without approval breaks trust.
- Exit 1 with findings is success. Exit ≥ 2, or a timeout, is failure — report it, do not hand-run a subset and present it as the full scan.
- A failed or skipped ruleset is named in the report. A partial scan presented as complete is worse than no scan.
- Never write into the target. Every write stays inside the output directory.
