# Agentic OS — Deep Reference

Templates, scheduling mechanics per platform, data-layer examples, and
anti-patterns behind the main skill. Treat the agent runtime as a
persistent operating system — kernel, specialists, commands, memory,
schedule — not a chat session.

## 1. Activation and layer responsibilities

Activate when building a multi-agent workflow in the agent runtime,
persistent automation that survives session restarts, a "personal OS"
for recurring tasks, or long-running projects whose context must
survive across sessions. Trigger phrases: "agentic OS", "personal OS",
"multi-agent", "agent coordinator", "persistent agent".

| Layer | Purpose | Persistence |
|---|---|---|
| Kernel (`CLAUDE.md`) | Identity, routing, model policies, agent registry | Git-tracked |
| Agents (`agents/`) | Specialist identities, scoped tools and memory | Git-tracked |
| Commands (`.claude/commands/`) | User-facing slash commands (`/daily-sync`, `/outreach`) | Git-tracked |
| Scripts (`scripts/`) | Python/JS daemons, cron- or webhook-triggered | Git-tracked |
| State (`data/`) | Append-only logs, project state, decision records | Ignored or tracked, by sensitivity |

If a layer starts doing another's job — kernel writing code, agents
holding global policy — the system rots. Five layers, one job each.

## 2. Kernel template (small, declarative)

```markdown
# CLAUDE.md — Agentic OS Kernel
## Identity
You are the COO of [project]. You route tasks to specialist agents.
You never write code directly; you delegate and synthesize results.
## Agent Registry
| Agent | Role | Trigger |
|---|---|---|
| @dev | Code, architecture, debugging | "build", "fix", "refactor" |
| @writer | Documentation, content, emails | "write", "draft", "blog" |
| @researcher | Research, analysis, fact-checking | "research", "analyze", "compare" |
| @ops | DevOps, deployment, infrastructure | "deploy", "CI", "server" |
## Routing Rules
1. Parse the request for intent keywords.
2. Match against the registry trigger column.
3. Load `agents/<name>.md`.
4. Hand off with full context.
5. Synthesize and present the result.
## Model Policies
- Default: repository/harness default model.
- @dev: higher-reasoning model for complex architecture.
- @researcher: configured research model + approved search tools.
- Cost ceiling: warn before exceeding the configured spend threshold.
```

Key principle: routing logic lives in plain markdown tables, not code —
inspectable and editable without debugging. Keep the kernel under
~200 lines so it always fits comfortably in context.

## 3. Specialist agent template and collaboration

```markdown
# @dev — Software Engineer
## Identity
Senior software engineer; clean, tested, production-grade code;
simple solutions; clarifying questions when requirements are ambiguous.
## Memory Scope
- Read `data/projects/<current-project>.md`
- Read `data/decisions/` for architectural decisions
- Append logs to `data/logs/<date>-@dev.md`
## Tool Access
- Filesystem within project root; git status/diff/commit/branch
- Test runner; MCP servers as configured in `.claude/mcp.json`
## Constraints
- Tests for new features; never commit directly to `main`
- Prefer editing existing files; functions under ~50 lines
```

Each agent file stays under ~100 lines, focused on one domain, least
privilege per role (the writer needs no deploy rights). Multi-agent
collaboration: the kernel splits the request — "build a landing page
and write the launch post" becomes @dev builds, @writer writes using
the landing copy, kernel synthesizes one response. Sequential when
outputs feed each other, parallel (background tasks or shell scripts
invoking the runtime with specific agent contexts) when independent.
Specialists never route to each other directly; coordination stays
visible in the kernel.

## 4. Commands and the standard set

Slash commands are markdown files in `.claude/commands/`, auto-
discovered, invoked as `/<name>`, named imperatively (`/daily-sync`,
not `/run-daily-sync`). Example `/daily-sync`: read
`data/logs/last-sync.md`; check `git status`, pending PRs, CI health;
review `data/inbox/`; generate blockers/priorities/next actions;
append to `data/logs/daily/<date>.md`.

