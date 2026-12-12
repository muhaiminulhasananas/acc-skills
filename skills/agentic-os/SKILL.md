---
name: agentic-os
description: Build a persistent multi-agent working system on an agent runtime — a small kernel file that routes work to specialist agents, slash commands for recurring workflows, file-based memory that survives sessions, and scheduled automation without external databases. Use when setting up a personal/team "agent OS", long-running projects needing cross-session context, or recurring automated workflows.
---

# Agentic OS: A Runtime, Not a Chat Session

A chat session forgets. An agentic OS remembers: it has a kernel that
routes work, specialists who do it, commands for the recurring jobs,
memory on disk, and a schedule that runs whether or not anyone is watching.
This skill builds that from plain files — markdown and JSON in a repo —
so the whole system is inspectable, diffable, and editable without tooling.

## Architecture at a Glance

```
project/
├── CLAUDE.md            # kernel: identity, agent registry, routing, policies
├── agents/              # one markdown file per specialist
├── .claude/commands/    # slash commands: the user-facing workflows
├── scripts/             # scheduled/event-driven jobs
└── data/                # state: logs, decisions, project context (files, not a DB)
```

Five layers, each with one job. If a layer starts doing another's job
(kernel writing code, agents holding global policy), the system rots.

## The Kernel: Small and Declarative

The kernel file is read at session start. It routes; it does not execute.
Keep it under ~200 lines so it always fits comfortably in context:

```markdown
# Kernel
You coordinate this project. You route tasks to specialists and
synthesize results; you do not do specialist work yourself.

## Registry
| Agent       | Owns                              | Route here when…            |
|-------------|-----------------------------------|-----------------------------|
| @dev        | code, architecture, debugging     | "build", "fix", "refactor"  |
| @writer     | docs, posts, email drafts         | "write", "draft", "announce"|
| @researcher | research, fact-checking           | "research", "compare"       |
| @ops        | deploys, CI, infrastructure       | "deploy", "CI", "server"    |

## Routing
1. Identify intent. 2. Load the matching agent file.
3. Hand off with full context. 4. Synthesize and report back.

## Policies
- Model tiers: default for routine work; higher reasoning for architecture.
- Cost ceiling: warn before a run expected to exceed the set threshold.
- Never act externally (send, publish, deploy) without user approval.
```

Routing lives in a readable table, not code. When routing misbehaves, you
edit a table row — you don't debug a program.

## Specialist Agents

One file per specialist, under ~100 lines, with four sections:

- **Identity** — role, standards, what "good" looks like.
- **Memory scope** — exactly which `data/` files it reads and where it
  appends logs. Scoped memory prevents every agent loading everything.
- **Tool access** — what it may use; least privilege per role (the writer
  doesn't need deploy rights).
- **Constraints** — hard rules (tests required, branch policy, style).

Multi-agent work: the kernel splits the request, runs specialists
sequentially when outputs feed each other, in parallel when independent,
then synthesizes one answer. Specialists never route to each other
directly — coordination stays visible in the kernel.

## Commands: Recurring Workflows as Files

Each slash command is a markdown file describing a repeatable workflow:
what to read, what to check, what to produce, where to write it. Name them
as imperatives (`/daily-sync`, `/weekly-review`, `/decision`). A good
command set covers: a morning/status briefing, the project's top two or
three recurring jobs, a research command with citation tracking, and a
decision-logging command. Commands are discovered from the commands
directory automatically; no registration code.

## Memory: Files Are the Database

Until you have concurrent users or gigabytes of state, files beat a
database: they're greppable, versionable, and the agent can read them
natively.

```
data/
├── daily-logs/    # append-only, one file per day
├── projects/      # per-project context
├── decisions/     # decision records with rationale
├── inbox/         # untriaged tasks/ideas
└── templates/     # reusable formats
```

Rules that keep memory trustworthy:

- **Append-only logs.** Never rewrite history; corrections are new entries.
- **Read at start, write at end.** Every session loads relevant context
  first and records outcomes, decisions, and next actions before closing.
- **JSON for structured state, markdown for narrative.** Don't force prose
  into JSON or parse tables out of prose.
- **Evolve schemas additively.** Add fields, deprecate old ones in place;
  never rename — historical files must stay readable without migrations.
- **Reflect briefly.** End sessions with three lines: what worked, what
  didn't, what to change. This is the feedback loop that improves the OS
  without code changes.
- Decide what's git-tracked (decisions, specs) vs ignored (sensitive logs),
  and never store credentials in any of it — env vars / secret store only.

## Scheduled Automation

Session-scoped scheduling dies with the session. For work that must run
unattended, use the OS scheduler (launchd on macOS, systemd timers or cron
on Linux, a process manager cross-platform) invoking the agent CLI
headlessly in the project directory. Each scheduled job needs: a scoped
prompt/command, explicit allowed actions, a log destination, and a failure
signal someone will actually see. Start read-only (briefings, reports);
earn write access job by job. Log cost per run alongside output.

## Build Order

1. Kernel with registry + routing + policies.
2. Two or three specialists for your real recurring work — not ten
   hypothetical ones.
3. `data/` skeleton + daily-log habit.
4. First command (usually the briefing), run manually until it's good.
5. Only then schedule it, and add specialists/commands as real work demands.

One project, one OS. Sharing a kernel across unrelated projects mixes
memory scopes and routing until neither works.

## Verification Gate

The OS is real when: a fresh session routes a sample task to the right
specialist without prompting; yesterday's decisions are recalled from
`data/` accurately; a scheduled job ran unattended and left a log + output;
and no credential exists anywhere in the tree (grep to prove it).

## Pitfalls

- One monolithic agent that does everything — split by domain, route centrally.
- Stateless sessions that re-derive context every morning.
- Reaching for Postgres/Redis/vector DBs before files actually hurt.
- Routing logic buried in code instead of the kernel table.
- Scheduling write-capable jobs before the manual version is trustworthy.
- Memory that grows unbounded and unpruned until retrieval is noise —
  archive old logs, keep current context lean.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
