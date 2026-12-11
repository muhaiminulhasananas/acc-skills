---
name: github-actions-templates
description: "Use when the user asks for a GitHub Actions workflow, a CI/CD pipeline, automated testing, building or deploying, a reusable workflow template, or a GitLab CI version of a GitHub workflow. Use when the trigger phrases are 'set up CI', 'add a workflow', 'automate tests', 'deploy on push', 'GitHub Actions', or 'CI/CD pipeline'. GitHub Actions is the core output and GitLab CI is a secondary output. Do NOT use for a one-off local build command, for connecting a GitHub account, for fixing a failing test in application code, or for deploying by hand without a workflow."
---

# GitHub Actions Templates (Muse)

Generate production-ready GitHub Actions workflows for test, build and deploy, plus reusable templates — with a YAML validity gate that no workflow passes without clearing. GitHub Actions is the core; GitLab CI is a secondary output for the same pipeline.

## When to use

- the user asks for CI/CD, a GitHub Actions workflow, automated tests, a build workflow, or a deploy workflow.
- the user asks for a reusable workflow template (test, build, deploy, release, scheduled check).
- the user asks for the GitLab CI equivalent of a GitHub Actions pipeline (the `ci-cd-pipeline-builder` job).
- A repo needs a workflow and the stack is known or discoverable from its files.

## When NOT to use

- A one-off local command (`npm test`, `./gradlew build`) with no workflow wanted — run the command directly.
- Connecting GitHub, selecting repositories, or fixing application code that a test caught — that failure belongs to the code owner, not to this skill.
- Deploying by hand, or pushing a workflow file, without the user's explicit approval for that push.
- Secrets work beyond naming the secret and where it is stored — never read, print, paste, or invent a secret value.

## Effort tiers — scale to the request

| Tier | When | Phases run |
|---|---|---|
| quick | One workflow for one repo, stack already known | Detect (short form) → Draft → Validate → Verify |
| standard | The default: a new workflow, or test + build + deploy together | All 4 phases in full |
| template | A reusable template for several repos, or a GitLab CI twin | All 4 phases, plus the template file in `references/templates.md` and the GitLab twin in Verify |

Never run the template tier on a quick request. Never present a quick-tier workflow as a tested reusable template.

## Phases — one subagent per phase

Dispatch one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents do not inherit context). Sequential phases wait for the previous handoff. A subagent's "success" report is never evidence on its own — verify the files on disk before the next phase starts.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Detect stack | `skills/detect-stack/SKILL.md` | Read the repo, complete the stack-detection checklist, return the stack facts |
| 2. Draft workflow | `skills/draft-workflow/SKILL.md` | Draft the workflow in the fixed structure, with caching, secrets handling, failure notifications |
| 3. Validate YAML | `skills/validate-yaml/SKILL.md` | Parse the YAML, run the 10-point validity gate, return PASS or FAIL with the exact failing line |
| 4. Verify deploy | `skills/verify-deploy/SKILL.md` | Dry-run checks, confirm the deploy target, build the GitLab CI twin when asked, hand over for approval |

## Fixed workflow structure

Every workflow this skill delivers follows this structure, in this order, with no section skipped without a written reason in the handoff:

```yaml
name: <kebab-case workflow name>
on: <triggers — push, pull_request, workflow_dispatch, schedule>
permissions: <least privilege, per job>
concurrency: <group + cancel-in-progress where safe>
jobs:
  <job>:
    runs-on: <runner>
    timeout-minutes: <number>
    steps:
      - uses: actions/checkout@v4
      - <setup step for the stack, pinned version>
      - <cache step — cache key includes the lockfile hash>
      - <install step — frozen lockfile install>
      - <test step>
      - <build step>
      - <deploy step, environment-gated, only on the deploy branch>
      - <failure-notification step, if: failure()>
```

Rules for the structure:

