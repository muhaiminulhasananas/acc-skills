# ck Behaviour & Data Reference — detail expansion

Companion to the main skill. The implementation is one dependency-free Node
script (`scripts/ck.mjs`, Node stdlib only); commands are deterministic —
the only step needing model judgement is distilling a session for `save`.
Present script stdout to the user verbatim; do not paraphrase briefings.

## 1. Invocation contract

- Chat commands `/ck:init|save|resume|info|list|forget|migrate` are
  case-insensitive (`/CK:SAVE` works). They map to subcommands of the one
  script: `node "${CLAUDE_SKILL_DIR}/scripts/ck.mjs" <command> [arg]`, where
  `${CLAUDE_SKILL_DIR}` is filled by the host or replaced with the absolute
  skill directory. Manual installs typically live under `~/.claude/skills/ck`;
  plugin installs live inside the plugin — always resolve the real path.
- Run from the project directory, never `cd` into the skill directory: the
  working directory (`$PWD`, falling back to `process.cwd()`) identifies the
  project.
- Expand `~` as `$HOME` in shell calls; `~` does not expand inside double
  quotes.
- Exit 0 = success, exit 1 = error with the message on stdout (invalid-JSON
  detail also on stderr). On exit 1, show the message; do not improvise by
  editing stored files.
- JSON input goes on stdin via a quoted heredoc (`<<'CK_JSON'`), never
  `echo '...'`: an apostrophe in any field would terminate the quoting and
  hand the rest to the shell.

## 2. Data layout

```text
$CK_HOME or ~/.claude/ck/
├── projects.json          registry: absolute path -> {name, contextDir, lastUpdated}
├── current-session.json   {sessionId, projectPath, projectName, startedAt} (hook-written)
└── contexts/<contextDir>/
    ├── context.json       SOURCE OF TRUTH (structured, version 2)
    └── CONTEXT.md         generated view — never hand-edit
```

`CK_HOME` relocates storage (tests, sandboxes). Writes are atomic
(temp file + rename) and JSON is pretty-printed with a trailing newline.
`context.json` fields: `version: 2`, `name` (= contextDir slug),
`displayName` (human name), `path`, `description`, `stack[]`, `goal`,
`constraints[]`, `repo`, `createdAt`, `sessions[]`. Each session: `id`,
`date` (ISO day), `summary`, `leftOff`, `nextSteps[]`,
`decisions[{what, why}]`, `blockers[]`, optional `gitActivity`.
`contextDir` derivation: name lowercased, whitespace→dashes, non
`[a-z0-9-]` stripped; collisions get `-2`, `-3`, … suffixes; a name with no
ASCII letters/digits at all falls back to `project-<8 hex of sha256(path)>`
so the directory is never empty (which would resolve to the contexts root).
Re-registering a project keeps its existing contextDir, `createdAt`, and
session history, updating only the profile fields.

## 3. Project resolution

No argument: match the registry by current directory (exact path, else the
nearest registered ancestor; path comparison is case-insensitive on
Windows). Numeric argument: 1-indexed into the list sorted alphabetically by
contextDir — the same order `list` prints, so numbers are stable. Name
argument: case-insensitive exact match, then prefix, then substring.
Unresolvable: exit 1 with `No project matching "<arg>".` or "This directory
is not registered", plus the init hint.

## 4. init: detection, then confirmation

`init` only detects and prints a JSON draft; nothing is written until the
user confirms and `save --init` persists it. Draft fields: `path`, `name`,
`description`, `stack`, `goal`, `constraints`, `repo`, `alreadyRegistered`.
Detection sources, in effect:
- `package.json`: name (scope stripped), description; stack from
  dependencies+devDependencies via a known-map (next→Next.js, react, vue,
  svelte, astro, express, fastify, hono, nestjs, typescript, prisma,
  drizzle, Neon, Upstash Redis, Clerk, Stripe, tailwindcss), plus
  TypeScript if `tsconfig.json` exists. Malformed JSON is ignored.
- `go.mod` (module basename), `Cargo.toml` / `pyproject.toml` (`name = "..."`)
  for names; presence of `pyproject.toml`/`requirements.txt`/`go.mod`/
  `Cargo.toml`/`pubspec.yaml`/`Gemfile` adds Python/Go/Rust/Flutter-Dart/Ruby.
