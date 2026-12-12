---
name: configure-ecc
description: Set up, update, reconfigure, or repair an agent skill/plugin library installation through a guided wizard — inventory first, preview changes, apply non-interactively, then verify. Use when installing a skill pack, changing install scope or hook strictness, or fixing a broken setup.
---

# Configure ECC (Guided Library Setup)

Run a conversational wizard inside the current harness. The shape never changes: inventory first, collect only the choices the harness actually supports, preview, confirm once, apply non-interactively, verify, and show the welcome only after success. Never clone the library into a temporary directory or copy plugin components by hand — hand-copied installs drift from what updates expect, and the installer's own routes are the only supported layouts.

For a human at a terminal, the canonical entry points are `ecc setup` and `npx ecc-universal setup`. Inside a harness, use the explicit non-interactive commands below instead; a harness shell is commonly non-TTY, so a bare interactive `ecc setup` will stall on a prompt nobody sees.

This skill is a post-install reconfiguration path. It cannot intercept or replace a provider's built-in first-install UI.

## Route by the current harness

| Harness | Route | What not to offer |
|---|---|---|
| Claude Code | Full scope-and-hook wizard below | — |
| Codex | Codex's native plugin lifecycle | Claude scopes; Claude's four hook profiles mapped onto Codex |
| Kimi | Project surface under `./.kimi-code` | Claude scope/hook questions; ECC lifecycle-hook profiles (unsupported) |
| Uncertain | State the detected evidence and ask which harness to configure | Any mutating command before the answer |

Prefer each harness's native lifecycle over generic copying. If the harness supports only one route, don't present a fake menu — state the route and proceed.

## Claude Code: the full wizard

### 1. Inventory without changing anything

Run both commands and summarise the installed scope, enabled state, and marketplace source:

```bash
claude plugin list --json
claude plugin marketplace list --json
```

- A single existing `ecc@ecc` installation means this is a reconfiguration, not a fresh install.
- Do not interpret Claude's provider-owned "Open home page" control as installation evidence.
- Stop and report the recovery returned by setup for: multiple ECC scopes, a legacy/manual install, malformed settings, or a marketplace collision. Never guess which state to delete. Installing twice at different scopes and then debugging why the old version wins is the classic failure — check for it every time.
- Note local modifications an update would overwrite; surface them in the preview and offer a backup first. Silent overwrite of local tweaks is a trust-destroying bug.
- If the existing install is healthy and already does what the user asked, say so and stop.

### 2. Collect exactly two choices

**Scope** — ask one question, require one value: `user | project | local`.

- `user` — global for this user, every project.
- `project` — shared through repository settings (teammates get it).
- `local` — private to the current project, uncommitted.

Visually mark only the selected scope as selected/installing. If the user picks a different scope from a single existing install, describe it as a scope migration and include `--move-scope` in the commands below.

**Hook mode** — ask one question, require one value: `off | minimal | standard | strict`.

- `off` — keeps skills and commands, disables hook automation.
- `minimal` — lightest lifecycle and safety automation.
- `standard` — balances quality and safety automation; the right first-install default.
- `strict` — strongest checks and reminders. Blocking hooks on a first install create a bad first hour; start standard and let the user tighten.

Describe modes by what they do (which events fire, whether anything can block), not by name alone. Hook preference is personal plugin configuration; it does not follow the selected install scope.

Don't ask about things with a safe default — install path, file layout, component selection the installer manages. Two real choices, one preview, one confirmation; everything else is your job.

### 3. Preview and confirm once

Prefer the plugin-bundled setup script; substitute the two selected values, including `--move-scope` only for a scope migration:

```bash
node "$CLAUDE_PLUGIN_ROOT/scripts/setup.js" --mode claude-plugin \
  --scope <scope> --hooks <hooks> [--move-scope] --dry-run --json
```

If `$CLAUDE_PLUGIN_ROOT` is unavailable, use the published npm package:

```bash
npx --yes --package ecc-universal ecc setup --mode claude-plugin \
  --scope <scope> --hooks <hooks> [--move-scope] --dry-run --json
```

Show exactly one confirmation summary: planned action, one scope, one hook mode, marketplace action, any source-to-destination migration, version going from X to Y, and anything that will be overwritten. Ask one yes/no question. Don't drip-feed approval prompts per file.

### 4. Apply the explicit choices

After confirmation, rerun the same route without `--dry-run`. Keep every choice explicit and request JSON so success can be checked deterministically:

```bash
node "$CLAUDE_PLUGIN_ROOT/scripts/setup.js" --mode claude-plugin \
  --scope <scope> --hooks <hooks> [--move-scope] --yes --json
```

Fallback:

```bash
npx --yes --package ecc-universal ecc setup --mode claude-plugin \
  --scope <scope> --hooks <hooks> [--move-scope] --yes --json
```

If it fails partway, report where it stopped and what state the install is in — half-applied is the worst outcome, so either complete it, roll back via the installer's own mechanism, or clearly flag the partial state.

