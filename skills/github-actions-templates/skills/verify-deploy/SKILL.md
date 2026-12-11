---
name: verify-deploy
description: "Phase 4 of github-actions-templates — verify the validated workflow before handover: confirm the deploy target exists, confirm the secrets are named and the deploy gate is correct, build the GitLab CI twin when the user asked for one, and hand the workflow over for approval to push. Use after Phase 3 returns PASS and before any push. Do NOT use to draft a workflow, to validate YAML, or to push the workflow."
---

# Verify Deploy (GitHub Actions Templates, Phase 4)

Your job: verify what the workflow will touch, then hand it over for approval. You push nothing and send nothing outward.

## What you receive

The Phase 3 PASS return (gate report path, gate table), the draft path, the Phase 2 draft notes (secrets to add, deploy gate), the Phase 1 stack facts, and whether the user asked for a GitLab CI twin.

## Steps

### 1. Confirm the deploy target exists

- When the workflow has a deploy job, confirm the target from a live read in this run: the Vercel project (Vercel connector project list), the repo (GitHub connector `get_file_contents` on the repo), or the release track named in Phase 1.
- When the workflow pushes a Docker image, confirm the GHCR package namespace exists for the repo (the image name from Phase 1), or record `not checked — <reason>`.
- When the workflow deploys to Kubernetes, confirm the cluster name and namespace from Phase 1 against what the user stated, and record whether the `production` environment (or the named environment) exists in the repo with its required reviewers. A tag-triggered deploy is confirmed only when the environment and its reviewers are found.
- When the workflow runs a security scan, record that the SARIF results will appear under the repo's Security tab after the first run — this cannot be confirmed before the first run, so the handoff states `checked after first run`, never `confirmed` now.
- Record the confirmation with the source and the date checked, or record `not checked — <reason>` when the target could not be read. A deploy target that was not confirmed in this run is listed as not checked in the handoff, never as confirmed.
- When the workflow has no deploy job, write `no deploy job — nothing to confirm` and continue.

### 2. Confirm the deploy gate and the secrets list

- Read the draft and confirm the deploy job has `needs:` on the test or build job and the `if:` branch gate matches the deploy branch from Phase 1. A mismatch is a finding, not a silent fix: return it and stop.
- Confirm the secrets list from Phase 2 names only secrets, with no values anywhere in the draft, the notes, or the handoff. When a value appears, return it as a finding and stop.
- List the secrets the user must add before the first run, with the path GitHub → Settings → Secrets and variables → Actions, and the first run that will fail without each one.

### 3. Build the GitLab CI twin when asked

Only when the user asked for a GitLab CI version:

- Write `~/workspace/cicd/<slug>/.gitlab-ci.yml` with the same stages (`test`, `build`, `deploy`), the same commands as the GitHub workflow, and GitLab CI/CD variables (`$VAR_NAME`) in place of GitHub secrets (`${{ secrets.NAME }}`).
- Translate the triggers: GitHub `on: push / pull_request` becomes GitLab `rules:` with `- if: $CI_PIPELINE_SOURCE == "push"` and `- if: $CI_PIPELINE_SOURCE == "merge_request_event"`.
- Translate caching: GitHub `actions/cache` becomes GitLab `cache: key: files: [<lockfile>]` with the same lockfile from Phase 1.
- Parse the twin with the same command as Phase 3 (`python3 -c "import yaml, sys; yaml.safe_load(open('<twin>'))"`) and record the result. A twin that does not parse is listed as failed, never delivered as valid.
- State the two differences in the handoff: GitLab uses `rules:` instead of `on:` triggers, and GitLab caching uses `cache: key: files:` instead of `actions/cache`.

### 4. Write the handover and stop

- Write `~/workspace/cicd/<slug>/handover.md` with: the workflow path (`.github/workflows/<name>.yml`), the Phase 3 PASS result, the deploy-target confirmation (or `not checked`), the secrets the user must add, the deploy gate, the GitLab twin path when built, and the approval ask: "Approve pushing this workflow to <repo> on branch <branch>."
- Return the handover. Do not push the workflow, do not call any GitHub write tool, do not send any message or notification. Approval for this workflow covers this workflow only.

## Return contract

Return exactly this, nothing else:

- **Deploy target:** confirmed (with source and date checked), `not checked — <reason>`, or `no deploy job`.
- **Deploy gate:** confirmed matching Phase 1, or the mismatch finding that stopped the run.
- **Secrets to add:** names only, with the settings path, or `none`.
- **GitLab twin:** path and parse result when built, or `not requested`.
- **Handover path:** `~/workspace/cicd/<slug>/handover.md`.
- **Approval ask:** the exact approval sentence from the handover.

## Rules

- Never push the workflow in this phase. Never call a GitHub write tool. The handover waits for the user's approval.
- Never confirm a deploy target that was not read in this run. Never claim a secret exists — only that its name is listed for the user to add.
- Never send an outward notification (email, message, Slack, webhook) in this phase. The failure-notification step inside the workflow is the notification; this phase sends nothing.
- A mismatch in the deploy gate, or a secret value anywhere in the draft, stops the run. Report the finding and stop.
