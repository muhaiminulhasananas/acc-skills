---
name: agent-architecture-audit
description: Diagnose why an LLM agent system misbehaves by auditing every layer between the model and the user — prompts, history, memory, retrieval, tool routing and execution, output shaping, rendering, and hidden retry or repair passes. Use when the same model works in isolation but degrades inside your wrapper, tools are skipped or faked, stale context leaks between sessions, or output changes between generation and delivery.
---

# Agent Architecture Audit

When an agent "gets worse", the model is rarely the first suspect. Between
the model and the user sits a stack of your own machinery — prompt assembly,
history replay, memory retrieval, summarizers, tool routers, formatters,
fallbacks — and any layer can silently corrupt a good answer. This audit
finds which layer is lying, with evidence, before you change anything.

## The Prime Rule

**Falsify the wrapper before blaming the model.** Run the failing prompt
against the bare model (playground or direct API). If it answers correctly
there and wrongly in your system, your stack introduced the defect. If it
fails in both places, you have a model/prompt problem, not an architecture
problem — stop auditing layers and fix the prompt or model choice.

## Map the Stack You Actually Have

Draw the real pipeline from code, not from the design doc. Typical layers,
in the order data flows:

1. **System prompt assembly** — static text plus injected rules, personas,
   tool descriptions. Watch for contradictions and bloat.
2. **Session history** — what prior turns are replayed, trimmed, or edited.
3. **Long-term memory / retrieval** — what is recalled, how it is ranked,
   who can write to it.
4. **Compaction / distillation** — summaries that re-enter later as if they
   were facts.
5. **Tool selection** — how the model (or router) picks tools; what happens
   when it picks none.
6. **Tool execution** — whether calls really run, with what arguments,
   timeouts, and validation.
7. **Tool-result interpretation** — how results are truncated, wrapped, or
   re-injected into context.
8. **Answer shaping** — format enforcement, post-processing, "polish" passes.
9. **Transport / rendering** — streaming, markdown/JSON parsing, UI mutation.
10. **Hidden passes** — retries, repair agents, fallback models, auto-fix
    loops that run a second LLM call nobody documented.
11. **Persistence** — cached artifacts, expired state reused as live evidence.

Mark which layers exist in this system. Layers that "shouldn't exist" but do
(especially #10) are prime suspects.

## Evidence Collection

Read code and logs, in this order:

- The agent loop and prompt-assembly code — what *exactly* is sent, per turn.
- One full failing transcript with raw tool calls and raw model output,
  captured before any shaping/rendering.
- Memory write/read paths: admission criteria, correction handling, expiry.
- Every place a second model call can fire:

```bash
rg -n "chat\.create|messages\.create|completion|invoke\(|generate\(" src/
rg -n "fallback|retry|repair|rewrite|re-?prompt|summar" src/
rg -n "must (use|call)|always call|required tool" prompts/   # prompt-only rules
```

Compare three artifacts for the same turn: what the model produced, what
the system stored, what the user saw. Any divergence names the guilty layer.

## Failure Patterns Worth Hunting

**Wrapper regression.** Bare model fine, wrapped agent wrong. Usually
contradictory instructions, duplicated context (same fact in system prompt +
history + memory + summary, possibly in conflicting versions), or a shaping
pass that mangles correct output.

**Memory contamination.** Old topics surface uninvited; user corrections
don't stick because an older memory outranks them; the agent's own past
speculation was saved and now returns as fact. Trace one contaminated answer
back to the exact memory record that fed it.

**Tool discipline failure.** "Must call search first" lives only in prompt
text, so the model sometimes answers from memory — or worse, narrates a tool
call that never executed. Check logs: does every claimed call have a real
execution record with arguments and result?

**Silent second passes.** A repair/fallback agent rewrites output without a
contract, so answers change between generation and delivery and nobody can
reproduce them. Find every model call outside the main loop and demand its
trigger, input, and authority to override.

**Rendering corruption.** Logs show a correct answer; the user sees broken
markdown, truncated JSON, or streaming fragments stitched wrongly. Diff raw
output against delivered output byte for byte.

**Stale-state reuse.** Cached plans, expired tokens, or yesterday's
distillation presented as current evidence. Check timestamps on everything
injected into context.

## Seven Diagnostic Questions

Answer each from evidence, not intuition:

1. Can the model skip a required tool and still produce a final answer?
2. Is any "must" rule enforced only by prompt wording?
3. Does content from a previous session/topic appear uninvited?
4. Is the same information injected through two or more layers?
5. Can the agent's own output be written to memory without verification?
6. Does any code path call a model outside the main loop?
7. Does delivered output ever differ from raw model output?

Every "yes" is a finding. Rank them; don't fix them in the order found.

## Writing Findings

Each finding needs: symptom the user sees, mechanism (how the layer causes
it), layer, root cause, evidence (`file:line` or log reference), and
confidence. Severity by blast radius:

- **Critical** — agent can confidently take wrong action or state false
  operational facts. Fix before release.
- **High** — frequent correctness/stability degradation. Fix this cycle.
- **Medium** — usually survives, but fragile or wasteful. Schedule it.
- **Low** — cosmetic or maintainability. Backlog.

No evidence, no finding. "Memory feels polluted" is a hypothesis; "record
#4821, written from an unverified agent claim on Mar 3, retrieved in 14 of
the last 20 sessions" is a finding.

## Fix Order (Code Before Prompts)

1. **Gate required tools in code.** If search must happen, the loop runs it
   or refuses to answer — prompt text is a request, code is a guarantee.
2. **Expose or remove hidden passes.** Every extra model call gets a named
   trigger, a contract, and logging — or gets deleted.
3. **Deduplicate context.** One fact, one layer. Corrections outrank the
   memories they correct.
4. **Tighten memory admission.** Verified facts and explicit user statements
   in; agent speculation out. Add expiry where facts decay.
5. **Make transport pass-through.** Render what the model produced; parse
   defensively; log raw vs delivered when they differ.
6. **Type the internal protocol.** Structured envelopes between layers beat
   freeform prose that downstream layers must guess at.

Re-run the original failing cases after each fix. A fix that doesn't change
the reproduction is decoration.

## Report Shape

Lead with the verdict, not compliments:

```
VERDICT: <overall health> — primary failure mode, most urgent fix
SCOPE: system, models, layers audited, time window
FINDINGS: severity-ranked, each with mechanism + evidence + fix
FIX PLAN: ordered, code-first, with expected effect per step
NOT CHECKED: layers or paths you could not inspect, and why
```

## Pitfalls

- Auditing the architecture you intended instead of the one in the repo.
- Accepting a clean current state as proof a historical incident didn't happen.
- Treating markdown prose between agents as a trustworthy protocol.
- Fixing five things at once, then being unable to say which one mattered.
- Ending with prompt tweaks when the defect is structural.

Related: `agent-introspection-debugging` for a single failing run,
`agent-eval` for measuring agent quality, `agent-security-hardening` for
trust boundaries.

Deep dive: [references/deep-dive.md](references/deep-dive.md) — detail checklist, worked examples, decision tables, verification.