- `.git/config`: first `url = ...` becomes `repo`.
- `CLAUDE.md` sections: `## Current Goal` (first line), `## Do Not Do`
  (bullets → constraints), `## Tech Stack` (comma/newline list, only if no
  stack detected yet), `## What This Is` or `## About` (first line →
  description).
- `README.md` fallback description: first line that is not a header, badge/
  image, quote, link, or rule, truncated to 120 chars.
- Name fallback: directory basename, lowercased, spaces→dashes.

Present the draft as a confirmation block (Project / Description / Stack /
Goal / Do-nots or "None" / Repo or "none"), wait for approval, apply edits,
then `save --init` with schema `{"name","path","description","stack":[],
"goal","constraints":[],"repo"}`. `name` and `path` are required. Guards:
if the project is registered but its `context.json` is unreadable, refuse
and change nothing; if it has `CONTEXT.md` but no `context.json` (v1 data),
refuse and direct the user to `migrate` first.

## 5. save: the judgement step

Distil the conversation: `summary` (one sentence, ~10 words max, what was
accomplished), `leftOff` (the specific file/feature/bug in flight),
`nextSteps` (ordered, concrete), `decisions` as `{what, why}` (the why is
the point), `blockers` (empty array if none), `goal` only if it changed
this session. Show a draft — `Session: '<summary>' — save this? (yes/edit)`
— and wait for confirmation before writing. Schema is exact:
`{"summary","leftOff","nextSteps":[],"decisions":[{"what","why"}],
"blockers":[]}`; a missing summary defaults to "Session saved", a string
`nextSteps` is wrapped into an array, empty blockers are filtered.
Mechanics: session id comes from `current-session.json` (written by the
hook) or a fresh 8-hex id; re-saving the same session id replaces that
session instead of duplicating it. Git activity since the previous
session's date is captured automatically (`git log --oneline --since=…`,
commit count plus files-changed from `diff --shortstat` over at most 50
commits; 3-second timeouts; non-git projects simply omit it). A changed
`goal` updates the profile. `context.json` + regenerated `CONTEXT.md` are
written and the registry `lastUpdated` is bumped.
Native-memory side effect: a Markdown entry is also written under the host's
per-project memory directory (`~/.claude/projects/<path with every
non-alphanumeric char replaced by '-'>/memory/ck_<date>_<id8>.md`) with
frontmatter (`name`, `description`, `type: project`, `source: ck`,
`sessionId`) and Decisions / Left Off / Next Steps / Blockers / Git Activity
sections. Failure there warns on stderr and never blocks the save.
Confirmation output: `✓ Saved. Session: <id8>`, optional `Git: …` line,
shown verbatim. Never store secrets, tokens, or personal data in a save.

## 6. resume / info / list rendering

`resume [name|number]`: if the project's path differs from cwd, print
`→ cd <path>` (or `WARNING Path not found: <path>`), then the bordered
briefing box (57 chars wide, values truncated with `…`): RESUMING name,
last session as relative label (Today / 1 day ago / N days ago) + session
count, session id (first 8), WHAT IT IS / STACK / PATH / REPO (if set) /
GOAL rows, WHERE I LEFT OFF bullets (multi-line leftOff splits), numbered
NEXT STEPS, BLOCKERS (or None), GIT line when present, DO NOT constraints.
Afterwards ask "Continue from here? Or has anything changed?"; reported
changes trigger an immediate `save`. Treat the briefing as a claim about the
past — verify branch/files/tests before acting on stale next steps.
`info [name|number]`: compact snapshot — name, 44-dash rule, PATH/REPO/
SESSION/GOAL, left-off bullets, next steps, blockers. No follow-up question.
`list`: ASCII table sorted by contextDir — `#`, Project (current project
marked `<-`, truncated to 18), Status from staleness (● Active <1 day,
◐ Warm ≤5 days, ○ Stale beyond/unknown), Last Seen, Session id8, Last
Summary (34 chars) — then "Resume which? (number or name)". A number/name
reply means run `resume`. Empty registry: exit 1, "No projects registered".

