# Modes, Results Cache, and Script Contracts (skill-stocktake reference)

## Scope

The stocktake audits skills and commands against a quality checklist
plus holistic judgment. Paths are relative to the invocation
directory:

| Path | What it holds |
|---|---|
| `~/.claude/skills/` | Global skills (all projects) |
| `{cwd}/.claude/skills/` | Project-level skills, if the directory exists |

At the start of inventory, explicitly list which paths were found
and scanned — "global only because no project directory" is a fact
the reader needs, not a detail to infer. To include project skills,
run from that project's root; with no `.claude/skills/` there, only
global skills and commands are evaluated.

Directories named `.trash` are excluded from both modes: archived
skills are not live inventory. If an older `results.json` contains
`.trash` entries, start a new Full Stocktake (cache initialization
below) before resuming Quick Scan — an ordinary merge-save does not
remove archived records, so they would otherwise haunt every diff.

## Modes

| Mode | Trigger | Typical duration |
|---|---|---|
| Quick Scan | `results.json` exists (default) | 5–10 min |
| Full Stocktake | `results.json` absent, or explicit `full` | 20–30 min |

Results cache: `~/.claude/skills/skill-stocktake/results.json`.
Shell implementations require Bash, Node.js, and `jq` on `PATH`;
the bundled Python inventory (`scripts/inventory.py`, own
implementation) covers scanning/diffing without them. Evaluation is
blind: the same checklist applies regardless of origin (bundled,
self-authored, auto-extracted), with no verdict branching by origin.
Archive/delete operations always require explicit user confirmation.

## Quick Scan flow

Re-evaluate only what changed since the last run:

1. Read `results.json`.
2. Run the diff (`quick-diff`): compare each live skill's mtime
   against its saved evaluation. Project dir auto-detected from
   `$PWD/.claude/skills`; pass explicitly only if needed.
3. Empty diff (`[]`) → report "No changes since last run." and stop.
4. Re-evaluate only changed files with the full criteria.
5. Carry forward unchanged skills from previous results.
6. Output only the diff.
7. Merge-save results (never `--replace` here).

Diff subtleties that matter: compare against the mtime of the
version actually evaluated for that skill, not the global completion
time — edits made during a long evaluation would otherwise look
"already evaluated". Older caches without per-skill mtimes fall
back to the completion-time comparison. A missing or malformed
`evaluated_at` must fail fast, not produce unpredictable ISO-string
comparisons against `"null"`. Paths are untrusted input: enumerate
NUL-delimited and sort bytewise so a filename containing a newline
cannot desync record boundaries, zero-pad record files so ordering
survives past nine records, and surface `find` errors (broken
symlinks, unreadable dirs) instead of silently under-counting.
Display paths home-relative (`~/...`) as cache keys.

## Full Stocktake flow

### Phase 1 — Inventory

Enumerate skill files, extract frontmatter (`name`, `description`),
collect UTC mtimes, and initialize or resume the cache — in one
invocation, so the inventory the agent sees and the cache state
cannot diverge:

- If the cache says `batch_progress.status == "in_progress"`, this
  is a **resume**: keep a saved evaluation only when its path is
  still live *and* its saved, non-null mtime matches the fresh
  inventory. Changed skills and entries without an mtime require
  re-evaluation. Normalize old name-keyed entries using their saved
  `path`. Refresh progress counts; remove archived/deleted entries.
- Otherwise start fresh: empty `skills`, `mode: "full"`,
  `batch_progress {total, evaluated: 0, status: "in_progress"}`,
  written with `--replace` (complete snapshot). Never use the empty
  initialization payload for a resume — it would erase finished
  batches.
- Later chunks, completion updates, and Quick Scans omit `--replace`
  so they merge instead of losing earlier results.

Present the scan summary and inventory table:

```text
Scanning:
  ✓ ~/.claude/skills/       (17 files)
  ✗ {cwd}/.claude/skills/  (not found — global skills only)
```

| Skill | 7d use | 30d use | Description |
|---|---|---|---|

Usage counts come from the optional `~/.claude/observations.jsonl`
(overridable via `SKILL_STOCKTAKE_OBSERVATIONS`), which the host
does not create by default. Counting rule: `Read` observations of
the skill path within the window. When the file is absent,
`use_7d`/`use_30d` are JSON `null` and display as **unmeasured**;
numeric `0` means the file exists with no matching reads. Missing
usage data is never evidence for retiring a skill — unmeasured and
unused are different claims, and conflating them deletes exactly
the rarely-needed-but-critical skills.

Frontmatter extraction limits to know: single-line `name:` /
`description:` values, quoted or unquoted; multi-line YAML blocks
(`|`, `>`) and nested keys are not parsed, so a skill using them
shows an empty description in inventory — fix the frontmatter or
read the file, do not judge the skill by the blank cell. Date
arithmetic must work on both macOS (`date -v-7d`) and GNU
(`date -d "7 days ago"`) or the usage windows silently break on one
platform. Test-only overrides (`SKILL_STOCKTAKE_GLOBAL_DIR`,
`SKILL_STOCKTAKE_PROJECT_DIR`) exist for test harnesses; do not set
them in production runs. A project-dir argument that exists but
does not look like a `.claude/skills` path earns a warning
(defense-in-depth against scanning the wrong tree).

### Phase 2 — Quality evaluation

