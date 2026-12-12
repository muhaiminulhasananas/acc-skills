# Core depth: reviewing a contribution packet like a maintainer

## What a packet can and cannot prove

A compiled packet proves shape and internal consistency of supplied
observations. It cannot prove the observations are true, that CI ran,
that coverage was measured on this head, or that evidence references
point at what they claim. Maintainer review therefore has two passes:
(1) packet-internal — contradictions, missing fields, impossible counts;
(2) evidence-external — open the referenced runs, diffs and files and
confirm they match. Skipping pass 2 because pass 1 is green is the
classic failure this workflow exists to prevent.

## Reconciliation arithmetic

Counts must reconcile in three directions at once: filesystem vs
documented catalog, manifest coverage + intentionally-unshipped vs
curated total, and harness copies vs canonical source (zero drift after
normalising only declared frontmatter adaptations). Any mismatch is a
contradiction, not a rounding issue: skills are discrete. When a count
changes, the packet must say which skill entered or left each bucket —
a bare delta hides accidental deletions.

## Hostile probes worth running

Twelve probes is a budget, not a ritual. Spend them where a skill can
hurt someone: prompt injection in skill text, instructions to exfiltrate
secrets or read credential files, shell commands with unquoted
interpolation, network calls to undeclared hosts, writes outside the
workspace, destructive commands without confirmation, personal paths or
identifiers baked into examples, licence-incompatible copied text,
frontmatter that misroutes triggering, scripts that fail open, hooks
that run on every tool call without a kill switch, and generated files
masquerading as canonical source. Record probe, input, observed
behaviour — "passed" alone is not evidence.

## Budgets and scope discipline

Change and test budgets force the contribution to stay reviewable: one
canonical source under `skills/`, no unnecessary command shim, install
manifests touched only where coverage actually changes, adapters only
where parity requires it. A packet that grows the diff to fix unrelated
drift should be split. Conventional-commit proposal is part of the
packet so the maintainer sees intent, but commit/push/PR authority
stays false until a human grants it separately.

## Coverage honesty

80–100% on lines/functions/branches/statements is a floor for the
changed code, not a target to game. Ask: which branches are uncovered
and why, do tests assert behaviour or merely execute lines, and would
the named RED tests fail on the base commit? A test that passes before
the change proves nothing about the change.

## Staleness and supersession

Any drift in HEAD, policy, manifests, catalog, adapters, tests,
coverage, security findings or review evidence supersedes the packet.
Recompiling is cheap; reviewing against a stale packet is how a
maintainer approves a tree that no longer exists. Stamp `observedAt`
with timezone and treat packets older than the branch's last push as
expired.

## Verification

- [ ] Verdict is `require_review` or `reject`, never an approval.
- [ ] Every `may*` authority flag is false; runners are typed argv arrays, unexecuted.
- [ ] Counts reconcile all three ways with named deltas.
- [ ] Coverage figures are within 80–100 and tied to named tests.
- [ ] Output path refuses overwrite; exit code 2 still inspected for a diagnostic packet.
