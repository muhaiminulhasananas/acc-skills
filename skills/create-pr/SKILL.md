---
name: create-pr
description: "Use when the user asks to open a pull request, raise a PR, put a branch up for review, or merge a change on GitHub — for example 'open a PR for this branch', 'raise a PR for the blocker fix', or 'create a PR that closes issue 12'. Builds a conventional-title PR with a structured body, a pre-PR checklist, and test evidence quoted from real runs. Do NOT use for committing code, pushing a branch with no review, merging a PR, reviewing someone else's PR, or opening a PR without the user's explicit approval of the draft title and body."
---

# Create PR (Muse)

Open a GitHub pull request with a conventional title, a structured description, an issue reference, and test evidence quoted from a real run — never invented. The PR is created only through the GitHub connector, and only after the user approves the exact draft title and body.

## When to use

- The user asks to open, raise, or create a pull request for a branch.
- A change is ready for review and needs a PR with a summary, a change list, test evidence, and a linked issue.
- The user names a ExampleApp change (or any repo change) and says "make a PR for it".

## When NOT to use

- Committing or pushing code with no PR — that is a git task, not this skill.
- Merging a PR, approving a PR, or reviewing someone else's PR — use the GitHub connector directly for those, outside this skill.
- Refreshing an existing PR after follow-up commits — that is not this skill's job. When prepare finds an open PR for the branch, this skill stops and reports it; if the follow-up commits materially changed scope, approach, breaking behaviour, risk, migration, or review expectations, the title and body need re-evaluating against the whole diff (keep-or-rewrite the title) before the PR goes back for review. No local skill owns that refresh yet — report it as the next action, do not do it inside this run.
- Opening a PR the user has not approved in draft form — stop at the draft and wait.
- A repo the GitHub connector cannot reach — verify access first; a missing repo is a blocker, not a reason to guess at URLs or claim the PR exists.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files and tool results on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Prepare | `skills/prepare/SKILL.md` | Resolve owner, repo, head branch, base branch, and issue; compute the changed-file list by comparing the head and base trees, then read the changed files at both refs; if the user is on the default branch, stop and offer a feature branch first |
| 2. Verify | `skills/verify/SKILL.md` | Run the pre-PR checklist: tests, build, secret scan, branch name, base branch |
| 3. Draft | `skills/draft/SKILL.md` | Write the conventional title and the structured PR body from verified evidence only |
| 4. Open | `skills/open/SKILL.md` | Show the draft, wait for explicit approval, create the PR through the connector, read it back |

Stop conditions: stop the run and report the blocker when the repo is unreachable, the head branch has no commits ahead of base, the checklist fails and the user does not waive the failure in explicit words, or the user does not approve the draft. Never work around a stop by weakening the checklist or inventing evidence.

## Title convention

`<type>(<scope>): <imperative summary>` or `<type>: <imperative summary>`

- `type` is one of `feat`, `fix`, `ref`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, `meta`, `license`, `revert`. (`ref` — not `refactor` — for a behaviour-preserving restructure.)
- `scope` is the area changed, in lowercase kebab-case, for example `blocker`, `streak`, `prayer`.
- Add `!` right after the type or scope — `<type>(<scope>)!:` — only when the change breaks an external contract (API, schema, payload, config, permission, storage, CLI surface). A breaking change always names the affected surface and the migration in the body.
- The summary uses the imperative mood ("Add partner approval", not "Adds" or "Added"), carries no trailing period, and keeps the whole title at or under 72 characters.
- Never use a vague subject: `update`, `cleanup`, `misc`, `fix stuff`, `address feedback`, or anything that does not say what changed.
- One change, one PR: a title that needs "and" twice signals two PRs, not one.
- Describe the dominant full-branch change with the narrowest accurate type and scope.

## PR body — the smallest structure that helps reviewers

The body is a cover note for reviewers, not a changelog, a template, a validation log, or a file-by-file summary. Lead with concrete changed behaviour, affected surfaces, and reviewer impact — implementation detail comes second. Choose the minimum useful shape for the change; never add a section that does not make review easier.

| Change | Body shape |
|---|---|
| Small or obvious (typo, copy, one-line config, docs) | One concise paragraph, no headings. No `## Changes` list, no checklist. |
| Feature, bug fix, or refactor | Changed behaviour and effect; add root cause for a bug fix, unchanged behaviour, or a non-obvious approach when relevant. |
| Contract or breaking change | Affected API, schema, payload, config, permission, storage, or CLI surface, with compatibility and migration guidance. |
| Operational, visual, or workflow change | User/operator effect, measured impact, failure modes, or flow when useful. |
| Broad, generated, or cross-cutting change | Organizing principle, why the breadth is necessary, and where review should start. |

