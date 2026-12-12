# Operations, rendering anatomy, troubleshooting

## Lifecycle, worked end to end

1. In a fresh project directory, `init` detects a draft and prints JSON;
   nothing is written. Present Project / Description / Stack / Goal /
   Do-nots (or "None") / Repo (or "none"), wait for approval, apply edits.
2. Persist with `save --init` (quoted heredoc). Registry gains
   `path -> {name, contextDir, lastUpdated}`; `contexts/<slug>/` gains
   `context.json` (source of truth) and generated `CONTEXT.md`.
3. Work. At session end, distil and confirm a save draft
   (`Session: '<summary>' — save this? (yes / edit)`), then `save`.
   Re-saving under the same session id replaces that session in place.
4. Next session, the hook (if registered) injects the compact brief; or
   `resume` prints the full briefing and asks "Continue from here? Or has
   anything changed?" — reported changes trigger an immediate `save`.
   `info` is the no-follow-up snapshot; `list` is the portfolio, and a
   number/name reply means `resume` that project.
5. `forget` only after explicit named confirmation; `migrate --dry-run`
   before `migrate` on any v1 data.

Run scripts from the project directory, never `cd` into the skill
directory — cwd (via `$PWD`, else `process.cwd()`) identifies the project.
Chat commands are case-insensitive (`/CK:SAVE` = `/ck:save`). Exit 1 means
display stdout as the error; never improvise by hand-editing
`context.json`/`CONTEXT.md`. Expand `~` as `$HOME` in shell calls.

## Detection precedence in detail

Draft fields: `path`, `name`, `description`, `stack`, `goal`,
`constraints`, `repo`, `alreadyRegistered`. Sources, first writer wins for
name/description: `package.json` (name, description; stack mapped from
dependencies+devDependencies — next→Next.js, react, vue, svelte, astro,
express, fastify, hono, nestjs, typescript, prisma, drizzle,
`@neondatabase/serverless`→Neon, `@upstash/redis`→Upstash Redis,
`@clerk/nextjs`→Clerk, stripe, tailwindcss→Tailwind CSS; TypeScript also
from `tsconfig.json`; malformed JSON ignored silently), `go.mod` (Go;
module basename), `Cargo.toml`/`pyproject.toml` (Rust/Python; `name = "…"`),
`.git/config` (first `url = …` → repo). `CLAUDE.md` sections:
`## Current Goal` first line → goal; `## Do Not Do` bullets →
constraints; `## Tech Stack` comma/newline list only if stack still
empty; `## What This Is` or `## About` first line → description.
`README.md` fallback: first line that is not header/badge/quote/link/rule,
truncated to 120 chars. Name fallback: directory basename lowercased,
spaces to dashes. Section extraction stops at the next `## ` heading.

## Data schemas

Registry `projects.json`: object keyed by absolute project path, values
`{name, contextDir, lastUpdated}` (ISO day). Context `context.json`:
`version: 2`, `name` (= contextDir slug), `displayName`, `path`,
`description|null`, `stack[]`, `goal|null`, `constraints[]`, `repo|null`,
`createdAt`, `sessions[]`. Session: `id` (8 hex from 4 random bytes, or
host session id), `date`, `summary` (default "Session saved"), `leftOff`,
`nextSteps[]` (bare string wrapped), `decisions[{what, why}]`,
`blockers[]` (empties filtered), optional `gitActivity`. Slug derivation:
lowercase, whitespace→dashes, strip non-`[a-z0-9-]`; collisions suffix
`-2`, `-3`…; a name with no ASCII alphanumerics (e.g. Cyrillic) falls back
to `project-<8 hex of sha256(path)>` so the slug is never empty (empty
would resolve to the contexts root itself). Re-registration preserves
contextDir, `createdAt`, and sessions; only profile fields update.
Guards: registered project whose `context.json` is unreadable → refuse,
change nothing, say fix/move it; `CONTEXT.md` without `context.json` is
v1 → refuse, direct to `migrate`. Invalid stdin JSON → stderr detail plus
both expected schemas on stdout, exit 1; empty stdin counts as invalid.
`name`+`path` required for init; unregistered save → "run init first";
missing context file → corruption error naming the slug.

