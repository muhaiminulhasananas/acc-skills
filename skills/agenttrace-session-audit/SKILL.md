---
name: agenttrace-session-audit
description: "Use when the user asks to audit an agent session trace — replay what the agent did, find wasted steps, errors, and where it went off-track — across Claude Code, Codex CLI, Qwen Code, Cline, Aider, Cursor exports, Hermes Agent, OpenCode, OpenClaw, Pi, Oh My Pi, Kimi CLI, Copilot-style logs, or generic JSON/JSONL traces, for cost, tokens, tool failures, latency, retry loops, anomalies, health, or CI gates. Do NOT use for a live price, availability, or account check, or to fix the agent's code — audit first, propose fixes separately."
---

# AgentTrace Session Audit (Muse)

Replay an agent session trace, find the waste, the errors, and the moments it
went off-track — with every finding tied to evidence you actually saw.

This skill is built from the upstream `agenttrace` project
(`luoyuctl/agenttrace`, 157 stars, MIT) and its canonical skill
`skills/agenttrace-session-audit/SKILL.md`, read in full on 2026-11-16. The
upstream skill is a single flat file: it assumes the `agenttrace` Rust binary
is on `PATH` and gives one linear command list. This version keeps that
binary as the preferred evidence source and adds what the original lacks: a
five-phase method with fixed budgets, a replay that reconstructs the step
sequence, a waste / error / drift classification, a verification gate that
kills unproven findings, and a persisted report. It never copies the upstream
file — it is a Muse-native rebuild grounded in Muse's real tools.

## When to use

- The user asks to audit a session: "why was this slow?", "what did this
  agent waste?", "where did it go off-track?", "was this run healthy?"
- The user hands over a session log, export, transcript, or JSON/JSONL trace
  and wants an operational read: spend, token burn, cache use, tool failures,
  retry loops, latency, health, anomalies.
- The user wants a CI gate on session health (`--fail-under-health`,
  `--fail-on-critical`, `--max-tool-fail-rate`).

## When NOT to use

- A single quick fact — answer directly.
- A live price, stock, availability, booking, or account check — check the
  live source directly.
- Fixing the agent's code or changing its workflow — audit first; propose
  fixes in the report and apply them only if the user asks.
- The user asked for a real-time trace viewer — this skill audits finished
  sessions, it does not stream live runs.

## Effort tiers — scale to the trace

| Tier | When | Sessions replayed | Verification |
|---|---|---|---|
| quick | One session, user wants the headline fast | 1 latest session | Spot-check the top 3 findings only; label the report a quick check |
| standard | The default: a real audit question | Up to 10 sessions, ranked by cost/duration/health | Full gate on every finding in the report |
| deep | High-stakes, contested, or a regression hunt | Up to 50 sessions + baseline comparison | Full gate + a critic read of the draft report |

Never run a deep tier on a one-session question. Never present a quick tier
as a verified audit.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. A subagent's "success" report is never evidence on
its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Collect | `skills/collect/SKILL.md` | Locate the trace, check the binary, set scope, record capability level |
| 2. Replay | `skills/replay/SKILL.md` | Rebuild the step-by-step timeline: turns, tool calls, gaps, retries |
| 3. Diagnose | `skills/diagnose/SKILL.md` | Classify waste, errors, and off-track drift; rank by severity with evidence |
| 4. Verify | `skills/verify/SKILL.md` | Re-check every finding against raw evidence; kill the unproven ones |
| 5. Report | `skills/report/SKILL.md` | Answer-first audit report, ranked fixes, CI gate command, persist to disk |

## Evidence sources — in this order

1. **The `agenttrace` binary, when installed.** Prefer it: it parses
   Claude Code, Codex CLI, Qwen Code, Cline, Aider, Cursor exports, Hermes
   Agent, OpenCode, OpenClaw, Pi, Oh My Pi, Kimi CLI, Copilot-style logs,
   and generic JSON/JSONL traces, and it reports cost, tokens, latency,
   failures, and health with explicit confidence. Check with
   `agenttrace --version` and `agenttrace --doctor` first.
2. **A trace file the user supplies** (session JSON/JSONL, export, or
   transcript). Read it with `muse.read` and analyse it directly; pass it
   to the binary with `agenttrace path/to/session-or-export.json` when the
   binary exists.
