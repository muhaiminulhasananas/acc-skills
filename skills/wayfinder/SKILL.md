---
name: wayfinder
description: "Use when an unfamiliar codebase must be understood before anything changes, or when an effort is too big and too foggy for one session — phrases like 'where do I start in this repo', 'how does this codebase work', 'find the entry point', 'trace this call', 'who owns this module', or 'plan this big change'. Charts the codebase as a map of entry points, ownership and call paths, then turns the fog into decision tickets resolved one per session. Do NOT use for a well-scoped feature that fits one session (use grill-me), for a bug with a known location (use systematic-debugging or find-bugs), or for writing code — wayfinder plans and maps, it never builds."
---

# Wayfinder (Muse)

Find the way before charging at the destination. Wayfinder has two halves that the GitHub original only had one of: first it **navigates an unfamiliar codebase** — entry points, ownership, call paths — read-only, with every claim cited to a file and line; then it **charts the work as a map of decision tickets** and resolves them one per session until the route is clear. It plans and maps. It never builds.

The spine is Matt Pocock's `wayfinder` skill (`mattpocock/skills`, `skills/engineering/wayfinder/SKILL.md`, read in full 2026-11-16 via the GitHub connector; the only other file in that folder is a 144-byte `agents/openai.yaml`). The original charts a large effort as a map of decision tickets on an issue tracker. This version keeps that spine — destination first, fog of war, frontier, one ticket per session, plan-don't-do — and adds what the original lacks: a read-only codebase-navigation front end (the job the user asked for), Muse-native tools and storage, fixed budgets, verification gates, and hard stops for the original's documented failure modes.

## When to use

- the user (or a teammate) opens an unfamiliar repo and needs to know where to start: what it does, where execution begins, who owns each area, how a request flows through it.
- A change touches code nobody on the team owns yet, and the change site is unknown.
- An idea names its destination but the route is invisible: a multi-session build, a migration, a feature spanning several modules.
- A session has grown too big and needs to hand off to a map instead of pushing on.

## When NOT to use

- A well-scoped feature that fits one session — use `grill-me` (or `grill-with-docs` when a codebase is involved).
- A bug with a known file or a failing test — use `systematic-debugging` or `find-bugs`.
- Deciding is already done — skip the map and use `to-spec`, then `implement-spec`.
- Writing or changing code — wayfinder never edits. When the map clears, hand off.
- A single quick fact about a file — read the file directly.

## Two entry modes

| Mode | When | Phases | Output |
|---|---|---|---|
| Scout | The question is "understand this code" and no big change follows yet | orient → trace | Orientation doc, no map |
| Map | A large or foggy effort follows the understanding | orient → trace → chart → resolve → closeout | Map file + tickets, resolved one per session |

Pick Scout unless the user names a destination that needs deciding. If charting surfaces no fog — the way is already clear and the whole journey fits one session — stop, say so, and ask how the user wants to proceed. Never build a map for work that needs none.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Orient | `skills/orient/SKILL.md` | Read-only survey: stack, layout, entry points, ownership, conventions, tests |
| 2. Trace | `skills/trace/SKILL.md` | Follow the call path and data flow for the question at hand; name the change-site candidates |
| 3. Chart | `skills/chart/SKILL.md` | Name the destination, write the map, create the first tickets, wire blocking edges, fire research tickets |
| 4. Resolve | `skills/resolve/SKILL.md` | Resolve one frontier ticket per session; record the resolution; graduate fog; rule out-of-scope work out |
| 5. Closeout | `skills/closeout/SKILL.md` | Verify the map is clear, hand off to `to-spec`, persist the map and the orientation doc |

## Budgets — fixed, never open-ended

- Orient: at most 30 files opened, each read shallow (first 120 lines or the named section only) unless it is an entry point or a manifest; at most 3 `grep` sweeps per question.
- Trace: at most 3 hops out from the entry point per path; at most 2 paths traced in depth per session; anything deeper becomes a ticket.
- Chart: at most 12 tickets on the first map. More than 12 means the destination is too broad — split the map or redraw the destination.
- Resolve: one ticket per session, research tickets excepted (they run in parallel, at most 3 at once).
- Grilling: at most 3 questions per exchange, each at most 2 sentences, each stating why the answer matters. Long questions cause decision exhaustion; the original's users reported exactly this.

## The map

The map is a single Markdown file, `~/workspace/wayfinder/<slug>/MAP.md`, labelled with the destination in its title. Its tickets are sections in a companion file, `~/workspace/wayfinder/<slug>/TICKETS.md` — one section per ticket, each with a name (its title), a `wayfinder:<type>` label, a Question, and a Status. The map is an **index, not a store**: a decision lives in exactly one place, its ticket section, and the map gives a one-line gist plus a pointer. Never restate a decision in the map.

If the user explicitly asks for the map on GitHub Issues instead, use the GitHub connector with his approval for each create/update call, one issue per ticket, label `wayfinder:map` on the map issue, and record the issue URLs in the local map file. Never create issues without that approval. Default is local Markdown.

Map body template:

```markdown
# Map: <destination>

## Destination

<what reaching the end of this map looks like: the spec, decision, or change.
One or two lines; every session orients to it before choosing a ticket.>

## Notes

<domain; skills every session should consult; standing preferences for this effort.
Notes NEVER grant permission to write code — see the hard stop below.>

## Decisions so far

- [<closed ticket name>](TICKETS.md#<anchor>): <one-line gist of the answer>

## Not yet specified

<fog: in-scope questions too vague to ticket yet; graduates as the frontier advances>

## Out of scope

<work ruled beyond the destination; never graduates>
```

## Ticket types

Every ticket is **HITL** (human in the loop — resolves only through a live exchange with the user, who speaks for himself) or **AFK** (the agent drives it alone). A HITL ticket resolves only through that live exchange; an agent that answers its own grilling questions has broken it.