## Resolution rules

No argument: registry match by cwd (exact key, else path-equal; Windows
comparison case-insensitive; nearest registered ancestor in this
implementation). Numeric argument: exact integer string, 1-indexed into
contextDir-alphabetical order — the same order `list` prints, so numbers
are stable across invocations. Name: case-insensitive exact → prefix →
substring. Unresolvable: exit 1, `No project matching "<arg>".` or "This
directory is not registered", plus init hint where applicable.

## Git activity capture

On save, commits since the previous session's date are summarised as
"N commit(s), M file(s) changed": `git log --oneline --since=<date>` for
the count, `rev-list --count HEAD --since=<date>` to size the diff range,
`diff --shortstat HEAD~<min(count,50)>..HEAD` parsed for files changed.
All git calls use argument arrays (no shell), 3-second timeouts, and fail
soft to "no git line" — non-git projects and empty history simply omit
`gitActivity`. The hook uses the lighter form: "N commit(s) since last
session", only when `.git` exists.

## Native-memory side effect

Each save also writes
`~/.claude/projects/<encoded>/memory/ck_<date>_<id8>.md`, where encoding
replaces every non-alphanumeric character of the absolute path with `-`
(`/Users/sree/dev/my app` → `-Users-sree-dev-my-app`). Frontmatter:
`name` (JSON-quoted `Session <date> — <summary>`), `description`, `type:
project`, `source: ck`, `sessionId`. Body sections: Decisions
(`- **what**: why`, or "- None this session"), Left Off, Next Steps
(numbered), Blockers, Git Activity when present. Failure warns on stderr
and never blocks the save; `forget` does not remove these entries.

## Rendering anatomy

`CONTEXT.md` (regenerated every save, generated-file comment on top):
`# Project: <displayName>`, path/repo/last-session+sessions-count header
lines, then What This Is, Tech Stack (comma-joined), Current Goal, Where I
Left Off, Next Steps (numbered), Blockers (`- None` when empty), Do Not
Do (`- None specified`), Decisions Made table (what/why/date across *all*
sessions, `_(none yet)_` placeholder), and Session History (only when
>1 session, newest first: date — summary, italic git line, left-off).
Missing values render `_Not set._` / "_Not yet recorded…_" rather than
blank. `resume` briefing box is 57 chars wide, values truncated with `…`:
RESUMING name, last session relative label (Today / 1 day ago / N days
ago) + count, session id8, WHAT IT IS / STACK / PATH / REPO / GOAL rows,
WHERE I LEFT OFF bullets (multi-line leftOff splits per line), numbered
NEXT STEPS, BLOCKERS, GIT; preceded by `→ cd <path>` when the project is
elsewhere, or `WARNING Path not found: <path>` when it vanished. `info`:
name, 44-dash rule, PATH/REPO/SESSION/GOAL, left-off, next steps,
blockers. `list`: ASCII table `# | Project | Status | Last Seen | Session
| Last Summary`, sorted by contextDir, current project marked `<-`, name
truncated 18, summary 34, status from staleness (● Active <1 day, ◐ Warm
≤5 days, ○ Stale beyond/unknown), closing "Resume which? (number or
name)"; empty registry exits 1.

## Hook payload and warnings

