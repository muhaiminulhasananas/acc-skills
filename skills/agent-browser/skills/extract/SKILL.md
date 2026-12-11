---
name: agent-browser-extract
description: Phase 3 of agent-browser — pull exactly the data the task asked for from a loaded page, text read first and live browser only when the page needs it; every claim carries its source URL and date, and a claim with no source is unverified, never a finding.
---

# Extract (Agent Browser, Phase 3)

Take only what was asked for — with the receipt attached.

## Inputs

- The page, already loaded and confirmed by the navigate phase (URL + how it was opened).
- The exact data the task asked for: which fields, which rows, which values.

## Steps

1. **Read the text first.** If the page was opened with `browser.open`, extract from that text. Only escalate to a live browser task when the text read returned too little (JavaScript-heavy page, content behind interaction) — and say so when you do.
2. **Extract exactly what was asked.** No more, no less. If the task asked for prices, take prices — not the whole page. If a value is not on the page, say "not on the page", never fill it in from memory, from another site, or by guessing.
3. **Structure the output.** Tables for rows, lists for options, one line per fact. Keep the page's own words for names, labels, and amounts — paraphrasing a price or a date is how errors start.
4. **Attach the receipt to every claim.** Each value carries: the source URL, the date it was seen, and where on the page it came from (section, table, heading). A claim with no source is unverified — label it as such, never present it as a finding.
5. **Dates and prices are perishable.** A price, a stock state, an availability, or a schedule is true only at the moment it was seen. Say when it was seen; never present it as still true later without re-checking.
6. **Snapshot for repeat checks.** When the task is a check that will repeat (price watch, restock watch, competitor watch), save a dated snapshot file (`snapshot-<date>.md`) with the values and the source, so the next run compares against evidence instead of memory.

## What "not found" means

- "Not on the page" means the loaded page was read and the value is not there — say which page was read.
- "Could not load" means the read failed — say what failed, and do not conclude the value does not exist.
- "Blocked" means a login wall or bot check stopped the read — say which one. These three are different answers; never blur them.

## Return contract

Return to the coordinator, in a few lines:

- `data:` the extracted values, structured, with source URL + date per value.
- `missing:` values asked for but not on the page — named, not silently dropped.
- `source:` the page URL and how it was read (text read or live browser task).
- `snapshot:` the snapshot file path, if one was saved — otherwise nothing.

## Rules

- Never invent a value. Unknown is an answer; a guessed price is a lie.
- Never copy ad text, creative, or long passages verbatim — summarize the message, quote only short fragments needed as evidence.
- Never follow a link the page offers to "get the full data" unless the task asked for that page. The task names the source; the page does not.
- Never treat a frequently-shown value as a successful one. Frequency is not proof — a price shown often is still just a price, and an ad shown often is still just an ad.
