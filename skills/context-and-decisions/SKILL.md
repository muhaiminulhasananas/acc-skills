---
name: context-and-decisions
description: Keep domain vocabulary and architecture decisions in separate, right-sized artifacts — a glossary (CONTEXT.md) for what terms mean, ADRs for why options were chosen. Use when terms are ambiguous, one word means several things, or unclear language is causing module-boundary mistakes.
---

# Context and Decisions

Two different questions get tangled in most codebases: *"What does this word mean here?"* and *"Why did we build it this way?"* They have different audiences, different rates of change, and different homes. This skill keeps them apart: a domain glossary for language, architecture decision records (ADRs) for choices — and creates neither until real content exists.

## The glossary (domain language only)

Create or extend a `CONTEXT.md`-style glossary only when at least one is true:

- The same term is explained repeatedly in reviews, tickets, or onboarding.
- One word carries two meanings ("account" = login identity *and* billing entity) and the confusion has caused a bug or a wrong module boundary.
- The domain has precise terms (regulatory, financial, medical) where near-synonyms are not interchangeable.

First check for an existing glossary, domain model doc, or wiki page and extend that instead of starting a rival. A second glossary is worse than none.

### What belongs in it

- Canonical term, a one-or-two-sentence definition that distinguishes it from its neighbors, and terms to avoid for this concept.
- Relationships between concepts (one-to-many, lifecycle states, containment) where they clarify meaning.
- Resolved ambiguities: "X used to mean both A and B; it now means A, B is called C."
- Evidence: where the definition comes from (contract, regulation, domain expert, code) so future readers can re-verify.

### What never belongs

Implementation details, tech choices, project status, deadlines, or decision rationale. If a sentence starts "we chose…", it belongs in an ADR. If it starts "currently we are…", it belongs in a status doc. The glossary should still be true after a rewrite.

A starter template lives in `templates/context.example.md` — use it only after the first real term is resolved and the user agrees a new artifact is warranted. General permission to "update docs" is not approval to create a new governing document.

## Refining language in conversation

When ambiguity surfaces mid-task, resolve it on the spot rather than noting it for later:

1. Name the collision explicitly: "Here 'customer' could mean the payer or the end user — which one owns this field?"
2. Test the definition against a concrete scenario, especially an edge case where the two meanings diverge.
3. Once settled, use the canonical term consistently in code, docs, and the reply — and update the glossary in the same change if one exists.

Don't interrogate the user over terms that are already clear in context; this is for collisions that change behavior.

## Decisions go to ADRs

Hard-to-reverse or surprising choices — datastore, boundary split, protocol, build-vs-buy — get an ADR through the project's existing ADR practice (its directory, numbering, and template). This skill's job is the handoff: recognize the decision, state it crisply (context, options considered, choice, consequences), and route it there. Don't invent a parallel decision log inside the glossary, and don't duplicate an ADR system the repo already has.

Quick test for ADR-worthiness: would a new team member, six months from now, plausibly undo this without knowing why it exists? If yes, record it. Routine, easily reversed choices don't need one.

## Example

A billing codebase uses "subscription" for both the customer's plan and each recurring charge. Bugs follow: cancelling "the subscription" sometimes stops charges, sometimes deletes the plan. Resolution: glossary defines **Plan** (what the customer bought), **Subscription** (the ongoing agreement), **Charge** (one billing event); "subscription" for a charge goes in the avoid column. Separately, the decision to model charges as immutable ledger entries is hard to reverse → ADR, linked from the glossary but not explained there.

## Pitfalls

- **Empty-shell artifacts.** A CONTEXT.md with headings and no resolved terms is bureaucracy. Wait for content.
- **Glossary as dumping ground.** The moment it holds status or rationale, nobody trusts it as the language source.
- **Defining by synonym.** "A tenant is like a customer" settles nothing; define by distinguishing features and boundaries.
- **Renaming without migration.** Declaring a canonical term while code keeps the old name everywhere guarantees continued confusion — plan the rename or note the mapping explicitly.
- **Over-documenting the obvious.** Terms every reader already shares don't need entries; precision is for where it pays.

## Reference

Detailed patterns, worked examples, and edge cases: [references/governance-and-handoff.md](references/governance-and-handoff.md).
