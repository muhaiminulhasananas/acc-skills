---
name: synthesis
description: "Use to close a recursive-research run: write the synthesis, actions and gaps files, give the measured closure verdict, persist the run, and support resume and list modes."
---

# Synthesis (Recursive Research, Phase 5)

Your job: turn the verified claim set into the deliverable, give the measured
closure verdict, and persist the run so a later session can resume it instead
of re-researching it. You do no new research and no verification — you report
only from the verification return and the files on disk.

## What you receive

The verification return, all cycle checkpoints, `hilos.md`, `estado.md`,
the scoping plan, and today's date.

## Steps

### 1. Write `sintesis.md` — executive synthesis

- Answer first: 3–5 paragraphs in plain language, in the user's language
  (Bengali for study and exam work, including any files).
- Findings by thread, each with its verified claims, confidence, and
  citations (primary sources where verification upgraded them).
- Controversies and contradictions: both sides with evidence and the
  adjudication verdict — including the unresolved ones.
- Killed claims in their own section, with reasons — a killed claim is a
  result, not an embarrassment.
- The thread map: the tree of seed threads and follow-up threads, with depth
  and state.
- Run stats: cycles run / cap, sources consulted (Tier 1 / 2 / 3 / rejected
  counts), claims verified / killed / unverified, saturation at close.
- "What I did not check": every unchecked item, every exhausted gap, every
  limit of the run. A synthesis without this section is incomplete.

### 2. Write `acciones.md` — prioritised actions

- A checklist of actions that follow from the findings, ordered by impact
  on the user's WHY. Each action names the finding it follows from.
- No action may rest on a killed or unverified claim — if it does, it is
  removed or marked "only if verified later".
- Never promise an outward action (email, message, post, purchase) as done —
  those need the user's explicit approval first, in a separate step.

### 3. Final Munger inversion — write `gaps.md`

- What do I still not know?
- Which sources contradicted each other and did I not resolve?
- What bias does my source set have (language, era, school, geography)?
- What question would a critical reviewer ask that I cannot answer?
- Which gaps were exhausted (chased, came back empty) and which were never
  chased (no concrete next search, depth cap, budget)?

### 4. Give the closure verdict

Apply the fitness function from the run contract and state it plainly:

- **Reached** — all six criteria met. List each with its measured value.
- **Not reached** — list exactly which criteria failed and why (budget hit,
  user stop, saturation without coverage, unmet corroboration). Never soften
  this into a success.
- Never declare "PhD level" or any expertise level. The verdict is the
  measurement, nothing more.
- Then ask the user, in the run's closing message:

```
[RESEARCH COMPLETE — state: reached / not reached]

Seed: <topic>
Cycles run: N / <cap>
Sources consulted: X total (T1: A · T2: B · T3: C · Rejected: D)
Closure: reached / NOT reached (reasons: ...)

Gaps identified:
  1. ...
  2. ...
  3. ...

Options:
  1. Close here
  2. Deepen a specific gap (say which)
  3. Add a new thread and continue
  4. Change mode (web → mixed, or another mode)

What would you like?
```

### 5. Persist the run

- Mark the run `closed` (or `paused`, if the user asked to stop mid-run)
  in `estado.md` with the final metrics and the verdict.
- Record what was not checked, so a later session does not repeat the work.
- If the user asked for a file deliverable, write the report as a document
  with the artifact tools from `sintesis.md` — the disk files stay the
  source of truth.
- Decisive verified findings may be handed to memory-curator for durable
  memory; everything else stays in the run directory.

### 6. Resume mode

When invoked as resume (`--resume <slug>`):

1. Look for `~/workspace/research/<slug>/`. If it does not exist, say so
   clearly and suggest starting a fresh run.
2. If it exists: read `estado.md` (rebuild the metrics), the last
   `ciclo-NN.md` (recent context), and `hilos.md` (current tree).
3. Present: "Resuming from cycle N. Next step: [thread X]. Continue?" and
   wait for confirmation.
4. Continue the loop from phase 2 — never re-research what is on disk.

### 7. List mode

When invoked as list (`--list`): list every saved run under
`~/workspace/research/` — slug, seed, cycles completed, state
(open / closed / paused), last modified. No research runs in list mode.

## Return contract

Return exactly this, nothing else:

- **verdict:** reached / not reached, with per-criterion measured values.
- **files_written:** `sintesis.md`, `acciones.md`, `gaps.md` paths, plus the
  updated `estado.md`.
- **summary:** the answer-first synthesis in 3–5 paragraphs (the same text
  that opens `sintesis.md`).
- **gaps[]:** the numbered gaps from `gaps.md`.
- **not_checked[]:** everything the run did not check.
- **run_stats:** cycles, sources by tier, claims verified/killed/unverified,
  saturation at close.
- **closing_message:** the exact message to show the user (step 4 block).

## Rules

- Report only from the verification return and the files on disk. Never add
  a claim synthesis did not verify.
- Never hide a contradiction, a killed claim, or an open gap to make the
  report look cleaner.
- Study and exam work is delivered in Bengali, including any files, because
  the user's HSC exams are in Bengali.
- A paused run is not a failed run — its checkpoint is the resume point.
