---
name: detect-stack
description: "Phase 1 of github-actions-templates — read the repo and complete the stack-detection checklist: language and version, package manager and lockfile, test and build commands, deploy target, existing workflows, secrets needed, branches, container image and Kubernetes manifests, and matrix dimensions. Use at the start of every workflow run, before any YAML is drafted. Do NOT use to draft a workflow, to validate YAML, or to push anything."
---

# Detect Stack (GitHub Actions Templates, Phase 1)

Your job: read the repo and return the stack facts. You draft no YAML and change nothing. A fact with no file behind it is marked `unknown`.

## What you receive

The repo name (owner/repo) or the workspace path the user uploaded, the workflow the user wants (test, build, deploy, or all three), and today's date.

## Steps

### 1. Create the run folder

- Run folder: `~/workspace/cicd/<slug>/`, where `<slug>` is a short kebab-case name for the workflow (for example `example-app-ci`, `shop-example-vercel-deploy`).
- Create `~/workspace/cicd/<slug>/stack.md` now, with the 10 checklist headings from the main skill.

### 2. List the repo root and the workflow folder

- Through the GitHub connector, call `get_file_contents` on the repo root, then on `.github/workflows/` when it exists. Through workspace files, run `ls` on the repo root and `.github/workflows/`.
- Record every file found. A missing `.github/workflows/` folder means no existing workflows — write that down, do not assume one exists.
- Budget: at most 12 repo files read in this phase. Read the manifest files first; stop at 12 and list what was left unread.

### 3. Read the manifest and lockfile

Read, in this order, the first manifest that exists:

- Node: `package.json` (scripts, engines), then `package-lock.json` / `pnpm-lock.yaml` / `yarn.lock` for the package manager.
- Android: `build.gradle.kts` or `build.gradle` (Kotlin version, compile SDK), then `gradle/wrapper/gradle-wrapper.properties` for the Gradle version.
- Python: `pyproject.toml` or `requirements.txt`.
- Go: `go.mod`.

Record language, version, package manager, and lockfile name, each with the file and line that proves it.

### 4. Find the exact test and build commands

- Take the test command from the manifest scripts (`package.json` scripts, Gradle tasks) or from the README. Copy the command verbatim.
- Take the build command the same way. When the repo has no test command, write `unknown — no test command in package.json / build.gradle.kts` and stop: do not invent a command.
- When the repo has no build command, write `unknown` the same way.

### 5. Identify the deploy target and the branches

- Deploy target: Vercel project, GitHub Pages, Google Play track, a server, or `none`. Prove it from a config file (`vercel.json`, `.github/workflows/`, `README.md`) or mark it `unknown` and ask the user.
- Branches: the deploy branch (usually `main`) and any branch protection the repo shows. When the repo is read through the connector and branch protection is not visible, write `not checked — branch protection not visible through the read tools`.

### 6. List existing workflows and secrets needed

- For each file under `.github/workflows/`, record its name and its jobs in one line each, so Phase 2 does not duplicate one.
- List the secrets the new workflow will need, names only, never values. When a secret name is not yet known (for example the Vercel token name for a repo with no Vercel config), write the expected name with `to confirm with the user`.

### 7. Check for a container image, Kubernetes manifests, and matrix dimensions

- `Dockerfile` present at the repo root or in a subfolder: record its path, or `none`. When present, record the registry target (GHCR by default, or the registry the user names) and the image name (default: the repo name).
- `k8s/` manifests present: record the manifest paths, the deployment name, and the namespace from them, or `none`. When the user names a cluster, record its name and region as he stated them — never from an example.
- Matrix dimensions: the versions and operating systems to test, from the manifest `engines` field, the README, or the user. Record each list exactly as found; a list the user did not state and the repo does not show is `unknown`, not guessed.
- Security scan wanted: `yes` (Trivy, Snyk, or both, as the user asked) or `no`. When the user asked for Snyk, record the `SNYK_TOKEN` secret name for the handoff.

## Return contract

Return exactly this, nothing else:

- **Stack facts:** the 10 checklist items, each with the proving file and line, or `unknown` with the question for the user.
- **Existing workflows:** one line per file, or `none found in .github/workflows/`.
- **Secrets needed:** names only, or `none`.
- **Blockers:** anything marked `unknown` that Phase 2 cannot proceed without, or `none`.
- **Evidence path:** `~/workspace/cicd/<slug>/stack.md`.
- **Files read:** the list of repo files actually read, out of the 12-file budget.

## Rules

- Never draft YAML in this phase. Never invent a test command, a build command, or a deploy target.
- Never read, print, or paste a secret value. Names only.
- A file you did not read is not evidence. Say which files were left unread when the budget runs out.
- Hitting the 12-file budget is a result, not a failure. Report it and stop.
