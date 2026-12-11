---
name: lead-research-searching
description: Phase 2 of lead-research-assistant — find target companies on the web and local businesses via places, recording the evidence for every candidate.
---

# Searching (Lead Research Assistant, Phase 2)

Find candidates with evidence attached — a name without a source is not a lead yet.

## Inputs

- The written ICP + value proposition from profiling.

## Steps

1. **Target companies (web):** `browser.search` with 2–3 phrasings per ICP slice (industry + area, pain point + area, technology + area). Look for signals of need: job postings, recent news, funding/expansion, hiring, tech stack, complaints or gaps the product fills.
2. **Local businesses (places):** for shop/partner prospecting, `browser.search` discovers places by category + area (one search per area — never one search for several areas). Then `/opt/hatch/bin/places details <place_id> --summary` for the shortlist — name, address, categories, hours, rating, phone, links when present. Never invent a location; if no location is available, ask the user.
3. **Record evidence per candidate:** name, what kind of business it is, area, and the source (search-result citation or place record). Skip permanently/temporarily closed places unless the user asked for them.
4. **Deduplicate** by name + area before handing over — the same shop under two spellings is one candidate.

## Return contract

Return to the coordinator, one line per candidate:

- `name`, `type`, `area`, `evidence:` (source + what was seen), `signal:` (why it might need the product).

## Rules

- Name only places and companies a tool returned. Never derive coordinates from a name, never pair a place ID with details from another record.
- A candidate with no evidence goes on the list as "unverified", never as a qualified lead.
- Stop when the list is big enough to score — searching forever is not diligence. If the user asked for 20, aim for ~25 candidates so scoring can reject the weak ones.
