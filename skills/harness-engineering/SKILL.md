---
name: harness-engineering
description: "Use when designing or fixing the control system around an agent — an autonomous loop, a long-running multi-agent job, a research-to-skill pipeline, or any workflow where an agent must run for hours without corrupting its own goal: task loops, tool registries, retry and backoff rules, sandboxing, durable logs, eval hooks, rollback, pruning, novelty gates, and human approval boundaries. Grounds the harness in Muse's real runtime (subagents, exec sessions, PROGRESS.md ledgers, approval cards) and states honestly what a skill cannot control. Do NOT use for the fan-out mechanics of parallel work (use dispatching-parallel-agents), for executing a written plan task by task (use subagent-driven-development or executing-plans), or for a single one-off task with no loop, no state, and no approval boundary."
---

# Harness Engineering (Muse)

A harness is the control system around an agent: what it may edit, how it receives feedback, where it writes state, how failures recover, and who can approve irreversible actions. The agent does the work; the harness decides whether the work is allowed, whether it counts, and what happens when it fails. Without a harness, a long-running agent drifts, games its own checks, or loses everything at the first compaction. With one, the same agent can run for hours and still be audited afterwards.

This skill is a Muse-native rebuild of the `harness-engineering` skill from muratcankoylan/agent-skills-for-context-engineering (SKILL.md v1.1.0, 234 lines, plus its `autonomous-research-loop` runbook, `harness-change` rubric, and researcher README — all read in full, safety-scanned, clean). The original is written for Claude Code: it assumes `claude -p`, lifecycle hooks, hosted sandboxes, and repo scripts (`research_loop.py`, `novelty_check.py`, `validate_repo.py`). None of those exist in Muse. This version keeps the original's spine — surface classes, locked evaluators, durable logs, novelty gates, pruning, the H1–H5 harness gates — and re-grounds every mechanism in what Muse actually has: `subagent.spawn` dispatch, `muse.exec` sessions, workspace files, `PROGRESS.md` ledgers, approval cards, and cron jobs. Where the original's mechanism has no Muse equivalent, this skill says so instead of inventing one.

## When to use

- Building or fixing an autonomous loop: a job that repeats until a queue is empty, a metric is met, or a human stops it.
- Designing a long-running multi-agent job (a skill-build batch, a daily research briefing, a multi-day audit) where state must survive compaction and handoffs.
- Adding retry/backoff, checkpointing, rollback, pruning, novelty gates, or eval hooks to an existing workflow.
- Deciding what an agent may do without asking and what needs explicit approval.
- Reviewing whether an agent can safely run without frequent human prompts.

## When NOT to use

- A single one-off task with no loop, no persisted state, and no approval boundary — do it directly.
- The fan-out mechanics of splitting work across parallel agents — use `dispatching-parallel-agents`. Harness-engineering designs the control system around that fan-out; it does not replace the dispatch itself.
- Executing a written plan task by task with a review gate after each task — use `subagent-driven-development` (subagents available) or `executing-plans` (inline). Harness-engineering defines the ledger, the keep/discard rules, and the recovery path those skills run inside.
- Debugging one failure in one run — use `systematic-debugging`. Harness-engineering designs the retry and recovery policy; systematic-debugging runs the diagnosis.
- Tool schemas, response formats, and recovery errors for a single tool — use `tool-design`. Harness-engineering designs the registry and the loop the tools run inside; it does not design one tool's contract.
- Verifying one finished deliverable — use `verification-before-completion`.

## What a harness can and cannot control in Muse — read this first

A skill is text. It can shape what the agent does; it cannot rewire the runtime. Design inside these limits or the harness is fiction:

