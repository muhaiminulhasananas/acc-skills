---
name: static-analysis
description: "Use when the user asks to scan code for security vulnerabilities, run a SAST scan, check code with CodeQL or Semgrep, parse SARIF results, or audit an app (for example ExampleApp's blocker and PIN code) for security flaws. Runs real tool-backed scans with a tool-availability gate, parses SARIF output, ranks findings by severity with file and line evidence, and re-scans to verify fixes. Also covers the trail-of-bits-security-skills static-analysis job (CodeQL/Semgrep). Do NOT use for a single quick code question (answer directly) or for binary analysis."
---

# Static Analysis (Muse)

Run CodeQL and Semgrep and parse SARIF output — real tool-backed vulnerability scanning instead of guesswork. Built from Trail of Bits' `static-analysis` plugin (skills `codeql`, `semgrep`, `sarif-parsing`, based on the Trail of Bits Testing Handbook), rebuilt Muse-native. It also covers the ChatGPT trail-of-bits-security-skills static-analysis job (CodeQL/Semgrep scanning).

## The one rule that matters most

**Never claim a scan ran when it did not.** Verified 2026-11-16 in this VM: neither `codeql` nor `semgrep` is installed (`which codeql semgrep` returns nothing; `jq` 1.7, `python3` 3.12 and `git` are present; `uv` is absent). The gate phase re-checks availability on EVERY run — availability can change if the user installs a tool — and if a scanner is missing the skill says so plainly, offers the install path, and degrades to what CAN run (SARIF parsing of existing results, manual review checklist). A report must always name, per tool, one of: `ran`, `not-installed`, `failed` (with exit code and last lines of output), or `skipped-by-user`. A partial scan presented as a complete one is worse than no scan.

## When to use

- The user asks to scan a codebase for vulnerabilities, run a SAST scan, or audit code for security flaws.
- The user names CodeQL, Semgrep, SARIF, taint analysis, or data-flow analysis.
- The user hands over a `.sarif` file and asks what it found.
- A security review of the user's own code — for example ExampleApp's blocker, PIN, and partner-approval code (Kotlin/Java), or ShopExample's backend — before a release or a submission.

## When NOT to use

- A single quick code question ("is this line safe?") — answer directly, reading the code.
- Binary analysis — this skill scans source code only.
- A scan of code the user does not own or does not have permission to scan. Scope is the user's own projects only.
- Live prices, availability, or account state — this skill never establishes those.

## Effort tiers — scale to the request

| Tier | When | What runs |
|---|---|---|
| `parse-only` | User supplies a `.sarif` file, or no scanner is installed and the user wants the results read | Gate (tool check, still recorded) → SARIF triage only |
| `quick` | First pass over a codebase, or only one scanner is installed | Gate → the available scanner, `important-only` mode → triage |
| `full` | Pre-release audit, or the user asked for a thorough scan | Gate → Semgrep AND CodeQL (each that is installed), `run-all` mode → triage → fix-verification plan |

Never run a `full` tier on a quick question. Never present a `parse-only` run as a scan.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk (scan outputs, SARIF files, triage report) before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Gate | `skills/gate/SKILL.md` | Check tool availability fresh, detect languages, fix scope, pick tier and rulesets, present the plan, get explicit approval — HARD GATE, nothing scans before it |
| 2. Semgrep | `skills/semgrep-scan/SKILL.md` | Fast pattern-based scan (when Semgrep is installed); `--metrics=off` always; writes SARIF + a run record |
| 3. CodeQL | `skills/codeql-scan/SKILL.md` | Deep taint/data-flow scan (when CodeQL is installed); build database, check database quality, run explicit query suites, write SARIF |
| 4. Triage | `skills/sarif-triage/SKILL.md` | Parse all SARIF with `scripts/sarif_parse.py` (stdlib only), resolve severity from the rule when the result omits it, dedupe, rank error → warning → note with file+line evidence, report, and verify fixes by re-scan diff |

