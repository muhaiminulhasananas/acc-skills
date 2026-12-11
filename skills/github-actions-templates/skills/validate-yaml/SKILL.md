---
name: validate-yaml
description: "Phase 3 of github-actions-templates — run the YAML validity gate on the Phase 2 draft: parse the YAML, run the 10-point gate plus the template-specific checks (matrix, Docker, Kubernetes, security scan, tag deploy, reusable workflow), scan for hardcoded secrets, and return PASS or FAIL with the exact failing line. Use after Phase 2 writes a draft and before any workflow reaches the user. Do NOT use to draft a workflow, to detect the stack, or to push anything."
---

# Validate YAML (GitHub Actions Templates, Phase 3)

Your job: run the gate. No workflow passes without clearing it. A FAIL names the exact failing line. You fix nothing in this phase — you report the failure and the fix goes back to Phase 2.

## What you receive

The draft path from Phase 2 (`~/workspace/cicd/<slug>/<name>.yml`), the Phase 2 return (jobs, secrets to add, deploy gate), and the run folder.

## Steps

### 1. Parse the YAML

Run this exact command, with the draft path in place of `<draft>`:

```bash
python3 -c "import yaml, sys; yaml.safe_load(open('<draft>')); print('YAML parses')"
```

- When the parser raises an error, record the error text verbatim with its line and column. That is a FAIL on gate point 1. Stop the gate there and return.
- When the parser succeeds, record `YAML parses` with the command output, and continue.

### 2. Run the 10-point gate

Check each point against the parsed YAML and the raw text. Record PASS or FAIL per point, with the line number for every FAIL:

1. YAML parses (step 1 result).
2. Top-level keys `name` and `on` exist, and `on` lists every trigger explicitly.
3. Every job has `runs-on` and `timeout-minutes` (a number, 5 or higher).
4. Every job sets `permissions`, and no job sets write-all permissions unless the handoff names the reason. The template-specific permissions are part of this point: `packages: write` for a GHCR push, `security-events: write` for a SARIF upload, `id-token: write` for OIDC cloud credentials — each is allowed only when the workflow actually uses that feature, and each is named in the handoff.
5. Every third-party action is pinned to a full version tag or a commit SHA (no `@main`, `@master`, or bare action name).
6. Every cache step keys on a lockfile hash (`hashFiles(` appears in the cache key), or the draft-notes file states the lockfile is missing.
7. Every install step uses the frozen lockfile form (`npm ci`, `pnpm install --frozen-lockfile`, `./gradlew`), never a plain `npm install`.
8. The deploy job, when present, has `needs:` on the test or build job and an `if:` branch gate on the deploy branch.
9. Every job has a failure-notification step with `if: failure()`.
10. No secret value is hardcoded: run the secrets scan in step 3 and record its result here.

### 3. Run the template-specific checks

The 10-point gate above is the same for every workflow. The checks below apply only when the draft uses that pattern, and each is recorded PASS, FAIL (with line number), or N/A in the gate report. A FAIL here is a FAIL of the run, same as a gate-point FAIL:

- Matrix: the matrix lists at most 3 versions × 3 operating systems unless the draft notes record that the user asked for more; every version and OS in it came from Phase 1.
- Docker: the push is guarded off pull requests (`push: ${{ github.event_name != 'pull_request' }}`), the metadata step has `id: meta` and the build step reads `steps.meta.outputs.tags`, and `cache-from` / `cache-to: type=gha` are present.
- Kubernetes: the deploy job has a `rollout status` step and a verify step, and credentials use OIDC (`role-to-assume`) or the draft notes record the static-key fallback with its reason.
- Security scan: the SARIF upload step is present when a scan step produces a `.sarif` file, and the Snyk step appears only when the draft notes record that the user asked for Snyk.
- Tag-triggered deploy: the trigger is `tags: ["v*"]`, the `environment` block has a `name` and a real app `url` (never the example URL), and a success-notification step appears only when the draft notes record the user's approval of that destination.
- Reusable workflow: every secret the workflow reads is declared in the `workflow_call` `secrets:` block, and a cross-repo caller pins to a tag or SHA (never a moving branch).

### 4. Scan for hardcoded secrets

Run this exact scan on the draft:

```bash
grep -nEi 'password|passwd|token|secret|api[_-]?key|private[_-]?key|bearer' '<draft>' || echo 'no secret keywords found'
```

- Every matching line is inspected by hand: a `${{ secrets.NAME }}` reference is allowed and is recorded as allowed; a literal value after a secret keyword is a FAIL on gate point 10, with the line number.
- When the scan finds no keywords, record `no secret keywords found`.

### 5. Write the gate report and return the verdict

- Write `~/workspace/cicd/<slug>/gate-report.md` with: the parse result, the 10-point table (point, PASS/FAIL, line number for each FAIL), the template-specific checks table (check, PASS/FAIL/N/A, line number for each FAIL), the secrets-scan output, and the verdict.
- Verdict `PASS` only when all 10 points pass and every applicable template-specific check passes. Any FAIL gives verdict `FAIL`.
- Budget: this phase runs at most 3 times per workflow (draft → fix → re-run). A third FAIL ends the run: return the failing lines and stop. Do not run a fourth gate.

## Return contract

Return exactly this, nothing else:

- **Verdict:** `PASS` or `FAIL`.
- **Gate table:** 10 rows, one per point, each with PASS or FAIL and the line number for each FAIL.
- **Template-specific checks:** one row per applicable check (PASS/FAIL/N/A), with the line number for each FAIL.
- **Parse result:** the parser output or the error text verbatim with line and column.
- **Secrets scan:** the scan output, with each matching line marked allowed (`${{ secrets.NAME }}`) or FAIL (literal value).
- **Gate attempts used:** 1, 2, or 3, out of the 3-attempt budget.
- **Report path:** `~/workspace/cicd/<slug>/gate-report.md`.

## Rules

- Never deliver a workflow to the user on a FAIL. Never mark a draft PASS when a point was not checked — an unchecked point is a FAIL.
- Never fix the YAML in this phase. A fix belongs to Phase 2, and the fixed draft re-enters this phase as a new attempt.
- Never claim the YAML is valid because it looks right. The parser must have run on the exact text delivered.
- Never approve a literal secret value by calling it a placeholder. A value that looks like a real token, key, or password is a FAIL.
