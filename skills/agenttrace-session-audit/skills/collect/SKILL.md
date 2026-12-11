---
name: collect
description: "Use when starting an agenttrace-session-audit run, before any replay: locate the trace, check the agenttrace binary, set the scope, and record the session capability level."
---

# Collect (AgentTrace Session Audit, Phase 1)

Your job: locate the evidence and set the scope. You do no replay, no
diagnosis, and no reporting. You return a collection record the replay
phase works from.

## What you receive

The user's audit request as asked, plus any context the orchestrator has
(the session, project, or trace file the user named; today's date).

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the session or project (1–2 queries). If a
  previous audit already covered this session, note its slug, date, and
  findings — replay must not re-litigate settled findings without saying so.
- Record anything already known in your return.

### 2. Check the binary (read-only, never install)

- Run `muse.exec`: `agenttrace --version`. If it succeeds, the binary is
  the preferred evidence source.
- If it fails (not installed), do NOT install it. Record `binary: missing`
  and give the user the install options in your return (Homebrew
  `brew install luoyuctl/tap/agenttrace`, npm
  `npm install -g @zack78/agenttrace`, or cargo install from source).
  Never run a piped install script (`curl … | sh`).
- If the binary exists, run `agenttrace --doctor` and record the detected
  agent directories and any parse warnings it reports.

### 3. Locate the trace

In this order, first hit wins:

1. A file or directory the user named — verify it exists with `muse.exec`
   (`ls`, `wc -l` for JSONL). If it does not exist, stop and say the exact
   path that was missing.
2. The binary's own discovery: `agenttrace --overview` (or
   `agenttrace --sessions`) for the default local session history.
3. Nothing found — stop. Report `trace: not found`, what was checked, and
   what the user needs to supply. Never fabricate a trace.

### 4. Set the scope — fixed controls only

Use only these scope controls, and record the exact values chosen:

- `--range today|7d|30d|all` (default: the smallest range that covers the
  user's question; `today` for "yesterday's session" is wrong — use the
  range that actually contains it, and say which).
- `--project <name>` when the user named a project (e.g. ShopExample).
- `--source <agent>` when the user named an agent (e.g. `claude_code`).
- `--model-filter`, `--query`, `--health`, `--cost`, `--anomaly`, `--sort`,
  `--order`, `--limit` only when the user asked for that filter.
- Effort tier from the main skill: quick (1 session), standard (up to 10),
  deep (up to 50 + baseline comparison when the user supplied one).

Never widen the scope silently to "make the audit look bigger".

### 5. Record the capability level

For each session in scope, record its capability level before anyone
relies on its evidence:

- `Detailed` — event-level evidence exists; latency and step claims are
  usable.
- `Aggregate` — totals only; latency and step claims are NOT usable.
- `Limited` — partial evidence; say exactly which fields are missing.

If the level is not `Detailed`, later phases must mark latency/step
findings `unavailable`, never zero.

### 6. Snapshot the raw evidence (read-only)

- Run the binary's machine-readable output once and save it:
  `agenttrace --overview --range <range> -f json -o ~/workspace/audits/<slug>/overview.json`
  (use the slug the orchestrator gave you, or derive one from the project
  and date, e.g. `shop-example-2026-11-16`).
- If there is no binary, copy nothing — record the supplied trace file's
  path, size, and line count instead. Never modify a source session file.
- Record pricing confidence as reported (`catalog_estimate`,
  `fallback_estimate`, `unpriced_or_unknown`) — do not upgrade it.

## Return contract

Return exactly this, nothing else:

- **slug:** the audit slug (project + date).
- **binary:** `present <version>` or `missing` (+ install options when missing).
- **doctor:** detected agent directories and warnings (or "not run — no binary").
- **trace_source:** file/directory path, or "binary discovery".
- **scope:** range, project, source, filters, effort tier — exact values.
- **sessions_in_scope:** count + list (id, source, model, capability level).
- **capability_levels:** per session, `Detailed` / `Aggregate` / `Limited`.
- **evidence_path:** where the raw JSON snapshot was saved (or the supplied
  trace path when there is no binary).
- **pricing_confidence:** as reported, per model group.
- **already_known:** previous-audit notes, or "nothing".
- **blockers:** anything missing, or "none".

## Rules

- Read-only. This phase changes nothing except writing the raw snapshot
  under `~/workspace/audits/<slug>/`.
- No replay, no diagnosis, no conclusions — that is the next phases' job.
- If the trace is missing, stop here: return the blocker, do not guess.
- Local and private: never upload a trace anywhere, never paste it into a
  web form or search box.