Evaluate in batches of ~20 skills per subagent invocation to keep
context manageable. Give the evaluator the actual inventory JSON
(values copied into the prompt — shell variables do not carry into
agent calls), the full inventory for overlap checks, and the
explicit paths in the current batch. Never send literal placeholders
where inventory or checklist content belongs.

Each result entry is keyed by inventory **path** (same keys across
batches, so merging cannot overwrite a different skill with the same
name) and carries `path`, scanned `mtime`, `verdict`, and a
self-contained `reason`. After each chunk, merge-save with
`mode: "full"` and cumulative `batch_progress` (total = inventory
size, evaluated = distinct evaluated paths including saved batches)
in the same invocation as the assignment. After all batches, persist
completion — verifying evaluated count equals total, erroring
otherwise — before presenting the summary.

Resume detection: `in_progress` on startup → reconcile against
fresh inventory (Phase 1), evaluate only absent paths, and if none
remain, persist completion immediately.

Checklist per skill:

- Content overlap with other skills checked.
- Overlap with MEMORY.md / CLAUDE.md checked.
- Freshness of technical references verified (web search when tool
  names, CLI flags, or APIs are present — do not judge currency from
  memory).
- Usage frequency considered when measured; missing observations
  marked unmeasured, never treated as zero.

Verdicts:

| Verdict | Meaning |
|---|---|
| Keep | Useful and current |
| Improve | Worth keeping; specific improvements needed |
| Update | Referenced technology outdated (verified, with sources) |
| Retire | Low quality, stale, or cost-asymmetric |
| Merge into [X] | Substantial overlap; name the target |

Judgment is holistic, not a numeric rubric. Guiding dimensions:
**actionability** (examples/commands/steps you can act on
immediately), **scope fit** (name, trigger, content aligned; neither
too broad nor too narrow), **uniqueness** (value not replaceable by
MEMORY.md/CLAUDE.md/another skill), **currency** (references work in
the current environment).

### Reason quality (the part that makes results usable later)

The `reason` must be self-contained and decision-enabling. Never
"unchanged" alone — always restate the core evidence.

- **Retire**: state (1) the specific defect, (2) what covers the
  need instead. Bad: "Superseded." Good: "`disable-model-invocation:
  true` already set; superseded by continuous-learning-v2, which
  covers the same patterns plus confidence scoring. No unique
  content remains."
- **Merge**: name the target and what to integrate. Bad: "Overlaps
  with X." Good: "42-line thin content; Step 4 of chatlog-to-article
  already covers this workflow. Integrate the 'article angle' tip as
  a note there."
- **Improve**: the specific change — section, action, target size.
  Bad: "Too long." Good: "276 lines; 'Framework Comparison'
  (L80–140) duplicates ai-era-architecture-principles; delete to
  reach ~150 lines."
- **Keep after mtime-only change**: restate the original rationale.
  Bad: "Unchanged." Good: "mtime updated, content unchanged. Unique
  Python reference imported by rules/python/; no overlap found."

### Phase 3 — Summary table

| Skill | 7d use | Verdict | Reason |
|---|---|---|---|

Unmeasured usage shows as "unmeasured", not 0.

### Phase 4 — Consolidation (human decides)

1. **Retire/Merge**: detailed justification per file before
   confirming — the specific problem, what alternative covers it
   (for Merge: target file and content to integrate), and impact of
   removal (dependent skills, MEMORY.md references, workflows).
2. **Improve**: specific suggestions with rationale ("trim 430→200
   lines because sections X/Y duplicate python-patterns"); the user
   decides whether to act.
3. **Update**: present updated content with sources checked.
4. Check MEMORY.md line count; propose compression if over 100 lines.

Nothing is archived, deleted, or merged on the stocktake's own
authority. The output is a decision package, not an action.

## Results file schema

`evaluated_at` is the actual UTC completion time
(`date -u +%Y-%m-%dT%H:%M:%SZ`), never a date-only approximation
like `T00:00:00Z` — Quick Scan comparisons depend on it.

```json
{
  "evaluated_at": "2026-03-04T09:15:00Z",
  "mode": "full",
  "batch_progress": { "total": 80, "evaluated": 80, "status": "completed" },
  "skills": {
    "~/.claude/skills/example-skill/SKILL.md": {
      "path": "~/.claude/skills/example-skill/SKILL.md",
      "verdict": "Keep",
      "reason": "Actionable steps no other skill covers; references current",
      "mtime": "2026-02-01T08:30:00Z"
    }
  }
}
```

## Save semantics

Merge-save (default): stdin `{skills, mode?, batch_progress?}` is
validated as JSON before the results file is touched; new entries
override old per path; `mode`/`batch_progress` update only when
present; `evaluated_at` is stamped by the saver, not trusted from
input. If no results file exists yet, merge-save bootstraps one.
`--replace` requires exactly one JSON object with a `skills` object
(not empty input, not a JSON stream) and writes the complete
snapshot. Writes go through a collision-safe temp file in the same
directory plus rename, so concurrent runs cannot race on a
predictable `.tmp` name and readers never see a torn file. Argument
errors (missing path, extra args, unknown flag) exit non-zero with
usage, before any write.

## Verification gate

- Scanned roots and exclusions (`.trash`) stated; counts reconcile
  with the inventory.
- Every verdict has a self-contained reason meeting the quality bar.
- Unmeasured usage never presented as zero or used as retire evidence.
- Cache state consistent: batch_progress matches evaluated entries;
  resume preserves only mtime-matching evaluations.
- No file modified, archived, or deleted without explicit confirmation.
