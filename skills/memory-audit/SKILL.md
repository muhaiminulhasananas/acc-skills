---
name: memory-audit
description: "Use when the user asks whether memory is correct, stale, or contradictory — 'is anything in your memory wrong', 'audit my memory', 'check what you remember about me' — or after a user correction, before a big task that depends on memory, or on a regular schedule. Finds contradictions, stale facts, unverified claims and missing coverage across MEMORY.md, the dated logs, and the people/group pages, verifies each claim against its live source, and proposes exact corrections. Use for a full audit, a single-topic audit (one person, one project, one date range), or the mid-task tripwire when a loaded memory contradicts what is observed. Do NOT use for recalling a fact (use claude-mem), for saving a new memory (use claude-mem capturing), or for forgetting something on request (use the forget skill)."
---

# Memory Audit (Muse)

Memory is written once and trusted forever — and it rots. Projects finish, emails change, deadlines pass, and the agent gets confidently wrong. This skill keeps memory healthy: it scans the whole memory system for contradictions, staleness, unverified claims and missing coverage, verifies each claim against its live source, and proposes exact corrections. It sits ON TOP of claude-mem: claude-mem is the memory system itself (recall, capture, reconcile, people, pruning); this skill governs auditing it.

The memory system (read before auditing — do not guess it):
- `~/MEMORY.md` — curated long-term memory: durable facts, preferences, commitments. Tight, not a diary. One home per fact; other files point to it.
- `~/memory/<date>.md` — daily logs, the timeline. Raw detail lives here; durable facts promoted to MEMORY.md.
- `~/memory/people/<name>.md` + `INDEX.md`, `~/memory/groups/<name>.md` + `INDEX.md` — one page per person/group, closest first.
- `~/memory/bank/` and `~/memory/index/` — runtime-managed; read-only, never audit-edited.
- Tools: `muse.memory_search` (find claims), `muse.memory_get` (read the cited lines), `muse.memory_explain` (where a claim came from, what replaced what).

## The loop

1. **Scan** — inventory every memory file, extract discrete checkable claims, collect cross-file conflicts.
2. **Verify** — verify each claim against its live source; every claim lands in exactly one verdict bucket.
3. **Correct** — draft exact-text corrections for what failed; apply only what is approved; record every correction in the dated log; never silently delete history.
4. **Report** — health score, coverage, ranked findings, top actions, audit log.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; verify waits for scan, correct waits for verify, report waits for correct. A subagent's "success" report is never evidence on its own — verify the cited file:line before applying anything.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scan | `skills/scan/SKILL.md` | Inventory all memory files, extract claims C1…Cn with file:line, find cross-file conflicts X1…Xn and missing coverage |
| 2. Verify | `skills/verify/SKILL.md` | Verify each claim against its live source; verdicts CONFIRMED / STALE / CONTRADICTED / UNVERIFIABLE |
| 3. Correct | `skills/correct/SKILL.md` | Exact old→new correction proposals, apply after approval, dated-log correction notes, never delete history silently |
| 4. Report | `skills/report/SKILL.md` | Health score 0–10, coverage, ranked findings, top actions, audit log at `~/memory/audit-<YYYY-MM-DD>.md` |

## When to run

- The user asks for it ("audit my memory", "is anything wrong in what you remember").
- After a user correction — the correction itself may have made an older claim stale.
- Before a big task that depends on memory (a submission, a form, a message about a person).
- On a schedule — monthly is the default cadence; the user asks for the schedule, this skill never sets one itself.
- Mid-task tripwire — during any normal task, if a loaded memory contradicts what is directly observed, emit one line and continue the task (see Rules).

## Rules that never bend

- **The audit never edits memory itself.** Scan, verify and correct return findings and exact-text proposals; the coordinator applies them with `muse.edit` after approval. An audit subagent that edits a memory file has broken the contract.
- **Nothing missing is ever counted as clean.** A file that failed to read is listed as NOT AUDITED. A claim with no source is UNVERIFIED, not confirmed. A check that could not run says so, with the reason.
- **Never silently delete history.** A superseded claim is corrected in place in MEMORY.md and its old value is recorded in the dated-log correction note. A deletion is proposed with exact lines, applied only with explicit approval, and recorded in the dated log.
- **Contradictions cite evidence.** A CONTRADICTED verdict names the file:line on both sides and the live source that decides it — never "this looks wrong".
- **Never guess.** UNVERIFIABLE means UNVERIFIABLE. No plausible-sounding replacement, ever.
- **Safety-load-bearing lines are rewrite-only.** Rules about secrets, passwords, boundaries and safety are never proposed as deletions.
- **Memory is personal.** An audit report stays with the user. Never volunteer private details from memory into a search query, a form field, a file, or a message to anyone else.
- **Never save secrets.** No passwords, tokens, PINs, OTPs or verification codes — in memory, in a report, or in a log. If a turn involved a secret, record only that the step happened, never the value.

## What this skill is not

- It does not replace claude-mem — recall, capturing and people pages are claude-mem's job; this skill audits what claude-mem keeps.
- It does not replace skill-improver — that audits skills; this audits memory.
- It does not replace the forget skill — an explicit "forget this" request goes to forget, not to an audit.
- It does not invent memory. Zero files found means saying so and stopping, not auditing nothing and calling it clean.