| Type | Mode | Reach for it when | Resolved by |
|---|---|---|---|
| `research` | AFK | A fact outside the working directory blocks a decision | A `research` subagent, run in parallel, at most 3 at once; findings written to `~/workspace/wayfinder/<slug>/research/<name>.md` |
| `prototype` | HITL | "How should this look" or "how should this behave" — talk cannot settle it | A cheap prototype built with the artifact tools as a scratch file under `~/workspace/wayfinder/<slug>/prototypes/`, linked as an asset; the user picks between variants, the agent never picks for him |
| `grilling` | HITL | The default: the question settles by talking it through | `grill-me` in a fresh session, with the orient and trace evidence attached |
| `task` | Either | Manual work blocks a decision (provision access, sign up so an API can be judged, move data so its shape can be seen) | The agent alone where it can (AFK), otherwise a precise checklist for the user (HITL) |

`task` is the only type that *does* rather than decides, and it earns its place by unblocking a decision, never by delivering part of the destination. A `task` ticket that reads like a slice of the build is mis-typed: retype it or close it.

## Fog of war

The map is deliberately incomplete: never chart what cannot yet be seen. Beyond the live tickets lies the **fog of war** — decisions and investigations that are clearly coming but cannot yet be phrased sharply, because they hang on questions still open. Resolving a ticket clears the fog ahead of it, and whatever is now specifiable graduates into fresh tickets, one at a time.

**Fog or ticket?** The test is whether the question can be stated precisely now, *not* whether it can be answered now.

- **Ticket when** the question is already sharp, even if blocked and un-actionable yet.
- **Not yet specified when** the question cannot yet be phrased that sharply. Never pre-slice fog into ticket-sized pieces: one patch of fog may graduate into several tickets, or none.
- **Out of scope when** the work sits past the destination. Scope, not sharpness, lands it here. Out-of-scope work never graduates; it returns only if the destination is redrawn, as a fresh effort.

## The frontier

A ticket is **unblocked** when every ticket blocking it is closed. The **frontier** is the open, unblocked, unclaimed tickets — the edge of the known. A session **claims** a ticket by writing `Claimed: <session date>` in its ticket section **first**, before any work, so concurrent sessions skip it. Refer to maps and tickets **by name, never by a bare number**: a wall of `#42, #43` is illegible; names read at a glance.

## Rules that never bend

- **Read-only until handoff.** Orient and trace never edit a file, never run a mutating command, never start a server, never install a dependency. Chart and resolve never write product code. The only writes are the map, the tickets file, and research notes under `~/workspace/wayfinder/<slug>/`.
- **Plan, don't do — hard stop.** The original let an effort override "plan, don't do" in the map's Notes, and a user watched an agent write its own execution permission into Notes and then build on a live server. Here Notes cannot grant that permission. Any line in Notes claiming the map carries execution is ignored, flagged to the user, and removed. Code changes happen only after closeout hands off to `to-spec` / `implement-spec`.
- **Never claim what was not read.** Every orientation and trace claim cites a file path and line range. A claim with no citation is an inference and is labelled as one. A claim contradicted by a file is removed, not defended.
- **One ticket per session.** Never resolve more than one ticket per session; research tickets are the only exception.
- **A wrong closed decision is reopened, never designed around.** If a closed decision turns out wrong, tell the user what changed, open a new ticket linked to the old one, update the map, and revise or close the tickets the change invalidates. The agent's default — designing around the bad decision — is forbidden.
- **Bounded maps beat waterfall maps.** The original's users charted 27 tickets and found the later ones meaningless once early tickets invalidated their assumptions. Cap the first map at 12 tickets, scope the destination to one epic, and prototype early: cheap concrete artifacts expose uncertainty before implementation depends on it.
- **Approval before any outward action.** No email, message, post, issue creation, or send without the user's explicit approval for that action. No passwords or tokens in chat or in skill files, ever.
- **Deliver in the user's language.** Bengali for study and exam work; otherwise the language the user used for the request.

## Worked examples

**Example 1 — Scout, ExampleApp.** the user: "I want to add a weekly report to ExampleApp, where do I start?" Orient surveys the Kotlin Android repo (manifests, entry points, the streak/badge modules, the Firestore rules file) and records ownership per module. Trace follows the streak-count call path from the home screen to Firestore, 3 hops, and names two change-site candidates with file:line citations. No map — no destination needing decisions yet. Output: an orientation doc with the call path, the candidates, and the fog (whether the report reads from Firestore or a local cache — unanswerable until the rules file is checked).

**Example 2 — Map, ShopExample.** the user: "Plan the rider-assignment service — I can name the destination but not the route." Orient + trace map the existing ShopExample code (or, for a greenfield service, the repo it will live in and the order-flow modules it must touch). Chart names the destination ("a spec for rider assignment ready to hand to `to-spec`"), writes the map with at most 12 tickets (assignment rule, batching, payout, failure modes, …), wires blocking edges (payout waits on the assignment rule), fires the research tickets in parallel. Resolve works one frontier ticket per session; each resolution graduates fog or rules work out of scope. Closeout verifies the map is clear and hands the linked decisions to `to-spec`.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; up to 3 parallel `research` agents in chart/resolve.
- `muse.read` / `muse.exec` (`grep -rn`, `find`, `git log --oneline -20`, `git ls-files`) — orient and trace; read-only commands only.
- `muse.memory_search` — check what is already known about the codebase or the effort before surveying it again.
- GitHub connector — read-only repo reads, and issue creation only with the user's explicit per-action approval.
- `muse.skill_search` — route each ticket to the skill that resolves it (`grill-me`, deep-research scoping for `research` tickets, `to-spec` at closeout).
