---
name: context-budget
description: Answer "how much context is left?" from the harness's native meter, and audit installed context overhead (skills, rules, instructions) only when explicitly asked. Use for remaining-capacity, token-usage, or context-bloat questions.
---

# Context Budget

Two questions hide under "context budget", and they need opposite methods:

1. **Live usage** — how full is *this session's* window right now? Only the provider's native meter knows.
2. **Installed overhead** — how much context do installed skills/rules/instructions consume before anything is typed? A bounded, estimated static audit, behind an explicit opt-in.

Conflating them produces confident, wrong numbers. Keep them separate, and keep the audit behind the opt-in.

## Default: live context

Treat an invocation with no audit request as a live-context request. This includes requests for the current window, remaining capacity, headroom, token usage, or a context breakdown — and phrases like "context is heavy" or "how much is left" never imply an audit request.

For this default path:

- Do not call or use tools.
- Do not scan or read files.
- Do not run shell commands, provider CLIs, debug logging, or MCP discovery.
- Reply with only the native command and one short explanation.

Route by the active harness:

| Harness | Native command | Guidance |
|---|---|---|
| Codex CLI | `/status` | Shows current token usage and remaining context capacity. Use `/statusline` and enable **Context stats** plus **Token counters** for a persistent footer meter |
| Codex app | `/status` | Shows current thread context usage and rate limits |
| Claude Code | `/context` | Shows the live context breakdown. Use `/context all` for expanded items |
| Other or unknown | None verified | State that live provider state cannot be read here and ask which harness is active |

