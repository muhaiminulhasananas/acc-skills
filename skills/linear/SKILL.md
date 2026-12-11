---
name: linear
description: "Use when the user wants to manage Linear issues, projects, cycles or team workflows — reading, creating, updating, triaging or planning tickets, sprints, releases, labels or docs, or asking what is blocked, what they are working on, or what is in a sprint. Do NOT use for GitHub issues, Google Tasks, or any tracker that is not Linear, and never use it to claim Linear state that was not read through the connector."
---

# Linear (Muse)

Manage Linear issues, projects, cycles and team workflows through Muse's own
Linear connector — read first, resolve identifiers before editing, and never
change anything without the user's approval.

## When to use

- The user wants to read, create, update, triage or search Linear issues.
- Sprint / cycle planning, bug triage, release planning, workload balance,
  documentation audits, retrospectives, or cross-project dependencies.
- The user names a Linear team, project, cycle, issue ID (e.g. `FAS-123`) or
  asks "what is blocked / what am I working on / what is in this sprint".

## When NOT to use

- GitHub issues or pull requests (use the GitHub connector), Google Tasks,
  or a tracker that is not Linear — say so and route to the right tool.
- A live price, stock or availability check — Linear holds no such data.
- A one-line question answerable from memory — answer directly.

## Connection — the rule that comes before everything

Muse reaches Linear through its own connector, **not** through Codex MCP
setup. The GitHub original's `codex mcp add linear`, `config.toml` and
`codex mcp login` steps do not exist in Muse — never quote them to the user.

- Check first: `/opt/hatch/bin/linear status`
- If `not_connected`: run `authorize-url` and share **only** the returned
  `connect_url`. the user connects Linear himself; never ask for a token, API key
  or password in chat, and never sign in as him.
- The first connection is **read-only**. Before any write, run
  `status --for-command <permission>` (e.g. `issues.create` for a new issue,
  `*.manage` when the call includes an `id`). If the result says
  `scope_status: not_granted`, copy `scope_add_url` exactly onto its own line
  as `[Additional Linear access](<scope_add_url>)`, wait for consent, retry
  once, and never construct a scope URL yourself.
- OAuth access and Muse's approval for an action are separate — one never
  replaces the other. Every create / update / comment still asks for the
  user's approval first.
- `disconnect` only when the user asks — it removes the stored connection.

## Tool map (Muse — real tools only)

- `/opt/hatch/bin/linear status` — connection + scope check.
- `/opt/hatch/bin/linear list-tools` — the reviewed tools and their live
  input schemas, each with `hatch_permission` / `hatch_action`. **Never guess
  a tool name or a required field** — read the live schema first. While the
  grant is read-only, write tools are hidden and `list-tools` returns
  `additional_access` entries for them instead.
- `/opt/hatch/bin/linear call-tool --name <tool> --arguments-json '<json>'`
  — run one tool call. Build the JSON from the live schema.
- Write tools (appear once the write scope is granted): `save_issue`,
  `save_project`, `save_comment`, `save_issue_label` (create when the
  arguments omit `id`, update when they include it), plus
  `create_issue_label`. Read tools cover issues, comments, projects,
  documents, teams, users, cycles, labels and statuses.
- `muse.memory_search` — check what is already known (the user's teams, project
  names, past Linear work) before querying Linear; his own records outrank a
  guess.
- `browser.search` / `browser.open` — only for public Linear documentation
  or how-to questions. Never use a search snippet to claim Linear state.

## Run contract

- **Read first, write second.** List / get / search to build context before
  any create or update. Resolve the team, project and issue before editing,
  and keep every field and relationship outside the requested change.
- **Budgets (fixed).** One task: at most 3 list calls to locate the target,
  at most 1 get call per issue before editing, at most 10 writes per batch.
  Break larger bulk work into smaller batches and say so before starting.
  If a batch would exceed the budget, stop, report what is done, and ask
  whether to continue — never silently loop.
- **Approval before any outward change.** State exactly what will change
  (issue, field, old value → new value) and wait for yes. No approval, no
  write. This covers issues, projects, labels, comments and cycle changes.