## 7. forget

Resolve the project first (list if unsure), ask "This will permanently
delete context for '<name>'. Are you sure? (yes/no)" in chat — the script
itself is the do-it step with no prompt. It deletes the context directory
recursively and removes the registry entry, but refuses any target that is
not strictly inside the contexts directory (relative-path check), so a
corrupted registry cannot turn it into `rm -rf` elsewhere. Deletion is
permanent; there is no undo and native-memory entries are not removed.

## 8. migrate (v1 → v2)

`migrate --dry-run` previews; `migrate` converts every registered v1 project
(`CONTEXT.md` + `meta.json`) to v2 `context.json`. Already-v2 projects are
skipped; a `context.json` that exists but is not a readable v2 context is
an error, skipped without changes. Parsing: sections What This Is/About,
Tech Stack, Current Goal (first line), Do Not Do bullets, Next Steps
bullets/numbered, Blockers bullets (dropping "None"), Decisions Made table
rows (skipping header/separator/placeholder rows), and Where I Left Off —
either simple bullets or multiple `Session N (YYYY-MM-DD):` blocks, each
becoming a session. Only the last session inherits next steps, decisions,
blockers, `meta.lastSessionId` (first 8) and `meta.lastSessionSummary`;
earlier ones are `Session N (migrated)`. Invalid `meta.json` warns and
continues with defaults. `meta.json` is renamed to `meta.json.v1-backup` —
nothing is deleted — `CONTEXT.md` is regenerated in v2 form, registry
`lastUpdated` bumps only when something migrated, and the summary line
reports `migrated / already v2 / errors`; any error exits 1. Dry run prints
description/stack/goal/session/decision/next-step counts per project and
writes nothing.

## 9. SessionStart hook

Register in `~/.claude/settings.json` (adjust the path to the real install;
`$HOME`, not `~`, inside the quoted command):

```json
{ "hooks": { "SessionStart": [ { "hooks": [
  { "type": "command", "command": "node \"$HOME/.claude/skills/ck/scripts/ck.mjs\" hook" }
] } ] } }
```

Behaviour: reads host JSON on stdin for `session_id`; reads the previous
`current-session.json` before overwriting it with the new session; emits
`{"additionalContext": "…"}`. Registered project: a compact ~100-token,
roughly 5-line brief (name | relative date | session count, Goal, Left off
first line, first two Next steps) plus warnings when applicable — previous
session id never saved ("Last session wasn't saved — run /ck:save"), git
commits since the last session, and goal mismatch between ck and
`CLAUDE.md`'s `## Current Goal` (case-insensitive compare, both goals shown
truncated to 40 chars, with the sync instruction). It instructs the agent
to display the block verbatim as its first message, then "Ready — what are
we working on?", mentioning warnings briefly. Unregistered directory: a mini
portfolio of the 3 most recent projects (name, staleness icon, last seen,
summary) with the list/resume/init hint; no projects at all → silence.
Hook failures are non-fatal by design.

## 10. Failure handling and rules

- Malformed `projects.json`: the script refuses with the file path rather
  than silently resetting — tell the user, offer to inspect/back up before
  any reset to `{}`.
- Missing/unreadable `context.json` for a registered project: error naming
  the project; do not fabricate a replacement.
- Invalid stdin JSON: schema reminder for both save modes, exit 1.
- Never hand-edit `context.json` or `CONTEXT.md`; always go through the
  script so registry, context, and generated view stay consistent.
- A briefing contradicting the repo loses: trust the repo, then save a
  corrected session.

## 11. Verification (script changes)

In a throwaway `CK_HOME` (and throwaway `HOME` so native-memory writes stay
contained) with a scratch git project: `init` detects name/stack/goal/
constraints → `save --init` registers → `hook` with a session id emits the
brief → `save` twice with the same session id yields one session →
`resume`/`info`/`list` render, prefix name lookup works → fabricate v1
files, `migrate --dry-run` writes nothing, `migrate` converts with backup
kept → `forget` removes context + registry entry and `list` then errors.
Also check: unregistered directory errors, malformed registry refusal, and
forget refusing a path outside the contexts directory.
