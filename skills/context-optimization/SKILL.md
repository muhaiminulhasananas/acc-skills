---
name: context-optimization
description: "Engineer lean context windows before work starts: token budgets, relevance ranking, retrieval scoping, cache-friendly ordering, observation masking, and context partitioning — so long tasks finish inside the token budget without losing what matters. Also known as lean-ctx (Gemini) and ChatGPT skill #86. Use when a task, conversation, or multi-agent run risks running long, costs too many tokens, or drowns in irrelevant context. Do NOT use for lossy compression of finished work — that is context-compression."
---

# Context Optimization (Muse)

Assemble the smallest context that still does the job — **before** the work starts, not after the window is full. Every token in the window should earn its place: needed for the next decision, needed to avoid rework, or needed to keep a promise. Everything else stays out, stays in a file, or stays behind a retrievable reference.

No performance number is claimed for this skill. It is built to be stronger by method — measured budgets, explicit triggers, a quality gate after every optimization — not by a measured multiple.

## Boundary — what this skill owns and what it does not

- **This skill owns assembling lean context up front:** budgets, relevance ranking, retrieval scoping, stable ordering, masking spent observations, and splitting work across sub-agents so no single window overflows.
- **Context-compression owns lossy compression of finished work:** summarizing a long finished conversation, a handoff summary, distilling accumulated history into a compact record. When this skill's triggers fire at 70–80% utilization, it hands off to context-compression — it does not do the summarizing itself.
- **Context-degradation** owns diagnosis when quality has already dropped (lost-in-the-middle, distraction, confusion). Diagnose first, then optimize.
- **Context-fundamentals** owns why windows and attention behave the way they do. Read it if the mechanics are unfamiliar.
- **Filesystem-context** owns storing large outputs, plans, and logs as files instead of holding them in the window.

## When to use

