---
name: apply
description: "Use after inspect and docs, when the Wrangler change itself is to be made: edit config, bindings, secrets, environments, or Previews, or deploy — through the project's own scripts and pinned Wrangler version, with the exact target confirmed first."
---

# Apply (Wrangler, Phase 3)

Your job: make the change the user asked for, using only what inspect established and docs retrieved. You run commands; you do not re-research syntax and you do not improvise flags.

## What you receive

The inspect brief (project, version, target) and the docs return (command syntax, config fields, sources, version gaps, warnings).

## Pre-flight gate — run before anything that changes remote state

1. **Target confirmed?** Account, Worker, environment, resource — all four named. If the environment is ambiguous, stop and ask; never deploy to production on a guess.
2. **Approval?** Deploying, deleting, or changing a remote resource is an outward action. If the task did not already name the exact target, confirm it with the user first.
3. **Version gap?** If docs reported `needs_upgrade`, stop — the upgrade is a separate, approved decision, not part of this change.
4. **Local vs remote?** For data operations, confirm the target scope from the inspect brief. A locally running Worker can still access real resources; check the selected bindings before testing writes.

## Steps

### 1. Config edits

- Prefer `wrangler.jsonc` for new config. Set a new project's [compatibility date](https://developers.cloudflare.com/workers/configuration/compatibility-dates/index.md) to today; review runtime changes and test when advancing an existing project's date. Preserve existing project conventions and avoid incidental format migrations.
- Check environment inheritance before adding bindings or variables — some fields must be specified separately for each environment; a working default config does not establish that staging is configured.
- With the Cloudflare Vite plugin, select the environment via `CLOUDFLARE_ENV` at dev or build time and deploy the resulting build; setting an environment at deploy time does not retarget its flattened config. See [Vite environments](https://developers.cloudflare.com/workers/vite-plugin/reference/cloudflare-environments/index.md).
- Reconcile dashboard changes with the config before deploying: Wrangler can overwrite dashboard variables and routes. When binding existing resources, verify their identifiers — omitted identifiers can trigger [automatic provisioning](https://developers.cloudflare.com/workers/wrangler/configuration/index.md#automatic-provisioning).

### 2. Secrets

- Keep secret values out of command arguments, source code, and logs. Use the documented interactive input or protected file/stdin mechanism for the command. Local secret files must be ignored by version control and are not automatically uploaded as deployed secrets.
- For missing local secrets, check file precedence and any `secrets.required` declaration in the secrets docs.
- Treat `wrangler secret put` and `secret delete` as deployments: they create a version and deploy it immediately. Use the documented `wrangler versions secret` workflow when the change must be staged.
- Never ask the user to paste a token or secret value into chat. The user signs in / connects accounts themselves.

### 3. Previews

- Workers Previews requires project-local Wrangler 4.135.0 or later; project commands do not use a newer global installation. Check the pinned version and make any required upgrade explicit.
- Use Previews for branch and pull request environments under the same Worker. Use Version URLs to inspect a specific uploaded version with production resources, and Wrangler environments for persistent, separately deployed Workers. Follow [Compare workflows](https://developers.cloudflare.com/workers/previews/compare-workflows/index.md) rather than adapting an older aliased Version URL workflow.
- First inspect how the user manages production configuration and deployments. Configure Preview domains through the same configuration system as production (Wrangler, dashboard, or Terraform). Run Preview deployments through the user's existing path (local CLI, Workers Builds, or external CI) unless the user requests a different workflow. Mirror the management approach, not production resource bindings or data.
- Follow the current [configuration placement table](https://developers.cloudflare.com/workers/previews/configuration/index.md#what-goes-in-the-previews-block) and [resource matrix and limitations](https://developers.cloudflare.com/workers/previews/resources/index.md). Do not infer isolation from the Preview name or allow writes to production resources unless the user explicitly intends to share them.
- Tell the user that Preview URLs are public unless access controls are configured, then let them decide whether to protect the URLs. Follow the [custom domain and access guidance](https://developers.cloudflare.com/workers/previews/custom-domains/index.md) for the chosen setup.
- Confirm which Worker or Wrangler environment the user intends to target. When targeting a Wrangler environment, pass the same `--env` value to every Preview command; omitting it targets the top-level Worker.

### 4. Deploy and rollback

- Deploy through the project's own build workflow and scripts, so the pinned version runs.
- Before a rollback, check [rollback limitations](https://developers.cloudflare.com/workers/versions-and-deployments/rollbacks/index.md): connected resources and their data are not rolled back with Worker code.
- Before a remote command, identify the authenticated member or API token and retrieve the current role and scope required for the exact operation. Prefer the narrowest scope that satisfies the user's intent.

## Budget

One change attempt per command, at most 2 retries of a failed command — and only when the error message names a fixable cause. After that, stop and report the failure with the exact error, not a new guess.

## Return schema

```yaml
changed: [<file + what changed, or command run + target>]
target: { account: <...>, worker: <...>, environment: <...>, resource: <...> }
commands_run: [<exact command + exit status, one line each>]
deploy_url: <URL or null>
preview_note: <"Preview URLs are public unless access controls are configured" if a Preview was created>
errors: [<exact error text, or "none">]
stopped_at_gate: <which pre-flight gate stopped the run, or null>
```

Report the exact commands run and their exit status. A command that was planned but not run does not appear under `commands_run`.
