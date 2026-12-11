---
name: devcontainer-setup
description: "Use when the user asks to set up a VS Code devcontainer, add devcontainer support to a project, or get an isolated reproducible development environment or a sandboxed agent workspace — detect the language stack, generate a pinned .devcontainer configuration with a hardened security model, verify it builds, and hand over lifecycle commands. Do NOT use for production containers, for general Docker questions, or as a default for projects already deploying elsewhere."
---

# Devcontainer Setup (Muse)

Turn a project into a reproducible VS Code devcontainer: the same tools, the
same versions, the same setup commands, on every machine — with the security
choices made explicitly instead of silently.

## Honest fit note — read this first

**Devcontainers are outside the user's current stack.** His projects deploy on
Vercel with Supabase as the backend, and he has no VS Code devcontainer
workflow. This skill is a **reference / design skill, not a default**: use it
only when he (or a collaborator) explicitly asks for a devcontainer, or when
a reproducible isolated environment is genuinely the goal. Do not propose a
devcontainer unprompted as the way to run a ShopExample or ExampleApp task.

- ShopExample (web app, Vercel + Supabase): the normal reproducible environment
  is the repo + `npm ci` + Supabase local / preview deployments, not a
  devcontainer. Offer that first unless he asks for a container.
- ExampleApp (Android app in Kotlin): a devcontainer does not replace
  Android Studio, the SDK, or an emulator/physical device. Say so plainly
  if he asks; a devcontainer can hold the Kotlin/Gradle CLI toolchain, but
  it cannot build-and-run the app on a phone by itself.
- If the real goal is "a teammate gets the same environment", a devcontainer
  is a good answer. If the real goal is "deploy it", it is the wrong answer
  — that is Vercel / production Docker, and this skill must say so.

## When to use

- The user asks to "set up a devcontainer" or "add devcontainer support".
- The user wants an isolated, reproducible development environment for a
  project (same toolchain for every contributor / machine).
- The user wants a sandboxed workspace for an AI coding agent, with
  filesystem and network boundaries stated up front.

## When NOT to use

- The user only wants to change an existing `.devcontainer/` — edit the
  files directly; do not re-run the whole skill.
- General Docker or container questions, or production containerisation /
  deployment — different job, different skill.
- The user has not asked for a container and the Vercel + Supabase workflow
  already answers the need (see the fit note above).

## What a finished devcontainer contains

Five files under the project's `.devcontainer/` directory:

| File | Purpose |
|---|---|
| `Dockerfile` | Container image: base image pinned by digest, system packages, language runtimes, CLI tools, non-root `vscode` user |
| `devcontainer.json` | VS Code configuration: build args, features, extensions, settings, mounts, environment, `postCreateCommand` |
| `post_install.py` | Post-creation setup run inside the container: shell/git/tooling config, ownership fixes — no secrets, no network calls that bypass the user's approval |
| `.zshrc` | Shell configuration with persistent history |
| `install.sh` / `devc` helper | Optional CLI helper (`up`, `rebuild`, `down`, `shell`, `exec`, `destroy`) for managing the container from the terminal |

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path +
full task context (subagents don't inherit context). Sequential phases wait
for the previous handoff. A subagent's "success" report is never evidence on
its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Recon | `skills/recon/SKILL.md` | Fit check, project name + language-stack detection, toolchain + host prerequisites, effort decision |
| 2. Design | `skills/design/SKILL.md` | Choose base image, features-vs-Dockerfile split, language config, volumes, security model, post-create chain |
| 3. Build + verify | `skills/build-verify/SKILL.md` | Write the five files, validate JSON, sweep placeholders, smoke-test the build, fix-or-stop |
| 4. Operate | `skills/operate/SKILL.md` | Start / rebuild / shell / exec / destroy lifecycle, `devc` helper, troubleshooting, handover note |

## Rules that never bend

- **Never claim what wasn't run or seen.** A config is "generated", not
  "working", until the build-verify phase actually ran its checks. If Docker
  or the devcontainer CLI is not available, say so and stop at a
  clearly-labelled generated-but-unverified config — do not present it as
  tested.
- **No secrets, ever.** Never put a token, API key, or password in a skill
  file, a generated file, or chat. Tokens reach the container only from the
  host environment (`remoteEnv` reading a host variable the user already
  set). Never ask the user to paste a token in chat. Never write a token into
  `devcontainer.json`, `.zshrc`, or any file under `.devcontainer/`.
- **Permissions default to ask, never bypass.** The GitHub original this
  skill is rebuilt from sets its agent to `bypassPermissions` by default.
  This version does NOT do that: the default permission mode is ask / the
  user's normal approval flow, and bypass is only ever added if the user
  explicitly asks for it, with the risk stated in the same message.
- **Destructive commands need explicit approval.** `destroy` (removes
  container, volumes, and image) and any overwrite of an existing
  `.devcontainer/` need the user to confirm after being shown exactly what
  will be removed. Never run them with a force flag on your own initiative.
- **Pin versions; verify installers.** Base images are pinned by digest,
  tools by version. Any installer fetched from the network is named with
  its URL in the design return, and pipe-to-shell installers are flagged as
  such — prefer a package manager or a verified release asset, and never
  run an installer the user has not seen named.
- **Security model is part of the deliverable, not an afterthought.**
  `.devcontainer/` is mounted read-only inside the container so a process
  in the container cannot rewrite the config that runs on the host.
  `SYS_ADMIN` is never added to `runArgs` (it would defeat that mount).
  Network-isolation capabilities (`NET_ADMIN` / `NET_RAW` for firewall
  rules) are opt-in, named, and explained — never silently added.
- **Approval before any outward action.** Generating local files is the
  job; nothing here sends email, messages, posts, or pushes to GitHub.
  Pushing the generated config to a repo is a separate step the user
  approves.
- **Fixed budgets, explicit stop conditions.** Recon reads at most 10
  project files. Build-verify gets at most 2 rebuild attempts for one
  failure; after that, stop and report the failing output verbatim instead
  of retrying endlessly.

## Worked examples

**Example 1 — fresh setup, Node project.** Input: "Add devcontainer support
to my Node API in `~/projects/shop-api`." Recon finds `package.json` (name
`shop-api`) and `package-lock.json`, no existing `.devcontainer/`, Docker
and the devcontainer CLI present. Design picks the pinned Ubuntu base,
`fnm` + Node 22, ESLint + Prettier extensions, and post-create
`uv run /opt/post_install.py && npm ci`. Build-verify writes the five files,
all 5 static checks pass, the build smoke test passes. Output: the file list
with verdict `verified`, the security note (ask-mode permissions, no
`SYS_ADMIN`, no token in any file), and the start command
`devcontainer up --workspace-folder ~/projects/shop-api`.

**Example 2 — fit check stops the run.** Input: "Set up a devcontainer for
ShopExample." Recon's memory check finds ShopExample deploys on Vercel with
Supabase, and returns fit `fits-with-caveat`: the reproducible environment
is already the repo + `npm ci` + Supabase local / Vercel preview. Output:
that verdict with the alternative in one line, and the run stops unless
the user confirms he still wants the container. No files are written on a
stopped run.

## Return contract (whole skill)

- **project:** name + slug, and how each was derived.
- **stack:** detected languages with the evidence file for each.
- **files:** the five generated files, with paths, and whether each is
  new / overwritten (overwrites only with prior approval).
- **security:** permission mode, capabilities granted, mounts, and what
  was deliberately NOT granted.
- **verification:** which checks ran, their results, and anything still
  unverified (with the reason).
- **start:** the exact commands to open / start the container.
- **not_checked:** anything the run did not verify.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase, briefed with the sub-skill file.
- `muse.read` / `muse.exec` — read project manifests; run `docker`,
  `devcontainer`, `jq` / `python3 -m json.tool` checks (read-only checks
  first; builds only in phase 3, with the user's go-ahead).
- `muse.write` / `muse.edit` — write the generated files, only into the
  target project's `.devcontainer/` (or a workspace staging copy if the
  user asked for a draft first).
- `browser.search` / `browser.open` — only to confirm a current version
  number or a devcontainer feature name from its official docs; never as
  a substitute for running the local checks.
- `muse.memory_search` — check what is already known about the project
  before re-detecting it.

## Source and what changed

Rebuilt from trailofbits/skills `plugins/devcontainer-setup` (SKILL.md,
README, both reference notes, and the `resources/` templates and scripts,
read in full 2026-11-16; commit `149d7b21`). The original is a single flat
Claude Code skill: it generates the config but never verifies the build,
defaults its agent to `bypassPermissions`, and assumes Claude Code + Docker
+ VS Code are present. This version adds the four-phase structure with
return contracts, a fit check against the user's Vercel + Supabase stack, a
build-verification gate with a 2-attempt stop rule, ask-by-default
permissions, and the explicit security model — and it writes its own
templates instead of copying the original's files. See `improvements.md`.
