# Agent architecture audit deep dive: 12 layers, phases, report schema

## Detail checklist (all must be handled)

1. Activate: before production release of any agent/LLM feature; tool
   calling, memory, multi-step workflows; degradation after wrapper layers;
   "agent getting worse" / "tools are flaky"; playground fine, wrapper
   broken; >15 minutes debugging without root cause; new prompt/tool/memory
   layers; inconsistent agents; fine yesterday, hallucinating today;
   suspected hidden repair/retry loops.
2. Not for: general code debugging (`agent-introspection-debugging`), code
   review (language reviewers), security scanning (`security-review`),
   benchmarking (`agent-eval`), writing features. Related also:
   `autonomous-agent-harness`, `agent-harness-construction`.
3. All 12 layers examined or explicitly excluded with reason (table below).
4. Five failure patterns hunted: wrapper regression, memory contamination,
   tool discipline failure, rendering/transport corruption, hidden layers.
5. Four phases: scope → evidence → failure mapping → fix strategy.
6. Findings carry symptom, mechanism, source layer, root cause, evidence
   reference, confidence 0.0–1.0; severity-ranked; no compliment-led intro.
7. Fix order code-first (below); anti-patterns avoided (below).
8. Structured report emitted in the schema shape (below) when a durable
   artefact is wanted.

## The 12-layer stack

| # | Layer | Typical corruption |
|---|---|---|
| 1 | System prompt | Conflicting instructions, bloat |
| 2 | Session history | Stale context from previous turns |
| 3 | Long-term memory | Cross-session pollution, old topics resurfacing |
| 4 | Distillation | Compressed artefacts re-entering as pseudo-facts |
| 5 | Active recall | Redundant re-summary wasting context |
| 6 | Tool selection | Wrong routing, required tools skipped |
| 7 | Tool execution | Hallucinated execution — claimed, never ran |
| 8 | Tool interpretation | Output misread or ignored |
| 9 | Answer shaping | Format corruption in final response |
| 10 | Platform rendering | UI/API/CLI mutates valid answers in transport |
| 11 | Hidden repair loops | Silent fallback/retry second LLM pass |
| 12 | Persistence | Expired state/cached artefacts reused as live evidence |

## Phases in detail

**Scope:** target system, entrypoints, model stack/providers, reported
symptoms, time window (when did it start — correlate with deploys), layers
in scope. **Evidence:** agent loop, tool router, memory admission, prompt
assembly; session traces and tool-call records; prompt templates, tool
schemas, provider settings; memory files/SOPs/archives. Search patterns:
prompt-only tool requirements (`must.*tool|required.*call` in markdown),
unvalidated tool execution (`tool_call|toolCall|tool_use`), hidden LLM
calls (`completion|chat.create|messages.create|llm.invoke`), memory
admission without correction priority, fallback/retry/repair loops, silent
output mutation (`mutate|rewrite.*response|transform.*output`). **Mapping:**
one row per finding with the six fields above. **Fix order:** 1 code-gate
tool requirements; 2 remove/narrow hidden repair agents (explicit
contracts); 3 reduce context duplication across prompt+history+memory+
distillation; 4 tighten memory admission (user corrections outrank agent
assertions); 5 tighten distillation triggers; 6 reduce rendering mutation
(pass-through); 7 typed JSON envelopes instead of freeform prose internally.

## Severity and diagnostics

Critical = confidently wrong operational behaviour, fix before release.
High = frequent correctness/stability degradation, fix this sprint. Medium
= fragile/wasteful, next cycle. Low = cosmetic/maintainability, backlog.
Quick questions (yes = finding): required tool skippable? old content in
new turns? same info in prompt AND memory AND history? second LLM pass
before delivery? output differs generation vs delivery? "must use tool"
only in prompt text? agent monologue can become persistent memory?

Anti-patterns: blaming the model before falsifying wrapper regression;
blaming memory without showing the contamination path; letting a clean
current state erase a dirty historical incident; trusting markdown prose as
internal protocol; accepting prompt-text tool rules code never enforces.

## Report schema (shape)

```json
{ "schema_version": "agent-architecture-audit.report.v1",
  "executive_verdict": {"overall_health": "high_risk",
    "primary_failure_mode": "…", "most_urgent_fix": "…"},
  "scope": {"target_name": "…", "model_stack": ["…"], "layers_to_audit": ["…"]},
  "findings": [{"severity": "critical|high|medium|low", "title": "…",
    "mechanism": "…", "source_layer": "…", "root_cause": "…",
    "evidence_refs": ["file:line"], "confidence": 0.0, "recommended_fix": "…"}],
  "ordered_fix_plan": [{"order": 1, "goal": "…", "why_now": "…",
    "expected_effect": "…"}] }
```

## Worked mini-audit

Symptom: agent cites last week's prices. Bare model: correct. Trace shows
layer 4 distillation summary ("prices as of…") re-injected at layer 5 every
turn, outranking fresh tool output (layer 8). Finding: high, confidence
0.9, evidence = summary record + injection code. Fix order: expire
distillations with timestamps (persistence), stop re-summary when tool data
is present, add regression case. Verify: replay the failing transcript;
price now sourced from tool result; repeat after a simulated week-old
summary is planted.
