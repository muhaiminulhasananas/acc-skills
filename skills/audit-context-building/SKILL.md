---
name: audit-context-building
description: "Use when an agent task went wrong, stalled, or wasted tokens and the cause may be its context — or before a long multi-agent run, when the context pipeline itself needs checking: audit what was loaded into context, what was dropped, what is wrong, stale, contradictory, or duplicated, and fix the pipeline that builds it. Also use to build deep architectural context for a codebase before a security audit or bug hunt. Do NOT use to engineer token budgets or ordering (context-optimization), to lossily summarise finished work (context-compression), or to name vulnerabilities or propose fixes for code — that is the hunting phase, which runs after this audit."
---

# Audit Context Building (Muse)

Audit how context was built, not what the task concluded. This skill answers one
question with evidence: **for this task, what went into the agent's context, what
was left out, what in it is wrong, stale, contradictory, or duplicated — and what
must change in the pipeline so the next run loads the right context?**

It is built from two GitHub originals, read in full on 2026-11-16 and safety-scanned
clean (prose only, no credentials, no network calls, no deletion, no exfiltration):

- **Trail of Bits `audit-context-building`** (`trailofbits/skills`,
  `plugins/audit-context-building/`) — the exact-name original. It builds deep
  architectural context for a codebase before any vulnerability hunt: per-function
  records of invariants, assumptions, and dependencies, the marker `nothing found`
  for an assumption nothing establishes, and open questions carried forward.
- **AI-Builder-Club `agent-context-audit`** (`AI-Builder-Club/skills`,
  `skills/agent-context-audit/SKILL.md`, repo ~1.3k stars) — the closest original
  to the agent-context job: inventory the context surface, audit each artifact
  against a rubric, probe for missing unknown-knowns with a knowledge quiz,
  deliver a scored findings report, and apply fixes only with approval.

The Muse version generalises the Trail of Bits method: the "codebase" becomes the
agent's own context, a "function" becomes one context item, an "invariant" becomes
a constraint or decision the task relies on, and a "call" becomes a reference from
one context item to another (a skill that assumes a file exists, a memory line that
assumes a decision still holds). The code-audit mode of the original is kept as a
second target mode below, with the same method and the same record format.

## Boundary — what this skill owns and what it does not

- **This skill owns auditing how context is built for an agent task:** inventory
  what was loaded, what was dropped, what is wrong / stale / contradictory /
  duplicated / missing, and fixing the pipeline (what loads, from which single
  home, in what order, with what verification). It diagnoses; it also applies
  approved fixes to the pipeline itself.
- **context-optimization owns budgets and ordering:** token budgets, relevance
  ranking, cache-friendly ordering, masking spent observations, partitioning work
  across sub-agents. When this audit finds bloat that belongs to optimization
  (a category over its cap, a window past 60% utilization), it hands off to
  context-optimization with the finding and the numbers — it does not do the
  optimization itself.
- **context-compression owns lossy summaries of finished work:** summarise-then-
  verify checkpoints, decision ledgers, resume-after-compaction packs. When this
  audit finds finished bulk that must be compressed, it hands off to
  context-compression — it never summarises finished work to save tokens.
- **skill-improver owns auditing a skill.** Use it to audit this skill; this
  skill does not audit itself.
- **The hunting phase owns verdicts on code.** In code-audit mode this skill
  never names a vulnerability, proposes a fix, writes a proof-of-concept, or
  rates severity. Those run after, with the dossier in hand.

## When to use

- A task went wrong, stalled, looped, or hallucinated, and the cause may be its
  context: the agent used a stale fact, missed a constraint, contradicted itself,
  or re-read files it already had.
- A long multi-agent run is about to start (a skill sweep, a plan-vs-form audit,
  an exam-prep series) and the context pipeline needs checking first.
- A session grew long and nobody can say any more what the agent is actually
  working from — what it loaded, what it dropped, what it still believes.
- A codebase is unfamiliar and somebody is about to hunt for bugs in it
  (code-audit mode): build the architectural context first.
- An earlier review produced findings nobody could judge, because no one had
  mapped how the system fits together.

## When NOT to use

- A single quick fact or one-off question — answer directly; an audit costs more
  than it saves.
- Token-budget engineering, masking, ordering, partitioning — use
  context-optimization.
