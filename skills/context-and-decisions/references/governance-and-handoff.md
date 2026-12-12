# Context governance and ADR handoff in detail

Govern "what these business terms mean" separately from "why this option was
chosen". Do not create an empty shell when no stable content exists.
Activate when domain terms need repeated explanation, one term has multiple
meanings, unclear language causes module-boundary mistakes, or domain
semantics must stay separate from architecture decisions. Merely consuming
established vocabulary during an ordinary bug fix needs no modelling session
and no new documentation.

## Where the glossary lives: reuse before creating

First reuse the repository's existing glossary/domain-model document, or the
`context` role in `.governance/docs-map.json`. If a context map identifies
separate business contexts, follow its links to the relevant glossary; ask
when the topic's owner is unclear. Different contexts may legitimately use
the same word differently — do not create a glossary per directory, and do
not impose one meaning across unrelated contexts.

Only when no equivalent exists **and** a term has been resolved, propose the
default `CONTEXT.md` (from `templates/context.example.md`). Creating that
new artifact needs the user's explicit approval, within the authorised
documentation scope: general permission to update documentation does not
approve a new artifact. Editing an existing mapped glossary within scope
needs no new-artifact approval. Use the project's existing glossary format
where one exists; omit template sections without real content; include
business concepts, not generic programming vocabulary (timeouts, utility
functions).

## What the glossary may contain — and where the rest goes

Record only: domain terms with precise definitions; relationships among core
concepts; confirmed ambiguities and the chosen interpretation; ambiguities
awaiting a domain owner. Route everything else to its home:

| Content | Home, not CONTEXT.md |
|---|---|
| implementation details | code / project map |
| current state, schedules, blockers | status doc / issue tracker |
| full requirements | spec |
| decision rationale | ADR |
| history of changes | log |

Terms must be traceable to code, contracts, or business evidence. Unconfirmed
items are marked `needs confirmation` — never guessed into fact. Definitions
run one or two sentences, with source and context-specific avoided synonyms
where useful. Avoided synonyms are recorded only where they truly denote the
same concept in this context; names of distinct concepts are not synonyms.

## Refining language during conversation (active modelling)

This is a live workflow, not a duty to rewrite the glossary whenever another
skill reads it.

- **Challenge contradictions.** User wording vs glossary: if "cancellation"
  means cancelling an entire order but the request permits cancelling one
  line, name the distinction and ask which meaning is intended; never
  silently redefine the term.
- **Separate overloaded concepts.** "Account": customer organisation,
  person's login, or billing relationship? Propose a precise term per
  concept.
- **Probe with concrete scenarios.** Can one customer have multiple logins?
  What happens to an invoice when only part of an order is cancelled?
  Scenarios expose boundaries; they are questions, not invented rules.
- **Check claims against evidence.** Inspect code, tests, contracts, records.
  If implementation cancels only whole orders, surface the mismatch with a
  proposed partial-cancellation rule. Code demonstrates current behaviour,
  not the owner's desired behaviour — don't decide which is correct alone.
- **Capture confirmed terms as they settle**, within an authorised edit,
  rather than deferring all definitions to closeout. Don't rewrite code,
  contracts, or accepted decisions merely to match a proposed term. In
  discussion-only/read-only work, present proposed wording without writing.

Worked pass: "users can pause their subscription" → glossary says
*Subscription* is the billing agreement, *Plan* is what was bought, *Charge*
is one billing event. Scenario probe: "paused — do charges stop but the plan
and its data remain? Does pausing extend the term?" Owner confirms charges
stop, term extends. Glossary gains *Pause* (suspends charges, extends term,
plan unchanged) with the owner as source; the decision to implement pause as
a ledger credit rather than a date shift is hard to reverse → ADR handoff,
linked, not explained in the glossary.

## ADR handoff: reuse the existing capability

This skill defines no second ADR directory, numbering scheme, lifecycle, or
template. When a decision is hard to reverse, would confuse a future reader
without context, and involves a real tradeoff:

1. Read and execute `architecture-decision-records`, preserving the repo's
   ADR location, format, and approval gates for initialisation and writing.
2. No convention exists → that skill chooses the minimum viable location;
   don't create a separate system here.
3. Link to the ADR from `CONTEXT.md`, the project map, or the relevant
   spec/issue instead of copying the decision body.
4. On accepted/superseded/deprecated, append an event to project history per
   the living-document rules.

Routine implementation details, easily reversible changes, and short-lived
experiments need no ADR. Quick test: would a newcomer in six months plausibly
undo this without knowing why it exists? If yes, record it.

## Scheduling and task boundary

Tasks, status, blockers, and schedules live in the existing tracker (GitHub
Issues, Linear) as single source of truth. Local `.scratch/` only when no
external tracker exists and the project explicitly adopts it. Never put
schedules in `CONTEXT.md`, ADRs, project-status docs, or a history index.

## How it works, end to end

1. Reuse mapped glossary; create `CONTEXT.md` only when none exists and the
   user explicitly approved the new artifact.
2. Challenge conflicting language, probe edge cases, cross-check code and
   contracts; record confirmed definitions/relationships; keep unresolved
   interpretations explicit, free of implementation/task state.
3. Route durable tradeoffs to `architecture-decision-records`; link the ADR.
4. Keep schedules/blockers/status in the tracker.

Examples of correct outputs: an overloaded term defined once and linked to
the code/contract proving its meaning; an interpretation marked
`needs confirmation` until the domain owner resolves it; a storage/boundary
decision handed to the ADR workflow and linked from the context artifact.

## Anti-patterns and verification

Copying tasks/schedules/requirements/implementation into `CONTEXT.md` ·
empty context files or a second ADR system "for completeness" · unconfirmed
interpretations stated as facts · ADR bodies copied into maps/logs ·
renaming distinct concepts as synonyms · forcing separate contexts into one
universal glossary · treating a glossary update as permission to change
implementation · treating code as proof of the intended business rule ·
renaming a canonical term without a code rename/mapping plan, guaranteeing
continued confusion.

Verify before finishing: every term has definition + source or a
`needs confirmation` mark · no implementation/status/rationale sentences ·
decisions linked, not copied · creation approval obtained if a new artifact
was made · tracker still the only home of schedules. Related skills:
`architecture-decision-records` (sole ADR methodology),
`living-docs-governance` (map/status/history lifecycle), `docs-governance`
(routing and closeout order).

Attribution: the terminology-refinement workflow adapts Matt Pocock's
MIT-licensed `domain-modeling` skill; see `references/source.md` for the
pinned source and adaptation boundaries. The existing ADR workflow remains
the sole decision-record owner.