Phases 2 and 3 run in sequence (both write into the same output directory; running them in parallel risks interleaved writes and a confused merge). If a scanner is missing, its phase returns `not-installed` immediately — it does not install anything, retry, or fake output. If the user supplies a SARIF file, phases 2 and 3 are skipped and phase 4 runs on the supplied file.

## Run contract

- **Output directory:** one per run, resolved once in the gate phase. Default `~/workspace/static-analysis/<slug>_1`, incrementing `_2`, `_3` when taken; a user-specified directory is honoured. Every generated file goes inside it — never scattered in the working directory, never inside the scan target.
- **Run record:** `$OUTPUT_DIR/run.json` — written by the gate phase, updated by each phase: target, tier, mode, per-tool status (`ran` / `not-installed` / `failed` / `skipped-by-user`), tool versions, rulesets used, SARIF paths, finding counts, what did not run and why.
- **Budgets:** `MAX_SCAN_MINUTES = 20` per scanner (a scan that exceeds it is stopped and reported as `failed: timeout`, not left running); `MAX_REPORT_FINDINGS = 200` (top by severity, then rule, then file — the rest counted by rule in the report, never silently dropped); `MAX_TRIAGE_FILES = 50` SARIF files per run.
- **Read-only scan:** no `--autofix`, no edits to the target, no writes outside the output directory. Fixing code is a separate user-approved step after the report.
- **Approval:** the gate phase presents the exact plan (target, tools, rulesets, mode, output directory) and waits for an explicit yes before any scan runs. The original request ("scan this codebase") is NOT approval.
- **Privacy:** Semgrep sends telemetry by default — every `semgrep` command includes `--metrics=off`, no exceptions. Never paste secrets, tokens, or passwords into a scan command, a report, or chat. SARIF files can contain code snippets — treat them as the user's own code, never share them outside the run.

## Worked example

**Quick tier, ExampleApp.** the user: "scan ExampleApp for security flaws before I test the new build." Gate: target is the ExampleApp repo (Kotlin/Java), `codeql` not installed, `semgrep` not installed — both recorded in `run.json`. The plan presented honestly is: no live scan is possible in this VM right now; options are (a) install Semgrep (`pip install semgrep`, needs the user's approval), (b) parse an existing SARIF file if one exists, (c) run the manual review checklist (hardcoded secrets, exported components, insecure storage, WebView settings, PIN handling) as a stopgap, labelled as a checklist, not a scan. the user picks (a); Semgrep installs; phase 2 runs `important-only` over the Kotlin/Java sources with `p/kotlin`, `p/java`, `p/security-audit`, `p/secrets`; phase 4 parses the SARIF, resolves severity from the rules, and reports 3 errors (all with file+line) — including a hardcoded API key — plus counts by rule, and lists CodeQL as `not-installed` so the deep taint check is visibly still missing. A re-scan after the fix diffs the findings and confirms the key is gone.

## Rules that never bend

- A tool that is not on `PATH` is not run, not emulated, and not claimed. `command -v <tool>` is the check, run fresh each time.
- Zero findings needs investigation, not celebration: it can mean poor extraction, the wrong rulesets, or a scan that never ran. Say which quality checks passed.
- Severity lives on the result OR on its rule — CodeQL omits `result.level` and records it on the rule. Reading `result.level` alone scores a CodeQL error run as clean. Always resolve through `scripts/sarif_parse.py`.
- Dedup key is (rule, full normalized path, line, message hash) — basename-only dedup throws away real findings in different directories.
- Every report ends with: what ran, what did not run and why, tool versions, finding counts by severity, and what was not checked.
- No passwords/tokens in chat or in skill files, ever. No apps connected, no emails/messages sent, no purchases, no GitHub writes.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, brief = sub-skill file + full context.
- `muse.exec` — `command -v` availability checks; run `codeql` / `semgrep`; run `scripts/sarif_parse.py`.
- `muse.read` / `muse.write` — read the flagged source lines for evidence; write the report and `run.json`.
- GitHub connector — read-only, only when the target is one of the user's GitHub repos and the code is not already on disk; never used to install tools or write code.
- `browser.search` / `browser.open` — only to look up a rule's documentation (CWE/OWASP reference) for a finding, never as a substitute for running the scanner.
