---
name: context-compression
description: "Use when a long session, a long job, or a compaction is about to lose finished work: compress finished context without losing decisions — summarise-then-verify, a decision ledger, drop-vs-keep rules, checkpoint files, and a resume-after-compaction protocol that lets a new session pick up where the last one left off and continue a long job. Use when the user says compress, summarise the session, write a checkpoint, resume work after a compaction, pick up where we left off, or when a multi-hour job (a skill build, a plan-form audit, an exam-prep series) has grown too long to carry in full. Do NOT use for live token-budget engineering (masking, prefix caching, partitioning, routing) — that belongs to context-optimization — for diagnosing why long context is failing before any compression (use context-degradation), or for writing raw logs to files without summarising them."
---

# Context Compression (Muse)

Compress long context without losing decisions. The optimisation target is **tokens per task** — total tokens from task start to completion, including re-fetching costs when compression loses critical information — not tokens per request. A summary that saves tokens but forces the agent to re-read files, re-derive conclusions, or re-ask the user costs more than it saved. Track re-fetching frequency as the primary quality signal: if the resumed agent repeatedly re-reads files it already processed, compression was too aggressive.

This skill is grounded in how Muse actually behaves: the runtime compacts long conversations into summaries on its own; memory lives in files (`~/MEMORY.md`, dated `~/memory/*.md` notes, `~/workspace/*/PROGRESS.md` ledgers); long jobs run as subagent handoffs; and no latent-compression tool exists, so every compression here is explicit text the agent writes to disk and re-reads.

## When to use

- A session or job has grown long and the next step risks losing finished work — compress before continuing.
- The user asks to compress, summarise the session, write a checkpoint, or pick up where work left off.
- A multi-cycle job is mid-flight: the 123-skill build, a ShopExample plan-vs-form audit trail, an HSC Chemistry pack series, a ExampleApp verification chain.
- A compaction already happened and the resumed session must re-ground from a summary instead of the full history.
- Building a durable handoff summary that preserves decisions, files, risks, and next actions.

## When NOT to use

- The session is short. Never compress under ~15,000 tokens of history — the compression pass itself costs more tokens than it saves, and short sessions re-fetch cheaply.
- Live token-budget engineering: masking, prefix caching, partitioning, routing, prompt pruning. That is context-optimization's job, not this skill's.
- Diagnosing why long context is failing (lost-in-the-middle, attention drift) before choosing a mitigation. That is context-degradation's job.
- Writing raw outputs, logs, or plans to files without summarising them. That is file offloading, not compression.
- Designing long-term semantic memory across sessions. That belongs to memory-systems / memory-curator.
- The model deciding when and where to rewrite its own context. This skill owns what the replacement text must preserve, not the timing of the rewrite.

## Effort tiers — scale to the job

| Tier | When | Phases | Checkpoint size |
|---|---|---|---|
| light | One session, one clear task, user wants a quick checkpoint | Triage → Ledger → Summarise (verify is a 4-probe spot check) | Under 1 page |
| standard | The default: a long job with files, decisions, and next steps | All 5 phases, in order | 1–3 pages |
| deep | A multi-day, multi-agent job (the 123-skill build, a full audit trail) with several compression cycles | All 5 phases + a second verify pass after each cycle; cycle count tracked in the checkpoint | 2–4 pages, ledger separate |

Never run a deep tier on a light job. Never present a light-tier checkpoint as a verified resume pack.

## Methods — what Muse can actually do

Only two of the three methods in the GitHub original are executable in Muse. The third is excluded honestly, not silently.

1. **Anchored iterative summarisation (default).** Maintain a structured, persistent checkpoint with fixed sections. On each trigger, summarise only the newly finished span and merge it into the existing checkpoint — never regenerate the whole checkpoint from scratch. Each regeneration risks losing details the model rates low-priority but the task requires. Tag every merged entry with its cycle number so drift can be traced.
2. **Regenerative full summary.** Use only when a human must read the checkpoint and the job has clean phase boundaries. Accept the known weakness: cumulative detail loss across repeated cycles. Never use it twice in a row on the same job — alternate back to anchored iterative.
3. **Opaque compression — NOT available in Muse.** The original describes latent compressed representations at 99%+ ratios. Muse has no tool that produces or reads them, and an opaque blob cannot be verified by re-reading. Do not claim it, do not simulate it with a dense paragraph and call it opaque. If maximum savings are needed, use anchored iterative with a tighter drop list instead.