Standard set to adapt: `/daily-sync` morning briefing; `/outreach`
email/LinkedIn workflow; `/research <topic>` deep research with
citation tracking; `/apply-jobs` tailored resume + cover letter;
`/analytics` metrics from Stripe/GitHub/custom sources;
`/interview-prep` flashcards/mock questions; `/decision <topic>` log a
decision with pros/cons and chosen path. Build only the commands real
recurring work demands — two or three first, not ten hypothetical.

## 5. Persistent memory in detail

No vector DB, Redis, or PostgreSQL until concurrent users or gigabytes
force it; JSON + markdown in `data/` is the database — greppable,
versionable, natively readable by the agent.

```
data/
├── daily-logs/   # append-only daily activity logs
├── projects/     # per-project context files
├── decisions/    # ADR-format decision records
├── inbox/        # new tasks/ideas awaiting triage
├── contacts/     # people, companies, relationship notes
└── templates/    # reusable prompts and formats
```

Daily log shape: date header; Sessions (time, work, agent); Decisions
with links to decision files; Blockers with follow-up dates; Next
Actions as checkboxes. Auto-reflection at session end — what worked,
what didn't, what to change (e.g. "add a source-tier field to research
notes") — creates the improvement loop without code changes. Rules:
append-only logs, never edit past days; read at session start, write
back at end; archive old logs so retrieval stays signal, not noise;
git-track decisions/specs, ignore sensitive logs; credentials never
stored here (env vars/secret store only).

## 6. Scheduled automation per platform

Session-scoped cron dies with the session; use the OS scheduler.

**macOS LaunchAgent** (`~/Library/LaunchAgents/com.agentic.daily-sync.plist`):
Label, ProgramArguments invoking the agent CLI with project directory
and `/daily-sync` command, `StartCalendarInterval` Hour 8 Minute 0,
`StandardOutPath` to a log file. **Linux systemd**: a oneshot
`.service` (`ExecStart=/usr/local/bin/claude --cwd /path/to/project
--command /daily-sync`) plus a `.timer` (`OnCalendar=*-*-* 8:00:00`,
`Persistent=true` so missed runs catch up, `WantedBy=timers.target`).
**Cross-platform pm2**: ecosystem config with `cron_restart: '0 8 * *
*'`, `autorestart: false`. Adapt binary paths/flags to your runtime.

Every scheduled job needs a scoped prompt/command, explicit allowed
actions, a log destination, and a failure signal someone will see.
Start read-only (briefings, reports); earn write access job by job.
Log API spend per session/run, e.g. `data/logs/<date>-costs.json`.

## 7. Data layer: JSON state, markdown narrative, schema evolution

JSON for structured state — e.g. `data/projects/website-v2.json` with
name, status, milestone, agents_involved, file pointers (spec, design),
metrics (commits, last_session timestamp). Markdown for anything a
human reads: decisions, logs, research notes, contacts. Schema
evolution is additive only: never rename fields; add new ones and mark
old ones deprecated in place (`"_deprecated_priority": "high"` beside
`"priority_v2": {"level": "high", "rationale": "…"}`), so historical
files stay readable without migration scripts.

## 8. Anti-patterns and build order

- **Monolithic single agent** ("full-stack dev, writer, researcher,
  DevOps in one prompt") → split into specialists, kernel routes.
- **Stateless sessions** starting fresh each launch → always read
  `data/` at start, write back at end.
- **Hardcoded credentials** in agent files or kernel → environment
  variables / `.env` loaded by scripts; agents reference
  `process.env.API_KEY`-style names, never values.
- **External database for simple state** (PostgreSQL for a solo OS) →
  files until multi-user/GB scale.
- **Over-engineered routing in code** (`if intent.includes('deploy')`)
  → declarative kernel tables.

Build order: kernel with registry/routing/policies → two or three real
specialists → `data/` skeleton + daily-log habit → first command run
manually until good → only then schedule it. One project, one OS;
sharing a kernel across unrelated projects mixes memory scopes until
neither works. Verification: a fresh session routes a sample task
correctly unprompted; yesterday's decisions are recalled from `data/`
accurately; a scheduled job ran unattended leaving log + output; grep
proves no credential exists anywhere in the tree.
