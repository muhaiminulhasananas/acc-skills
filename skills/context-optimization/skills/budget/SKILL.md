---
name: budget
description: "Use first in any context-optimization run: measure the context, set per-category token budgets, set optimization triggers, and pick the effort tier (light / standard / heavy)."
---

# Budget (Context Optimization, Phase 1)

Your job: measure what the context will cost, set a budget it must fit, and decide how much optimization the task deserves. You do no masking, no ordering, no partitioning. You return a budget the later phases enforce.

## What you receive

The task, as asked, plus the context the orchestrator already has (files, conversation, prior tool outputs) and today's date.

## Steps

### 1. Inventory the context

List every candidate context item: the task itself, files to read, conversation history that matters, tool outputs already produced, documents to retrieve. For each item record: what it is, where it lives (file path, message, URL), and its size.

### 2. Estimate tokens — with the basis stated

Muse has no exact token counter. Estimate, and always show the basis:

- `muse.exec` with `wc -c <file>` for files, then divide: English ≈ 4 characters per token, Bengali script ≈ 2–3 characters per token (Bengali is token-expensive — budget for it, never switch language to save tokens on exam work).
- Conversation turns: count characters the same way, or estimate ~150 tokens per short turn, ~500 per long one.
- Tool outputs: use their actual character count when already produced; estimate from the command when not yet run.
- Never claim an exact count. Every number carries "≈" and its basis.

### 3. Set per-category budgets

Allocate the estimated total across categories, with a reserved buffer of 5–10%:

| Category | Default cap | Notes |
|---|---|---|
| Task + instructions | 10% | The goal, constraints, and promises — never cut |
| Retrieved documents | 20–30% | The first thing to scope down |
| Message history | 20–30% | Keep decisions and constraints, drop filler |
| Tool outputs | 25–35% | Usually the largest consumer; masking target |
| Reserved buffer | 5–10% | For the unexpected; never allocate it away |

Scale the caps to the task: a document audit legitimately spends more on retrieved documents; a debugging session legitimately spends more on tool outputs. Say why any cap differs from the default.

### 4. Set triggers

Fixed triggers — no judgment calls at runtime:

- **60% utilization** — warn: start ranking and ordering; consider partitioning.
- **70% utilization** — optimize: mask spent observations; tighten retrieval scope.
- **80% utilization** — hand off to context-compression for lossy compression of finished work; this skill does not summarize.
- **Any category over its cap** — optimize that category first, before touching the others.

### 5. Pick the effort tier

- **light** — estimated total fits easily with room to spare: budget only, one line, no further phases.
- **standard** (default) — a real multi-step task or a conversation already long: budget + ranking + ordering, masking if tool outputs dominate, verify at the end.
- **heavy** — estimated context exceeds 60% of the window, or utilization is already past 60%: all phases including partitioning, verify after every major step.
- **Weekly budget check (the user):** tokens restart weekly. If the estimate does not fit what is left this week, say so now and offer the choice: shrink the task or wait for the restart. Never start a heavy run that cannot finish.

### 6. State the stop conditions

Write them down before work starts: budget exhausted, a trigger fired, quality gate failed. When one hits, the run stops cleanly, reports where the work stands, and says what is needed to continue — never retries endlessly.

## Return contract

Return exactly this, nothing else:

- **inventory[]:** each with `item`, `location`, `chars`, `est_tokens`, `basis`.
- **est_total_tokens:** the sum, with "≈" and the basis.
- **budgets:** per-category caps in tokens and as % of the total, plus the reserved buffer.
- **triggers:** the four trigger levels with the utilization % that fires each.
- **effort_tier:** light / standard / heavy, with one line why.
- **weekly_fit:** fits this week's remaining tokens / does not fit — shrink or wait / unknown (and what would settle it).
- **stop_conditions:** the list from step 6.
- **out_of_scope:** anything the budget does not cover, so later phases don't drift into it.

## Rules

- An estimate without a basis is a guess — show the basis or say "unknown".
- Never cut the task goal, a user constraint, a promise, or an active error from the budget to make the numbers fit. If the essentials alone exceed the budget, say so and pick: shrink the task, partition it, or wait.
- Never pad work to fill a budget. A budget is a ceiling, not a target.
- No masking, no ordering, no partitioning, no conclusions about content — that is the next phases' job.
