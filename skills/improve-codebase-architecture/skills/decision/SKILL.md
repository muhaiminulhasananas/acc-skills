---
name: improve-codebase-architecture-decision
description: Phase 5 of improve-codebase-architecture — stop after the report, grill only the candidate the user picks (opt-in), keep the glossary current, offer an ADR for a lasting rejection.
---

# Decision (Improve Codebase Architecture, Phase 5)

The report is delivered. Stop and ask: "Which of these would you like to explore?" — and "none / just the report" is a complete answer. Nothing continues on its own.

## Inputs

- The report (artifact link) and analysis's candidates.
- The user's pick, if any — or "just the report".

## Steps

1. **No pick, no grill.** If the user wants just the report, end here. Return `done: report delivered, no candidate picked`.
2. **Grill the picked candidate — opt-in, one candidate only.** Use **grill-me** to walk the decision tree with the user: constraints, dependencies, the shape of the deepened module, what sits behind the seam, what tests survive. Keep it to this one candidate; the rest become a follow-up list for later sessions, not more work now.
3. **Keep the domain model current as decisions crystallize:**
   - Naming a deepened module after a concept not in `GLOSSARY.md`? Add the term to `GLOSSARY.md`. Create the file lazily if it doesn't exist.
   - Sharpening a fuzzy term during the conversation? Update `GLOSSARY.md` right there.
4. **A lasting rejection earns an ADR offer.** If the user rejects a candidate with a load-bearing reason (one a future reviewer would need to avoid re-suggesting it), offer: "Want me to record this as an ADR so future architecture reviews don't re-suggest it?" Skip ephemeral reasons ("not worth it right now") and self-evident ones.
5. **Hand the decision onward.** The output of this phase is a decision, not a diff. The decided candidate goes to the normal build flow: **karpathy** for the implementation rules, **superpowers** for the workflow — this skill does not implement. If the user wants the design worked out first, that design step belongs to karpathy (or a spec), not here.

## Return contract

Return to the coordinator, in a few lines:

- `done:` report delivered, and the picked candidate (or "none picked").
- `decision:` what was decided about the picked candidate, in one or two lines.
- `glossary_updated:` yes/no, and what changed.
- `adr_offered:` yes/no, and the user's answer.
- `follow_up:` the unpicked candidates as a list for later sessions.

## Rules

- Never grill without a pick. Never grill more than one candidate in a session.
- Never start implementing. A decision is the end of this skill's job.
- Never invent a pick the user did not make.
