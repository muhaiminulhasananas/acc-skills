---
name: differential-review
description: "Use when reviewing a pull request, commit, or diff for security vulnerabilities — checking whether a change re-introduces a previously fixed bug, asking what else a change could break, or finding which changed code has no test covering it. Security-reviews the change against git history so regressions such as a removed validation check are caught before merge, and ends in a merge / no-merge verdict with file+line evidence. Do NOT use for greenfield code with no baseline, documentation-only or formatting-only changes, or when the user explicitly wants only a quick summary."
---

# Differential Review (Muse)

Security-focused review of a code change, judged against what the code used to do — not against an ideal. A removed check is only suspicious if git history shows why it existed; a new input path is only dangerous if an attacker can reach it. This skill makes both questions answerable with evidence, then ends in a merge / no-merge verdict the user can act on.

## When to use

- Reviewing a pull request, a commit, or a pasted diff for security issues.
- Checking whether a change re-introduces a previously fixed bug (a regression).
- Asking what else a change could break — blast radius, callers, invariants.
- Finding which changed code has no test covering it.
- The user's own projects first: ExampleApp (Kotlin Android app — blocker, partner-email approval, PIN, Firestore rules, local VPN DNS filter), ShopExample (Vercel + Supabase), or any repo the GitHub connector can reach.

## When NOT to use

- **Greenfield code** — no baseline to compare against; use systematic-debugging or code-review instead.
- **Documentation-only or formatting/linting changes** — no security impact; say so and stop.
- **User explicitly wants a quick summary only** — they accept the risk; give the summary and label it unreviewed.
- **No diff available** — ask for the PR number, commit range, or the diff itself. Never review from a description alone. If all three diff paths (approval-gated `get_commit`/`pull_request_read`, targeted fetch + local diff, public compare `.diff`) fail, return `blocked` with which path failed and why — never a review of an undescribed change.

## Tool map (Muse — real tools only)

- `subagent.spawn` — one agent per phase, brief = the sub-skill file path + full task context. Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and claims on disk before the next phase starts.
- GitHub connector (`/opt/hatch/bin/github`, read tools only): `get_file_contents` (accepts `ref`/`sha` — fetch any file at any commit), `list_commits` (accepts a `path` filter and a `sha` — list commits touching one file up to a commit), `list_pull_requests`, `search_code`. Never use `call-tool` (writes) for a review — a review reads, it never pushes, merges, comments, or approves. If the repo is not installed for the Muse GitHub App, stop and tell the user to select it; do not guess at access.
- **The connector's read set has NO commit-diff, PR-diff, or compare tool** — verified against the live tool catalog 2026-11-16 (`get_pull_request`, `get_pull_request_files`, `get_pull_request_status` are NOT in the read set, despite the connector doc listing them; there is no compare tool at all). The diff must therefore be obtained by one of the three paths below, in this order. Never reconstruct a changed-file list with a recursive tree walk — that is the exact failure mode of the 2026-11-16 test (130+ calls → HTTP 429 → no diff, no review).
  - **Path A — approval-gated single-call diff (preferred when the user is present):** `get_commit` with `detail: "full_patch"` returns the unified diff for one commit (one call per commit in a range; `detail: "stats"` first gives the file list when a range has > 10 commits). For a PR: `pull_request_read` with `method: "get_diff"` (or `"get_files"` for the file list). Both tools live under `call-tool` / the write permission, so **each call pops a fresh approval card for the user even though the call only reads** — tell him that up front, and if he declines, fall back to Path B. Never use any other `call-tool` operation in a review.
  - **Path B — no-approval targeted fetch + local diff (works unattended):** `list_commits` for the range (messages + SHAs) → build a candidate-file list from (a) files named in commit/PR messages, (b) the project's HIGH-risk shortlist (ExampleApp: `app/src/main/java/com/example/MainActivity.kt`, `BlockerManager.kt`, `AntiUninstallManager.kt`, `LockManager.kt`, `PinLockActivity.kt`, `LocalDnsVpnService.kt`, `ProtectionService.kt`, `EmailJsSender.kt`, `app/src/main/AndroidManifest.xml`, `firestore.rules`, `approve.html`), (c) files the user names. Confirm each candidate with ONE `list_commits` call with the `path` filter at the head SHA — if the newest commit touching the path is inside the range, the file changed. Then `get_file_contents` at the base SHA and at the head SHA for each confirmed file, save both versions under `~/workspace/reviews/<project>_before/` and `<project>_after/`, and run `diff -u` locally to produce the unified diff. Cap: 12 candidate files / 24 fetches per run. Files never confirmed stay `unconfirmed (not fetched)` — never call them clean.
  - **Path C — public repos only:** `browser.open` on `https://github.com/<owner>/<repo>/compare/<base>...<head>.diff` (or `/commit/<sha>.patch` for one commit) returns raw unified diff text. A private repo returns 404 — do not retry; fall back to Path B. No auth, no sign-in.
