---
name: context-compression-summarise
description: "Phase 3 of context-compression — write the summarise-then-verify draft: summarise only the newly finished span and merge it anchored-iterative into the checkpoint, applying the drop-vs-keep rules. Use when the ledger phase has returned and the checkpoint skeleton is ready to fill."
---

# Summarise (Context Compression, Phase 3)

Your job: turn the newly finished span into a structured summary and merge it into the checkpoint — without touching the existing summary. You produce a draft. The verify phase decides whether it becomes the checkpoint.

## What you receive

The ledger return (checkpoint path, cycle number, ledger entries, artifact index), the triage return (method, tier, budget, stop conditions), and the newly finished span (not the whole history — only what is new since the last checkpoint).

## Steps

### 1. Confirm the span boundary

- Read the checkpoint to find where the last cycle ended. Summarise only the new span. If no checkpoint exists, the span is the whole session.
- If the method is regenerative (triage picked it), summarise the full checkpoint instead — and record in the checkpoint header that this cycle was regenerative, so the next cycle must be anchored iterative.

### 2. Draft the structured summary

- Use the checkpoint template's fixed sections: Session Intent, Current State, Next Steps, Open Questions, Risks, What Was Dropped, What Was Not Checked. Adapt sections to the job's domain (a debugging job needs "Root Cause" and "Error Messages"; an audit needs "Mismatches" with plan-vs-form pairs) — the structure matters more than the exact section names.
- Apply the drop-vs-keep rules from the main skill:
  - KEEP VERBATIM: identifiers, numbers, decisions + rationale, open questions, pending approvals, user quotes and user-chosen wording, paths to durable records, active constraints.
  - DROP: greetings, acknowledgements, repeated status pings, dead-end explorations with no outcome, superseded drafts (once the final is recorded), tool-call chatter.
  - CONDENSE: reasoning chains to conclusion + one-line rationale + source pointer; long tool outputs to outcome + `file:line` or URL.
- Code and prose compress differently: summarise prose aggressively; preserve code blocks and structured data verbatim.
- Tag every merged entry with its cycle number (`[cycle N]`), so drift can be traced later.
- Bengali delivery for study/exam work: checkpoint summaries for HSC Chemistry packs and other exam work are written in Bengali.

### 3. Merge anchored-iterative — never regenerate

- Merge the new summary into the existing checkpoint sections; deduplicate by file path and decision identity (the ledger's entry numbers are the dedup keys for decisions).
- Never re-summarise the existing summary. Never rewrite the preamble. Never rewrite the ledger — append only.
- If the merged checkpoint exceeds the tier's size budget, cut dropped-category content first. Never cut keep-category content to fit a budget. If it still exceeds the budget, report the overrun in your return instead of cutting keep-category content.

### 4. Mark the draft honestly

- Keep the file header as `Status: DRAFT — summarise-then-verify not yet run` until verify passes.
- List, in the "What Was Not Checked" section, every claim in your draft you could not confirm against a source file or tool result. An unconfirmed claim stays in that list; it does not become a finding.

## Return contract

Return exactly this, nothing else:

- **checkpoint_path:** full path.
- **cycle:** cycle number.
- **method_used:** anchored iterative / regenerative (must match triage, or state why it changed).
- **sections_filled:** the section names written or merged.
- **entries_tagged:** count of entries tagged `[cycle N]`.
- **size:** checkpoint size in pages (estimate) vs the tier budget; overrun reported, not hidden.
- **unconfirmed_claims:** the list from "What Was Not Checked", or "none".
- **ready_for_verify:** yes/no.

## Rules

- Summarise only the new span. Re-summarising the old summary is how detail dies.
- A number you round is a number you fabricate. Copy numbers verbatim or mark them unconfirmed.
- Never present the draft as verified — the header says DRAFT until the verify phase flips it.
- If the span contains a contradiction (two turns disagree on a fact), record both sides with sources and flag it for verify — never pick one silently.
