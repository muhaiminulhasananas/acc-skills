---
name: improve-codebase-architecture
description: "Scan a codebase for deepening opportunities — shallow modules that could become deep ones — and present them as a visual report, then walk the user through whichever candidate they pick. Use when a codebase feels hard to change or test, before a big build (point it at the spec), for a brownfield audit of a large unstructured repo, or for routine upkeep every few days. Do NOT use when something specific is broken (use code-review or a bug fix instead), to design a module already chosen (use karpathy), or to change code — this skill never changes code, it only surveys and proposes."
---

# Improve Codebase Architecture (Muse)

Surface architectural friction and propose **deepening opportunities**: refactors that turn shallow modules into deep ones. The aim is testability and AI-navigability. The run produces a report and a conversation — no code changes. The refactor happens later, in a separate session, through the normal build flow.

## The vocabulary (self-contained — no outside skill needed)

- **Module** — a unit with an interface and an implementation. Never "component", "service", or "layer".
- **Interface** — the surface callers use. Never "API" or "signature".
- **Depth** — how much behaviour sits behind how small an interface. A **deep** module hides a lot behind a little; a **shallow** module's interface is nearly as complex as its implementation.
- **Seam** — the place where one module meets another. Never "boundary".
- **Adapter** — the piece that sits on a seam to swap implementations. One adapter = hypothetical seam; two = real seam.
- **Leverage** — one interface serving many call sites.
- **Locality** — a bug and its cause live in the same module, so the fix stays in one place.
- **Deletion test** — would deleting this module concentrate its complexity behind a smaller interface, or just spread it across the callers? Only "concentrates" passes.

## The loop

1. **Scope** — decide where to look: the user's direction, or the git hot spots (recently changed paths). Read `GLOSSARY.md` and ADRs in the area first.
2. **Scan** — walk the codebase with fresh context, note friction: shallow modules, leaks across seams, missing locality, untestable interfaces.
3. **Analyze** — turn friction into candidates. Every candidate must pass the deletion test. Score strength, pick the top recommendation, mark ADR conflicts.
4. **Report** — build the visual report as an artifact: one card per candidate with files, problem, solution, benefits, before/after diagram, strength badge. End with the top recommendation.
5. **Decide** — stop and ask which candidate to explore. Grill only the picked one, only if the user wants the walkthrough. Update `GLOSSARY.md`, offer an ADR for a rejected candidate with a lasting reason.

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order — each needs the previous result. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Direction or git hot spots, glossary + ADR reading, scope decision |
| 2. Scanning | `skills/scanning/SKILL.md` | Walk the code, friction notes, deletion test, shallow-module detection |
| 3. Analysis | `skills/analysis/SKILL.md` | Friction → candidates, strength badges, top recommendation, ADR conflicts |
| 4. Reporting | `skills/reporting/SKILL.md` | Visual report as an artifact, before/after diagrams, badges |
| 5. Decision | `skills/decision/SKILL.md` | Grill the picked candidate (opt-in), glossary updates, ADR offer |

## Rules that never bend

- **Never change code.** Survey only. The only repo writes allowed are `GLOSSARY.md` term updates and an ADR the user agreed to, both in the decision phase.
- **Report first, grill only on a pick.** The report comes first and the run stops there. Grilling starts only on a candidate the user chose — and only if they want the walkthrough ("just the report" is always an acceptable answer).
- **Deletion test or no card.** A candidate that fails the deletion test is not a candidate, however untidy the code looks.
- **Hot spots first.** Unless the user points elsewhere, weight the scan toward paths that changed recently — a deepening in code nobody touches never pays back.
- **Use the domain's own nouns.** If `GLOSSARY.md` defines a concept, candidates name it ("deepen the Order intake module"), never an invented class name.
- **Say when nothing is wrong.** If no candidate passes the bar in the scanned scope, say so plainly — never pad the report with speculative cards to fill it.
- **One candidate per session.** The rest become a follow-up list, not more work in the same conversation.

## What this skill is not

- It does not replace **karpathy** — karpathy owns how code gets written (simplicity, surgical changes, verification). This skill finds *where* the structure should change; karpathy implements the change.
- It does not replace **superpowers** — superpowers owns the general build workflow (brainstorm → plan → test-first → debug). This skill's output (one decided candidate) feeds into that flow.
- It does not replace **code-review** — code-review judges a diff that already exists; this skill surveys a codebase that has no diff yet.
- It does not replace **grill-me** — grill-me is the questioning method the decision phase uses; this skill decides when to grill (only on a picked candidate) and what the grill is about.
- It does not design a single module in depth — once a candidate is decided, the design work belongs to karpathy (or a spec), not to this skill.

## Communicating with the user

Plain language, the user's language. The report is the deliverable; after it, one question: "Which of these would you like to explore?" — and "none / just the report" is a complete answer. Never narrate the scan steps, the git commands, or the candidates that failed the deletion test.