These commands are documented in the [Codex command reference](https://developers.openai.com/codex/cli/slash-commands) and [Claude Code command reference](https://code.claude.com/docs/en/commands). For usage/consumption in Claude Code, `/usage` is the command and `/cost` an alias (version-appropriate; see the same reference).

A skill cannot invoke a TUI slash command on the user's behalf. Never replace the native command with an estimated scan: only the harness accounts for system prompt, tool definitions, compaction, and caching, and an estimate dressed as a measurement is worse than no number. If the user is worried about running out, one practical lever is fine to add (compact, start fresh with a summary, trim installed overhead via the audit below) — but the reply stays short.

## Explicit static audit

Run an installation/configuration audit only when the user explicitly says `--audit`, "audit installed components", or equivalent unambiguous wording ("audit my setup", "which skills are heaviest"). `--verbose` changes report detail; it does not opt into an audit by itself.

If the audit scope is ambiguous, ask for the harness and installation root before reading anything. Keep every audit bounded and read-only:

1. Inspect only the named plugin/install root and the named harness's known configuration files.
2. Never recursively enumerate the workspace root, home directory, provider cache, transcripts, debug logs, or unrelated worktrees.
3. Never launch a provider CLI, MCP server, or debug session to count tools.
4. Cap inventory output at 50 entries per component class; summarize the rest.
5. Do not write temporary logs or copy configuration content into the report.

Audit only the component metadata relevant to eager discovery:

- Agent and skill descriptions (the always-loaded frontmatter)
- Command descriptions, when the harness discovers them eagerly
- Always-loaded instruction files in the explicitly named scope
- Configured MCP tool schemas, when an existing bounded manifest exposes them

Full skill, agent, command, and rule bodies are generally on-demand content. Report their disk size separately from estimated eager overhead instead of adding every body to the session baseline — counting bodies as always-on inflates overhead and leads to deleting useful skills; descriptions are the standing cost.

### Method

1. Inventory the components above within the named scope.
2. Measure each in bytes and convert to approximate tokens (roughly 4 bytes/token for English prose; code and non-English text differ — state the divisor used). Prefer a real tokenizer if one is available for the model in question.
3. Separate **always-on** cost (instructions, descriptions, tool schemas) from **on-demand** cost (bodies, referenced docs). Always-on is the number that matters every session; on-demand matters only when triggered.
4. Rank contributors and flag duplicates (same guidance in two files), dead weight (skills never used, rules for removed tools), and oversized descriptions (frontmatter is paid every session — keep it tight). Do not recommend cuts without usage evidence: a heavy skill used daily earns its place; a light one never triggered may not.

### Audit output

A compact report containing:

- Harness and exact paths inspected
- Estimated eager/discovery overhead by component class (component, approx tokens, always-on or on-demand)
- Installed counts and the heaviest metadata entries
- Assumptions, unavailable measurements, and up to three optimizations with concrete actions

Every calculated token number is an estimate of static configuration overhead, not live session context. Do not claim an estimate is provider-reported, current, exact, or evidence of realized savings — "~3.2k tokens (estimated at 4 bytes/token)" is honest, "3,187 tokens" from a byte count is not. Direct the user back to the native live-context command for current usage.

## Optional selected-record diagnostic

Inspect a persisted record only when the user explicitly selects that file for this diagnostic. This is separate from the default live-context request and from the installation audit. Persisted session files measure disk bytes, not context: attachments, tool results, and metadata inflate them, and compaction means the live window may hold far less.

For a local file diagnostic, explicitly select a stable, regular JSONL file or a snapshot you intend to inspect, and replace the example path below; this does not find or reconnect a session. The snippet prints aggregate byte counts only. It reads one line at a time, so memory use depends on the largest record; avoid very large records and actively growing files.

```sh
python3 "/path/to/selected-session.jsonl" <<'EOF'
import json
import sys
from collections import Counter

sizes = Counter()
try:
    with open(sys.argv[1], "rb") as source:
        for raw in source:
            try:
                record = json.loads(raw.decode("utf-8"))
                kind = record.get("type") if isinstance(record, dict) else None
            except (UnicodeDecodeError, json.JSONDecodeError):
                kind = None
            bucket = kind if isinstance(kind, str) else "unclassified"
            sizes[bucket if bucket == "attachment" else
                  ("unclassified" if bucket == "unclassified" else "other")] += len(raw)
except OSError:
    print("Cannot read selected JSONL file.", file=sys.stderr)
    raise SystemExit(1)

total = sum(sizes.values())
share = sizes["attachment"] * 100.0 / total if total else 0.0
print(f"persisted {total}B | attachment records {sizes['attachment']}B ({share:.1f}%) | "
      f"other records {sizes['other']}B | unclassified {sizes['unclassified']}B")
EOF
```

Reading the result honestly:

- The three categories add up to the original file bytes, including line endings and blank lines.
- `attachment` is an exact record-type filter, not a guarantee about a harness's current internal schema. Other records have a different string `type`; malformed JSON, invalid UTF-8, non-object values, missing or non-string types, and blank lines are unclassified.
- Neither category means "conversation", and the percentage is only a share of persisted bytes.
- These counts do not establish active context, remaining room, token usage, billing, or what a reconnect loads. Never convert them to "tokens used" or "context remaining". For current harness-reported context and usage, use the version-appropriate [`/context` and `/usage` commands (`/cost` is an alias)](https://code.claude.com/docs/en/commands).

## Decision table

| User says | Path |
|---|---|
| "How much context is left?" / "context is heavy" | Default: native command only, no tools |
| "`--audit`" / "audit installed components" | Bounded static audit of the named scope |
| "`--verbose`" alone | Still default; verbose is detail, not opt-in |
| "Analyse this session file" + explicit path | Selected-record diagnostic, byte shares only |
| Harness unknown | Say live state can't be read; ask which harness |

## Pitfalls

- **Estimating live usage from files** — the single most common failure; don't.
- **Auditing unprompted** — a full inventory when the user asked "how much is left?" answers the wrong question, slowly.
- **Counting skill bodies as always-on** — inflates overhead, invites bad deletions.
- **False precision** — label every estimate with its divisor or tokenizer.
- **Unbounded audit scope** — recursive home/workspace scans, provider caches, transcripts, and debug logs are all out of bounds.
- **Recommending cuts without usage evidence.**

## Verification gate

- [ ] Live questions answered with the native command only, no tool use
- [ ] Audit ran only on explicit opt-in, within the named scope, read-only, capped at 50 entries per class
- [ ] Always-on and on-demand costs reported separately; estimates labelled as estimates
- [ ] Transcript diagnostics reported as persisted byte shares, never as tokens or remaining context
