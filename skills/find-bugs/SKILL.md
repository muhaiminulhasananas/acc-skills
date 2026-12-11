---
name: find-bugs
description: "Use when the user asks to hunt bugs in a branch, a diff, or a pull request — 'find bugs in this branch', 'check my changes for bugs', 'is this code safe to merge', 'audit this diff for security holes', or any pre-PR defect check. Audits the current branch's changes for bugs, security holes and quality issues with a fixed check-category list, severity ranking, and file-plus-line evidence for every finding. Do NOT use to review code against repo standards or a spec (use code-review), to review a whole codebase at once (review one diff at a time), or to diagnose something already broken (use systematic-debugging)."
---

# Find Bugs (Muse)

An adversarial pass over the current branch's changes that catches defects before a pull request exists. It reads the diff, hunts it against a fixed checklist, re-checks every candidate finding against the full file it came from, kills the ones that do not hold up, and reports the survivors ranked by severity — each with the exact file, line, and quoted code behind it.

This fills a gap the local code-review skill names explicitly: code-review refuses bug-hunting ("Do NOT use to hunt bugs in a diff (null paths, races, off-by-one)") and checks standards and spec instead. When the question is "is this code correct and safe", this skill runs; when the question is "is it built right and is it the right thing", code-review runs. The two never substitute for each other.

The GitHub original (getsentry/skills, `find-bugs`, read in full 2026-11-16, SHA 490a181b) is a single flat SKILL.md run in one context: five phases — full-diff gathering, attack-surface mapping, an 11-item security checklist, verification, and a pre-conclusion audit — with Critical/High/Medium/Low severities and a rule never to invent issues. This version keeps all of that and adds what the original lacks: a pinned diff before any hunting starts, two independent hunts in fresh contexts (correctness and security), a verification gate that re-reads every cited line in full-file context and kills unverified findings, a fixed severity scale, a finding schema that forbids vague claims, effort tiers for large diffs, and grounding in the user's real stacks (ExampleApp Kotlin/Android, ShopExample web on Vercel + Supabase). The original's attack-surface map, its full security checklist (including CSRF, session, cryptography, and DoS — items the first build missed), its test-search verification step, and its pre-conclusion audit are all carried into this version below.

## When to use

- The user asks to find bugs in a branch, a diff, or a PR — "find bugs in this branch", "check my changes", "is this safe to merge".
- A change is about to become a PR and needs one adversarial pass first.
- The user names a defect class to check — null paths, races, off-by-one, input validation, secrets in code, error handling.

## When NOT to use

- Reviewing against repo standards or a spec — use code-review.
- Reviewing a whole codebase at once — say so, and audit one diff at a time.
- Something is already broken and the cause is unknown — use systematic-debugging.
- Writing new code well from the start — use karpathy's behaviour rules while writing.

## Effort tiers — scale to the diff

| Tier | When | Hunt agents | Verification |
|---|---|---|---|
| small | Diff ≤ 200 changed lines | 2 (one per hunt axis, in parallel) | Full gate on every finding |
| standard | Diff 201–2,000 changed lines | 2 (one per hunt axis, in parallel) | Full gate on every finding |
| large | Diff > 2,000 changed lines | 2, plus the scoping phase names the 10 highest-risk files and the hunts read those files in full before sampling the rest | Full gate on every finding; the report states which files were sampled and which were read in full |

Never run a large tier on a small diff. Never present a sampled large-diff audit as a full audit — the report states the coverage.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Scoping | `skills/scoping/SKILL.md` | Resolve the diff source (local git three-dot diff or GitHub PR), fail fast on a bad ref or an empty diff, resolve the default branch name instead of assuming `main`, detect stack and language per file, map the attack surface per file, pick the effort tier, list the files each hunt reads |
| 2. Correctness hunt | `skills/hunt-correctness/SKILL.md` | Adversarial hunt for correctness defects: null paths, races, off-by-one, logic errors, error handling, resource leaks, API misuse |
| 3. Security hunt | `skills/hunt-security/SKILL.md` | Adversarial hunt for security defects: input validation, injection, secrets in code, auth/authz gaps, data exposure |
| 4. Verification | `skills/verification/SKILL.md` | Re-read every cited line in full-file context, kill findings that do not hold up, dedupe, assign severity, order the survivors |
| 5. Reporting | `skills/reporting/SKILL.md` | Run the pre-conclusion audit (files read, all sixteen categories, unverifiable areas), then write the report in the finding schema, with fix suggestions, a killed-findings section, run stats, and what was not checked |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases 2 and 3 run **in parallel** — each hunt gets a fresh context so neither sees the other's reasoning. Phase 1 runs first; phases 4 and 5 run last, in order. Do not poll for results — results arrive as handoffs; acknowledge the work and wait. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