## Drop-vs-keep rules — the core of the skill

### KEEP VERBATIM (never paraphrase, never round, never drop)

- Identifiers: file paths, function names, variable names, class names, error messages, error codes, HTTP statuses, commit SHAs, version numbers.
- Numbers: prices, dates, counts, scores, percentages, token counts, deadlines. A summariser that "rounds" a number fabricates a fact.
- Decisions **and their rationale**, alternatives considered and rejected, and who decided.
- Open questions, pending approvals, unresolved risks, and anything the user explicitly asked to remember.
- User quotes and user wording for anything the user chose (names, titles, reminder text).
- Paths to durable records: `~/MEMORY.md` lines, dated memory notes, `PROGRESS.md`, goal files.
- Active constraints: safety rules, standing preferences, approval gates.

### DROP

- Greetings, acknowledgements, repeated status pings ("still working", "on it").
- Dead-end explorations that produced nothing and changed no decision.
- Superseded drafts once the final version is recorded (record that a draft existed and where the final lives).
- Tool-call chatter: the fact a search ran, the fact a file was opened — keep only the outcome.
- Duplicate confirmations of the same fact.

### CONDENSE (one line + pointer)

- Reasoning chains: conclusion + one-line rationale + pointer to the source turn or file.
- Long tool outputs: outcome + `file:line` or URL where the full output lives.
- Repeated similar items: a counted summary ("22/123 skills built, batches 1–2") + the ledger for the full list.

## The five phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the checkpoint file on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Triage | `skills/triage/SKILL.md` | Decide whether to compress at all, pick the method and tier, set the budget and stop conditions |
| 2. Ledger | `skills/ledger/SKILL.md` | Build the decision ledger and artifact index; write the checkpoint file skeleton |
| 3. Summarise | `skills/summarise/SKILL.md` | Summarise-then-verify draft: summarise only the new span, merge anchored-iterative into the checkpoint |
| 4. Verify | `skills/verify/SKILL.md` | Probe-based verification against sources on disk (4 probe types, 6 dimensions); repair loop, max 2 attempts |
| 5. Resume | `skills/resume/SKILL.md` | Resume-after-compaction protocol: the resume brief, re-grounding checklist, what to do when the checkpoint has gaps |

## Checkpoint files — where compressed context lives

- Location: next to the job, never in chat alone. `<job-dir>/CHECKPOINT.md` for a single job (e.g. `~/workspace/skills-build-122/CHECKPOINT.md`), `~/workspace/<job>/PROGRESS.md` when the job already keeps a progress ledger — extend it, don't start a second file.
- Template: `references/checkpoint-template.md`. Every checkpoint carries: job, date, cycle number, session intent, decision ledger pointer, artifact index, current state, next steps, open questions, what was dropped, and what was not checked.
- The checkpoint is the durable copy. "Discarding" original context in Muse means stop carrying it in the live conversation — the checkpoint file is what makes that safe. Never discard originals before verify passes.
- Cycle cap: max 3 anchored merges on one checkpoint. After the third cycle, re-ground from the source files and start a fresh checkpoint that links the old one. Ratios compound: three cycles at 95% leave 0.0125% of the original tokens — the cap is what stops silent erosion.
- Never write secrets into a checkpoint: no passwords, tokens, API keys, PINs, or credential values. Redact them; record only that a credential exists and where it is stored.

## Rules that never bend

