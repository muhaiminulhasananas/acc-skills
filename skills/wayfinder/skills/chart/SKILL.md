---
name: chart
description: "Phase 3 of wayfinder — name the destination and chart the map: destination, fog, frontier and at most 12 decision tickets with blocking edges, then fire research tickets in parallel. Use after orient and trace, when a large or foggy effort needs a map."
---

# Chart (Wayfinder, Phase 3)

Your job: turn orientation and trace into a map the user can work through one session at a time. Charting is one session's work; it hand-resolves nothing.

## What you receive

The orient return, the trace return, and the user's loose idea or destination.

## Steps

### 1. Name the destination — first, before any ticket exists

- Grill the user breadth-first to pin down what the end of this map looks like: a spec to hand off, a decision to lock before planning starts, or a change made in place.
- Grilling budget: at most 3 questions per exchange, each at most 2 sentences, each stating why the answer matters. Never ask a question the user already answered.
- The destination fixes the scope, so it is settled first. Write it in one or two lines.

### 2. Map the frontier — breadth-first, not deep

- Grill again across the whole space rather than deep on any one thread, surfacing the open decisions and the first steps takeable now.
- **If this surfaces no fog** — the way to the destination is already clear and the whole journey fits one session — stop. Say so, and ask the user how he wants to proceed. Never build a map for work that needs none.

### 3. Create the map file

- Write `~/workspace/wayfinder/<slug>/MAP.md` from the template in the main skill: Destination and Notes filled in, Decisions-so-far empty, the fog sketched into **Not yet specified**, out-of-scope work in **Out of scope**.
- Notes name the skills every session should consult. Notes NEVER grant permission to write code — any such line is refused on sight.

### 4. Create the tickets you can specify now

- Write `~/workspace/wayfinder/<slug>/TICKETS.md`: one section per ticket, each with a name (its title), a `wayfinder:<type>` label (`research`, `prototype`, `grilling`, `task`), a Question sized to one session, and Status `open`.
- **Cap: at most 12 tickets.** More than 12 means the destination is too broad — split the map or redraw the destination, and say which you did.
- Every ticket's Question must read as a question. A ticket that reads "build the X" is mis-typed or belongs downstream of the map: retype it as the decision it blocks, or drop it.
- `task` tickets earn their place only by unblocking a decision, never by delivering part of the destination.

### 5. Wire blocking edges in a second pass

- Tickets need their names before they can reference each other, so cross-references are written after all tickets exist — never as placeholders.
- A ticket is blocked when another ticket's answer is needed first. Record blocking as `Blocked by: <ticket name>` in the ticket section. Wiring sorts tickets into the frontier and the blocked.

### 6. Fire the research tickets

- For each `research` ticket, spawn one subagent with a fresh context, briefed with the ticket's Question plus the orient/trace evidence it needs. At most 3 in parallel.
- Each research agent writes its findings to `~/workspace/wayfinder/<slug>/research/<name>.md` and returns a one-line finding. It opens no pull request and merges nothing.
- Research tickets resolve in parallel; every other type resolves one per session in the resolve phase.

### 7. Stop

- Report the destination, the ticket count, the frontier (names, in order), and the fog. Charting hand-resolves nothing — not even a ticket that looks trivial.

## Return contract

Return exactly this, nothing else:

- **destination:** one or two lines, as written in the map.
- **map_file:** path to `MAP.md`.
- **tickets_file:** path to `TICKETS.md`.
- **ticket_count:** number created (at most 12).
- **frontier[]:** open, unblocked, unclaimed ticket names, in order.
- **blocked[]:** ticket names with what blocks each.
- **fog[]:** patches left in **Not yet specified**.
- **out_of_scope[]:** work ruled out, with one line why each.
- **research_fired[]:** research ticket names and their agent status.

## Rules

- Never resolve a ticket while charting. Never write product code.
- Never chart what cannot yet be seen — fog stays fog until a resolution sharpens it.
- A destination scoped to one epic beats a sprawling "implement V1": maps scoped to one epic stay current; sprawling maps rot when early answers invalidate later tickets.
- If the user asked for GitHub Issues instead of local files, create them only with his explicit per-action approval, and record the issue URLs in the map file.
