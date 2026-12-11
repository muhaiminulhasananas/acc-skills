---
name: analyze
description: "Use after a run finishes (or on ffuf JSON the user hands over): triage results against the baseline, rank findings by severity, and write a plain-language report with follow-up fuzz suggestions. Never claims a finding that is not in the JSON."
---

# Analyze (ffuf, Phase 4)

Your job: turn `results.json` into a triaged report the user can act on. You
send no requests. You read the JSON, compare every row to the baseline,
rank what matters, and write the report to the run folder.

## What you receive

The Phase 3 return (results file, status, stop condition, notes), the
Phase 1 baseline (404 status/size, homepage status/size), and the goal in
the user's words. Or, if the user handed over ffuf JSON directly with no run: the
JSON file path and whatever baseline he can give — if there is no baseline,
say so and treat every verdict as provisional.

## Steps

### 1. Load and count

- Run `python3 ~/.claude/skills/ffuf-claude-skill/scripts/ffuf_helper.py analyze <run-folder>/results.json`
  for the first pass: status distribution,
  size stats, keyword hits, timing outliers.
- Read `results.json` yourself for the top rows — never report the helper's
  summary without spot-checking at least the top 10 rows against the file.
- Record: total rows, status-code distribution, size range (min/median/max),
  and whether the run was complete or partial (a partial run's "no findings"
  means "not fully checked", not "clean").

### 2. Triage against the baseline — every row earns its verdict

| Verdict | Rule |
|---|---|
| **Interesting** | Status, size, or timing differs clearly from the baseline (e.g. 200 on a hidden path, 403 at a different size from the baseline 403, a response 2x slower than the median). |
| **Worth a look** | Keyword hit (`admin`, `api`, `backup`, `config`, `.git`, `.env`, `staging`, `test`) with a non-baseline response — needs a manual check, not a conclusion. |
| **Noise** | Matches the baseline 404/403 size and status — the expected "not found" answer. Do not list these as findings. |
| **Needs follow-up** | An interesting row on a directory (fuzz inside it), or a parameter name that returned differently (fuzz its values). Name the exact next command. |

Rules for the triage:

- A 403 is **not** a vulnerability and not a finding on its own — it is a
  finding only if its size/timing differs from the baseline 403.
- A 404 at baseline size is noise, even if the path looks exciting.
- A `.env`, `.git`, backup, or config path that returns 200 is **Critical**
  — say so immediately and tell the user to remove/restrict it before anything
  else. Do not fetch its contents yourself.
- Never fetch the body of a sensitive-looking hit (no `.env` contents, no
  backup download, no admin page scrape). Report the URL + status + size
  and let the user decide.
- Timing outliers (2x median duration) are "possible slow handling", not
  proof of injection — label them as a lead, never as a confirmed flaw.

### 3. Rank and write the report

Severity tiers:

- **Critical:** exposed secrets/config/backup returning 200 (`.env`,
  `.git/HEAD`, `.sql`, `.bak` with real content size). Act now.
- **High:** admin / debug / staging endpoints returning 200 or an unusual
  403 — reachable surface the user did not know about.
- **Medium:** API endpoints, parameter names, or directories that exist
  but need auth — confirm whether they should be reachable at all.
- **Low / info:** interesting names that return baseline responses — noted,
  no action.
- **Noise:** baseline-matching rows — counted, not listed.

Write `<run-folder>/report.md`: answer first (what was found in one
paragraph), findings table (URL, status, size, why it differs from
baseline, severity), follow-up fuzz suggestions with exact commands,
coverage (wordlist, mode, complete/partial, what was not checked), and
run stats. Keep it plain — the user reads the verdict first, the table second.

### 4. Suggest follow-ups, don't run them

Name up to 3 follow-up runs with exact commands (e.g. recurse into a found
directory, fuzz parameters on a found endpoint, re-run with extensions).
Do not run them — the orchestrator starts a new Phase 1–4 pass for each,
so the scope gate is re-checked.

## Return contract

Return exactly this, nothing else:

- **verdict:** one paragraph — what was found, or "nothing interesting".
- **critical_count / high_count / medium_count / low_count / noise_count:**
  numbers, adding up to the total rows.
- **findings[]:** each with `url`, `status`, `size`, `why_interesting`
  (baseline comparison), `severity`, `next_step`.
- **follow_ups[]:** up to 3, each with the exact command and why.
- **report_file:** path to `report.md`.
- **coverage:** wordlist + mode + complete/partial + what was not checked.
- **not_checked:** anything the run could not cover (partial run, blocked
  range, auth gaps).

## Rules

- Never claim a finding that is not a row in `results.json`. Quote the
  status and size from the file, not from memory.
- Never present noise as findings. If everything matches the baseline, the
  verdict is "nothing interesting" — that is a good result, say so.
- Never fetch sensitive content, never paste a live secret, never exploit
  a finding. Discovery ends at the report.
- If there was no baseline, every severity is provisional — say so at the
  top of the report.