- Lossy compression of finished work — use context-compression.
- Diagnosing why output quality already dropped from long context alone
  (lost-in-the-middle, distraction) before any audit — use context-degradation
  first if that skill exists, then audit the pipeline.
- Naming vulnerabilities or fixing code — that is the hunting phase.
- The context is already known to be correct and the failure is elsewhere
  (a tool outage, a wrong tool call, a user error). Auditing clean context
  produces a clean report and wastes the run.

## Target modes

| Mode | The "codebase" | A "function" | What a record holds |
|---|---|---|---|
| A — agent-task context (primary) | The task's assembled context: system prompt, loaded skills, memory lines, files read, tool outputs, conversation history | One context item: one skill, one memory line, one file section, one tool output, one instruction | Purpose, assumptions + what establishes each, dependencies on other items, trust level, staleness verdict |
| B — code audit (Trail of Bits mode) | An unfamiliar codebase | One function or logical block | Purpose, inputs + assumptions, outputs + effects, block-by-block analysis, cross-function dependencies, open questions |

Mode A is the default. Mode B is used only when the user asks for a pre-audit
codebase analysis. The record format (`references/record-format.md`) is the same
in both modes; only what fills each slot changes.

## Effort tiers — scale to the task

| Tier | When | What happens |
|---|---|---|
| light | One short task, one agent, context failure suspected in one place | Inventory + item-analysis on the suspect items only + a short report; no fan-out, no quiz |
| standard | The default: a real multi-step task, or a conversation already long | All 5 phases in order; item-analysis fans out per high-weight item; knowledge quiz with 5 questions |
| deep | A long multi-agent run, a whole-repo context audit, or a codebase audit | All 5 phases + a second cross-cutting pass after fixes are applied; knowledge quiz with 10 questions; coverage record of what was not audited |

