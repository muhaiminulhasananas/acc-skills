---
name: find-bugs-hunt-correctness
description: Phase 2 of find-bugs — adversarial hunt for correctness defects in the pinned diff: null paths, races, off-by-one, logic errors, error handling, resource leaks, and API misuse, with file-plus-line evidence for every candidate finding.
---

# Correctness Hunt (Find Bugs, Phase 2)

Hunt the pinned diff for correctness defects. Assume the code is wrong somewhere and prove it line by line — this is an adversarial pass, not a friendly read. Do not invoke find-bugs again or spawn additional agents: perform this hunt directly.

## Inputs

- The pinned diff from the scoping phase: the diff command or PR number, the commit list, the file list with languages, the effort tier, and the full-read file list when the tier is large.
- The stack notes: ExampleApp Kotlin/Android and ShopExample web (Vercel + Supabase) carry their own defect patterns — see the list below.

## Steps

1. **Read the diff in full.** Read every changed hunk. For a large tier, read the 10 full-read files in full first, then sample the rest in the order scoping listed them, and record which files were sampled.
2. **Check every category against every changed line.** The seven categories are fixed — check all of them, and say for each one whether it produced findings or none:
   1. **Null paths** — nullable dereferences, `!!` in Kotlin, force-unwraps, missing null checks on values from intents, bundles, Firestore documents, API responses, and Supabase query results. Trace each nullable value from its source to its first use.
   2. **Races** — shared mutable state across coroutines or threads, unsynchronised reads and writes, check-then-act sequences, coroutine cancellation leaving partial state, Android lifecycle races (fragment detached, activity destroyed, ViewModel cleared mid-call).
   3. **Off-by-one** — loop bounds, index arithmetic, pagination offsets, date and time boundaries, substring and slice ranges, tier and threshold comparisons (`>` where the boundary needs `>=`).
   4. **Logic errors** — inverted conditions, wrong operator, wrong variable, dead branches, unreachable code, conditions that can never be true or false, business-logic edge cases, state-machine violations, numeric overflow.
   5. **Error handling** — swallowed exceptions, empty `catch` blocks, error paths that leave state inconsistent, missing failure branches for network, Firestore, and payment calls.
   6. **Resource leaks** — unclosed streams, cursors, listeners, and subscriptions; leaked coroutines, unregistered receivers, timers that outlive their owner.
   7. **API misuse** — calls used against their documented contract: wrong thread, wrong lifecycle state, deprecated calls, mismatched units (milliseconds vs seconds, metres vs kilometres).
3. **Read the full file behind every candidate finding.** A diff hunk alone never proves a finding — the null check, the lock, or the guard may sit three lines above the hunk. Use `muse.read` on the full file. If the full file disproves the candidate, drop it here and note it as dropped, with the reason.
4. **Trace the trigger.** For each surviving candidate, name the concrete input, state, or sequence that makes it happen. A candidate with no traceable trigger is a suspicion, not a finding — drop it and note it as dropped.
5. **Write each surviving candidate in the finding schema** (severity left blank — verification assigns it):

```text
<title>
file: <path>:<line>
code: <exact quoted lines>
why: <what goes wrong, in one or two sentences>
trigger: <the concrete input, state, or sequence that makes it happen>
fix: <the concrete change — a named check, call, or guard>
refs: <OWASP, RFC, or other standard the finding violates, when one applies — optional>
```

## Rules

- Every candidate cites the exact code: file, line, quoted lines. No citation, no candidate.
- Never claim a defect from a hunk alone. Read the full file first.
- Never assign severity — that is the verification phase's job, from the evidence.
- Never touch the security categories (input validation, injection, secrets, auth, data exposure, CSRF, session, cryptography, DoS) — the parallel security hunt owns them. If a candidate sits on the boundary, report it and label it `boundary: security`, so verification can route it.
- Never reproduce a secret value in a quote. If a line under audit contains one, redact it as `<redacted>` and report the file, line, and secret type only.
- Do not fix the code. This phase hunts and reports only.

## Return

Return to the coordinator:

- `candidates:` the list of findings in the schema above, grouped by category.
- `categories_checked:` all seven categories, each marked `findings: N` or `none`.
- `dropped:` candidates dropped in this phase, each with the reason it died.
- `coverage:` files read in full, files sampled, files not reached (large tier only).