- **Rate-limit gate (all phases):** hard budget of 30 GitHub calls per intake run; count every call. On the FIRST HTTP 429: stop immediately, save a checkpoint file `~/workspace/reviews/<project>_intake_checkpoint_<YYYY-MM-DD>.md` (range, commits fetched, files confirmed / fetched / unfetched, calls made), return `blocked: GitHub rate limit (HTTP 429) — resume after the limit clears; re-run intake with this checkpoint`. Never retry in the same run, never switch endpoints to dodge the limit, never do a recursive tree walk to "catch up".
- `muse.exec` with `git` — only on a local checkout the user already has (or a clone the user explicitly asked for): `git diff`, `git log -S`, `git blame`, `git show`. Never `git checkout`, `git reset`, or any command that moves HEAD or deletes work — read history, do not rewrite it.
- `muse.read` — read the before and after versions of changed files, full files, never snippets alone.
- `muse.exec` with `grep -rn` — caller counts (blast radius) and pattern searches in a local checkout; `search_code` via the GitHub connector when there is no local checkout.
- No `gh` CLI, no Claude Code slash commands, no `claude -p` — those do not exist in Muse. Anything the original trailofbits skill does with them is done here with the tools above.

## Effort tiers — scale to the change

| Tier | When | Depth |
|---|---|---|
| quick | ≤ 5 files, ≤ 200 changed lines, no HIGH-risk file | Intake + history-context + checklist only; no adversarial phase; verdict still written |
| standard | Default: 6–50 files, or any HIGH-risk file | All 5 phases; adversarial only on HIGH/CRITICAL findings |
| deep | Auth/crypto/payment rewrite, or > 50 files with HIGH-risk files | All 5 phases; adversarial on every HIGH/CRITICAL finding; second history-context pass on the top 3 riskiest files |

Never run a deep tier on a quick change. Never present a quick tier as a full verified review — label it "quick triage" in the report.

## Fixed budgets

- Max 50 files fully analysed per run; beyond that, triage ranks and the top 50 by risk are analysed, the rest listed as unreviewed in the report.
- Max 30 hunks per file get full history context; beyond that, sample the 30 riskiest (removed lines first).
- Max 10 findings per severity band in the report body; the rest go in an appendix table.
- If the diff is bigger than the budget, say so in the report — never silently skip files and claim full coverage.

## Phases — one subagent per phase

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Intake | `skills/intake/SKILL.md` | Fetch the diff (PR / commit range / pasted diff), count files and lines, classify every file HIGH/MEDIUM/LOW, pick the tier, set the budget |
| 2. History context | `skills/history-context/SKILL.md` | For every removed line and every re-added pattern: `git blame`, `git log -S`, the commit that added it and why — regression detection |
| 3. Checklist analysis | `skills/checklist-analysis/SKILL.md` | Per-hunk security checklist (removed validation, new input paths, auth changes, secret handling, Android/Kotlin patterns), test-coverage check, blast-radius count |
| 4. Adversarial | `skills/adversarial/SKILL.md` | Attacker model + concrete exploit scenario + exploitability rating, only for HIGH/CRITICAL findings |
| 5. Verdict | `skills/verdict/SKILL.md` | Severity ranking with file+line evidence, coverage and blast-radius roll-up, merge / no-merge verdict, report file |

Dispatch: one `subagent.spawn` per phase, in order; phase 4 is skipped entirely on the quick tier and when phase 3 returns zero HIGH/CRITICAL findings. Do not poll for results — results arrive as handoffs; acknowledge the work and wait.

## Severity rubric — deterministic, no vibes

Score every finding on three axes, each 0–2, then add:

| Axis | 0 | 1 | 2 |
|---|---|---|---|
| Reachability | Only reachable by the app owner / partner with the PIN | Reachable by an authenticated user | Reachable by an unauthenticated attacker (public function, exported component, unauthenticated endpoint) |
| Impact | Cosmetic / log noise | Data leak, state corruption, or bypass of a non-critical check | Auth bypass, privilege escalation, funds/data loss, full account takeover |
| History | New code, no security past | Touches code added in a hardening commit | Removes or re-adds code from a "fix / security / CVE" commit |

- **Total 5–6 → CRITICAL. 4 → HIGH. 2–3 → MEDIUM. 0–1 → LOW.**
- A finding with no file+line evidence is not a finding — it is a suspicion, listed separately and never counted in the severity table.
- Test coverage moves severity up, never down: a HIGH-risk function with no test stays HIGH; a new untested validation change is elevated one band (MEDIUM → HIGH).

## Verdict rules — the merge decision is mechanical

