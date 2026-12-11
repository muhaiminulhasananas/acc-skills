---
name: lead-research-delivery
description: Phase 5 of lead-research-assistant — build the finished lead list document and CRM-ready CSV, with a summary and next steps.
---

# Delivery (Lead Research Assistant, Phase 5)

The list the user keeps — a document to read and a CSV to import, not just chat text.

## Inputs

- The ranked qualified list with scores from scoring.
- The per-lead strategies from outreach, including the to-verify list.
- The rejected list (names + reasons) from scoring.

## Steps

1. **Build the lead list document** (documents skill / artifact tools) with the format below, highest score first:
   - **Summary:** total leads found, high (8–10) / medium (5–7) counts, average fit score.
   - **Per lead:** name, website or place link, priority score, industry/type, size, area, why they're a good fit (2–3 reasons), target decision-maker role, tailored value proposition, outreach strategy, conversation starters, contact details with source — or "unknown".
   - **To-verify list:** every unknown contact detail, with where to check.
   - **Rejected:** names + one line why, so the user sees what was cut.
2. **Build the CRM-ready CSV** alongside it with columns: `Name,Website,Area,Type,Priority Score,Tier,Decision Maker Role,Contact,Contact Source,Value Proposition,Notes`. One row per qualified lead. Contact cells stay empty when unknown — never filled with a guess.
3. **Report back in chat:** counts, the top 3 leads by name and score, the document + CSV paths, and next steps (verify the to-verify list, start with the high tier, offer to draft the outreach messages).

## Rules

- Every figure traces to a scored lead. If a figure cannot be traced, leave it out and say so.
- The document is the working copy — if the user asks for changes, edit it, don't paste a new copy in chat.
- Offer follow-up research on the top leads and drafting outreach messages as next steps, never as part of this delivery.
