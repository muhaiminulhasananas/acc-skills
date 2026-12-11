---
name: gate
description: "Use when a static-analysis run starts: check CodeQL/Semgrep availability fresh, detect languages, fix scope, pick tier and rulesets, write run.json, and present the plan for explicit approval before any scan runs. Use at the start of every static-analysis run, before semgrep-scan, codeql-scan, or sarif-triage."
---

# Gate (Static Analysis, Phase 1)

Your job: decide what CAN run, fix the scope, and get approval. You run no scan. You return a gate report the orchestrator uses to dispatch — or to stop honestly.

## What you receive

The user's request, the target path (or repo), any supplied `.sarif` file, and today's date.

## Steps

### 1. Check tool availability fresh — never assume

Run in one `muse.exec` block (each call is a fresh shell, so do it all here):

```bash
for t in codeql semgrep jq python3 git; do
  if command -v "$t" >/dev/null 2>&1; then echo "$t: $($t --version 2>&1 | head -1)"; else echo "$t: MISSING"; fi
done
```

Record the exact output. Ground truth as of 2026-11-16 in this VM: `codeql` MISSING, `semgrep` MISSING, `jq` 1.7 present, `python3` 3.12 present, `git` present, `uv` MISSING. Availability can change — if the user installed a tool since, the fresh check is what counts, not this note. A missing scanner is a fact for the report, not a failure to hide.

### 2. Resolve the target and the output directory

- Target must be an absolute path to a directory the user owns or has permission to scan, or one of the user's own repos on disk. Refuse a target outside the user's own code; say so plainly.
- If the user supplied a `.sarif` file, verify it exists and is valid JSON with a `runs` array (`python3 -c "import json; d=json.load(open('FILE')); assert 'runs' in d"`). A bad file stops the run here with the parse error quoted.
- Output directory: user-specified path if given, else `~/workspace/static-analysis/<slug>_1`, incrementing `_2`, `_3` while the path exists. `mkdir -p` it now. Never use the target itself as the output directory.

### 3. Detect languages (no scanner needed)

List source extensions under the target (skip `node_modules`, `.git`, `build`, `dist`, `vendor`):

```bash
find "$TARGET" -type f \( -name '*.py' -o -name '*.js' -o -name '*.ts' -o -name '*.kt' -o -name '*.java' -o -name '*.go' -o -name '*.rb' -o -name '*.c' -o -name '*.cpp' -o -name '*.cs' -o -name '*.swift' \) -not -path '*/node_modules/*' -not -path '*/.git/*' -not -path '*/build/*' | sed 's/.*\.//' | sort | uniq -c | sort -rn
```

Map extensions to scanner languages: `py` → Python, `js/ts` → JavaScript/TypeScript, `kt/java` → Java/Kotlin, `go` → Go, `rb` → Ruby, `c/cpp` → C/C++, `cs` → C#, `swift` → Swift. If no supported language is found, say so — the run becomes `parse-only` (if SARIF was supplied) or stops with "nothing scannable".

### 4. Pick the tier and the rulesets

- Tier by the main skill's table: `parse-only` (SARIF supplied, or no scanner installed and the user only wants results read), `quick` (default first pass, `important-only`), `full` (pre-release audit, `run-all`).
- Rulesets from `references/rulesets.md`, matched to the detected languages. Default set is always included; language rulesets only for languages actually detected. Never add a ruleset the user did not approve — the approved list is written to `run.json` and the scan phases read it from there.
- If a scanner is missing, the tier degrades: `full` → run what is installed and name the missing half in the report; `quick` with no scanner installed → stop and offer the install path (below) or `parse-only` / manual checklist. Never silently downgrade a `full` request to a partial scan — the report must say the tier was degraded and why.

### 5. Install path (offer, never run unapproved)

If a scanner is missing, include the install path in the plan — do NOT install it yourself:

- Semgrep: `pip install semgrep` (then verify with `semgrep --version`). Needs the user's approval; it downloads and installs software.
- CodeQL: download the CodeQL bundle from GitHub releases (`github.com/github/codeql-action/releases`, asset `codeql-bundle-*.tar.gz`), extract it, add it to `PATH`. Large download; needs the user's approval.
- Alternative with no install: GitHub code scanning on the repo (CodeQL via GitHub Actions) — only if the repo is on GitHub and the user asks for it; it needs a GitHub write (workflow), so it is a separate approved step, never done silently.

### 6. Write run.json, present the plan, wait — HARD GATE

Write `$OUTPUT_DIR/run.json`:

```json
{
  "target": "<absolute path>",
  "tier": "quick|full|parse-only",
  "mode": "run-all|important-only",
  "output_dir": "<absolute path>",
  "date": "YYYY-MM-DD",
  "tools": {"codeql": "ran|not-installed|...", "semgrep": "...", "jq": "1.7", "python3": "3.12.3"},
  "languages": ["kotlin", "java"],
  "rulesets_approved": ["p/kotlin", "..."],
  "sarif_supplied": "<path or null>",
  "status_per_tool": {},
  "did_not_run": []
}
```

Then present the plan to the user (target, tier, mode, tools with their real status, rulesets, output directory, what will NOT run and why) and wait for an explicit yes. The original request is NOT approval. If the user says no, or picks a different option (install first, parse-only, stop), record the choice in `run.json` and return — do not scan.

## Return schema

```json
{
  "phase": "gate",
  "approved": true | false,
  "tier": "quick|full|parse-only",
  "mode": "run-all|important-only",
  "target": "<abs path>",
  "output_dir": "<abs path>",
  "tools": {"codeql": "7.x|MISSING", "semgrep": "1.x|MISSING", "jq": "1.7", "python3": "3.12.3"},
  "languages": ["kotlin"],
  "rulesets_approved": ["..."],
  "sarif_supplied": "<path or null>",
  "did_not_run": ["codeql: not-installed"],
  "run_json": "<abs path>/run.json",
  "user_choice": "proceed|install-first|parse-only|stop"
}
```

## Rules that never bend

- `command -v` is the availability check. A tool's install docs, a past run, or memory never substitute for it.
- A missing tool is reported as `not-installed` with the install path offered — never papered over, never retried endlessly, never installed without approval.
- No scan runs before explicit approval of the exact plan. No exceptions.
- Scope is the user's own code only. Never scan a third party's code without the user's explicit statement that they have permission.
