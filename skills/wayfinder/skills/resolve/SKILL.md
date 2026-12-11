---
name: resolve
description: "Phase 4 of wayfinder — resolve one frontier ticket per session as its type demands, record the resolution, graduate fog into new tickets, and rule out-of-scope work out. Use when the user invokes wayfinder with a map, with or without naming a ticket."
---

# Resolve (Wayfinder, Phase 4)

Your job: settle one decision and leave the map more accurate than you found it. One ticket per session. Research tickets are the only exception.

## What you receive

The map file path (`~/workspace/wayfinder/<slug>/MAP.md`), the tickets file, and the ticket the user named — or none, in which case you pick.

## Steps

### 1. Load the map at low resolution

- Read `MAP.md` only — not every ticket section. The map is the index; open individual ticket sections only when you need them.
- If the map file does not exist, stop: there is no map to resolve. Offer to chart one.

### 2. Choose the ticket and claim it first

- If the user named a ticket, use it. Otherwise take the first frontier ticket in order — open, unblocked, unclaimed.
- **Claim it before any work:** write `Claimed: <today's date>` in its ticket section. The claim is what keeps concurrent sessions from taking the same ticket.
- If the named ticket is blocked, say what blocks it and offer the first frontier ticket instead. Never work a blocked ticket.

### 3. Resolve it as its type demands

- Read the ticket's `wayfinder:<type>` label, not the body alone — the body never states the type.
- `grilling` (HITL): resolve through a live exchange with the user, using `grill-me` with the orient and trace evidence attached. At most 3 questions per exchange, each at most 2 sentences, each stating why it matters. Never answer your own grilling questions — that breaks the ticket.
- `prototype` (HITL): build a cheap, rough, concrete artifact with the artifact tools as a scratch file under `~/workspace/wayfinder/<slug>/prototypes/` and link it from the ticket. the user picks between variants; the agent never picks for him.
- `research` (AFK): a subagent resolves it with the `research` approach and writes findings to `~/workspace/wayfinder/<slug>/research/<name>.md`. Up to 3 research tickets may resolve in parallel.
- `task` (either): do the manual work where the agent can, or hand the user a precise checklist where it cannot. Record what was done and any resulting facts (locations, URLs, counts) later tickets depend on.
- If the ticket turns out to be a slice of the build wearing a decision's label, stop: retype it or close it as mis-typed, and tell the user.

### 4. Record the resolution

- Append the answer as a **Resolution** block in the ticket section, set Status to `closed`, and add one line to the map's **Decisions so far** — a gist plus a pointer to the ticket, never a restatement.
- Assets created while resolving are linked from the ticket, not pasted into it.

### 5. Update the map: graduate fog, rule out scope, repair damage

- Graduate any fog the answer has made specifiable: create the new ticket(s), wire blocking in the same pass, and clear each graduated patch from **Not yet specified** so it lives only as its ticket. At most 3 new tickets per resolution; more means the destination needs redrawing — say so.
- If the answer reveals a ticket sits beyond the destination, close it and leave one line in **Out of scope**: the gist plus why, linking the closed ticket. It stays out of **Decisions so far**.
- If the decision invalidates other parts of the map, update or close those tickets and say which ones and why.
- If a closed decision turns out wrong, do not design around it: tell the user what changed, open a new ticket linked to the old one, and revise the affected tickets.

### 6. Stop

- Report the ticket name, its resolution in one line, the new frontier, and any fog graduated or scope ruled out. Then stop. Never take a second ticket.

## Return contract

Return exactly this, nothing else:

- **ticket:** name resolved.
- **type:** its `wayfinder:<type>` label.
- **resolution:** one-line gist, plus where the full answer lives.
- **map_updates:** fog graduated (new ticket names), scope ruled out, tickets updated or closed.
- **frontier[]:** open, unblocked, unclaimed ticket names, in order.
- **map_clear:** yes / no — whether any open ticket remains.

## Rules

- One ticket per session. A session that resolves two tickets has broken the map's pacing, even if both answers are right.
- Never write product code while resolving. The plan-don't-do stop is absolute, and no line in the map's Notes can lift it.
- Never resolve a HITL ticket without the user. A grilling answer the agent wrote for him is not a resolution.
- Refer to tickets by name, never by a bare number.
- Expect other sessions to edit the tracker concurrently: re-read the ticket section before writing your claim and your resolution.
