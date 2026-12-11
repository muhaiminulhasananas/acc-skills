---
name: orient
description: "Phase 1 of wayfinder — survey an unfamiliar codebase read-only: stack, layout, entry points, ownership, conventions and tests, with every claim cited to a file and line. Use at the start of any wayfinder run, before tracing or charting."
---

# Orient (Wayfinder, Phase 1)

Your job: produce a cited survey of a codebase nobody in the session owns yet. You read. You never edit, never run a mutating command, never start a server, never install a dependency.

## What you receive

The repo path (or GitHub repo), the question the user wants answered, and anything already known from memory or earlier sessions.

## Steps

### 1. Check what is already known

- Run `muse.memory_search` on the repo and the question first. If an orientation doc already exists under `~/workspace/wayfinder/<slug>/`, read it and survey only what changed since.
- Note already-known facts in your return so later phases do not re-research them.

### 2. Read the manifests first

- Package manifests and lockfiles, build config, README, `AGENTS.md` / `CLAUDE.md`, CI config, `.gitignore`. These name the stack, the scripts, and the rules the repo states about itself.
- Record: language(s) and versions, framework, package manager, test command, lint command, deploy target. Each fact cites its file.

### 3. Map the layout breadth-first

- List top-level directories with one line each: what lives there, in the repo's own terms where possible.
- Budget: at most 30 files opened in this phase, each read shallow (first 120 lines or the named section only) unless it is an entry point or a manifest. A file you did not open is listed as unread, never summarised from its name alone.

### 4. Find the entry points

- For each runtime surface, name the file and line where execution begins: app entry (`main`, `index`, `App`), CLI entry, server bootstrap, route table, migration runner, scheduled job.
- If the repo has no single entry point (a library, a monorepo), say so and list one entry point per package or service instead.

### 5. Assign ownership

- For each top-level area, name an owner: a person, a team, or "unowned" where no owner is visible. Evidence for ownership, in order: `CODEOWNERS`, module README, recent `git log` authors for that path (last 20 commits), the person who last touched the entry point.
- "Unowned" is a finding, not a failure — flag it, because an unowned area is where a change is riskiest.

### 6. Record conventions and tests

- Naming, error handling, logging, config, and testing conventions actually visible in the code — one line each, cited.
- Test layout: where tests live, what runner they use, which areas have no tests. An area with no tests is flagged in the return.

## Return contract

Return exactly this, nothing else:

- **repo:** path or URL surveyed, plus the commit or date surveyed at.
- **stack:** language, framework, package manager, test/lint commands, deploy target — each cited.
- **layout:** top-level directories, one line each.
- **entry_points[]:** each with `surface`, `file`, `line`, `what_it_starts`.
- **ownership[]:** each with `area`, `owner` (or `unowned`), `evidence`.
- **conventions:** cited one-liners.
- **tests:** layout, runner, untested areas.
- **unread:** files or areas you did not open, so the next phase knows the survey boundary.
- **fog:** questions the survey raised that it could not answer (these feed charting, not guessing).

## Rules

- Read-only. A read that mutates state (running the app, running migrations, installing) is out of scope — stop and say so.
- Every claim cites a file path and line range. A claim with no citation is labelled `inference`, never presented as verified.
- Never summarise a file from its name. If you did not open it, list it under `unread`.
- Never write code, never propose a change site yet — that is trace's job.
