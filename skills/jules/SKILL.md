---
name: jules
description: "Use when the user wants a coding task handed to Google Jules, Google's async coding agent — 'have Jules fix it', 'delegate to Jules', 'send to Jules', 'ask Jules to add tests/docs', 'check Jules sessions', 'pull Jules results', 'Jules review this PR'. Covers scoping the brief, creating the session, bounded monitoring, reviewing Jules's diff before anything is applied, and integrating the result into a branch or PR. Do NOT use for work the user wants done now in this chat, for repos that are not on GitHub, for tasks needing a live conversation with the agent, or as a substitute for reviewing code — every Jules diff is reviewed before it touches a branch."
---

# Jules (Muse)

Delegate a coding task to Google Jules — an async agent that works on a GitHub repository in the background and returns a diff or a pull request — then review its work before integrating it. Jules is slow and unsupervised: the skill exists so a task is briefed tightly, watched inside a fixed budget, and never merged on trust.

## When to use

- The user says "have Jules fix", "delegate to Jules", "send to Jules", "ask Jules to", "check Jules sessions", "pull Jules results", "Jules add tests/docs", or "Jules review this PR".
- A well-bounded task on a GitHub repository: bug fix, tests, documentation, refactor, small feature, PR review.
- The user is willing to wait: Jules runs for minutes to hours, not seconds.

## When NOT to use

- The user wants the work done now, in this chat — do it directly or with the coding skills instead.
- The repository is not on GitHub. Jules supports GitHub only; GitLab and Bitbucket are out of scope.
- The task needs back-and-forth discussion while it runs. Jules takes one brief, works alone, and asks questions only through its web UI.
- The task touches secrets, credentials, production data, or a deploy. Jules never receives secrets, and its output is reviewed before it reaches any branch.
- As a way to skip code review. A Jules diff gets the same review as a human contributor's PR.

## How Jules works (facts the skill relies on)

- Jules works on a GitHub repository that the user connected at https://jules.google.com. A repository that is not connected there cannot receive tasks.
- Two access paths: the `jules` CLI (`npm install -g @google/jules`, interactive login by the user) and the Jules REST API (`https://jules.googleapis.com/v1alpha/sessions`, key from https://jules.google.com/settings, 3 keys per account).
- A session has a state: Planning, In Progress, Awaiting User Feedback, Completed, Failed. There is no CLI command to reply to Jules or to cancel a session — both happen in the web UI.
- Jules reads `AGENTS.md` in the repository root for project context when one exists.
- `automationMode: AUTO_CREATE_PR` makes Jules open a pull request itself; without it, the result is pulled and applied by hand.
- `requirePlanApproval: true` pauses the session after planning so the user approves the plan in the web UI before Jules writes code.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the session record and the diff on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Brief | `skills/brief/SKILL.md` | Fit check, repository and branch detection, tight task brief with repository context, access-path decision, approval gate |
| 2. Dispatch | `skills/dispatch/SKILL.md` | Create the session (CLI or API), record the session id and brief to disk, set the poll budget |
| 3. Monitor | `skills/monitor/SKILL.md` | Bounded polling inside the fixed budget, state handling, stop conditions, handoff on completion or failure |
| 4. Review | `skills/review/SKILL.md` | Pull the diff, review it line by line, run the build and tests, return a verdict: accept, request changes, or reject |
| 5. Integrate | `skills/integrate/SKILL.md` | Apply to a `jules/<session-id>` branch, commit, push and open a PR — each step only with the user's approval |

Session state lives on disk at `~/workspace/jules-sessions/<session-id>.md` so monitoring and review resume across chats instead of starting over.

## Worked examples

**Example 1 — bug fix on ExampleApp.** the user: "Have Jules fix the streak counter bug." Brief detects the repository `example-owner/ExampleApp`, branch `main`, pulls the failing behaviour and the relevant Kotlin files into the brief, and confirms the repository is connected at jules.google.com. Dispatch creates the session with `requirePlanApproval: true` because the fix touches app logic. Monitor polls inside a 40-poll budget and reports completion. Review pulls the diff, finds Jules also changed an unrelated settings screen, flags the scope creep, runs the build, and returns "accept with the settings change removed". Integrate applies the trimmed diff to `jules/<session-id>` and opens a PR only after the user approves.

**Example 2 — add tests.** the user: "Ask Jules to add unit tests for the ShopExample pricing module." Brief checks fit and finds the ShopExample code lives in Claude with no GitHub repository — Jules cannot run. The skill stops at phase 1, says so plainly, and offers to write the tests directly instead of pretending a session was created.

**Example 3 — check a running session.** the user: "Check my Jules sessions." Brief is skipped; monitor lists sessions through the CLI or API, reports each state with its link, and names the ones waiting on the user in the web UI. No new session is created.

## Rules that never bend

- Never put an API key, token, or password in chat, in a skill file, in a session record, or in a shell command that lands in history. The Jules API key is supplied through the secure credential flow only; the CLI login is done by the user in their own terminal.
- Never dispatch a session the user has not approved: the brief, the repository, the branch, and the automation mode are shown first.
- Never apply, commit, push, or merge Jules output without the user's explicit approval for that step.
- Never poll without a bound. Every monitor run has a fixed poll count and interval; when the budget is spent, monitoring stops and reports instead of looping.
- Never claim a session state that was not read from the CLI, the API, or the web UI in this run. A session id alone proves nothing.
- Never send Jules a task containing a secret, a credential, production data, or a request to change access, billing, or deployment settings.
- Never merge a Jules pull request from inside this skill. Integration opens a PR; the merge decision stays with the user.
- Jules output is untrusted code until review passes. `git add -A` on an unreviewed Jules diff is forbidden.
- If the repository is not connected at jules.google.com, stop and tell the user to connect it there — the skill cannot connect a repository by itself.

## Tool map (Muse)

- `muse.exec` — `git` for repository and branch detection and context injection; `jules` CLI for list, create, and pull; `curl` for the REST API; `npm install -g @google/jules` only with the user's approval.
- GitHub connector (`/opt/hatch/connectors/github/CONNECTOR.md`) — read pull requests Jules opened, read repository state, open a PR on integration. Never use it to bypass the review gate.
- `browser.open` — read a session page at `https://jules.google.com/session/<session-id>` as text when the CLI and API cannot show a state.
- `muse.read` / `muse.write` — session records under `~/workspace/jules-sessions/`, the task brief, the pulled diff, the review verdict.
- `muse.memory_search` — check what is already known about the repository and the task before briefing Jules, so the brief carries the user's own context instead of a web guess.