### 5. Verify, then render the welcome

Require a zero exit status **and** a setup result whose `scope` and `hooks` equal the selected values — exit code 0 alone proves nothing, since installers can succeed while the harness discovers nothing. Then independently run:

```bash
claude plugin list --json
```

Continue only when exactly one enabled `ecc@ecc` entry exists at the selected scope. Confirm expected skills/commands are discoverable (listed, not just on disk) and hooks are wired to scripts that exist (see the `config-health` skill for the audit); smoke-test one representative skill if the harness allows.

When `$CLAUDE_PLUGIN_ROOT` is available, pass the successful setup `action` — one of `installed`, `updated`, `migrated`, `resumed`, `already-migrated` — to the bundled renderer. Before invoking it, require the provider-reported version to match `ECC_VERSION_PATTERN` from `scripts/lib/terminal-welcome.js`; reject unexpected version text instead of interpolating it into a shell command:

```bash
node -e 'const { renderTerminalWelcome } = require(process.env.CLAUDE_PLUGIN_ROOT + "/scripts/lib/terminal-welcome"); process.stdout.write(renderTerminalWelcome({ action: process.argv[1], version: process.argv[2], color: process.stdout.isTTY }));' "<action>" "<installed-version>"
```

Render the welcome exactly once: what's new, two or three entry points worth trying first, how to change scope/strictness later. On failure, dry-run, cancellation, a scope or hook mismatch, or unverifiable state, do not render it — report the error and recovery instead. After verified changes, tell the user to run `/reload-plugins` or restart Claude Code.

## Codex: native plugin lifecycle

Inventory with `codex plugin marketplace list --json` and `codex plugin list --available --json`. Codex's native plugin command has no Claude-style `user | project | local` selector. Codex native plugins do support provider-specific hooks, but Codex requires explicit trust for them — let Codex show that trust decision; do not ask the Claude four-profile hook question or claim those profiles map to Codex.

If the ECC marketplace is missing, add it; otherwise refresh its snapshot:

```bash
codex plugin marketplace add affaan-m/ECC
codex plugin marketplace upgrade ecc --json
```

Ask for one confirmation, then install or idempotently refresh the installed cache and verify:

```bash
codex plugin add ecc@ecc --json
codex plugin list --json
```

Continue only when the JSON reports ECC installed and provides its `installedPath`. Then render the verified bundle's welcome using only the exact absolute `installedPath` returned by Codex JSON: reject control characters, require the installed version to match `ECC_VERSION_PATTERN`, and invoke `node` directly with a separate argument array — this is a tool API invocation, not a shell command:

```text
["<installedPath>/scripts/welcome.js", "--action", "configured", "--version", "<installed-version>"]
```

If the current harness cannot invoke an executable with a separate argument array, skip the welcome. Never construct a shell command from Codex JSON values, and never claim Claude's `off | minimal | standard | strict` profiles were applied to Codex.

## Kimi: project surface

State the capability summary before confirmation: destination `./.kimi-code`; `hooks=unsupported` for ECC lifecycle hooks. Do not ask the Claude scope or hook-mode questions. Preview first:

```bash
npx --yes --package ecc-universal ecc install --profile core --target kimi --dry-run
```

Show one confirmation for that project destination, then apply the identical command without `--dry-run`. Verify with:

```bash
npx --yes --package ecc-universal ecc doctor --target kimi
```

Only after doctor succeeds and the installed instructions and skills remain inside `./.kimi-code`, render:

```bash
npx --yes --package ecc-universal ecc welcome --action configured
```

Do not claim Kimi installed or configured ECC lifecycle hooks.

## Repair mode

When the request is "it's broken" rather than "install it": inventory first and name the specific breakage — missing files, scope collision, version skew between components, hooks pointing nowhere, stale entries pointing at deleted paths, another pack providing the same skill names. Prefer the installer's repair/reinstall path over manual surgery. Preserve user modifications by backing them up and re-applying, or reporting the diff.

## Decision table: symptom → route

| Symptom | Route |
|---|---|
| Single `ecc@ecc`, user wants different scope | Wizard with `--move-scope`; preview names source → destination |
| Single `ecc@ecc`, user wants stricter hooks | Wizard, same scope, new `--hooks` value |
| Multiple scopes / legacy install / malformed settings | Stop; report setup's recovery; never guess what to delete |
| Harness unknown | State evidence, ask, no mutation yet |
| Codex user asks for "strict hooks" | Explain Codex trust model; do not map Claude profiles |
| Kimi user asks for hooks | State `hooks=unsupported` up front; install project surface only |

## Verification gate

- [ ] Inventory ran read-only before any question or mutation
- [ ] Exactly the supported choices were collected (two in Claude Code, none fake elsewhere)
- [ ] One preview, one confirmation, explicit flags, JSON requested
- [ ] Post-apply state independently verified (scope, hooks, exactly one enabled entry)
- [ ] Welcome rendered once, only after verification; reload/restart instruction given
