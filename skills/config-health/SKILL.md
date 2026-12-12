---
name: config-health
description: Audit an agent harness configuration for broken hook wiring, missing referenced rule files, and stale guards, warning early instead of failing silently. Use at session start, after installing or editing hooks/rules, or when automation mysteriously stops firing.
---

# Config Health

Agent setups rot quietly: a hook points at a script that was moved, a rule file is renamed, a guard never triggers again. Nothing errors — the protection just isn't there. This skill finds that drift while it is still cheap to fix, and reports it as warnings, never as a hard block on unrelated work.

## When to run it

- First session after installing a plugin, skill pack, or hook set.
- After editing settings, moving scripts, or renaming rule files.
- When a hook "used to fire" and no longer does.
- Periodically (weekly is plenty) on a setup that accumulates rules.

Skip it mid-task for a one-line question; it is a startup/maintenance check, not a per-edit toll. Running a full audit before every file edit costs more attention than it saves — reserve that for genuinely high-risk operations, and only if the user opted in.

## The audit

Work through three layers, in order. Report findings grouped by layer, worst first.

### 1. Hook wiring

For every hook command in the active settings files:

1. Split the command the way a shell would. Quoted segments stay intact — `python3 "/opt/my tools/guard.py"` is one path with a space, not two broken ones. Separators (`;`, `|`, `&&`) inside quotes are literal characters.
2. Expand the placeholders you actually know: home (`~`, `$HOME`), project directory, and plugin root variables. A placeholder you cannot resolve means "unknown", not "missing" — skip it rather than crying wolf.
3. Resolve relative paths against every plausible base (project root, home config dir, plugin root). Only flag a path missing from *all* of them.
4. Recurse into shell wrappers: `bash -c "python3 x.py"` contains a real command line worth checking. Do **not** recurse into interpreter code bodies (`node -e`, `python -c`) — strings inside source code are not file references, and guessing produces false alarms.
5. Confirm each referenced script exists and is executable (or invoked via an interpreter that exists).

### 2. Referenced documents

Collect every file the main instruction file points at (rules, imported markdown, skill directories). Each target must exist. A dangling reference means the agent silently runs without guidance the user believes is active — flag it with the referencing line.

Also check the reverse: rule files on disk that nothing references. They may be intentional spares, so list them as "orphaned, confirm intent" rather than errors.

### 3. Staleness

If the harness keeps a log of guard/rule firings, look at recent sessions (five or more before judging — small samples lie). A guard that never fires across many substantial sessions is either obsolete, misconfigured, or guarding against something that no longer happens. Recommend one of: fix its trigger, merge it into a sibling, or delete it. Never auto-delete; the user may know why it exists.

No firing log? Say so, and judge staleness only from obvious signals (references to removed tools, duplicated rules, contradictory instructions).

## Severity and reporting

| Level | Meaning | Example |
|---|---|---|
| Broken | Configured protection is not running | Hook script missing |
| Drift | Works, but not as the user thinks | Rule file orphaned; duplicate rules disagree |
| Stale | Probably dead weight | Guard silent for 10+ sessions |

Each finding gets: what was checked, what was found, the exact path/setting, and the smallest fix. End with a one-line verdict: healthy, warnings only, or broken items needing action.

Example finding:

> **Broken — hook wiring.** `PostToolUse` hook runs `scripts/lint-on-save.sh`, missing from project root, home config, and plugin root. Either restore the script or remove the hook entry; until then, lint-on-save is not happening.

## Verification gate

Before declaring a setup healthy:

- [ ] Every hook command was parsed, not eyeballed — including quoted and wrapped commands.
- [ ] Unresolvable placeholders were listed as "could not verify", not silently passed.
- [ ] Every referenced rule/doc path was checked on disk.
- [ ] Staleness claims cite a session count, not a vibe.
- [ ] Nothing was modified without the user's go-ahead; this skill diagnoses first.

## Pitfalls

- **False positives from naive splitting.** Splitting on spaces breaks Windows paths and quoted arguments, and one noisy report teaches the user to ignore all future ones. Precision beats coverage.
- **Treating unknown as missing.** Environment-specific variables you cannot expand are a verification gap to disclose, not a defect.
- **Blocking work.** A stale rule should never stop the user's actual task. Warn once, clearly, and move on.
- **Auditing only one settings file.** User-level, project-level, and local overrides layer; a hook broken in any layer that is active counts.
- **Fixing by deletion.** Removing a broken hook makes the report green and the setup weaker. Prefer restoring intent; deletion needs explicit approval.

## Deep reference

Read [`references/deep-patterns.md`](references/deep-patterns.md) for the full detail: decision tables, worked examples, edge cases, pitfalls, and verification steps beyond this summary.