## The fixed check categories

Every hunt checks every category below against every changed line. A category with zero findings says so in the report — silence is not coverage.

**Correctness (hunt-correctness):**
1. **Null paths** — nullable dereferences, `!!` in Kotlin, force-unwraps, missing null checks on values from intents, bundles, Firestore documents, API responses, and Supabase query results.
2. **Races** — shared mutable state across coroutines/threads, unsynchronised reads and writes, check-then-act sequences, coroutine cancellation leaving partial state, Android lifecycle races (fragment detached, activity destroyed).
3. **Off-by-one** — loop bounds, index arithmetic, pagination offsets, date/time boundaries, substring and slice ranges.
4. **Logic errors** — inverted conditions, wrong operator, wrong variable, dead branches, unreachable code, conditions that can never be true or false, business-logic edge cases, state-machine violations, numeric overflow.
5. **Error handling** — swallowed exceptions, empty `catch` blocks, error paths that leave state inconsistent, missing failure branches for network, Firestore, and payment calls.
6. **Resource leaks** — unclosed streams, cursors, listeners, and subscriptions; leaked coroutines, unregistered receivers, timers that outlive their owner.
7. **API misuse** — calls used against their documented contract (wrong thread, wrong lifecycle state, deprecated calls, mismatched units).

**Security (hunt-security):**
1. **Input validation** — unvalidated input from users, intents, deep links, web forms, and API callers reaching storage, queries, navigation, or pricing.
2. **Injection** — SQL/NoSQL injection, command injection, template injection, header injection, XSS in web views and rendered HTML (every output escaped), intent redirection, unsafe deserialisation.
3. **Secrets in code** — API keys, tokens, passwords, private keys, and service credentials committed in source. Report the file, line, and secret type only — never reproduce the secret value; redact it in every quote.
4. **Auth and authorisation** — missing auth checks, authorisation checked on the client and never on the server, IDOR (access control verified per object, not per session alone), Firestore security rules that admit writes the app never intends, partner-approval flows that the client can bypass.
5. **Data exposure** — sensitive data in logs, error messages, analytics, crash reports, or URLs; over-broad permissions; cleartext network traffic; timing attacks that leak whether a value exists.
6. **CSRF** — state-changing operations (writes, payments, settings changes, approval actions) without an anti-CSRF token or equivalent origin check.
7. **Session** — session fixation, missing or over-long expiration, cookies or tokens without secure / HttpOnly / SameSite flags where the platform provides them.
8. **Cryptography** — insecure randomness, weak or home-grown algorithms, hard-coded keys or IVs, secrets written to logs.
9. **DoS and resource exhaustion** — unbounded loops, pagination, uploads, or queries; missing rate limits on expensive endpoints; operations an unauthenticated caller can repeat to exhaust memory, CPU, or quota.

## Severity scale

| Severity | Meaning | Examples |
|---|---|---|
| P0 — blocker | Exploitable, or data loss, or a crash on the happy path | Secret committed in code; Firestore rules allow any authenticated user to write another user's data; null dereference on the main launch path |
| P1 — serious | Wrong behaviour or a security weakness a real input can trigger | Off-by-one that drops the last page of results; input reaching a query unvalidated; swallowed exception that leaves a payment in an unknown state |
| P2 — minor | A defect with a narrow trigger or a contained impact | Race that needs two specific events in the same millisecond; error message that leaks an internal path |
| P3 — nit | A quality issue worth fixing, not a defect | Dead branch; misleading variable name that invites a future bug |

