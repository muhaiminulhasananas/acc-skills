# Budget Templates (Context Optimization)

Ready-to-use budget shapes. Copy the one that fits, adjust the caps to the task, and record why any cap differs from the default. All token numbers are estimates — show the basis every time.

## How to estimate

- Files: `wc -c <file>`, then divide: English ≈ 4 characters per token, Bengali script ≈ 2–3 characters per token.
- Conversation: ~150 tokens per short turn, ~500 per long one, or count characters the same way.
- Tool output: actual character count when already produced; estimate from the command when not yet run.
- Never claim an exact count. Every number carries "≈" and its basis.

## Template A — Document audit (e.g. ShopExample plan vs SME grant form)

| Category | Cap | Notes |
|---|---|---|
| Task + instructions | 10% | Goal, audit checklist, submission date |
| Retrieved documents | 35% | Only the sections that differ; the rest stays referenced |
| Message history | 15% | Decisions and constraints only |
| Tool outputs | 30% | Comparison tables, verification reads |
| Reserved buffer | 10% | For a re-read of a disputed page |

Triggers: 60% warn, 70% mask spent reads, 80% hand finished sections to context-compression.

## Template B — Multi-agent sweep (e.g. 52-skill real-work test)

| Category | Cap | Notes |
|---|---|---|
| Task + instructions | 10% | Goal, per-skill return contract |
| Retrieved documents | 15% | Per-skill briefs carry their own material, not the coordinator |
| Message history | 10% | Coordinator keeps decisions only |
| Tool outputs | 55% | Structured sub-agent returns, merged — never raw working context |
| Reserved buffer | 10% | For a missing partition re-run |

Gate: partition when estimated context exceeds 60% of the window or subtasks number 3+. Coordinator merges structured returns only.

## Template C — Study / exam pack (HSC Chemistry, Bengali delivery)

| Category | Cap | Notes |
|---|---|---|
| Task + instructions | 10% | Chapter, exam date (30 Nov 2026), target 90%+ |
| Retrieved documents | 40% | Chapter material in Bengali — budget for Bengali's higher token cost |
| Message history | 20% | What the student already covered (Day 1–6 packs) |
| Tool outputs | 20% | Practice questions, worked solutions |
| Reserved buffer | 10% | For a follow-up explanation |

Note: Bengali delivery is non-negotiable for exam work. The budget absorbs the higher token cost; the language never changes to save tokens.

## Template D — Debugging session (e.g. ExampleApp Android app)

| Category | Cap | Notes |
|---|---|---|
| Task + instructions | 10% | Bug, reproduction steps, app version |
| Retrieved documents | 25% | Only the files the error names |
| Message history | 15% | What was already tried, and what failed |
| Tool outputs | 40% | Error logs, stack traces — masking suspended for error outputs while debugging is active |
| Reserved buffer | 10% | For the fix verification run |

Rule: while an error is active (last 3 turns), no masking of error-related observations.

## Trigger table

| Utilization | Action |
|---|---|
| 60% | Warn — start ranking and ordering; consider partitioning |
| 70% | Optimize — mask spent observations; tighten retrieval scope |
| 80% | Hand finished work to context-compression (lossy compression of finished work); this skill does not summarize |
| Any category over cap | Optimize that category first, before touching the others |