Never run a deep tier on a light task. Never present a light-tier report as a
verified dossier.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Inventory | `skills/inventory/SKILL.md` | Map the whole context surface: static items, dynamic items, dropped items; estimate sizes with the basis stated |
| 2. Item analysis | `skills/item-analysis/SKILL.md` | One agent per high-weight item, in parallel: micro-analysis, assumptions with `nothing found` where nothing establishes them, dependencies by following references |
| 3. Cross-cutting | `skills/cross-cutting/SKILL.md` | Conflicts, redundancy and single-home violations, staleness (map ≠ territory), gaps via knowledge quiz; the dossier of cross-item rules |
| 4. Report | `skills/report/SKILL.md` | Scored findings report: scorecard, findings table with concrete rewrites, gaps, before → after projection; top findings first |
| 5. Fix | `skills/fix/SKILL.md` | Apply approved fixes to the pipeline only; hand off budget work to context-optimization and finished-work compression to context-compression; re-verify |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full
task context (subagents don't inherit context). Sequential phases wait for the
previous handoff. Phase 2 is the exception: spawn one item-analysis agent per
high-weight item, all in the same turn, each briefed with only its item — never
with the whole context being audited. Do not poll for results — results arrive as
handoffs; acknowledge the work and wait. A subagent's "success" report is never
evidence on its own — verify the files on disk before the next phase starts.

**Do not analyze in this context.** The analysis is long, and this context needs
to survive to use it. The item-analysis agents write their full records to disk
under `~/workspace/context-audits/<slug>/items/` and return only the compact
record defined in `references/record-format.md`. The main context works from what
comes back: the index, the `nothing found` assumptions, the open questions.

## Rules that never bend

- **Audit first, fix second.** Nothing is edited until the report phase has
  delivered findings and the user has approved which ones to apply.
- **Every claim cites a location, or becomes an open question.** A finding
  without `file:line`, a message reference, or a tool-result reference is a
  guess, not a finding. Cut the hedges: "probably", "seems to", and "should be"
  each become either a claim with a location or an open question.
- **Follow the references.** Whether a context item is correct usually depends
  on something another item establishes. A constraint looks enforced because a
  memory line says so; read the memory line, follow its source, and say what
  makes it true. When nothing does, write `nothing found`.
- **Where two records disagree, quote both.** Do not reconcile them silently.
  A disagreement is a fact about the context, not a flaw in the analysis.
- **Finishing with open questions is a complete audit.** Finishing with open
  questions never written down is not.
- **Never drop:** the task goal, a user constraint or promise, a decision already
  made, an error still being debugged, or the most recent turn's observations.
  An audit that deletes the goal to make the context lean is worse than the
  bloat it found.
- **Never put a secret, token, or password in context, in a file, or in a
  sub-agent brief — ever.** If an audited item contains one, redact it and
  record only that a credential exists and where it is stored.
- **Approval before any outward action.** An audit never sends an email,
  message, or post, never connects an app, and never publishes anything. If a
  fix needs one, the fix phase flags it and waits for approval.
- **Estimates are estimates.** Label them, with the basis. Muse has no exact
  token counter: ~4 characters ≈ 1 token for English, ~2–3 characters ≈ 1 token
  for Bengali script. Estimate with `muse.exec` (`wc -c` on the file, then
  divide), never claim an exact count.
- **Token discipline (the user's standing rule).** Never pad work to fill a budget.
  Never fake results: a measurement that was not run is "not measured", never a
  number. Every run states its stop conditions up front; when one hits, stop
  cleanly, report where the work stands, and say what is needed to continue —
  never retry endlessly. Tokens restart weekly: a deep audit planned late in the
  week must fit what is left, or wait for the restart.
- **Bengali delivery for study/exam work.** Audit reports for HSC Chemistry
  packs and other exam work are written in Bengali (Bengali script), matching
  the user's exam language.

## Worked examples

**Example 1 — standard tier, agent-task context (ShopExample plan-vs-form audit).**
An audit of a 13-mismatch plan-vs-form comparison kept producing a wrong rollout
sequence. Inventory lists the loaded items: the business plan PDF, the SME grant form
PDF, the Claude-imported model notes, and MEMORY.md lines about the rollout.
Item-analysis on the plan finds the assumption "rollout is Gulshan first" with
`nothing found` — nothing in the loaded plan establishes it; the form says
example-city first and the plan file on disk was superseded. Cross-cutting finds the
conflict (plan vs form vs memory, all three quoted) and the staleness (the loaded
plan is the pre-14-November version). The report leads with that conflict, proposes
the fix (load the verified form copy, move the rollout sequence to a single home
in the form, leave a pointer in the plan), and the fix phase applies it with
approval.

**Example 2 — light tier, one suspect item (HSC Chemistry pack).** A Day 6 organic
chemistry pack cites a reaction the student says was never in the chapter.
Inventory shows only two items matter: the chapter file and the pack file.
Item-analysis on the pack finds the cited reaction's assumption "this reaction is
in Chapter 5" with `nothing found` — the chapter file has no such reaction.
The report has one high finding with the exact pack line and the fix (remove the
reaction, add the chapter's actual reactions). No fan-out, no quiz.

**Example 3 — code-audit mode (ExampleApp, before a bug hunt).** Before hunting
bugs in the blocker flow, inventory maps the Kotlin sources; item-analysis fans
out one agent per function in the blocker module, each writing a record (purpose,
assumptions, what establishes each, callees followed to their bodies, open
questions). Cross-cutting finds the cross-function rule "blocking turns off only
on partner-email approval, never on PIN" and one `nothing found`: the code counts
on the Firestore rules being published and nothing in the repo establishes that.
The dossier carries that assumption forward to the hunting phase instead of the
hunt assuming it.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; one agent per high-weight item in
  phase 2 (parallel fan-out).
- `muse.read` / `muse.exec` (`grep`, `ls`, `wc -c`) — the verification
  workhorse: check that every location a finding cites exists and every quoted
  line appears in the cited file.
- `muse.memory_search` — check what durable memory already holds before
  loading it into context again; the user's own records outrank re-reading a
  file, and a memory line that contradicts a file is a finding, not a tie-break.
- `browser.search` / `browser.open` — only when the audited context contains
  web findings that must be re-cited; copy URLs verbatim from tool results.
- `scripts/check_audit.py` — deterministic report checker: every finding row
  carries a location, a severity, and a proposed fix; every `nothing found`
  assumption is listed; the scorecard and open-questions sections exist.
- `muse.write` / `muse.edit` — audit records and the report live under
  `~/workspace/context-audits/<slug>/`; never in `/tmp` (ephemeral) and never
  in chat alone.
