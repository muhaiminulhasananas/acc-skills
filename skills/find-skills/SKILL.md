---
name: find-skills
description: "Use when the user asks 'find a skill for X', 'is there a skill that can...', or 'how do I do X' where a skill may exist, or wants to know what skill covers a job — search, match and rank available skills for the task, local first, then the open ecosystem, with a scored vetting step before anything is recommended or installed. Do NOT use when the task already names its skill (load that skill instead), or for a trivial one-line question — answer it directly."
---

# Find Skills (Muse)

Find the right skill for a task — local first, ecosystem second, vetted before
anything is recommended or installed.

The original this is built from is Vercel Labs' `find-skills`
(`vercel-labs/skills`, `skills/find-skills/SKILL.md`, commit `af860243`,
39,550 stars, MIT) — a single flat file for Claude Code that searches only
the outside ecosystem with `npx skills` and installs with `-g -y`, no
confirmation. This version keeps its spine (understand the need → search →
vet → present → install) and fixes what it lacks: it searches **Muse's own
local skills first** (the answer is usually already installed), scores
candidates on a fixed rubric instead of vibes, runs a safety scan before any
adoption, never installs silently, and never copies a Claude Code skill into
Muse — an external skill is rebuilt as a better Muse-native version, per
the user's standing rule.

## When to use

- The user asks "find a skill for X" or "is there a skill for X".
- The user asks "how do I do X" where X might be a common task with an
  existing skill.
- The user asks "can you do X" where X is a specialised capability.
- The user wants to extend what the agent can do, or to browse skills by
  topic for a new machine or project.
- The user wants to check a skill's source and popularity before adopting it.

## When NOT to use

- The task already names its skill — load that skill instead.
- A trivial one-line question, a single search, a single file read — answer
  directly, no discovery ceremony.
- The user asked for the work itself, not for a skill — do the work; only
  surface a skill when finding one is the point or when no local skill
  covers it and a new one would clearly help.

## Phases — one subagent per phase

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Phases run in order;
phase 2 runs only when phase 1 finds no good local match. A subagent's
"success" report is never evidence on its own — verify the files and the
numbers on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Search local | `skills/search-local/SKILL.md` | Live local inventory (`muse.skill_search` + `~/.claude/skills/`), match and rank local skills per part |
| 2. Search ecosystem | `skills/search-ecosystem/SKILL.md` | Only when local has no good match: skills.sh, `npx skills find`, GitHub — live counts, dated |
| 3. Vet & rank | `skills/vet-rank/SKILL.md` | Fixed scoring rubric, copycat check, skill-scanner safety gate, ranked shortlist (max 3) |
| 4. Present & acquire | `skills/present-acquire/SKILL.md` | Present the shortlist, approval gate, then acquire the Muse-native way — or the no-match path |

## Budgets — fixed, never exceeded

- Max 3 search phrasings per part (closest to the user's words first).
- Max 5 candidates carried into vetting; max 3 presented to the user.
- Max 2 external sources per search (skills.sh + one of `npx skills find` /
  GitHub search). If the first external source answers, stop.
- Stop conditions: a local skill scores 8+/10 on the rubric → stop, do not
  search the ecosystem. No candidate scores 5+/10 → stop searching, take the
  no-match path. Two failed external searches → stop, report what was tried.

## Rules that never bend

- **Local first, always.** Check local skills before looking anywhere else.
  The live inventory (`~/.claude/skills/` + `muse.skill_search`) IS
  the catalog — never trust a cached or hardcoded list.
- **Never recommend on search results alone.** Every recommended skill is
  vetted: its SKILL.md read, its source checked, its score computed. A
  description is a claim; the files are the evidence.
- **Popularity is not safety.** Install counts and GitHub stars never
  outrank the safety scan. A high-install copycat (many installs, few stars,
  unknown author) is flagged, not recommended.
- **Never install silently.** No `-y`, no `-g` without the user saying so.
  Nothing is installed, built, or added until the user approves the specific
  skill — one line per skill, name + what it does + score + source.
- **Never copy a Claude Code skill into Muse.** External skills are
  research-only: read and safety-scan them, then build the user's own better
  Muse-native version (skill-creator's rules, multi-agent structure,
  validated). A Claude Code skill's tools (`claude -p`, lifecycle hooks,
  slash commands) do not exist in Muse.
- **Safety scan before adoption.** Any external skill goes through
  skill-scanner before it is built or recommended. A REJECT verdict ends
  that candidate — usefulness never outranks a confirmed compromise path.
- **No passwords or tokens, ever.** In chat or in skill files. Never ask
  for one, never paste one.
- **Never claim what wasn't run or seen.** Install counts and star counts
  are quoted with the date they were checked. A count copied from an old
  example is stale, not a fact.
- **Never block the task on discovery.** If no skill fits, say so in one
  line and do the work directly. Discovery serves the task, never the
  other way round.

## Worked examples

**Example 1 — local match, stop early.** User: "Find a skill for writing
Playwright end-to-end tests." Search-local finds `webapp-testing` (live
browser testing) — scores 9/10, but notes it has no Playwright in the VM.
The shortlist says so plainly; no ecosystem search is needed because a
local skill covers the job honestly. Present it with its limit stated.

**Example 2 — no local match, ecosystem find.** User: "Find a skill for
building n8n workflows." Search-local finds only `n8n-skills` (already
local — that is the answer, stop). If it were missing, search-ecosystem
would check skills.sh, run `npx skills find n8n workflow`, and vet-rank
would score the candidates before any of them is presented.

**Example 3 — nothing credible.** User: "Find a skill for writing Fortran
77 numerical code." Local search: nothing. Ecosystem search: nothing
scoring 5+/10. Present-acquire says so in one line, offers to do the task
directly, and mentions a custom skill can be built if this repeats.

## Tool map (Muse)

- `muse.skill_search` — local discovery; 2–3 phrasings per part.
- `muse.read` / `muse.exec` (`ls ~/.claude/skills/`) — live local
  inventory and frontmatter checks.
- `browser.open` — skills.sh pages; copy URLs verbatim from tool results.
- `muse.exec` — `npx skills find <query>` (needs Node.js 22.20+); run at
  most twice per search, then stop.
- GitHub connector (`/opt/hatch/bin/github call-read-tool`) — `search_repositories`
  / `search_code` / `get_file_contents` for source checks and star counts.
- `skill-scanner` — safety gate on any external candidate before adoption.
- `skill-creator` — rebuild an adopted external skill as a better
  Muse-native version; never copy it in as-is.
- `skill-router` — hand over when the found skill is one part of a larger
  task that needs routing, connectors, or a combination of skills.

## Communicating with the user

Plain language, in the user's language (Bengali for study/exam work).
The user sees the shortlist, not the plumbing: name, one line on what it
does, score, installs/stars with the check date, source, and what happens
next. Never narrate the search queries or the candidates that were killed
— except the one line when a popular-looking candidate was rejected as a
copycat or unsafe, because that protects him.