- **NO MERGE** if any CRITICAL finding exists.
- **NO MERGE** if any HIGH finding has no test covering the changed code.
- **NO MERGE** if a removed check traces to a "fix / security / CVE" commit and the PR gives no explanation.
- **CONDITIONAL MERGE** if only HIGH findings with tests, or MEDIUM findings — merge after the listed fixes, no re-review needed for MEDIUM-only.
- **MERGE** only if zero findings above LOW, or all findings are LOW with a note.
- The verdict is never "looks fine" without the severity table behind it.

## Rationalizations (do not skip)

| Rationalization | Why it's wrong | Required action |
|---|---|---|
| "Small PR, quick review" | Heartbleed was 2 lines | Classify by RISK, not size |
| "I know this codebase" | Familiarity breeds blind spots | Build explicit baseline context in phase 2 |
| "Git history takes too long" | History reveals regressions | Never skip phase 2 |
| "Blast radius is obvious" | You'll miss transitive callers | Count callers in phase 3 |
| "No tests = not my problem" | Missing tests = elevated risk | Elevate severity, flag in report |
| "Just a refactor, no security impact" | Refactors break invariants | Analyse as HIGH until proven LOW |
| "I'll explain verbally" | No artifact = findings lost | Always write the report file |

## Red flags — stop and investigate, even in quick triage

- Removed code from a "security", "CVE", or "fix" commit.
- Access-control modifier removed (onlyOwner, partner-only, internal → public, Android component newly exported).
- Validation removed without replacement.
- New external call / new network endpoint / new intent filter without checks.
- Secret, token, or API key added to the diff (never paste the value into the report — cite file+line only).
- High blast radius (50+ callers) + HIGH-risk change.

## Report

Phase 5 writes one Markdown file to `~/workspace/reviews/<project>_DIFFERENTIAL_REVIEW_<YYYY-MM-DD>.md` and returns the verdict + severity table in chat. The report always contains: verdict, severity table, what changed, findings with file+line evidence and history context, test-coverage gaps, blast radius, recommendations, methodology and limits (what was NOT reviewed, confidence). Never present a review only in chat — the file is the deliverable.

## Rules that never bend

- Never claim what wasn't run or seen. A file not fetched is "not reviewed", never "clean".
- Never invent a tool, a commit, a line number, or a test. Every finding cites a real file, a real line, and (where history matters) a real commit hash.
- Never paste a secret, token, password, or API key into the report or chat — cite file+line only, and tell the user to rotate it.
- Never merge, approve, comment on, or push to a PR as part of a review. A review reads; the user decides and acts.
- Never `git checkout`, reset, or rewrite history. Read-only git only.
- Never reconstruct a changed-file list with a recursive tree walk, and never make more than 30 GitHub calls in one intake run. On the first HTTP 429, stop, save the intake checkpoint, and return `blocked` — never retry in the same run.
- Approval before any outward action (email, message, post, send) — a review never sends anything on its own.
- If the diff is in Bengali context (the user's study work), deliver the verdict and the executive summary in Bengali; the report file keeps code and file paths in English.

## Worked example — ExampleApp

the user asks for a review of a ExampleApp PR that changes the blocker: the diff removes the partner-email approval check before `disableBlocking()` and adds a new exported Activity that opens the blocker settings. Intake: 4 files, 180 lines, 2 HIGH-risk files (blocker logic, AndroidManifest) → quick tier is wrong (HIGH-risk file present) → standard tier. History-context: the removed check was added in a commit "Partner approval required to disable blocking" — a security commit, so removal is a regression flag. Checklist: auth change (partner approval gone) + new input path (exported Activity reachable by any app) + no test for `disableBlocking()`. Adversarial: attacker model = any installed app / unauthenticated user; exploit = launch the exported Activity, call disable, blocking off without partner approval — EASY. Verdict: CRITICAL, score 6 (reachability 2, impact 2, history 2) → NO MERGE, with the fix (restore the partner-approval check, set `android:exported="false"`).

## Worked example 2 — quick triage, clean merge (ShopExample)

the user asks for a review of a 3-file ShopExample PR (120 lines) that renames a Supabase query helper and adds a loading spinner to the shop list. Intake: 3 files, 120 lines, zero HIGH-risk files → quick tier. History-context: no removed lines match any validation or auth pattern; the renamed helper's blame shows a feature commit, not a fix. Checklist: no validation removed, no new input path (same query, same parameters), no auth change, no secrets; the changed function has an existing test, still passing in shape. Adversarial: skipped — quick tier, zero HIGH/CRITICAL findings. Verdict: MERGE, zero findings above LOW, report notes the 3 files reviewed and the spinner change as LOW (UI only). The review still writes the report file — a clean review is a record, not a shrug.
