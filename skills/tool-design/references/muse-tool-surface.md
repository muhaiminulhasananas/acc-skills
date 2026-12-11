# Muse Tool Surface (Tool Design)

Ground every tool design in what Muse can actually call. A design that assumes a capability outside this list is a failed design — Inventory must catch it before Contract drafts anything.

## Agent-side tools (what the agent itself calls)

| Tool | What it does | Design note |
|---|---|---|
| `muse.exec` | Run a shell command in the VM | The primitive behind most designed tools; a script under `~/workspace` is usually invoked through this |
| `muse.read` / `muse.write` / `muse.edit` | Read, write, and edit files | File access for tools that consume or produce documents |
| `muse.memory_search` / `muse.memory_get` | Search the user's durable memory | A tool that needs user context reads memory first, never guesses |
| `browser.search` / `browser.open` | Public web search and page text | Discovery only; never establishes live prices, stock, or account state |
| `subagent.spawn` | Dispatch one focused agent with a brief | How phases run; a designed tool never spawns agents itself — orchestration stays with the caller |
| `artifact` tools | Build durable documents, pages, spreadsheets | The delivery route when the user asked for a file |
| `muse.skill_search` | Find skills by capability | Check before designing: a skill may already own the job |

## Connector CLIs (what designed tools wrap)

Executable CLIs live under `/opt/hatch/bin`. Each has a `CONNECTOR.md` under `/opt/hatch/connectors/<name>/` — read it before wrapping anything. Known-good examples in the user's setup:

| Connector | CLI | Typical designed-tool use |
|---|---|---|
| GitHub | `github` | Read repos, files, issues (read-only calls via `call-read-tool`); never design a tool that writes without approval |
| Gmail | (connector commands) | Search/read mail; sending always needs approval |
| Google Calendar | (connector commands) | Read events, check free/busy; creating events needs the user's confirmation |
| Google Sheets / Docs / Drive | (connector commands) | Read and edit the user's documents |
| Stripe | (connector commands) | Charges, refunds, customers — always destructive: idempotency + dry-run default |
| Vercel | (connector commands) | Deployments, logs, domains — read first, deploy only on approval |
| Zapier | (connector commands) | Automation across connected apps |

## Workspace scripts (the pattern to copy)

Good existing examples of agent-callable scripts — study these before writing a new one:

- `~/.claude/skills/csv-data-summarizer/scripts/analyze.py` — stdlib only, no network, reads a file, writes a JSON facts file, never modifies its input, never writes outside `--out`. The model for a well-designed script tool.
- `~/.claude/skills/statistical-analysis/scripts/test.py` — deterministic computation behind a skill phase.
- `~/.claude/skills/skill-creator/scripts/quick_validate.py` — a validator script: one input, one verdict, exit code carries pass/fail.

A script designed as a tool follows the same contract as any tool: named by its job, arguments documented with examples, JSON output on stdout, errors as structured messages with a retry verdict, exit code 0 = pass / 1 = fail / 2 = bad input.

## What does NOT exist — never design around these

- No `claude -p`, no Claude Code lifecycle hooks, no slash commands. Those belong to Claude Code, not Muse.
- No MCP `ServerName:tool_name` routing in Muse. Tool naming here is `snake_case` with a domain prefix, not a server prefix.
- No direct database connection. A tool that needs a database reads through an approved connector or a script that opens a file — it never assumes a live Postgres/MySQL handle.
- No silent outward action. A tool that emails, messages, posts, charges, or publishes always has an approval gate and a dry-run default.