The default full shape below applies to every non-trivial change. A small change uses the one-paragraph shape instead — the draft phase decides, and the test-evidence line still appears (one quoted line per command, never a pasted log).

```markdown
## Summary

<1–3 sentences: what changes and why, from the linked issue or the user's words>

## Changes

- <one bullet per file group or behaviour change, with the file path>

## Test evidence

- <command run, verbatim> — <verbatim result line, or the exact failure>
- Tests not run: <reason, or delete this line when tests ran>

## Linked issue

Fixes #<number> — <issue title, copied from the issue>

## Checklist

- [x] Tests and build run, output quoted above
- [x] Diff reviewed file by file
- [x] No secrets, tokens, keys, or credentials in the diff
- [x] Branch name follows `<type>/<short-description>`
- [x] Base branch is correct
```

Issue links: `Fixes #<number>` only when the change actually resolves the issue; `Refs #<number>` when it only relates to it. Never invent an issue reference — use one only when verified from the user, the branch name, the commits, or the issue record.

## Reviewer aids — only when they reduce reviewer work

Use an aid only when it saves the reviewer from reconstructing the change. Introduce it with one sentence saying what to notice; omit it when prose is clearer.

- A compact before/after block for a changed contract (API, schema, payload, output shape).
- A small Mermaid diagram for an async flow, queue, or state transition. Keep it simple; omit it when the rendering is uncertain or prose is clearer.
- A screenshot or recording note when visual evidence exists.
- A rollout, compatibility, risk, or review-order note when reviewers or adopters need it — for example where to start reviewing a broad PR, or a feature-flag / deprecation note.

## Body rules

- Never add default `Summary`, `Changes`, or `Test Plan` headings to a small change, and never paste commands, CI logs, validation dumps, commit logs, placeholders, or exhaustive file lists. Test evidence is one quoted result line per command, never a dump.
- Never include customer or organization names, user emails, support ticket contents, secrets, or PII in the title or body.
- Never write internal process terminology in the body — no mention of phases, agents, prompts, or checklists-as-process. Describe the change, not how the PR was produced.
- Explain motivation, risk, tradeoffs, migration, or review focus only when useful — a sentence when it changes how the reviewer reads the diff, nothing when it is obvious.

## Pre-PR checklist (summary — the verify phase owns the full gate)

1. Head branch is ahead of base by at least one commit.
2. Branch name matches `<type>/<short-kebab-description>` with `type` from the title list above (`feat`, `fix`, `ref`, `perf`, `docs`, `test`, `build`, `ci`, `chore`, `style`, `meta`, `license`, `revert`).
3. Base branch is the repo's real default or the branch the user named.
4. Tests and build ran in this session and their verbatim output is on record.
5. The diff contains no secret: no token, password, API key, private key, `.env` file, keystore, or credential file. For Android, `google-services.json` and any keystore file are flagged for the user to confirm.
6. The linked issue exists and its number and title match the body.
7. No unrelated files ride along in the diff.

A failed item blocks the draft until it is fixed or the user waives it in explicit words. A waiver is recorded verbatim in the PR body under `## Notes`.

## Evidence rule — never bend

- The PR body quotes test and build results only from commands run in this session, with the command and its verbatim result line. A result from an earlier session, a different branch, or memory is not evidence.
- When tests could not run, the body says "Tests not run: <reason>" and the checklist box stays unchecked. A PR with unrun tests is allowed only with the user's explicit waiver.
- Never claim a PR was created unless the connector's create result returns its number and URL, and the open phase reads it back with `pull_request_read` (method `get`, via `call-tool` — it is write-gated, so the read-back asks for fresh approval). A call that timed out or errored means the PR state is unknown — check `list_pull_requests` before trying again, so a retry never opens a duplicate.

## Tool map (Muse)

