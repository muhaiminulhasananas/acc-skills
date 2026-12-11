---
name: lead-research-assistant
description: "Find and qualify high-quality leads for a product, service or startup — define the ideal customer profile, search target companies and local businesses, score each lead 1-10 with evidence, and deliver a prioritised lead list with contact strategies and a CRM-ready CSV. Use when the user wants leads, prospects, target companies, shops or partners to sign up, or an outreach strategy. Never invents contact details — unknown contacts go on a to-verify list."
---

# Lead Research Assistant (Muse)

Find the right leads, qualify them honestly, and hand over a list the user can actually act on — with a contact strategy for each one.

## When to use

- The user wants leads, prospects, target companies, or partners for a product, service, or startup.
- Building a sign-up list for a launch — e.g. local shops, pharmacies, restaurants in an area.
- Preparing sales or business-development outreach.

## When NOT to use

- The user only wants one company looked up (a single search — just do it).
- Competitor research without an outreach goal (use competitor-scout / deep-research instead).
- Writing the outreach messages themselves after leads exist (do that directly once the list is delivered).

## The loop

1. **Profile** — the business + its ideal customer profile (ICP), in writing.
2. **Search** — find target companies and local businesses with evidence.
3. **Score** — fit score 1–10 per lead, ranked, weak fits rejected.
4. **Outreach** — contact strategy per lead; never invent a contact detail.
5. **Deliver** — lead list document + CRM-ready CSV + next steps.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order — each one needs the previous result. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Profiling | `skills/profiling/SKILL.md` | Business, value prop, ICP — ask once for what's missing |
| 2. Searching | `skills/searching/SKILL.md` | Target companies (web) + local businesses (places) with evidence |
| 3. Scoring | `skills/scoring/SKILL.md` | Fit score 1–10, tiers, ranking, rejects |
| 4. Outreach | `skills/outreach/SKILL.md` | Decision-maker role, value prop, conversation starters |
| 5. Delivery | `skills/delivery/SKILL.md` | Lead list doc + CSV, summary, next steps |

## Rules that never bend

- **Evidence or it did not happen.** Every lead carries its source — a URL, a place record, or a named observation. A lead with no evidence is unverified, never a finding.
- **Never invent contact details.** No guessed emails, phone numbers, or decision-maker names. A real detail comes from a tool result or the user; anything unknown goes on the to-verify list.
- **Never pad the list.** If the user asked for 20 leads and only 12 genuinely qualify, deliver 12 and say so. A padded list wastes the user's outreach.
- **Score before you strategise.** No outreach plan for a lead that has not been scored.
- **Local first.** For local prospecting, name only places a tool returned; never invent a location or a shop.
- **Deliver the list, not just chat.** The finished lead list lives in a document + CSV the user can keep and import.