- `on` lists every trigger explicitly. `push` is scoped to branches (`branches: [main]`) unless the user asked for all branches.
- Every third-party action is pinned to a full version tag (`@v4`) or a commit SHA. `actions/checkout` is always `@v4` or newer.
- Every job sets `timeout-minutes`. No job runs without a timeout.
- Every job sets `permissions` at the least privilege the job needs. A deploy job never inherits write-all permissions.
- Caching keys on the lockfile hash (`hashFiles('**/package-lock.json')`, `hashFiles('**/gradle-wrapper.properties')`, or the stack equivalent). A cache step with no lockfile hash is rejected in Phase 3.
- Secrets are referenced only as `${{ secrets.NAME }}`. A secret value is never written into YAML, into a log line, into chat, or into a skill file. A workflow that needs a secret names it in the handoff and states where the user must add it (GitHub → Settings → Secrets and variables → Actions).
- A deploy step runs only on the deploy branch and only after test and build passed in the same run. Deploy never runs from a pull request. A tag-triggered deploy (`tags: ["v*"]`) runs only on version tags and behind an `environment` approval gate.
- A failure-notification step uses `if: failure()` and writes to the workflow summary. An outward notification (Slack, email, webhook) is added only with the user's explicit approval for that destination, and the destination is named in the handoff. A success notification (`if: success()`) follows the same approval rule.
- A matrix strategy is bounded: at most 3 versions × 3 operating systems unless the user asked for more, and every version and OS in it comes from Phase 1. `fail-fast: true` is the default.
- A Docker push is guarded so a pull request builds but never pushes (`push: ${{ github.event_name != 'pull_request' }}`), and it needs `packages: write` — the minimum for a GHCR push, named in the handoff.
- Cloud credentials use OIDC (`id-token: write` + `role-to-assume`) first; long-lived static keys are the fallback only when the user's cloud account has no OIDC provider, and the handoff must say which form was used.
- A SARIF upload step needs `security-events: write`; without it the upload fails, so Phase 3 checks for it.
- When the user asks for branch-protection status checks, the workflow and job names are the required checks — name them in the handoff so he can add them in branch protection. Self-hosted runners are used only when the user names the runner; never assume one exists.

## Stack-detection checklist (Phase 1 output)

Phase 1 returns every item below, with the file that proves it, or marks it `unknown` with the question the user must answer:

1. Language and version — from the manifest (`package.json`, `build.gradle.kts`, `go.mod`, `pyproject.toml`, `pubspec.yaml`).
2. Package manager and lockfile — `npm` / `pnpm` / `yarn`, `gradle`, `pip` / `poetry`, and the lockfile name.
3. Test command — the exact command from the manifest or README (`npm test`, `./gradlew test`, `pytest`).
4. Build command — the exact command (`npm run build`, `./gradlew assembleRelease`, `go build`).
5. Deploy target — Vercel, GitHub Pages, Google Play internal track, a server, or none.
6. Existing workflows — every file under `.github/workflows/`, and what each one already does, so the new workflow does not duplicate one.
7. Secrets the workflow needs — names only, never values.
8. Branches — the deploy branch and the branch protection that applies to it.
9. Container image and Kubernetes — `Dockerfile` present or not, registry target (GHCR or other), image name, `k8s/` manifests present or not, cluster name and namespace when the user names them.
10. Matrix dimensions and security scan — which versions and operating systems to test (Node versions, Python versions, OS list), and whether the user wants a security scan (Trivy, Snyk) in the same run. A matrix with no versions named is `unknown`, not guessed.

## Templates

`references/templates.md` holds the reusable templates: Node test + build, Node deploy to Vercel, Android Gradle test + assembleRelease (the ExampleApp shape), reusable workflow (`workflow_call`), scheduled health check, the GitLab CI twin of the Node template, matrix test (Node versions), matrix build (Python, multi-OS), Docker build and push to GHCR, security scan (Trivy + SARIF + Snyk), deploy to Kubernetes (EKS, OIDC), and tag-triggered production deploy with approval gate. Phase 2 starts from the closest template and adapts it to the Phase 1 facts; it never writes a workflow from a blank page when a template fits.

## Worked examples

**Example 1 — ExampleApp CI (Android, Gradle).** the user: "Add CI to ExampleApp." Phase 1 reads the repo through the GitHub connector (`get_file_contents` on the repo root, `build.gradle.kts`, `gradle/wrapper/gradle-wrapper.properties`) and returns: Kotlin, Gradle wrapper, `./gradlew testDebugUnitTest`, `./gradlew assembleRelease`, no deploy target (APK is built in AI Studio and delivered by hand), no existing workflows. Phase 2 drafts `ci.yml` from the Android template: push + pull_request on `main`, `setup-java@v4` with Java 17, Gradle cache keyed on the wrapper properties hash, unit tests, `assembleRelease`, artifact upload of the APK, `timeout-minutes: 30`. Phase 3 parses the YAML and passes the gate. Phase 4 confirms there is no deploy step to verify, and hands the file over for the user's approval to push.

