---
name: partitioning
description: "Use when one context window cannot hold the task: split the work across sub-agents with isolated lean contexts, then merge only their structured returns."
---

# Partitioning (Context Optimization, Phase 5)

Your job: split a task too big for one window into independent subtasks, each with a lean brief, and define how their returns merge. You do no masking and no summarizing. You return a dispatch plan the orchestrator fans out in one turn.

## What you receive

The task, the budget phase's estimate and triggers, the ranking phase's kept/referenced lists, and the masking phase's still-over-cap report.

## Steps

### 1. Check the gate — partition only when it pays

Partition only when one of these holds:

- Estimated task context exceeds 60% of the window limit.
- Utilization is already past 60% and masking did not bring it under cap.
- The task decomposes into 3+ independent subtasks. Fewer than 3, and the coordination overhead (coordinator prompt, per-agent system prompts, aggregation) usually exceeds the savings — say so and recommend staying in one window.

Estimate the total cost before committing: coordinator prompt + one brief per sub-agent + aggregation. If that total is not clearly less than the single-window cost, do not partition.

### 2. Decompose into independent subtasks

- Break the task into subtasks that can be done without seeing each other's working context: per-skill tasks, per-document audits, per-angle research, per-chapter study packs.
- Each subtask gets an explicit boundary: what it covers and what it does not cover. A subtask without a boundary will drift and duplicate another's work.
- Shared ground goes in every brief identically: the task goal (one line), the output format, the return contract, today's date. Nothing else is shared by default.

### 3. Write a lean brief per subtask

Each brief carries only what its agent needs:

- WHO, WHY, WHAT (with boundaries), TODAY's date, HOW (the sub-skill file to follow, if any).
- Only the ranked kept items that subtask needs — never the whole history, never another subtask's material.
- The structured return contract it must follow (see step 4).
- Its stop conditions and token discipline: never pad, never fake results, stop cleanly when its budget is spent.

### 4. Define the merge contract

The coordinator merges only structured returns, never raw working context:

- Each return: `subtask`, `findings[]` (each with evidence or "not verified"), `tokens_used` (estimate with basis), `what_was_not_checked`.
- The coordinator validates that all partitions completed before merging. A missing partition is reported as missing — never papered over with a guess.
- If the merged output still exceeds budget, the coordinator summarizes the merged returns (or hands finished work to context-compression) — it does not re-open the sub-agents' full contexts.

### 5. Name the failure modes

- A subtask that needs another subtask's result mid-way: the decomposition was wrong — re-decompose with the dependency made explicit, or run those two in sequence, not parallel.
- A sub-agent that returns unstructured prose: send it back once with the return contract quoted; if it still fails, the coordinator records the subtask as incomplete rather than inventing its findings.
- A run where the coordinator prompt itself grows past its cap: the task was split too finely — merge subtasks and re-dispatch.

## Return contract

Return exactly this, nothing else:

- **gate:** pass / fail, with the numbers (estimated context, % of window, subtask count, coordination overhead estimate).
- **subtasks[]:** each with `label`, `covers`, `does_not_cover`, `brief` (the full lean brief text), `return_contract`.
- **merge_contract:** the structured return format and the validation rule (all partitions complete before merging).
- **coordinator_notes:** what the coordinator must check at merge time, and what to do if a partition is missing.
- **not_partitioned:** if the gate failed, what to do instead (stay in one window, mask more, hand to context-compression).

## Rules

- Never brief a sub-agent with the whole history. A partition that carries the full context saves nothing.
- Never merge by pasting sub-agents' raw working context into the coordinator. Structured returns only.
- A missing partition is a missing result, never an invitation to guess.
- No masking, no summarizing of finished work — those belong to phase 4 and context-compression.