- `/opt/hatch/bin/github call-read-tool --name search_repositories` — resolve the repo by name when the user gives a name such as ExampleApp.
- `/opt/hatch/bin/github call-read-tool --name list_commits` — list commits on the head and base branches (messages and SHAs only — it never returns per-commit changed files).
- `/opt/hatch/bin/github call-read-tool --name get_file_contents` — compare the head and base trees: directory listings at each ref with `fields` set to `["name", "type", "path", "sha"]`, recursing only into directories whose SHAs differ, then read each changed file at both refs and diff locally. Never use `get_commit` for the diff: it is not in the read-only set (it errors via `call-read-tool` and asks for fresh approval per call via `call-tool`).
- `/opt/hatch/bin/github call-read-tool --name search_issues` — confirm the linked issue exists and copy its exact title. There is no `get_issue` tool; the exact issue record is available only through `call-tool --name issue_read` with `method: get`, which is write-gated and asks for fresh approval.
- `/opt/hatch/bin/github call-tool --name create_pull_request` — create the PR. This is a write call: it asks for fresh approval each time. Read its live argument schema with `/opt/hatch/bin/github list-tools` first and pass the argument names exactly as the schema spells them; never guess argument names. Pass `draft: true` unless the user explicitly asked for a ready (non-draft) PR — new PRs open as drafts by default.
- `/opt/hatch/bin/github call-tool --name pull_request_read` with `method: get` — read the created PR back and confirm its number, URL, title, and body. There is no `get_pull_request` tool. `pull_request_read` is write-gated, so the read-back asks for fresh approval; its `get_files`, `get_diff`, `get_status`, and `get_check_runs` methods give the file list, diff, and CI evidence for an existing PR.
- `/opt/hatch/bin/github call-read-tool --name list_pull_requests` — check for an existing or duplicate PR before creating or retrying.
- `muse.exec` — run the repo's tests and build (for ExampleApp: `./gradlew test` and `./gradlew assembleDebug` from the project root) and capture verbatim output.
- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.

## User context

- ExampleApp is the user's Android app (Kotlin). Its repo is the usual PR target when the user says "ExampleApp" without naming a repo — still resolve it with `search_repositories` and confirm the owner and repo name with the user when more than one match appears.
- The user never pastes tokens or passwords in chat. The skill never asks for one and never puts one in a PR title, body, branch name, or skill file.
- Approval before any outward action: creating a PR is outward and needs the user's explicit approval of the draft first. Showing the draft is not approval; "go ahead" on the exact draft is.

## Worked examples

**Example 1 — ExampleApp blocker fix.** User: "Open a PR for the partner-approval fix, it closes issue 12." Prepare resolves the repo, head branch `fix/blocker-pin-approval`, base `main`, issue #12 "Partner approval turns blocking off". Verify runs `./gradlew test`, quotes `BUILD SUCCESSFUL`, scans the diff, finds no secret. Draft writes title `fix(blocker): require partner approval to turn blocking off` and the body from the template with the quoted test line and `Fixes #12`. Open shows the draft, the user approves, the connector returns PR #14 with its URL, and the open phase reads it back and reports the number and URL from the tool result.

**Example 2 — blocked PR.** User: "Raise a PR for my new branch." Prepare finds the head branch has zero commits ahead of `main`. The run stops at phase 1 and reports "no commits ahead of base — nothing to open a PR for" instead of opening an empty PR. No draft is written and no create call is made.

**Example 3 — breaking contract, compact before/after aid.** User: "Open a PR for the run-log change." The change emits chunk-level log records instead of one skill-level record, breaking consumers that read top-level `findings`. Draft writes title `feat(logs)!: emit chunk-level run log records` and a body that names the affected surface and the migration, with a compact before/after aid:

```markdown
Run logs now emit chunk-level records instead of one skill-level record. Consumers that read top-level `findings` must iterate over `chunk.findings` for each record.

Before:

```json
{"skill": "security-review", "findings": [...]}
```

After:

```json
{"schemaVersion": 1, "chunk": {"index": 1, "findings": [...]}}
```
```

**Example 4 — small change, one paragraph.** User: "Open a PR for the typo fix in the README." The diff is one line. Draft writes title `docs(readme): fix partner email typo` and a one-paragraph body with no headings — "Fixes the partner email in the setup steps; the old address bounced." — plus the single test-evidence line. No `## Changes` list, no checklist.

## What the user gets back

When the run completes, report exactly this and nothing else as the outcome:

- **PR number and URL**, copied from the connector's read-back — never from the draft.
- **Draft status**, whether the PR opened as a draft (default) or ready.
- **Title**, as read back from the created PR.
- **Test evidence**, one line per command quoted in the body.
- **Linked issue**, number and title, or "no issue linked".
- **Blocked runs:** the phase, the blocking reason, and the next action — never a partial PR presented as done.

## Rules that never bend

- No PR without an approved draft. No approval, no create call.
- No invented test results, build results, or issue links. Every claim in the body traces to a tool result from this session.
- No secrets in the diff, the title, the body, or the branch name. A secret found in the diff stops the run until the user removes it.
- No customer or organization names, user emails, support ticket contents, or PII in the title or body.
- No pasted logs, dumps, commit logs, placeholders, or exhaustive file lists in the body — one quoted result line per test/build command, nothing more.
- No duplicate PRs: check `list_pull_requests` before creating, and after any uncertain create call, before retrying.
- Never claim the PR exists until the connector confirms it and the read-back matches.
