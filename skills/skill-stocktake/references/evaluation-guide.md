# Evaluation Guide (skill-stocktake reference)

## Inventory mechanics
- Roots: global skills dir plus project skills dir when present; state both
  in the report header with file counts, including "not found" for absent
  project roots. Run from the project root to include project skills.
- Exclude trash/archive directories from both modes. If an old results file
  contains archived entries, start a fresh full stocktake; merge-mode saves
  do not purge archived records.
- Inventory fields per skill: path (the key — same-named skills in two roots
  must not collide), name, description, line count, UTC mtime.
- Usage counts (7d/30d) only when an observations source exists. Absent
  source = `null` = display "unmeasured". A numeric 0 means measured and
  unused in the window. Never treat unmeasured as zero; never retire on it.

## Modes and resume semantics
- Quick scan: results file exists; diff mtimes, re-evaluate changed only,
  carry forward the rest, output the diff. Empty diff = "no changes", stop.
- Full stocktake: no results file or explicitly requested; evaluate all in
  batches of ~20, saving after each batch with progress
  (total/evaluated/status) so interruption resumes.
- Resume: reconcile saved evaluations against fresh inventory; keep a saved
  verdict only when the path still exists and its mtime matches exactly.
  Changed or mtime-less entries are re-evaluated. Completion is persisted
  only when evaluated count equals inventory total.
- Results schema:
```json
{
  "evaluated_at": "2026-02-21T10:00:00Z",
  "mode": "full",
  "batch_progress": {"total": 80, "evaluated": 80, "status": "completed"},
  "skills": {
    "/path/to/skill/SKILL.md": {
      "path": "/path/to/skill/SKILL.md",
      "verdict": "Keep",
      "reason": "Self-contained, decision-enabling reason",
      "mtime": "2026-01-15T08:30:00Z"
    }
  }
}
```
`evaluated_at` is the real UTC completion time (`date -u +%Y-%m-%dT%H:%M:%SZ`),
never a date-only approximation.

## Evaluation checklist per skill
- [ ] Overlap with other skills checked against full inventory
- [ ] Overlap with instruction/memory files checked (duplicated rules rot)
- [ ] Technical references verified current (tool names, CLI flags, APIs,
      prices) — web-check suspicious ones, note what was checked
- [ ] Usage considered when measured; unmeasured marked as such
- [ ] Trigger description matches body; name matches folder
- [ ] Bundled scripts read; anything unsafe flagged regardless of verdict

## Verdict reason quality (examples)
- Retire, bad: "Superseded." Good: "Auto-extraction disabled in frontmatter;
  the newer skill covers all the same patterns plus confidence scoring; no
  unique content remains; referenced by nothing."
- Merge, bad: "Overlaps with X." Good: "42-line thin skill; step 4 of the
  target already covers this workflow; move the one unique tip there."
- Improve, bad: "Too long." Good: "276 lines; the framework-comparison
  section (lines 80–140) duplicates another skill; delete to reach ~150."
- Keep after mtime-only change: restate original rationale; "unchanged"
  alone is not a reason.
- Update: name the outdated reference and the verified current replacement.

## Batching discipline
Each evaluation batch receives the full inventory (for overlap checks) plus
the explicit list of paths to evaluate, with values copied into the prompt —
shell variables do not carry into subagent calls. Results return keyed by
path with path, mtime, verdict, reason. Merge batches into the results file
incrementally; a final completion write happens only at full coverage.

## Consolidation presentation
Per retire/merge candidate: defect found, what covers the need instead,
impact of removal (dependent skills, instruction-file references, workflows).
Per improve candidate: exact change and rationale, user decides. Per update:
replacement content with sources checked. Also check instruction/memory
file length; propose compression when it exceeds ~100 lines. Archive/delete
only on explicit confirmation, reversibly.

## Blindness rule
Same checklist regardless of origin (bundled, community, self-authored,
auto-extracted). Origin-based verdict branching hides exactly the rot a
stocktake exists to find.