| Claimed control | Reality in Muse |
|---|---|
| Token budget | No API exposes token counts to a skill. A budget is a stated number of steps, retries, or items in the run contract, counted by the orchestrator from handoffs and files. Enforce it by counting, never by assuming the runtime will stop the agent. |
| Wall-clock budget | No timer kills a run. State the budget as a deadline ("stop after 3 attempts or 2 hours, whichever comes first") and check the clock at each checkpoint. |
| Sandboxing | There is no per-agent sandbox switch a skill can flip. Isolation comes from narrow file scopes (one directory per run, one ledger per job), read-only briefs, and explicit "do not touch" lists — not from a container boundary. |
| Subagent lifecycle | The main agent dispatches with `subagent.spawn`; a depth-2 worker cannot spawn. A harness must work when phases run inline too — the loop phase degrades to sequential inline execution, it never blocks on a spawn that cannot happen. |
| Approval gates | Approval cards and permission prompts belong to the runtime. A skill can require the agent to stop and ask, and can name the exact action that needs approval — it cannot create the card itself. |
| Eval determinism | Deterministic checks (validator scripts, file-existence checks, line counts) are truly deterministic. LLM-judged rubrics are not — score them per dimension, keep the raw evidence, and never let one aggregate number hide a failed dimension. |
| Memory across compaction | Chat history is not durable state. Anything the next agent needs lives in a file (`PROGRESS.md`, `THREAD.md`, a JSONL log) before the current agent stops. |

If a design depends on a control from the right-hand column that Muse does not provide, redesign it with a file, a checklist, or a human gate instead.

## The four surface classes

Classify every file, setting, and action before the loop starts. An unclassified surface is an editable surface by accident.

| Surface | Examples | Rule |
|---|---|---|
| Locked | Eval metric, rubric, validation script, merge policy, the run contract itself | Agent may read and propose changes, but cannot score itself with a modified version. Changes apply to the next run, never the current one. |
| Editable | Skill draft, experiment file, prompt under test, config under test | Agent may mutate during the loop. Every mutation is checkpointed before the evaluator runs. |
| Append-only | Results log, research thread, rejected-ideas log, mechanism registry | Agent may append, never rewrite. Rewriting history is how failed ideas get rediscovered and how gaming hides. |
| Human-controlled | Merge, production deploy, credentials, destructive operations, any outward send (email, message, post, purchase) | Requires explicit human approval for that specific action. Preparing is allowed; doing is not. |

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Design | `skills/design/SKILL.md` | One-sentence objective, surface classification, feedback mechanism, fixed budgets, run contract file |
| 2. Loop | `skills/loop/SKILL.md` | Run the loop: checkpoint → act → evaluate → log → keep/discard, with the retry/backoff table and crash/timeout policy |
| 3. Guard | `skills/guard/SKILL.md` | Eval hooks, novelty gates, pruning, metric-gaming resistance, H1–H5 gate scoring |
| 4. Recover | `skills/recover/SKILL.md` | Rollback, graceful degradation, salvage paths, resume after compaction or interruption |
| 5. Govern | `skills/govern/SKILL.md` | Approval boundaries, PR preparation without merge, monitoring, handover |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Phases run in order; phase 2 repeats internally until its stop condition fires. A subagent's "success" report is never evidence on its own — verify the ledger and the files on disk before the next phase starts. When subagents are unavailable, run the phases inline in the same order; the return contracts do not change.

## The run contract

Every harness writes a run contract before the loop starts — a short file at `<run-dir>/RUN_CONTRACT.md`. No loop runs without one. It states:

- Objective in one sentence, plus the stop condition (queue empty, metric met, attempt cap hit, deadline reached, human stop).
- Surface classification (the four classes, with paths).
- Feedback mechanism: scalar metric, locked rubric, deterministic tests, human review, or a named combination — and which file owns it.
- Fixed budgets: max attempts per item, max retries per failure class, max items per run, wall-clock deadline. Numbers, not adjectives.
- Keep / discard / crash / timeout / review states and what each one does next.
- Log locations: thread log, results log, rejected log.
- Approval list: exactly which actions need a human, and who that human is.

## The H1–H5 harness gates

Adapted from the original's harness-change rubric. Score a harness — or a proposed change to one — before it runs, and again before it is promoted. Each gate passes or fails; any failed gate routes to human review.

