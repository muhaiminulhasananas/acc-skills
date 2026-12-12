# Core depth: operating an instinct system without it rotting

## Confidence arithmetic that behaves

Use bounded movement, not linear addition. Confirmation moves confidence
toward a ceiling (0.9) by a fraction of the remaining distance;
contradiction moves it toward a floor (0.3) faster, because one clear
"no, not like that" outweighs several silent successes. Suggested
starting points: inferred from one observation 0.4–0.5, repeated pattern
0.6–0.7, explicit user statement 0.85, user-pinned edit 0.9 and immune
to automatic decay. Thresholds for behaviour: below 0.5 mention as a
suggestion only, 0.5–0.75 apply but make it visible in the summary,
above 0.75 apply silently. Never let confidence reach 1.0 — certainty
is how a stale convention becomes unchallengeable.

Worked example: `prefer-result-types` starts 0.5. Three confirmations
at 35% of remaining distance: 0.64, 0.73, 0.79. One contradiction at
45% toward the floor: 0.79 − 0.45×(0.79−0.3) ≈ 0.57. The instinct drops
back to "apply but mention", which is exactly the humility wanted.

## Observer discipline

The observer is a distiller, not a diarist. Feed it compact records
(tool, target class, outcome, user correction text redacted), never raw
file contents or secrets. Run it when there is enough signal
(e.g. ≥20 new observations or at session end), cap its runtime, and
make its failure invisible to the main task. Four pattern families are
worth detecting: user corrections (strongest), error→resolution pairs,
repeated multi-step workflows (promotion candidates), and tool
preferences. Everything else is usually noise.

Deduplication rule: before creating an instinct, search existing ids
and triggers in both scopes. Updating evidence on an existing instinct
beats minting a near-duplicate that will fight it later. If two
instincts contradict, keep both, lower both confidences, and surface
the conflict to the user — silent resolution hides real ambiguity.

## Project identity edge cases

| Situation | Identity choice | Why |
|---|---|---|
| Same repo, two machines, same remote | hash of remote URL | portable, shared learning |
| Fork with different remote | different id | conventions may diverge |
| Monorepo with sub-projects | toplevel id + domain tag | one store, separable triggers |
| No git at all | explicit env override, else global | never guess from cwd name alone |
| Renamed remote | registry alias to old id | avoid orphaning history |

Registry file maps id → human name and last-seen path; it is a
convenience index, never the source of truth. Deleting it must lose
nothing but names.

## Promotion and evolution gates

Project→global promotion needs evidence in at least two projects or an
explicit user decision, plus a wording pass that removes project nouns
("in this codebase" → the universal trigger). Evolution into a skill,
command or agent needs more: the instinct (or cluster) fires often,
its steps are stable, and a human reviews the generated artefact
before it becomes default behaviour. Keep the source instincts after
evolution, marked as evolved-into, so the lineage is auditable and the
skill can be retired back into instincts if it misfires.

## Privacy, decay, and audit

Redact at observation time, not at export time: credential-shaped
strings, tokens, personal data and private message bodies never enter
the log. Decay untouched instincts slowly (e.g. −0.02 per month below
0.6) and archive below 0.35 with evidence intact. Quarterly audit:
list instincts by confidence, delete the embarrassing ones, pin the
load-bearing ones. The store being plain files is a feature — grep is
the audit tool.

## Verification

- [ ] Hook failure never blocks or slows the underlying tool call.
- [ ] Same repo on a second machine resolves to the same project id.
- [ ] A contradiction visibly lowers confidence and changes behaviour tier.
- [ ] Promotion refuses single-project evidence without an explicit flag.
- [ ] Export → wipe → import round-trips ids, scopes and confidences.
- [ ] Grepping the store finds no secret-shaped strings.