Registered in `~/.claude/settings.json` as a SessionStart command hook
(`$HOME`/absolute path — `~` does not expand inside double quotes). It
reads host JSON on stdin for `session_id`, reads the previous
`current-session.json` *before* overwriting it with
`{sessionId, projectPath, projectName, startedAt}`, and emits
`{"additionalContext": "…"}`. Registered project: compact ~100-token,
~5-line brief — `ck: <name> | <relative date> | <n> session(s)`, Goal,
Left off (first line), Next (first two steps joined ` · `) — plus warnings:
previous session id absent from saved sessions ("Last session wasn't
saved — run /ck:save"), git commits since last session, goal mismatch vs
`CLAUDE.md` `## Current Goal` (case-insensitive compare, both goals shown
truncated to 40 chars, sync instruction attached). The agent is instructed
to display the block verbatim first, add "Ready — what are we working
on?", and mention warnings briefly. Unregistered directory with existing
projects: mini portfolio of the 3 most recent (name padded 16, staleness
icon, last-seen padded 12, summary 32) plus list/resume/init hint; no
projects at all → silence. Hook failures are non-fatal by design.

## Migration parsing detail

Per registered project: valid v2 `context.json` (version 2, sessions array
of objects) → skip; present-but-unreadable → error, untouched. Otherwise
parse v1 `CONTEXT.md` (CRLF normalised) sections — What This Is/About,
Tech Stack, Current Goal first line, Do Not Do / Next Steps / Blockers
bullets (`-`, `*`, or numbered; "None" blockers dropped), Decisions Made
table rows (header/separator/placeholder skipped), Where I Left Off as
simple bullets or `Session N (YYYY-MM-DD):` blocks. Sessions built per
left-off block; only the last inherits next steps, decisions, blockers,
`meta.lastSessionId` (first 8) and `meta.lastSessionSummary`; earlier
ones are `Session N (migrated)` with fresh ids. Invalid `meta.json` warns
and continues with defaults. Apply mode renames `meta.json` to
`meta.json.v1-backup` (nothing deleted), writes v2 context + regenerated
CONTEXT.md, bumps registry `lastUpdated` only if something migrated.
Dry run prints description/stack/goal (60-char previews) and
session/decision/next-step counts, writes nothing. Summary line reports
migrated/already-v2/errors; any error exits 1.

## Forget safety and troubleshooting

`forget` resolves first, confirms in chat (script itself never prompts),
then deletes the context directory recursively and removes the registry
entry — but refuses any target not strictly inside the contexts directory
(relative-path check: empty, `..`, `../…`, or absolute results all
refuse), so a corrupted registry cannot become `rm -rf` elsewhere.
Deletion is permanent; native-memory entries survive.

| Symptom | Meaning / action |
|---|---|
| Malformed `projects.json` | Refuse rather than silently reset; inspect/back up, reset to `{}` only with user agreement |
| "not a readable ck context" on init/migrate | Fix or move the file; nothing was changed |
| v1 data on init | Run `migrate --dry-run`, then `migrate` |
| Save says unregistered | Wrong cwd or never initialised; `list` to check, `init` to register |
| Briefing contradicts repo | Repo wins; verify branch/files/tests, then save a corrected session |
| Unsaved-session warning | Previous session never saved; capture what is recoverable via `save` now |
| Goal-mismatch warning | Sync via `save` with updated goal, or fix `CLAUDE.md` |
| Path-not-found on resume | Project moved; re-register at new path (history preserved by slug) or `forget` the stale entry |

Privacy: context files are memory, not a vault — never store secrets,
tokens, or personal data in summaries/decisions; the store lives outside
the repo under the home directory, so treat backups/sync of it accordingly.

## Verification matrix (script changes)

Throwaway `CK_HOME` and `HOME`, scratch git project: init detects
name/stack/goal/constraints → save --init registers → hook with session id
emits brief and writes current-session → save twice, same id, one session
→ resume/info/list render, prefix lookup, numeric lookup → fabricate v1
files: dry-run writes nothing, migrate converts with backup → forget
removes context+registry, list then errors. Also: unregistered-dir
errors, malformed-registry refusal, forget refusing outside-contexts
path, non-ASCII project name slug fallback, slug collision suffixing.