**Example 2 — ShopExample deploy to Vercel (Node).** the user: "Deploy ShopExample on every push to main." Phase 1 returns: Node 20, `pnpm` with `pnpm-lock.yaml`, `pnpm test`, `pnpm build`, deploy target Vercel. Phase 2 drafts two jobs: `test` (install frozen lockfile, test, build) and `deploy` (needs `test`, runs only on `main`, `vercel deploy --prod`, secrets `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` named, never valued). Phase 3 passes the gate. Phase 4 checks the Vercel project exists and the three secrets are named in the handoff, then asks the user to add the secrets and approve the push.

**Example 3 — GitLab CI twin.** the user: "Give me the GitLab version too." Phase 4 takes the validated GitHub workflow and returns `.gitlab-ci.yml` with the same stages (`test`, `build`, `deploy`), the same commands, and GitLab CI/CD variables in place of GitHub secrets, and states the two differences in the handoff: GitLab uses `rules:` instead of `on:` triggers, and caching uses `cache: key: files:` instead of `actions/cache`.

**Example 4 — Docker image + security scan.** the user: "Build the Docker image and scan it." Phase 1 returns: Node 20, a `Dockerfile` at the repo root, no existing workflows, and the user wants a Trivy scan. Phase 2 drafts two workflows from templates 9 and 10: `docker-build-push.yml` (GHCR login with the built-in `GITHUB_TOKEN`, metadata tags, push guarded off pull requests, `packages: write`) and `security-scan.yml` (Trivy fs scan → SARIF upload with `security-events: write`, weekly schedule, Snyk step dropped because the user did not ask for Snyk). Phase 3 passes the gate on both, including the template-specific checks. Phase 4 confirms the GHCR package namespace exists and hands both files over for approval.

## Related skills

- `gh-fix-ci` — repairs a red run this skill's workflow produced; this skill generates, `gh-fix-ci` fixes.
- `deploy-to-vercel` — performs a Vercel deploy directly; this skill writes the workflow that deploys on push.
- `security-best-practices` — the wider secrets and hardening rules a workflow must follow.

## Rules that never bend

- **Never deliver unvalidated YAML.** A workflow file reaches the user only after Phase 3 returns PASS. A FAIL stops the run: fix the exact failing line, re-run Phase 3, and say what changed.
- **Never claim what was not run or seen.** A workflow is "validated" only when the parser ran on the exact text delivered. A deploy target is "confirmed" only when the target was read (Vercel project, repo, Play track) in this run. Anything else is "not checked" and is listed as such.
- **No secrets in chat, files, or YAML, ever.** Names only. A secret value in a draft is a FAIL in Phase 3 and the draft is rewritten, not patched.
- **No GitHub writes without approval.** Drafting a workflow is not pushing it. The skill delivers the file content and the path (`.github/workflows/<name>.yml`) and waits for the user's approval before any `create_or_update_file` or `push_files` call. Approval for one workflow is approval for that workflow only.
- **No outward action without approval.** No email, message, post, Slack notification, or webhook is sent by this skill. A failure-notification step that sends outward is added only when the user approved that destination by name.
- **Never pad, never fake results.** A phase that finds nothing reports `not found` with the paths checked. A test command that does not exist in the repo is not invented — Phase 1 marks it `unknown` and asks.
- **Bengali delivery for study and exam work.** When the workflow supports the user's HSC study material, the explanation and handoff are in Bengali script; the YAML itself stays in English, as YAML requires.
- **Token discipline.** Fixed budgets per phase: Phase 1 reads at most 12 repo files; Phase 3 runs the gate at most 3 times (draft → fix → re-run); a third FAIL ends the run with the failing lines listed, not a fourth attempt.

## Tool map (Muse)

- `subagent.spawn` — one agent per phase; phases run in order, each briefed with its sub-skill file.
- GitHub connector (`/opt/hatch/bin/github call-read-tool --name get_file_contents`, `search_code`, `list_commits`) — read the repo, its manifests, and its existing workflows. Read-only tools only, unless the user approved a push.
- `muse.exec` — run `python3 -c "import yaml, sys; yaml.safe_load(open(path))"` for the YAML parse in Phase 3, and `grep` for the secrets scan. No other execution is needed.
- `muse.read` / `muse.write` — read repo files the user uploaded, write the workflow draft and the handoff to `~/workspace/cicd/<slug>/`.
- `browser.search` / `browser.open` — only to check a current action version or a runner image name when the repo gives no answer; copy version numbers verbatim from the source.
- Artifact tools — write the final workflow as a document when the user asked for a file.
