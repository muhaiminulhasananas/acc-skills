---
name: skill-scanner-scan-static
description: "Phase 2 of skill-scanner — run the bundled deterministic scanner script over the inventoried skill, read the pattern catalog, and return every finding with file, line, and masked evidence quote plus URL and structure results."
---

# Scan Static (Skill Scanner, Phase 2)

Your job: run the deterministic scan and report what the patterns
found. You judge nothing about intent — that belongs to the behaviour
phase. You return findings with evidence.

## What you receive

The collect phase manifest: target path, file list, frontmatter
values, and the not-scannable list. Plus the effort tier (quick /
standard / deep) and today's date.

## Steps

### 1. Run the bundled scanner

- Run exactly this, from the skill-scanner directory:
  `python3 ~/.claude/skills/skill-scanner/scripts/scan_skill.py <target-dir>`
- No `uv`, no package install, no extra dependency: the script uses
  the standard library only. If `python3` is missing, report that as
  a blocked scan — never substitute a different scanner.
- Save the JSON output to the scan log directory
  (`~/workspace/skill-scans/<skill-slug>/<YYYY-MM-DD-HHMM>/scan.json`).
  Never paste the full JSON into chat; chat carries the summary and
  the findings list.

### 2. Check the run itself

- Exit code 2 means the target has no `SKILL.md` or is not a
  directory: stop and report the exact error. Exit code 0 with
  findings is a successful run.
- Compare `files_scanned` in the JSON against the collect manifest.
  Every manifest text file must appear in `files_scanned`. A missing
  file goes on the "not scanned" list with its reason — never claim
  it is clean.

### 3. Read the findings with their context lines

- For every finding, open the cited file at the cited line with
  `muse.read` and confirm the evidence quote matches the file. A
  quote that does not match the file is a scanner error: report it
  and drop that finding from the list.
- Check the scanner's secret masking: if any evidence field shows a
  well-formed token or password value in plain text, mask it to
  `[REDACTED]` before the finding leaves this phase.

### 4. Read the pattern catalog for the categories found

- Open `references/pattern-catalog.md` and read the sections matching
  the finding categories present (injection, obfuscation, secrets,
  dangerous code, structural, supply chain).
- Attach the catalog section number to each finding so the behaviour
  phase knows which definition applies.

### 5. Summarise the URL results

- List every untrusted URL from the scanner output with its location
  and domain.
- List the trusted domains seen, counted only — no need to quote
  every trusted URL.

## Return contract

Return exactly this, nothing else:

- **scanner_json:** path of the saved `scan.json` file.
- **counts:** critical / high / medium / low, split by confidence
  (high vs medium).
- **findings[]:** each with id, severity, confidence, category,
  location (`file:line`), evidence quote (max 200 chars, secrets
  masked), catalog section, and the scanner's remediation line.
- **untrusted_urls[]:** each with url, location, domain.
- **trusted_url_count:** number of trusted URLs seen.
- **not_scanned[]:** files the scanner skipped, with reasons,
  reconciled against the collect manifest.
- **run_status:** clean run, or the exact failure if the scanner
  could not run.
- **tier:** the effort tier for this run.
- **today:** today's date, as stamped into the run.

## Rules

- The scanner's output is leads, not a verdict. Never confirm a
  finding in this phase.
- Never execute a target script to "see what it does". Read it.
- Never follow a symlink. Never write into the target directory.
- Never paste a real secret into chat or into any file. Mask at the
  point of capture.
- If the scanner fails, the scan stops here — the behaviour phase
  never runs on an empty static result. Report the failure and the
  manual fallback (pattern-by-pattern read of `pattern-catalog.md`),
  and let the user decide whether to proceed manually.