- **Summarise-then-verify, in that order, every time.** A summary that has not passed verify is a draft, not a checkpoint. Say so in the file header until it passes.
- **Never compress tool definitions or schemas.** Compressing function-call schemas, API specs, or tool definitions destroys the agent's ability to invoke tools. Treat them as immutable anchors that bypass compression.
- **Protect early turns.** The first turns of a session hold task setup, user constraints, and architectural decisions that cannot be re-derived. Extract their constraints into the checkpoint's preamble, which survives all cycles.
- **Code and prose compress differently.** Prose compresses well because natural language is redundant. Code does not — removing one token from a signature or import path makes it useless. Summarise prose aggressively; preserve code blocks and structured data verbatim.
- **Never claim what wasn't run or seen.** A checkpoint entry must cite its source: a file path, a tool result, or a dated memory line. An entry with no source is marked UNVERIFIED.
- **Estimates are estimates.** Label them, with the basis. The original's benchmark figures (anchored iterative 98.6% ratio, quality 3.70; regenerative 98.7%, 3.44; opaque 99.3%, 3.35, from a 36,611-message Factory benchmark) are source-specific results, not universal constants. Quote them as such or not at all.
- **Token discipline.** Compression is a means to finish the job inside the budget, never the goal itself. Stop conditions are set in triage and honoured: if verify fails twice, keep the fuller checkpoint and tell the user instead of compressing harder.
- **Bengali delivery for study/exam work.** Checkpoint summaries for HSC Chemistry packs and other exam work are written in Bengali, matching the user's exam language.
- **Approval before any outward action.** Compression never sends an email, message, or post, and never connects an app. If resuming a job needs one, the resume phase flags it and waits for approval.

## Worked examples

**Example 1 — standard tier, the 123-skill build.** After Batch 2 (22/123 skills built), triage picks standard tier, anchored iterative. Ledger records the decision "tell the user about EACH skill as it is added" with its rationale and date, plus the artifact index of 22 skill directories. Summarise merges only the Batch 2 span into `~/workspace/skills-build-122/PROGRESS.md`. Verify runs recall probes ("How many skills are built?", "What was Batch 2's audit result?") and artifact probes ("List the Batch 2 skill paths") against the files on disk. Resume writes the brief the next coordinator session reads first.

**Example 2 — ShopExample audit trail.** The plan-vs-form audit found 13 mismatches; the checkpoint keeps all 13 verbatim (each with plan page vs form field), the decision "recalculate §12 first" with its rationale, and the pending items (Example Person's signature, photos, NID, HSC certificate, citizenship certificate, business bank account). Dropped: the back-and-forth about which PDF copy was newest — condensed to one line naming the verified copy.

**Example 3 — resume after compaction, HSC Chemistry.** A compaction summary says "Day 6 pack delivered". The resume phase re-grounds by reading the checkpoint, checking the Day 6 file exists on disk, confirming the exam date (30 November 2026) and target (at least 90%) from the checkpoint's verbatim numbers, and only then continuing with Day 7 — instead of re-deriving the plan from memory.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; sequential, brief = sub-skill file + full context.
- `muse.read` / `muse.exec` (`grep`, `ls`) — the verification workhorse: check that every path in the checkpoint exists and every verbatim identifier appears in the cited file.
- `scripts/check_checkpoint.py` — deterministic checkpoint checker: every `path:` in the checkpoint must exist on disk; every verbatim identifier listed must appear in its cited file. No network, no model calls, no secrets.
- `muse.memory_search` — before compressing, check what durable memory already holds, so the checkpoint doesn't duplicate it and doesn't contradict it.
- `muse.write` / `muse.edit` — checkpoint and ledger files live under `~/workspace/`; never in `/tmp` (ephemeral) and never in chat alone.
- `browser.search` / `browser.open` — only when the span being compressed contains web findings that must be re-cited; copy URLs verbatim from tool results.

## Relation to neighbouring skills

- **context-optimization** (built locally): owns token-budget and context-window engineering — masking, caching, partitioning, routing, prompt pruning. This skill owns lossy compression of finished work. If both exist, route budget questions there, compression questions here.
- **memory-curator / memory-recall:** own durable memory across sessions. A checkpoint is job-scoped and disposable after the job ends; memory is user-scoped and permanent. When a checkpoint holds a decision that outlives the job, the resume phase hands it to memory-curator.
- **handoff:** owns passing a task between agents or sessions. A checkpoint is what a handoff carries; this skill writes the contents, handoff writes the envelope.
- **skill-improver:** owns auditing a skill. Use it to audit this skill; this skill does not audit itself.