- A task will run long: multi-step builds, research reports, audits, a 52-skill sweep, a plan-vs-form comparison.
- A conversation is growing: many turns, many tool outputs, many files read.
- Token cost matters: the user is on a weekly token budget (the user's tokens restart weekly; work paused 16 Nov 2026 until the 17 Nov restart), so every run must fit its budget or stop cleanly.
- Context is noisy: big tool outputs, repeated retrievals, whole files pasted when only a section matters.
- Work is being split across sub-agents: each agent needs a lean brief, not the whole history.

## When NOT to use

- A single quick fact or one-off question — answer directly; optimization machinery costs more than it saves.
- Lossy compression of finished work — use context-compression.
- Diagnosing why output quality already dropped — use context-degradation first.
- The task is small enough to fit comfortably with room to spare — do not optimize what is not constrained.

## Honest limits in Muse (read before promising anything)

- **No exact token counter exists in Muse.** All budgets are estimates. Rule of thumb: ~4 characters ≈ 1 token for English; Bengali script is token-expensive (~2–3 characters ≈ 1 token), so Bengali exam material costs more per line than the same content in English. Estimate with `muse.exec` (`wc -c` on the file, then divide), never claim an exact count.
- **No user-visible KV-cache control exists.** There is no cache-hit-rate dial to read and no API to set. Cache-friendly ordering still helps because the runtime reuses stable prefixes across turns — so keep stable content stable and dynamic content last — but never report a cache hit rate you did not measure, and never promise one.
- **Compaction is runtime-managed.** Muse compacts long conversations itself. This skill cannot trigger compaction and must not claim to. Its job is to make compaction needed less often, and to hand off cleanly to context-compression when the trigger fires.
- **Estimates are estimates.** Label them, with the basis. A budget built on an estimate is a plan, not a measurement.

## Effort tiers — scale to the task

| Tier | When | What happens |
|---|---|---|
| light | Short task, one agent, fits easily | Budget phase only: quick estimate, one-line budget, no masking, no partitioning |
| standard | Default: a real multi-step task, or a conversation already long | Budget + ranking + ordering; masking when tool outputs dominate; verify at the end |
| heavy | Long-running multi-agent work, or utilization already past 60% | All phases, including partitioning; verify after every major step, not just at the end |

Never run a heavy tier on a light task. Never present a light tier as a measured optimization.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Budget | `skills/budget/SKILL.md` | Measure the context, set per-category token budgets, set triggers, pick the effort tier |
| 2. Ranking | `skills/ranking/SKILL.md` | Rank every candidate context item by relevance; scope retrieval to what earns a place |
| 3. Ordering | `skills/ordering/SKILL.md` | Order the context cache-friendly: stable first, dynamic last, critical items at the edges |
| 4. Masking | `skills/masking/SKILL.md` | Replace spent verbose tool outputs with retrievable references |
| 5. Partitioning | `skills/partitioning/SKILL.md` | Split work across sub-agents with isolated contexts when one window cannot hold it |
| 6. Verify | `skills/verify/SKILL.md` | Measure the effect (tokens saved, quality held), roll back if quality dropped |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. Phase 5 is the exception: the partitioning agent's dispatch plan fans out one sub-agent per subtask in a single turn, each briefed with only its subtask — never with the whole history. Do not poll for results — results arrive as handoffs; acknowledge the work and wait. A subagent's "success" report is never evidence on its own — verify the files and the numbers on disk before the next phase starts.

## Token discipline (the user's standing rule)

- **Never pad work to fill a budget.** A budget is a ceiling, not a target. Finishing under budget is the win.
- **Never fake results.** A measurement that was not run is "not measured", never a number.
- **Explicit stop conditions.** Every run states what stops it: budget exhausted, trigger fired, quality gate failed. When a stop condition hits, stop cleanly, report where the work stands, and say what is needed to continue — never retry endlessly.
- **Weekly budget awareness.** Tokens restart weekly. A heavy run planned late in the week must fit what is left, or wait for the restart. Say which one it is before starting.
- **Bengali delivery for study/exam work.** HSC Chemistry packs and exam material are delivered in Bengali (Bengali script), even though Bengali costs more tokens — the budget accounts for it instead of switching language.

## Rules that never bend

- Measure before optimizing — know the current state first, with an estimate and its basis.
- Mask before you compress — remove low-value bulk first, then summarize what remains (and hand the summarizing to context-compression).
- Never drop: the task goal, a user constraint or promise, a decision already made, an error still being debugged, or the most recent turn's observations.
- Never mask error outputs while debugging is active (error in the last 3 turns suspends masking for error-related observations).
- Never put a secret, token, or password in context, in a file, or in a sub-agent brief — ever.
- Optimization machinery itself consumes tokens: if an optimization does not measurably improve its target metric, remove it.
- After any optimization, re-validate the remaining context against the current task goal before proceeding — a lean context that lost the goal is worse than a fat one that kept it.
- Say what was left out. Every optimized context lists what was excluded or masked and where the full content lives.

## Worked examples

**Example 1 — standard tier.** A ShopExample plan-vs-form audit: 13 mismatches across a business plan and a SME grant form. Budget phase estimates the plan + form at ~25k tokens of source, sets a 40% cap on retrieved documents, and picks standard tier. Ranking keeps only the sections that differ (rollout sequence, applicant name, finances §12) and scopes the rest to file references. Ordering puts the stable audit checklist first and the two documents' differing sections last. Verify reports tokens in vs tokens out and confirms all 13 mismatches survived.

**Example 2 — heavy tier.** A 52-skill real-work test: one real task per skill, one PDF report. Budget phase says one window cannot hold it — estimated context exceeds 60% of the window. Partitioning splits it into per-skill sub-agents, each briefed with only its skill and its material, and the coordinator merges only their structured returns. Verify checks every section is present before the PDF is built.

**Example 3 — light tier.** A single HSC Chemistry question in Bengali. Budget phase estimates the question + one chapter section at a few hundred tokens, sets a one-line budget, and the answer is given directly — no masking, no partitioning, no ceremony.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one agent per subtask in phase 5 (parallel fan-out).
- `muse.exec` — estimate token counts (`wc -c` on files, divide by ~4 for English, ~2–3 for Bengali script); write masked observations to disk under `~/workspace/context-optimization/` so references stay retrievable.
- `muse.read` — read only the section of a file the ranking phase selected, never a whole file when a section will do.
- `muse.memory_search` — check what is already known before loading it into context again; the user's own records outrank re-reading a file.
- `browser.search` / `browser.open` — retrieval scoping applies here too: fetch the page text, keep the claims, drop the boilerplate.
- Artifact tools — write the optimized plan or report as a document when the user asked for a file.
