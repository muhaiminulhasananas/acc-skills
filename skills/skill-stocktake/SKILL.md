---
name: skill-stocktake
description: Audit an installed skill library for quality, overlap, staleness, and dead weight, with a quick scan of changed skills or a full stocktake ending in keep, improve, update, merge, or retire verdicts. Use when the library has grown unwieldy, triggers collide, or before a cleanup or publishing pass.
---

# Skill Stocktake

Skill libraries rot quietly: duplicates accumulate, descriptions stop
matching triggers, referenced tools change, and nobody deletes anything.
A stocktake turns that drift into a short list of decisions — each with
evidence a human can act on without re-reading the whole library.

## Scope and modes

Inventory the skill roots that actually load: the global skills directory and
any project-level one, excluding trash/archive folders (archived skills are
not live inventory). State at the start which roots were found and scanned;
a report that silently covered half the library is worse than none.

- **Quick scan:** re-evaluate only skills changed since the last stocktake
  (compare modification times against the saved results file). Minutes, not
  half an hour; the right cadence after editing a few skills.
- **Full stocktake:** evaluate everything, in batches of roughly 20 skills
  per evaluation pass to keep judgments consistent, saving progress after
  each batch so an interrupted run resumes instead of restarting.

The bundled `scripts/inventory.py` emits the inventory as JSON (path, name,
description, line count, modification time) and, given a previous results
file, lists what changed. It reads only; it never modifies skills.

```bash
python3 scripts/inventory.py ~/.claude/skills ./.claude/skills > inventory.json
python3 scripts/inventory.py ~/.claude/skills --changed-since results.json
```

## Evaluation

Judge each skill holistically — a numeric rubric creates false precision —
along four dimensions:

- **Actionability:** could an agent execute this without inventing steps?
  Concrete commands, examples, and a verification gate beat principles.
- **Scope fit:** name, trigger description, and body agree; not so broad it
  fires on everything, not so narrow it never fires.
- **Uniqueness:** value not already covered by another skill, the project's
  instruction file, or general model knowledge. Overlap is checked against
  the whole inventory, not just neighbors.
- **Currency:** referenced tools, flags, APIs, and prices still exist.
  Verify suspicious references rather than assuming; note what you checked.

Usage data, when it exists, informs but never decides: a rarely used
emergency skill may be priceless, and *missing* usage data means "unmeasured",
never "unused". Do not retire on absent telemetry.

## Verdicts

| Verdict | Meaning |
| --- | --- |
| Keep | Useful, current, uniquely scoped |
| Improve | Worth keeping; name the specific edit (section, action, target size) |
| Update | Referenced technology moved; name what to verify or replace |
| Merge into X | Substantial overlap; name the target and what content moves |
| Retire | Stale, broken, or fully covered elsewhere; name the replacement |

Every reason must be self-contained and decision-enabling. "Superseded" is
not a reason; "the newer continuous-learning skill covers all three patterns
here plus confidence scoring, and nothing unique remains" is. For Improve,
point at lines/sections ("the 60-line framework comparison duplicates
another skill; cutting it lands near 150 lines"), not adjectives.

## Consolidation — human decides

Present retire/merge candidates with: the defect found, what covers the need
instead, and the blast radius (skills, instruction files, or workflows that
reference it). **Deletion and archiving always require explicit user
confirmation**, one batch at a time, and should be reversible (archive
folder or git) until the user is sure. Apply Improve/Update edits only on
approval; a stocktake is an audit, not a license to rewrite the library.

Save results (verdict, reason, path, modification time, evaluation timestamp
in UTC) so the next quick scan can diff against them. Key entries by full
path — two roots can contain same-named skills, and name-keyed storage would
silently overwrite one with the other.

## Example output

```text
Scanning: ~/.claude/skills (84 skills), ./.claude/skills (6 skills)
Keep 61 · Improve 14 · Update 5 · Merge 6 · Retire 4

Retire candidates (need your confirmation):
- old-deploy-notes — references a retired CLI; deploy-checklist covers the
  same flow with current commands. Referenced by: nothing.
Merge candidates:
- pdf-extract + pdf-tools → pdf-tools; move the table-extraction section.
```

## Pitfalls

- Evaluating skills in isolation and missing the overlap that is the point.
- Retiring on missing usage data, or keeping everything to avoid decisions.
- Reasons so terse the user must re-read the skill to act — the audit failed.
- Editing or deleting during the audit without approval.
- Losing progress on a long run: save after each batch, resume by path+mtime.

## Verification gate

- [ ] Scanned roots stated; archive/trash excluded; counts reconcile
- [ ] Every skill has a verdict with a self-contained reason
- [ ] Overlap checked across the full inventory, not per-batch
- [ ] Currency claims verified for flagged references
- [ ] No file changed or deleted without explicit confirmation
- [ ] Results saved by path with timestamps for the next quick scan

## Reference

Detailed material: `references/evaluation-guide.md` — read it when implementing or reviewing in depth.

## Deep-dive references

- `references/modes-cache-and-scripts.md`
- `scripts/save_results.py`
