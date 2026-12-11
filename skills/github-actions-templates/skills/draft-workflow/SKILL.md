---
name: draft-workflow
description: "Phase 2 of github-actions-templates — draft the GitHub Actions workflow in the fixed structure from the Phase 1 stack facts and the closest template in references/templates.md, with triggers, jobs, caching, secrets handling, and failure notifications. Use after Phase 1 returns stack facts and before any YAML validation. Do NOT use to detect the stack, to validate YAML, or to push the workflow."
---

# Draft Workflow (GitHub Actions Templates, Phase 2)

Your job: draft the workflow. You start from the closest template and adapt it to the Phase 1 facts. You validate nothing and push nothing.

## What you receive

The Phase 1 return (stack facts with proving files, existing workflows, secrets needed, blockers), the run folder `~/workspace/cicd/<slug>/`, and the workflow the user wants.

## Steps

### 1. Pick the closest template

- Read `references/templates.md` in the skill folder.
- Pick the template whose stack matches Phase 1: Node test + build, Node deploy to Vercel, Android Gradle test + assembleRelease, reusable workflow, scheduled health check, matrix test (Node versions), matrix build (Python, multi-OS), Docker build and push to GHCR, security scan, deploy to Kubernetes, or tag-triggered production deploy with approval gate.
- When no template matches, write the workflow from the fixed structure in the main skill and record in the handoff that no template matched and which structure section was used instead.
- When Phase 1 returned a blocker (`unknown` test command, `unknown` deploy target), stop and return the blocker. Do not draft around a missing fact.

### 2. Fill the fixed structure, in order

Write the workflow in this order, with no section skipped without a written reason:

1. `name` — kebab-case, matching the workflow purpose.
2. `on` — every trigger explicit: `push` scoped to branches, `pull_request`, `workflow_dispatch` when the user wants manual runs, `schedule` only for the health-check template.
3. `permissions` — least privilege per job. A test job gets `contents: read`. A deploy job gets only what its deploy action needs, and never write-all.
4. `concurrency` — group by workflow and branch, `cancel-in-progress: true` for test jobs, `false` for deploy jobs.
5. Jobs, each with `runs-on`, `timeout-minutes`, and steps in this order: checkout, setup, cache, install, test, build, deploy, failure notification.

### 3. Pin versions, cache, and secrets

- Pin every third-party action to a full version tag (`actions/checkout@v4`, `actions/setup-node@v4`, `actions/setup-java@v4`) or a commit SHA. An unpinned action (`@main`, `@master`, no tag) is not allowed in the draft.
- Cache key includes the lockfile hash from Phase 1 (`hashFiles('**/package-lock.json')`, `hashFiles('**/pnpm-lock.yaml')`, `hashFiles('**/gradle-wrapper.properties')`). When Phase 1 found no lockfile, write the cache step with a comment stating the lockfile is missing, and flag it in the handoff.
- Install uses the frozen lockfile form (`npm ci`, `pnpm install --frozen-lockfile`, `./gradlew --no-daemon`). A plain `npm install` is not allowed in the draft.
- Secrets appear only as `${{ secrets.NAME }}`. No secret value appears in the draft, in a comment, or in an `echo` step. A step that would print an environment variable holding a secret is removed from the draft.

### 4. Gate the deploy and add failure notification

- The deploy job has `needs: [test]` (or `[build]`) and `if: github.ref == 'refs/heads/<deploy-branch>'`. Deploy never runs from a pull request.
- The deploy step is environment-gated (`environment: production`) when the target supports it.
- Add a failure-notification step to every job with `if: failure()`, writing the failed job name and the run URL to the workflow summary (`$GITHUB_STEP_SUMMARY`). An outward notification (Slack, email, webhook) is added only when the user approved that destination by name in the task; otherwise the summary step is the whole notification.

### 5. Apply the pattern-specific rules

- Matrix: bound the matrix (at most 3 versions × 3 OS unless the user asked for more), take every version and OS from Phase 1, keep `fail-fast: true` unless the user asked otherwise.
- Docker: push guarded off pull requests (`push: ${{ github.event_name != 'pull_request' }}`), `packages: write` as the only added permission, login with the built-in `GITHUB_TOKEN`, `cache-from` / `cache-to: type=gha` for layer caching.
- Kubernetes: OIDC first (`id-token: write` + `role-to-assume` from `${{ secrets.AWS_ROLE_TO_ASSUME }}`); static AWS keys only when the user's account has no OIDC provider, and the handoff must say so. Keep the `rollout status` and verify steps — a deploy that does not wait for rollout status is not a verified deploy.
- Security scan: `security-events: write` for the SARIF upload; Trivy alone by default; add the Snyk step only when the user asked for Snyk, with `SNYK_TOKEN` named, never valued.
- Tag-triggered deploy: trigger `tags: ["v*"]`, `environment` with `name` and the real app `url` from Phase 1, and a success notification only when the user approved that destination by name.
- Reusable workflow: declare every needed secret in the `workflow_call` `secrets:` block; the caller passes each one. Use the local caller form (`./.github/workflows/...`) when the reusable workflow lives in the same repo — it needs no version pin.

### 6. Write the draft and the handoff

- Write the draft to `~/workspace/cicd/<slug>/<name>.yml`.
- Write `~/workspace/cicd/<slug>/draft-notes.md` with: template used, every adaptation made from the template, every section skipped with its reason, the secrets the user must add (names only, with the path GitHub → Settings → Secrets and variables → Actions), and the deploy branch the deploy job is gated on.

## Return contract

Return exactly this, nothing else:

- **Draft path:** `~/workspace/cicd/<slug>/<name>.yml`.
- **Template used:** the template name, or `none matched — built from the fixed structure`.
- **Jobs:** one line per job with its trigger, runner, and timeout.
- **Secrets to add:** names only, with the settings path, or `none`.
- **Deploy gate:** the branch and environment the deploy job is gated on, or `no deploy job in this workflow`.
- **Skipped sections:** each skipped section with its reason, or `none skipped`.
- **Notes path:** `~/workspace/cicd/<slug>/draft-notes.md`.

## Rules

- Never validate the YAML in this phase — that is Phase 3, and a draft that claims to be validated before Phase 3 runs is a false claim.
- Never push the workflow. Drafting is not pushing.
- Never invent a secret value, a test command, or a deploy target. When Phase 1 marked a fact `unknown`, stop instead of drafting around it.
- Never use an unpinned action, a plain `npm install`, or a cache key with no lockfile hash without flagging it in the handoff.