3. **Never invent a trace.** If no binary and no supplied trace exist, stop
   and say so — report what would be needed, do not fabricate metrics.

## Budgets (fixed — never exceeded without saying so)

- Sessions scanned per audit: quick 1, standard 10, deep 50.
- Steps replayed per session: max 200; beyond that, sample the first 50,
  the worst 50 by duration/failure, and the last 50 — and say so.
- Findings in the final report: max 10 ranked findings; the rest go in an
  appendix as unranked observations.
- One audit pass only. If a finding needs a second look, that is a new,
  explicitly scoped audit — never loop silently.

## Rules that never bend

- **Local and private.** Prompts, code, and session contents stay on the
  machine. Never upload logs to any external service, never paste a trace
  into a web form or search box.
- **Never invent metrics.** If a parser cannot infer cost, model, or
  latency, say which field is missing. A missing value is `unavailable`,
  never zero.
- **Capability level first.** Report the session capability level
  (`Detailed`, `Aggregate`, or `Limited`) before relying on any latency or
  step evidence. Never present `Aggregate` or `Limited` evidence as a
  complete execution trace.
- **Tool Steps are metadata-only.** No prompt, response, result, or
  tool-argument body is stored in steps — do not claim to have seen one.
- **Costs are estimates.** All cost values are estimates from a pricing
  catalog, with status `catalog_estimate`, `fallback_estimate`, or
  `unpriced_or_unknown`. Never present an estimate as provider billing.
- **Delivery evidence is a heuristic.** A Git commit overlapping a session
  window is correlation only — it does not prove authorship, merge status,
  or business value.
- **Do not install anything yourself.** If the binary is missing, give the
  user the install options (Homebrew, npm, cargo) and let them install it.
  Never run a piped install script (`curl … | sh`) — that pattern is in the
  upstream README, and this skill deliberately does not reproduce it.
- **Do not overwrite user reports** unless the user asked for that output
  path. Audit reports go to `~/workspace/audits/<slug>/` by default.
- **No passwords or tokens** in chat or in any file this skill writes, ever.
- **Approval before any outward action.** The audit itself is read-only.
  Sending the report anywhere (email, message, post) needs explicit
  approval first.
- **Language.** Deliver the report in the user's language. For the user's study
  and exam work, deliver in Bengali (Bengali script).

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, in order; phase briefs carry the
  sub-skill file path and the full task context.
- `muse.exec` — run the local `agenttrace` binary (`--doctor`,
  `--overview`, `--audit`, `--recommend`, `--latest`, `--sessions`) and
  read-only local inspection (`ls`, `wc`, `head`); never pipe-to-shell
  installs, never modify source session files.
- `muse.read` — read supplied trace files and the persisted audit outputs.
- `muse.write` — write the audit report and evidence files under
  `~/workspace/audits/<slug>/`.
- `browser.search` / `browser.open` — only to check upstream `agenttrace`
  documentation when a flag's meaning is unclear; never to upload a trace.
- `muse.memory_search` — check what is already known about the session or
  project before auditing, so repeat audits don't re-litigate settled
  findings.

## Worked example

**Standard tier.** the user: "Why did yesterday's ShopExample session take so
long?" Collect finds the binary, runs `agenttrace --doctor`, scopes to
`--range 1d --project shop-example`, records capability `Detailed`. Replay
rebuilds 87 steps: 3 long gaps, 1 retry loop of 6 identical tool calls.
Diagnose ranks the retry loop P0 (wasted ~40% of tokens), the gaps P1.
Verify kills the claim "the model was slow" (no per-call latency evidence
in this trace — marked unavailable, not zero). Report delivers a Bengali
audit: answer first, the retry loop with step numbers, the exact
`--fail-on-critical` gate command for CI, and the persisted report path.

**Example 2 — quick tier.** the user: "Was my last session healthy?" Collect
confirms the binary and scopes to the latest session only (`--latest`).
Replay rebuilds 23 steps: no retry loops, 1 failed tool call, 1 gap of 90
seconds. Diagnose ranks the failed call P2 and the gap an observation.
Verify spot-checks the top 3 findings and certifies them. Report delivers a
short Bengali note — "healthy, one failed call at step 14, nothing to fix"
— labelled plainly as a quick check, not a verified audit.