Severity is assigned in the verification phase, from the evidence — never by the hunt that found it. Within one severity, findings order security first, then correctness bugs, then quality nits (the original's priority: security vulnerabilities > bugs > code quality). Severity maps to the original's labels: P0 = Critical, P1 = High, P2 = Medium, P3 = Low.

## Finding schema — every finding uses this shape, no exceptions

```text
[SEVERITY] <short title>
file: <path>:<line>
code: <exact quoted lines, secret values redacted>
why: <what goes wrong, in one or two sentences>
trigger: <the concrete input, state, or sequence that makes it happen>
fix: <the concrete change — a named check, call, or guard, not "handle it better">
refs: <OWASP, RFC, or other standard the finding violates, when one applies — optional>
```

A finding without a file, a line, and quoted code is not a finding — it is dropped in verification. Vague claims ("this looks risky", "could be a problem") are dropped the same way. Purely stylistic or formatting issues are out of scope and dropped — a P3 nit is a quality issue that invites a future bug (a dead branch, a misleading name), never a matter of style.

## Stack notes — the user's real code

- **ExampleApp (Kotlin/Android):** watch `!!` and platform types from Java APIs; coroutine scope and cancellation in ViewModels; Firestore rules as the real authorisation boundary (the client check is not one); the partner PIN/approval flow must never be bypassable from the client; the local VPN/DNS filter must keep Bangladeshi banking and payment apps (bKash, Nagad) working — a bypass list that drops an app is a P1; never log a PIN, token, or partner email.
- **ShopExample (web, Vercel + Supabase):** watch secrets in client-side code and env files; Supabase row-level security as the real authorisation boundary; Stripe calls must run server-side; delivery-tier and pricing arithmetic must be checked against the order total at the boundary (off-by-one in a price tier is a P1); never trust a price, distance, or tier sent from the client.

## Worked examples

**Example 1 — ExampleApp, small diff.** The diff adds a streak-restore call in a ViewModel. Scoping pins `main...HEAD` (3 files, 87 lines, Kotlin). The correctness hunt finds a P0: `streakDoc.getLong("count")!!` dereferences a nullable Firestore field on the launch path — a document without `count` crashes the app at startup. The security hunt finds nothing in its categories and says so. Verification re-reads the file, confirms the field is written by a different code path that can skip it, keeps the P0, and drops a P2 race claim whose trigger cannot happen because the call runs on a single-threaded dispatcher. The report lists the P0 with file, line, quoted code, trigger, and fix (`getLong("count") ?: 0` plus a migration for old documents).

**Example 2 — ShopExample, standard diff.** The diff adds a promo-code endpoint. Scoping pins the PR (12 files, 640 lines, TypeScript). The security hunt finds a P0: the discount percentage comes from the request body and is applied to the order total with no server-side check against the promo table — a caller can send any percentage. The correctness hunt finds a P1: the tier boundary uses `>` where the spec uses `>=`, so an order exactly at the threshold gets the wrong delivery fee. Verification confirms both against the full files. The report lists the P0 first, then the P1, with the exact lines and fixes.

## Rules that never bend

- **Pin first, fail fast.** A bad ref or an empty diff fails in phase 1, before any hunt is spawned — never inside two parallel agents.
- **Every finding cites the exact code.** File, line, quoted lines. No citation, no finding. Secret values are redacted in every quote, always.
- **Fresh context hunts.** The two hunt agents start with fresh context (that is what `subagent.spawn` gives them). Never hunt a diff the same context authored in the same turn — same context hunting itself is confirmation, not review.
- **No recursion.** Every hunt brief forbids it: "Do not invoke find-bugs again or spawn additional agents: perform this hunt directly." (The known failure mode: sub-agents re-invoking the skill fan out without limit.)
- **Verification kills.** A finding that does not survive re-reading against the full file goes in the killed-findings section with the reason it died — never in the findings list, never deleted silently.
- **One pass is a list of leads, not a loop.** Findings are leads: act on the ones with cited code behind them, then stop. Do not re-run until it comes back clean — each fix adds new code to audit.
- **An empty report is a valid outcome.** If nothing significant is found, say so plainly — never invent a finding to fill a report.
- **Uncommitted work is not audited.** The three-dot diff excludes staged and working-tree changes. Commit first, then audit, then amend or add a fixup.
- **No passwords or tokens in chat or in skill files, ever.** If a secret is found in the diff, report its file, line, and type — never its value.
- **No outward action.** This skill reads code and reports. It never edits code, never opens a PR, never emails or messages anyone, never connects an app. Fixes happen only when the user asks for them as a separate task.
- **Never claim what was not run or seen.** A category the hunts did not reach is listed under "not checked", never as "clean".

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases 2 and 3 in parallel, each with a fresh context.
- `muse.exec` — local git: `git rev-parse`, `git diff <base>...HEAD`, `git log <base>..HEAD --oneline`. Read-only commands only.
- GitHub connector (`/opt/hatch/bin/github call-read-tool`) — `get_pull_request`, `get_pull_request_files`, `list_commits` for a PR diff.
- `muse.read` — read the full file behind every cited line; a diff hunk alone never proves a finding.
- `muse.memory_search` — check what is already known about the code under audit (known issues, past fixes) before hunting; the user's own records outrank a guess.
