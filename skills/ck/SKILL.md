---
name: ck
description: Persistent per-project memory across agent sessions via a small Node CLI — register a project, save session state with decisions and next steps, resume with a compact briefing, list or forget projects, and migrate legacy context data. Use when context must survive between sessions or a project is picked up without re-explaining it.
---

# ck — Context Keeper

Sessions end; projects don't. `ck` stores a small structured brief per project outside the repo, so a fresh session starts from "where we left off" instead of archaeology.

## Mechanics

One dependency-free Node script drives everything: `scripts/ck.mjs` beside this file (call its directory `${CLAUDE_SKILL_DIR}` where the host provides it, else use the absolute path). **Run it from the project directory** — the working directory identifies the project. Never hand-edit the stored JSON or generated Markdown; go through the script so registry and context stay consistent.

```text
$CK_HOME or ~/.claude/ck/
  projects.json            registry: path -> {name, contextDir, lastUpdated}
  contexts/<slug>/
    context.json           source of truth
    CONTEXT.md             generated view
```

Set `CK_HOME` to relocate storage (tests, sandboxes, shared setups).

## Commands

### Register — `init`, then confirm, then save
```bash
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" init
```
Prints a detected draft as JSON (name, description, stack, repo, whether already registered). Show it to the user, apply edits, ask for goal and constraints if missing, and only after confirmation persist it — JSON via quoted heredoc on stdin, never `echo '...'` (an apostrophe would break out of the quoting):

```bash
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" save --init <<'CK_JSON'
{"name":"…","path":"…","description":"…","stack":["…"],"goal":"…","constraints":["…"],"repo":"…"}
CK_JSON
```

Re-registering an existing project updates its profile and preserves session history.

### Save session state — `save`
The one step needing judgement. Distil the session into: `summary` (one short sentence), `leftOff` (the specific file/feature/bug in flight), `nextSteps` (ordered, concrete), `decisions` as `{what, why}` pairs, `blockers`, and `goal` **only if it changed**. Show the draft and get a yes/edit before writing:

```bash
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" save <<'CK_JSON'
{"summary":"…","leftOff":"…","nextSteps":["…"],"decisions":[{"what":"…","why":"…"}],"blockers":[]}
CK_JSON
```

Write decisions with their *why* — future sessions need the reasoning, not just the outcome. Keep summaries factual; this file is memory, not marketing. Never store secrets, tokens, or personal data in context.

### Resume / info / list
```bash
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" resume [name|number]   # full briefing
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" info   [name|number]   # one-glance snapshot
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" list                   # all projects, numbered
```
With no argument, the project is resolved from the current directory (or its nearest registered ancestor). Present output, then ask whether to continue from there or whether anything changed; if it changed, save an update immediately. Treat the briefing as a claim about the past — verify against the repo (branch, files, tests) before acting on stale next steps.

### Forget — destructive, confirm first
Resolve the exact project (list if unsure), ask for explicit confirmation naming it, then:
```bash
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" forget [name|number]
```
The script refuses paths outside its contexts directory, but deletion is still permanent — no undo.

### Migrate legacy data
```bash
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" migrate --dry-run   # preview
node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" migrate             # convert v1 meta.json + CONTEXT.md
```
Originals are kept as `meta.json.v1-backup`; nothing is deleted.

### Session-start hook (optional)
Register the `hook` subcommand as a SessionStart hook to inject a compact brief automatically; it stays silent in unregistered directories:

```json
{ "hooks": { "SessionStart": [ { "hooks": [
  { "type": "command", "command": "node \"$HOME/.claude/skills/ck/scripts/ck.mjs\" hook" }
] } ] } }
```
Use `$HOME` or an absolute path — `~` does not expand inside double quotes. Adjust the path to where this skill actually lives.

## Rules and failure handling

- Command names are case-insensitive at the chat level (`/ck:save`, `/CK:SAVE`).
- Non-zero exit: show the script's message; don't improvise a fix by editing stored files.
- Malformed registry JSON: the script refuses rather than silently resetting — tell the user, offer to inspect/back up before any reset.
- A briefing that contradicts the repo loses: trust the repo, then save a corrected session.

## Verification

After init/save, run `info` (or `resume`) and confirm the stored brief matches what was confirmed. For script changes, test in a throwaway `CK_HOME` with a scratch project: init → save --init → save → resume → list → forget.

## Reference files

- `references/behavior-and-data.md` — invocation contract, schemas, resolution, rendering, hook, migration.
- `references/operations-and-rendering.md` — lifecycle, detection precedence, git/native-memory detail, troubleshooting, verification matrix.