- **Never retry a failed or timed-out write automatically.** Read the issue
  first — Linear may already have applied the change. A retry that duplicates
  a comment or an issue is worse than a missed write.
- **Never claim what was not run or seen.** An issue's status, assignee or
  due date is only what the last `call-tool` result showed, with the time it
  was checked. A search snippet is not a fact.
- **Pagination.** Follow the returned pagination fields to read more; do not
  stop at the first page and present it as the whole list.

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task
context (subagents do not inherit context). Sequential phases wait for the
previous handoff. A subagent's "success" report is never evidence on its own
— verify the files and tool results before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Connect | `skills/connect/SKILL.md` | Status, authorize or scope escalation, confirm workspace/team access |
| 2. Scope | `skills/scope/SKILL.md` | Clarify the goal, resolve team/project/issue/cycle identifiers |
| 3. Execute | `skills/execute/SKILL.md` | Read-first batched tool calls, then approved writes, bulk rules |
| 4. Workflows | `skills/workflows/SKILL.md` | The named workflow (sprint, triage, release, workload, retro…) |
| 5. Report | `skills/report/SKILL.md` | Summarize results, gaps/blockers, verification, next actions |

Small tasks (one issue read, one status check) skip the fan-out: run phases
1–3 inline in order. Multi-step work (sprint planning, triage of many
issues, a retrospective) runs all five phases.

## the user context

- **ShopExample** (his first startup, quick-delivery app) and **ExampleApp**
  (Android app, Kotlin) are the projects most likely to live in Linear. When
  he says "ShopExample" or "ExampleApp" without a team key, resolve the
  matching Linear team/project first — never guess the key from the name.
- **HSC Chemistry in Bengali:** study work is delivered in Bengali script,
  but Linear issue titles, labels and comments stay in whatever language the
  team already uses — do not translate existing issues. Summaries and
  explanations for the user himself can be in Bengali.
- **Stack:** Vercel + Supabase. A Linear issue about a deploy or backend
  belongs to that stack; do not propose a different one inside the issue.
- **Token discipline:** never pad work, never fake results, explicit stop
  conditions (see budgets above). If Linear is not connected, do the
  unblocked part (draft the issue text, plan the sprint) and say plainly the
  write waits on connection.

## Worked examples

**Example 1 — bug triage.** the user: "Triage the critical bugs for ShopExample and move the worst ones to In
Progress." Connect confirms Linear is connected with write scope. Scope
resolves the ShopExample team and lists open issues labelled `bug` at critical /
high priority. Execute reads each candidate issue, ranks by user impact, and
presents the top 3 with old → new status before touching anything. the user
approves; the writes run in one batch; Report lists what moved, what stayed
and why, and the one issue that could not be resolved (missing assignee).

**Example 2 — single issue, read-only.** the user: "What is the status of
FAS-118?" Connect confirms the read-only grant is enough — no scope check
needed. Scope resolves team ShopExample and issue key `FAS-118`. Execute reads
the issue once through `call-tool` and returns its status, assignee and due
date exactly as Linear showed them at 12:31 Asia/Dhaka. No write is
attempted, no approval is asked for, and Report states the check time so the
answer is never mistaken for live state later.

## Troubleshooting

- **Not connected:** `status` says so → `authorize-url`, share only the
  `connect_url`, the user connects, then retry once.
- **Write fails for missing access:** `status --for-command <permission>` →
  `scope_add_url` link → wait for consent → retry once.
- **Tool name / field error:** the live `list-tools` schema is the truth;
  re-read it, do not guess, and do not reuse a Codex MCP tool name.
- **Missing data:** verify workspace access, check for archived projects,
  confirm the correct team was selected — a wrong team is the most common
  cause of an empty list.
- **Performance / rate limits:** batch bulk operations, use specific filters,
  cache or reuse filters when listing frequently, and split large updates
  into smaller batches.

## Rules that never bend

- No passwords, tokens or API keys in chat or in skill files, ever.
- No app is connected by the skill itself; the user connects Linear himself.
- No email, message or post is sent on the user's behalf as part of a Linear
  task unless he explicitly asked for that send, naming the recipient.
- Never delete an issue, project or comment unless the user explicitly asked for
  that deletion, naming the item. Archiving is the safe default; say which
  one you used.
