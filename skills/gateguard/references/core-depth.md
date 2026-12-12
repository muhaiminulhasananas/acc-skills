# Core depth: tuning a fact-forcing gate so it stays on

## Why gates get disabled

A gate survives only if its friction is visibly buying quality. Gate
reads and it taxes investigation; gate every edit and it becomes a
toll booth; gate nothing sensitive and it is theatre. The sustainable
point: first mutation per target per session, destructive commands
every time, routine shell once, sensitive targets always with no
exemptions. Measure the payoff — denials where the retry edit differs
from the first attempt — and publish it; a gate with no measured delta
should be loosened or removed, not defended.

## Fact quality, not fact theatre

Checkable facts name importers found by search, quote schema fields,
and reproduce the user's instruction verbatim. Vague facts ("I
understand the module") should be rejected by the same standard a
reviewer would use. Credit prior investigation: if the session already
searched importers or read the schema, the facts exist and re-asking
is theatre. Conversely, facts copied from the target file itself prove
nothing about callers — the gate exists precisely to force looking
outward.

## Target identity and bypass resistance

Canonicalise paths (absolute, symlink-resolved, case-normalised where
the filesystem is) so aliasing cannot re-gate or bypass. Hard-linked
targets share identity. Parallel batches: evaluate every target in
the batch before applying any, and deny the batch with the full fact
list rather than half-applying. Same-turn sibling creation collapses
to one gate when files are created together as one unit. Comment- and
whitespace-only edits can take a lighter gate, but decide explicitly
and log the class.

## Configuration surface

Environment controls worth having: a kill switch (`GATEGUARD_DISABLED`),
exempt globs (`GATEGUARD_EXEMPT_GLOBS`) with documented glob semantics
(`**` crosses directories, `*` does not, exclusions win), extra
destructive patterns, routine-bash opt-out, denial caps
(`GATEGUARD_FACT_FORCE_MAX_DENIALS`) after which the gate yields rather
than deadlocking a session, metrics toggle and state directory.
Graduated strictness by path class: full gate on source, lighter on
docs/tests, off in throwaway sandboxes — with sensitive classes
(auth, billing, migrations, secrets, CI workflows) pinned to full.

## Questions fit the change

Tailor questions to target class: schema/migration files ask about
data shape and rollback; API surfaces ask about consumers and versioning;
config asks about environments; tests ask what behaviour is pinned.
Generic questions produce generic answers.

## Verification

- [ ] First-touch edit denied; retry with concrete facts allowed; second edit free.
- [ ] Destructive command gated on every occurrence, including via aliases/extra patterns.
- [ ] Exempt globs match as documented and never exempt sensitive targets.
- [ ] Batch denial leaves the tree untouched.
- [ ] Kill switch works; metrics show denial→changed-edit delta.
