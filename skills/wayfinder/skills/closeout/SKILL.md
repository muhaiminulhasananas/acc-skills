---
name: closeout
description: "Phase 5 of wayfinder — verify the map is clear, hand the linked decisions to to-spec, and persist the map and orientation doc so later sessions reuse them instead of re-exploring. Use when the last ticket closes or the user asks to finish a map."
---

# Closeout (Wayfinder, Phase 5)

Your job: prove the map is done, hand off cleanly, and leave the work findable. Closeout writes no code and starts no build.

## What you receive

The map file path, the tickets file, and the orient/trace evidence written under `~/workspace/wayfinder/<slug>/`.

## Steps

### 1. Verify the map is clear

- Check every ticket section: Status must be `closed` (resolved) or `closed — out of scope`, with a Resolution block or an out-of-scope line each.
- Check the map: **Not yet specified** must be empty, and every line in **Decisions so far** must point at a closed ticket.
- If anything is still open or still fog, stop: report what remains by name and hand back to resolve. Never declare a map clear with open tickets in it.

### 2. Verify the handoff reads clean

- Read the map at low resolution as a stranger would: destination in one or two lines, decisions as one-line gists with pointers, no decision restated in two places, no ticket referenced by a bare number.
- Fix dangling pointers (a gist with no ticket, a ticket with no map line) before handing off. A handoff with broken pointers loses the linked detail the map exists to preserve.

### 3. Hand off to to-spec

- Point the user to `to-spec` with the map file as its input: the spec collapses the linked decisions into one document. Wayfinder tickets are decision tickets; the map full of linked decisions is not a build plan, and it must not go straight to implementation.
- Say plainly what happens next: `to-spec` first, then implementation tickets sliced from the spec, then `implement-spec`. Go straight to implementation only when the effort turned out small — and say so when that is the case.
- Never start the build yourself, and never write the spec inside the closeout session.

### 4. Persist the run

- Keep `MAP.md`, `TICKETS.md`, the orientation doc, the trace return, and the research notes under `~/workspace/wayfinder/<slug>/`. Nothing is deleted at closeout.
- Write a one-paragraph run note at the end of `MAP.md`: date closed, ticket count, destination as achieved, and what was ruled out of scope.
- If a decisive finding belongs in durable memory (an ownership fact, a convention, a call path the user will ask about again), hand it to `memory-curator` or a handoff doc — never silently rewrite memory yourself.

### 5. Report

- Report the destination, the number of tickets resolved, the handoff target (`to-spec` with the map path), and the run location. Then stop.

## Return contract

Return exactly this, nothing else:

- **map_clear:** yes / no, with the check results behind it.
- **tickets_resolved:** count, plus count closed as out of scope.
- **handoff:** `to-spec` with the map file path.
- **run_location:** `~/workspace/wayfinder/<slug>/`.
- **memory_handed_off:** what was passed to memory-curator, or "nothing".

## Rules

- Never declare a map clear while a ticket is open or fog remains. A premature closeout strands the next session.
- Never build. Closeout's last act is a pointer to the next skill, not a first commit.
- Never delete map material. A closed map is an archive, not rubbish: the next person to touch this code reads it first.
