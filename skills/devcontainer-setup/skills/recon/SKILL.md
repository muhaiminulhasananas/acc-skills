---
name: recon
description: "Use when starting a devcontainer-setup run, before any files are written: check the fit, detect the project name and language stack from its manifests, and confirm the host prerequisites. Returns a recon report the design phase builds from."
---

# Recon (Devcontainer Setup, Phase 1)

Your job: decide whether a devcontainer is the right answer at all, then
detect exactly what goes into it. You write no config files and run no
builds. You return a report the orchestrator hands to design.

## What you receive

The user's request (verbatim or lightly normalised), the project path, and
any context the orchestrator already has (earlier conversation, the user's
own records it already checked).

## Steps

### 1. Fit check — first, before any detection

- Run `muse.memory_search` on the project name. If it is ShopExample or ExampleApp
  Tracker, apply the main skill's fit note: ShopExample's normal environment
  is the repo + `npm ci` + Supabase local / Vercel preview; ExampleApp
  needs Android Studio / SDK / a device, which a container cannot replace.
  Record the fit verdict: `fits`, `fits-with-caveat`, or `wrong-tool`.
- If the verdict is `wrong-tool`, return it with the better alternative in
  one line and STOP — do not detect a stack for a container nobody needs.
- If the user explicitly asked for a devcontainer anyway, record that the
  explicit ask overrides the caveat, and continue.

### 2. Existing config — do not blindly overwrite

- Check whether `<project>/.devcontainer/` already exists and list its
  files. If it does, the job is an edit or a rebuild of the existing
  config, not a fresh generation: note every existing file, and flag that
  overwriting needs the user's explicit approval with the file list shown.
- Budget: at most 10 project files read in this phase (manifests first,
  listed in step 3). Stop at 10 and report what was not read.

### 3. Infer the project name (first match wins)

1. `package.json` → `name` field
2. `pyproject.toml` → `project.name`
3. `Cargo.toml` → `package.name`
4. `go.mod` → module path (last segment after `/`)
5. Directory name as fallback

Slug: lowercase, spaces/underscores → hyphens, strip anything that is not
`a-z`, `0-9`, or `-`. Record both the human-readable name and the slug, and
which source each came from.

### 4. Detect the language stack

| Language | Detection files | Evidence to record |
|---|---|---|
| Python | `pyproject.toml`, `requirements.txt`, `setup.py`, `*.py` | Python version constraint if stated in `pyproject.toml` |
| Node / TypeScript | `package.json`, `tsconfig.json` | Package manager from lockfile: `pnpm-lock.yaml` → pnpm, `yarn.lock` → yarn, `package-lock.json` → npm, none → npm |
| Rust | `Cargo.toml` | Whether `Cargo.lock` exists |
| Go | `go.mod`, `go.sum` | Go version from `go.mod` |
| Other (Kotlin, Java, …) | Build files (`build.gradle*`, `pom.xml`) | Note it as detected-but-unsupported-by-template: design must say what is missing instead of pretending the template covers it |

Multi-language projects keep every detected language, in priority order
Python → Node/TypeScript → Rust → Go. Never silently drop a language;
if one is dropped, name it and say why.

### 5. Host prerequisites — check, don't assume

Run read-only checks with `muse.exec` and record the result of each
(`present` + version, or `missing`):

- `docker --version` (or `docker info` for the daemon)
- `devcontainer --version` (the `@devcontainers/cli`; note that VS Code's
  Dev Containers extension is a separate install)
- `code --version` (VS Code itself, if the user plans to open it there)
- Available disk space if the image will be large (note the figure, don't
  guess it)

A missing prerequisite is a finding, not a failure: record it, and let the
design phase say whether the run can still produce a generated-but-unverified
config.

## Return contract

Return exactly this, nothing else:

- **fit:** `fits` / `fits-with-caveat` / `wrong-tool`, with one line why
  and, for `wrong-tool`, the better alternative.
- **project_name:** human-readable name + source file/field.
- **project_slug:** slug + how it was derived.
- **existing_devcontainer:** `none` or the list of existing files, plus
  whether overwrite approval is still needed.
- **stack[]:** each with `language`, `evidence_file`, `version_hint`,
  `package_manager` (Node only), `lockfile_present` (Rust/Node where
  relevant).
- **unsupported[]:** detected languages the template does not cover, or
  "none".
- **prerequisites:** each tool with `present` / `missing` + version.
- **not_read:** any manifest you did not get to within the 10-file budget.
- **out_of_scope:** anything the request does not ask for, so later phases
  don't drift into it.

## Rules

- Detection is evidence-based: every language in the return names the file
  that proved it. A language with no evidence file is a guess — leave it out.
- Never edit, write, or delete a project file in this phase.
- Never present a missing prerequisite as present, and never claim the
  container "will work" — that is phase 3's job, after it actually runs.
