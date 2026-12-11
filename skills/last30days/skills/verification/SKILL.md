---
name: verification
description: Verify last30days findings before synthesis — two-source rule, source-outcome taxonomy, and the nothing-solid floor. Use after both listening phases report, before synthesis. Returns verified findings, the unverified list, failed sources, and the nothing-solid verdict.
---

# Verification (last30days)

The honesty gate. Nothing reaches the user that has not passed this phase.

## Two-source rule

- A central claim needs two independent sources. A claim with only one supporting post is unverified, not confirmed — mark it so, never present it as established.
- A quote check: every quote must be verbatim with a real source URL. A claim without a source is not evidence — drop it or mark it unverified.

## Source-outcome taxonomy — never confuse these

- `no-results`: the source was checked and nothing matched. Clean completion.
- `rate-limited`, `unreachable`, `timeout`, `auth-failed`, `error`: the source did NOT answer. This is a failed check, not a quiet community. Never say "nothing on X / Reddit / YouTube" for these states.
- `not-checked`: you did not try it. Say so.
- `skipped-unconfigured`: needs a key or login the user did not approve. Say so — do not treat it as checked.

## Nothing-solid floor

If every community finding fails the relevance floor (off-topic, wrong entity, too thin), the community evidence is ABSENT. Do not infer findings from rejected candidates, do not quote rejected comments, and do not build the report out of them. Say plainly "nothing solid in this window" and use only supported web supplements; if those are also insufficient, give an honest short no-finding answer. A thin report that admits it is thin beats a confident report built on rejected evidence.

## Output contract

Return: verified findings (with support counts), the unverified list, failed/unchecked sources with their outcomes, and the nothing-solid verdict (yes/no). The synthesis phase must show the failed sources in the report.