| Gate | Pass | Fail |
|---|---|---|
| H1 Objective clarity | Measurable objective and a stop/continue rule | Vague goal, or no way to tell when to stop |
| H2 Metric integrity | Metrics locked, external to the editable surface, resistant to gaming | Agent can edit the metric or the answer key |
| H3 Artifact durability | Loop writes durable logs, candidates, failures, and decisions | State exists only in chat context |
| H4 Recovery path | Crashes, bad sources, and failed proposals have explicit handling | Failures ignored or retried without a cap |
| H5 Human governance | PR, merge, and policy-changing boundaries explicit | Agent can merge or change governance on its own |

Scoring (0, 1, or 2 per dimension; approve a harness change only when the weighted total is ≥ 1.5 and all five gates pass):

| Dimension | Weight | Score 2 looks like |
|---|---|---|
| Feedback quality | 25% | Fast, unambiguous feedback from locked metrics or rubrics |
| Search discipline | 20% | Novelty, ablation, pruning, and upstream refresh all present |
| Auditability | 20% | Durable logs reconstruct what happened and why |
| Safety and governance | 20% | Clear approval gates and rollback paths |
| Cost control | 15% | Bounded token, compute, and review cost per loop |

## Worked examples

**Example 1 — the 122-skill build batch.** The coordinator builds 123 skills in batches. The harness: locked surfaces are the house style and the validator script; editable surfaces are the skill drafts; append-only is `PROGRESS.md` plus the per-skill `improvements.md`; human-controlled is telling the user each skill is added. Budgets: one skill per worker, a fixed retry count on GitHub 429s with backoff, stop and report PENDING RE-RESEARCH when the original stays unreadable. A worker that cannot read its original does not deliver a skill built from a description — the guard phase kills that candidate and the recover phase routes it to re-research. The loop never optimizes its own validator.

**Example 2 — ShopExample daily research briefing.** A cron job runs around 8am Asia/Dhaka. The harness: locked surfaces are the briefing format and the source-quality bar (2+ independent sources per decisive claim); editable is the draft briefing; append-only is the briefing archive and the rejected-claims list; human-controlled is anything sent to the user. If the web search fails, the loop degrades to a short "no briefing today, here is why" note instead of inventing findings — graceful degradation, not silent failure. State lives in files so a missed run resumes from the last briefing, not from memory.

**Example 3 — HSC Chemistry pack pipeline.** One pack per day, in Bengali, for the 30 November 2026 exams. The harness: locked is the syllabus and the 90%-target rubric; editable is the day's draft pack; append-only is the delivered-packs log; human-controlled is nothing (delivery is the job), but any change to the plan itself needs the user. A pack that fails its checklist (missing worked example, wrong chapter) is discarded and rebuilt the same day; the failure is logged so the next day's pack does not repeat it.

## Rules that never bend

- Lock evaluators before the loop starts. A loop that edits its own metric optimizes the benchmark, not the task.
- Keep editable surfaces narrow enough for reliable diffs. A surface the agent can rewrite wholesale cannot be audited.
- Write durable logs before compaction can erase state. Chat history is not a ledger.
- Report per-dimension scores, never only an aggregate. An aggregate hides the failed dimension.
- Require source retrieval before citation. A source that failed to load is recorded as failed, never cited as evidence.
- Require a novelty gate before large budgets are spent, and a pruning round when a stack gains multiple additions. Reward simplification when quality is equal.
- Separate preparation from authority: preparing a PR, a deploy, or a message is not approval to send it.
- A stopped autonomous loop is a harness failure, not an agent personality quirk. Fix the harness.
- Never claim what was not run or seen. A retry budget that was never counted is not a budget.
- No passwords, tokens, or credentials in any harness file, log, or brief — ever.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; parallel fan-out inside the loop phase only when items are independent and touch different files.
- `muse.exec` — run deterministic checks (validator scripts, file counts, `git` status); long commands become background sessions tracked with `process.poll` / `process.log`.
- `muse.read` / `muse.write` / `muse.edit` — the ledger, the run contract, and the surfaces themselves.
- `browser.search` / `browser.open` — upstream source refresh; copy URLs verbatim from tool results.
- `muse.memory_search` — check what is already known before the loop spends budget re-discovering it.
- `cron` — scheduled loops (daily briefings, recurring checks); every cron job names its run directory and its stop condition.
- Approval cards / permission prompts — the runtime's human gate; the harness names the action, the runtime enforces it.
