---
name: config-gc
description: Garbage-collect an AI coding tool's configuration directory — scan skills, memory, hooks, permissions, MCP servers, scheduled jobs, project history, and caches for stale, orphaned, duplicated, or low-value items, then clean up with per-item human confirmation and an undo path. Use when config feels bloated, skills overlap, startup is noisy, or a periodic review is due.
---

# Config GC

Append-only configuration leaks: skills, hooks, permissions, and memory only ever get added, then rot silently. Like a runtime collector, this finds unreferenced and redundant objects — with one difference: **a human confirms every collection. Nothing is deleted autonomously.**

## Principles

1. **Periodic beats purge.** Small reviews (~monthly, and after installing large packs) over heroic cleanouts.
2. **Per-channel signals.** Each accumulation type goes stale differently; one rule for all produces false positives.
3. **Soft-delete first.** Disable-rename or move to a dated trash folder; hard delete only on explicit request. Every action has an undo.
4. **One item, one decision.** No "delete all 15?" bulk approval — that's where the seasonal-but-needed skill dies.
5. **Log everything** in a permanent GC log: what, why, how to undo. "Why did I disable that hook?" always comes up later.
6. **Stay in bounds.** Only the tool's config directory (and project-level config). Never wander into source trees. Not for chat history or uninstalling the tool.

## Scan channels

| Channel | Staleness / redundancy signals |
|---|---|
| Skills | Overlapping triggers, broken/empty definitions, domains the user no longer works in, never invoked |
| Memory | Duplicate topics, contradictions with newer entries, expired dates, orphans missing from the index, fragments that should merge |
| Hooks | Scripts on disk referenced by no config; superseded versions |
| Permissions | Duplicates; specific grants shadowed by a wildcard; one-off experiment grants |
| MCP servers | Failing to connect, functional duplicates, long unused |
| Scheduled jobs | Fired one-shots long past; targets that no longer exist |
| Project history | Superseded handoff snapshots |
| Caches/logs | Large and old (sort by size and age) |

Age alone is a signal, not a verdict — quarterly/tax-season tooling looks dead eleven months a year. That's exactly why confirmation is per item.

## Workflow

1. **Scan** all channels (or the subset named). Collect path, channel, flagging signal, size, last-modified. Read-only at this stage; don't print secrets found in config — report their presence, not their values.
2. **Rank** by confidence: broken/orphaned/duplicated = high; merely old = low. Present a numbered table, capped around 20 candidates per run.
3. **Confirm one by one** with evidence shown: keep / soft-delete / skip. The user can stop anytime; remaining candidates wait for the next run.
4. **Soft-delete confirmed items**: `.disabled` rename for skills/hooks; dated trash move for files. For permission entries inside JSON: back up the settings file, log each removed entry verbatim, then edit with a JSON tool (never sed on JSON).
5. **Log** the run: timestamp, items actioned, undo instructions.
6. **Report**: space reclaimed, channels healthy, anything needing a decision later, suggested next review.

## Example scans (adapt paths to the tool)

```bash
# Orphaned hook scripts: on disk, referenced by no settings file
for f in ~/.claude/hooks/*; do
  grep -rq "$(basename "$f")" ~/.claude/settings*.json 2>/dev/null || echo "ORPHAN: $f"
done

# Duplicate permission grants, and specific grants shadowed by a wildcard
jq -r '.permissions.allow[]' ~/.claude/settings.local.json | sort | uniq -d

# Largest stale cache files (portable: du instead of GNU find -printf)
find ~/.claude/file-history ~/.claude/shell-snapshots -type f -mtime +30   -exec du -k {} + 2>/dev/null | sort -rn | head -20
```

Soft-delete with a log line whose date can't disagree with the folder:

```bash
gc_date=$(date +%Y-%m-%d)
mkdir -p ~/.claude/_gc_trash/$gc_date
mv ~/.claude/skills/dead-skill ~/.claude/_gc_trash/$gc_date/
echo "$(date -Iseconds) moved skills/dead-skill -> _gc_trash/$gc_date/ (undo: mv back)" >> ~/.claude/gc_log.md
```

## Judgement calls

- Overlapping skills: disable the one with the weaker trigger description — it's probably the one never firing.
- Contradicting memory files: read both, keep the newer truth merged — never truncate the longer one and call it cleanup.
- Permission cleanup is the highest value per minute: redundant grants make security review harder and hide the grants that matter.
- After a big install, run GC immediately — overlap with the pre-existing setup is freshest then.

## Verification gate

- [ ] Every deletion individually confirmed and soft-deleted with undo
- [ ] Settings JSON backed up before edits; removed entries logged verbatim
- [ ] Tool still starts cleanly after cleanup (smoke check)
- [ ] GC log updated; report states what was *kept* as well as removed

## Pitfalls

Bulk approval; hard-deleting first pass; treating old as dead; cleaning memory by truncation; touching paths outside config; exposing secret values found during the scan.
