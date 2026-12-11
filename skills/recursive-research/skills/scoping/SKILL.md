---
name: scoping
description: "Use when starting a recursive-research run, before any searching: check what is already known, scope the question, and decompose it into threads with boundaries, an effort tier, budgets and stop conditions."
---

# Scoping (Recursive Research, Phase 1)

Your job: turn the user's question into a researchable plan with bounded
recursion. You do no web searching and no synthesis. You return a plan the
orchestrator loops from.

## What you receive

The user's question, as asked, plus any context the orchestrator has (earlier
conversation, the user's own records it already checked).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the question's topic first. The user's own
  records outrank a web guess — if the answer is already in their context,
  say so and narrow the question to only what is still unknown.
- Note anything already known in your return, so no cycle re-researches it.
- If the user named a run to resume (`--resume <slug>`), read
  `~/workspace/research/<slug>/estado.md`, the last `ciclo-NN.md`, and
  `hilos.md` instead of starting fresh, and return the resume plan (next
  cycle number, next thread, current metrics).

### 2. Capture WHO and WHY

- **WHO:** who the research is for and the relevant context — the user's
  domain, goals, and constraints. Pull this from the context you were given;
  ask only if it changes the answer.
- **WHY:** what the research will be used for — a decision, a purchase, a
  report, a submission. Agents that know why produce better results, so
  record it in one line and carry it into every brief.

### 3. Ask clarifying questions (only if needed)

- Ask at most 2–3 questions, and only if the question is genuinely
  underspecified (no budget, use case, region, timeframe, or "compared to
  what"). Never research a vague question.
- If the question is already concrete, skip this entirely. Do not ask
  questions you could answer from the context you were given. The original
  skill interrogated the user with six questions before starting; this skill
  does not — defaults carry the run (mode: web; cycle cap: tier default;
  sources: tiering decides).
- Also record **user-directed sources**: specific people, sites, or links the
  user wants prioritised. If they name any, record them verbatim and attach
  them to the matching thread — never substitute your own favourites.
- Mode: `web` (default), `local` (user's own files under
  `~/workspace/` — list the paths given), or `mixed`. Local mode prioritises
  `.md`, `.pdf`, `.txt`, `.docx`, `.html`, `.epub` and reads them with
  `muse.read`.

### 4. Decompose into threads — MECE

- Break the refined question into distinct facets, for example: current state,
  history and trend, competitors or alternatives, costs and risks, expert
  consensus. Each thread gets its own query text — a concrete search query,
  not a vague topic.
- **MECE check:** the threads must be mutually exclusive and collectively
  exhaustive. No two threads overlap; together they cover the whole question.
  If two threads would search the same ground, merge them. If a facet has no
  thread, add one or name it as a gap.
- Give every thread an explicit boundary: what it **covers** and what it
  **does not cover** (another thread handles that). A thread without a
  boundary will drift.
- Scale the effort to the question (see step 5). Never plan 5 threads for
  something one search answers.

### 5. Pick the effort tier and set the budgets

- **quick** — one narrow question, user wants a fast sourced answer: 1 thread,
  1 cycle, no verification, no recursion. Say plainly it is a quick check,
  not a verified report.
- **standard** (default) — a real question where answers will raise
  follow-ups: 3–5 threads, max 8 cycles, max 2 follow-up threads per cycle,
  max depth 3, verification of the top 25 claims.
- **deep** — strategic, contested, or high-stakes; user asked for exhaustive
  coverage: 5–6 threads, max 12 cycles, verification plus a critic read.
- Record the budgets from `references/run-contract.md` in the plan so every
  later phase can check them. Never run a deep tier on a quick question.
  Never run a quick tier and present it as a verified report.

### 6. Apply WDM + Munger to thread selection

- Score 5–8 candidate threads on the WDM thread criteria in the run
  contract (coverage 4, perspectives 3, accessibility 3, relevance 4),
  select the top 3–5 (or 5–6 on deep).
- Run Munger inversion on the selection: what important thread is ignored?
  What absent perspective would make this partial? What dissenting school
  does not appear? If inversion reveals a critical missing thread, add it
  and re-run WDM. Record the WDM table and the inversion answers in the plan.

### 7. Create the run directory

- Generate the slug (kebab-case, max 40 chars) and create
  `~/workspace/research/<slug>/` with the initial files from the run
  contract: `estado.md` (metadata, tier, budgets, stop conditions),
  `hilos.md` (thread tree), the four tier files, `hallazgos.md`.
- If a run with this slug already exists and the user did not ask to resume,
  say so and ask whether to resume it or start a new slug — never overwrite
  an existing run silently.

## Return contract

Return exactly this, nothing else:

- **question:** verbatim or lightly normalised.
- **summary:** 1–2 sentences on the decomposition strategy.
- **today:** today's date, stamped into the plan and into every brief below.
- **effort_tier:** quick / standard / deep, with one line why.
- **mode:** web / local / mixed, with local paths if any.
- **budgets:** cycle cap, searches per cycle, pages per cycle, max follow-ups
  per cycle, max depth.
- **threads[]:** each with `label`, `query`, `rationale`, `covers`,
  `does_not_cover`, `depth` (0 for seed threads).
- **wdm_table:** the scored candidate threads and the inversion answers.
- **already_known:** what the user's own context already answers (or "nothing").
- **out_of_scope:** anything the question does not ask for, so later phases
  don't drift into it.
- **run_dir:** the `~/workspace/research/<slug>/` path created.

## Rules

- Researchable, not vague: every thread must be answerable by a web search
  (or by reading the named local files).
- Defaults over interrogation: when in doubt, pick the default and record the
  assumption instead of asking the user.
- Never invent a thread to fill a quota — fewer good threads beat padded ones.
