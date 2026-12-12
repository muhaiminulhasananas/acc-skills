---
name: token-card
description: "Generate a shareable SVG stat card of local AI coding-agent usage — total tokens, equivalent API cost, streak, per-agent split — from Claude Code, Codex, Gemini CLI, and OpenCode session logs, and commit it into the repo for the README. Use when someone wants a usage figure or activity card in their README."
---

# Token Card

A small, honest badge of how much AI assistance went into a project: rendered from the session logs already on the machine, written as an SVG file the README can embed. It is a committed artifact, regenerated on demand — not a live service.

## What the card shows

- Total tokens across detected agents, with the split per agent (Claude Code, Codex, Gemini CLI, OpenCode — whichever have local logs).
- Equivalent API cost: tokens priced at published per-model rates, labeled as an *estimate*. Subscription usage isn't billed per token; the card must not imply it was.
- Current activity streak (consecutive days with sessions) and the date range covered.
- Generated-on date, so a stale card looks stale.

## Workflow

1. **Locate logs.** Check each agent's conventional local log/session directory. Report which agents were found and which weren't — a card silently missing an agent understates usage. Never upload logs anywhere; all parsing is local, and the card contains aggregates only, never prompt content, file paths, or project names from sessions.
2. **Aggregate.** Sum input/output tokens per agent and model where the logs distinguish them. Deduplicate by session ID — resumed sessions often appear in multiple log files and double-counting is the classic bug here.
3. **Price.** Apply current published rates per model; if a model is unknown, count its tokens but exclude it from cost with a footnote, rather than guessing a rate. Note the pricing date on the card or in the commit message, since rates change.
4. **Render SVG.** Self-contained: no external fonts, images, or scripts (GitHub strips scripts and blocks external resources in README SVGs anyway). Fixed dimensions, text as text, works on light and dark backgrounds — use a background rect rather than assuming the page color.
5. **Place and reference.** Write to a stable path (e.g. `assets/token-card.svg`) and add/update the README embed: `![AI usage](assets/token-card.svg)`. Regeneration overwrites the same file so the README never needs editing again.
6. **Commit** if the user wants it committed, with a message noting the totals and date. Don't commit unprompted — the card reveals usage patterns some people consider private.

## Example output summary

```text
Agents found: Claude Code, Codex (Gemini CLI, OpenCode: no local logs)
Sessions: 214 (2026-09-02 → 2026-12-11), streak: 12 days
Tokens: 48.2M total (Claude Code 39.1M, Codex 9.1M)
Equivalent API cost: ~$612 at Dec 2026 published rates (estimate)
Wrote assets/token-card.svg; README embed updated.
```

## Verification gate

- Totals reconcile: per-agent numbers sum to the headline total; session count matches deduplicated IDs.
- SVG renders standalone (open it directly) and in the README preview, on both themes.
- No prompt text, paths, or other private log content in the SVG — grep the file for anything beyond aggregates.
- Cost labeled as estimate with its pricing basis.

## Pitfalls

- Double-counting resumed/continued sessions across log files.
- Presenting equivalent cost as money actually spent.
- External resources in the SVG that GitHub will strip, leaving a broken card.
- Committing the card (or worse, raw logs) without the user's explicit go-ahead.
- Stale card presented as current — always stamp the generation date.

## Deep reference

### Log sources per agent

Each agent stores session data locally in its own format/directory (home-directory config folders, JSONL transcripts, SQLite stores). Discovery approach: check the conventional locations for Claude Code, Codex, Gemini CLI, and OpenCode; parse defensively (skip malformed lines/records, count what was skipped); extract per-session: id, timestamps, model, input tokens, output tokens, cache tokens where reported. Formats change between agent versions — version-tolerant parsing (optional fields, unknown-field tolerance) and a sanity check on totals (orders of magnitude) before rendering. Report per-agent: found/not found, sessions parsed, records skipped.

Privacy boundary: logs contain prompts, code, file paths. The card pipeline reads them locally and emits aggregates only. Never include session titles, project paths, or prompt excerpts on the card or in commit messages. If the user runs the card generation in a shared/CI environment, warn that logs there may include other people's sessions.

### Aggregation rules

- Dedupe by session ID across files (resumed/continued sessions, copied logs).
- Token categories: input, output, cache-read, cache-creation where available; headline total = input + output (+ cache if the agent counts it that way — state the convention on the card or in the summary, since agents differ).
- Date range: first to last session; streak: consecutive calendar days (local timezone) with ≥1 session, ending today or yesterday (a streak not yet extended today isn't broken until day end — decide and state).
- Per-agent and per-model splits; unknown models counted in tokens, excluded from cost with footnote.

### Cost estimation

Price per model from published API rates (input/output/cache priced differently). Equivalent cost = Σ tokens×rate. Label: "equivalent API cost (estimate)" + pricing date. Subscription plans (flat monthly) mean actual spend differs — the card must not claim otherwise. If rates can't be verified current, show tokens only and omit cost rather than publishing stale prices. Round cost sensibly ($612, not $612.483).

### SVG rendering details

Fixed viewBox (e.g. 480×160), background rect (works on light/dark README themes), system font stack (`font-family="system-ui, sans-serif"` — no webfonts, GitHub strips external refs), text elements with tabular numbers where possible, per-agent bars or segments with a legend, generation date + date range in small print. No scripts, no external images, no links inside the SVG (GitHub sanitizes). Escape XML entities in any dynamic text. Keep file small (<20KB typical). Alt text in the README embed carries the headline numbers for screen readers: `![AI usage: 48.2M tokens across Claude Code and Codex, updated 2026-12-11](assets/token-card.svg)`.

### Placement and regeneration

Stable path (`assets/token-card.svg` or repo convention), README embed added once. Regeneration overwrites in place; commit message includes totals + date for history. Automation option: a local script/alias the user runs before releases — do not wire it into CI that would need access to personal logs, and don't schedule commits without explicit instruction. If numbers drop between generations (log rotation/cleanup), that's explainable — note log retention as the cause rather than letting it look like an error.

### Verification detail

Reconcile: agent splits sum to total; session count matches deduped IDs; date range matches min/max timestamps; streak recomputed independently. Render check: open SVG directly + README preview, light and dark. Grep SVG for path-like strings, usernames, project names — aggregates only. Cost math spot-check one model by hand.

### Anti-patterns

Double-counted resumed sessions · cost presented as actual spend · external resources in SVG · committing without consent · raw logs committed "for transparency" (privacy incident) · stale card without date · silently missing an agent whose logs exist in a non-default location (ask/report search paths).
