---
name: configure-ecc
description: Set up, update, reconfigure, or repair an agent skill/plugin library installation through a guided wizard — inventory first, preview changes, apply non-interactively, then verify. Use when installing a skill pack, changing install scope or hook strictness, or fixing a broken setup.
---

# Configure a Skill Library

A guided setup for installing or reconfiguring an agent skill/plugin library in whatever harness is running. The shape is always the same: look before touching, ask only the choices that matter, show the plan, apply it in one non-interactive pass, and prove it worked. (Named for its original library; the workflow fits any comparable pack.)

## Ground rules

- **Use the library's own installer.** Never clone the repo into a temp folder and hand-copy components, and never improvise file layouts the installer doesn't produce. Hand-copied installs drift from what updates expect.
- **Inventory before questions.** Most "choices" disappear once you see what is already installed.
- **One confirmation.** Preview the full change set once; don't drip-feed approval prompts per file.
- **Verify before celebrating.** No success message until the post-install check passes.

## Workflow

### 1. Inventory (read-only)

Establish, without changing anything:

- Which harness is running and which install mechanisms it natively supports (plugin marketplace, CLI installer, project-local directory, etc.). Prefer the harness's native lifecycle over generic copying.
- What is already installed: library version, install scope (user-wide, project, or local-only), enabled hooks and their strictness profile, and any local modifications that an update would overwrite.
- Conflicts: duplicate installs at two scopes, stale entries pointing at deleted paths, another pack providing the same skill names.

Report this in a few lines. If the existing install is healthy and the user asked for something it already does, say so and stop.

### 2. Collect the real choices

Typically only two decisions genuinely belong to the user:

1. **Scope** — user-wide (every project), this project only, or local/uncommitted. Explain the trade-off in one line each: reach vs. repo cleanliness vs. sharing with a team.
2. **Hook strictness** — off, minimal, standard, or strict, described by what each actually does (which events fire, whether anything can block) rather than by name alone.

Don't ask about things with a safe default (install path, file layout, component selection the installer manages). If the harness only supports one route, don't present a fake menu — state the route and proceed.

### 3. Preview

Show exactly what will change: scope, version going from X to Y, hooks added/removed/changed, files the installer will write, and anything that will be overwritten (especially local edits — offer to back them up first). Then ask for a single go/no-go.

### 4. Apply

Run the installer non-interactively with the chosen options passed explicitly as flags/arguments, so the run is reproducible and doesn't stall on a prompt nobody sees. If it fails partway, report where it stopped and what state the install is in — half-applied is the worst outcome, so either complete, roll back via the installer's own mechanism, or clearly flag the partial state.

### 5. Verify, then welcome

- Confirm the installed version matches the preview.
- Confirm each expected skill/command is discoverable by the harness (listed, not just present on disk).
- Confirm hooks are wired to scripts that exist (see the `config-health` skill for the audit).
- Smoke-test one representative skill or command if the harness allows it.

Only after these pass, show a short welcome: what's new, the two or three entry points worth trying first, and how to change scope/strictness later.

## Repair mode

When the request is "it's broken" rather than "install it": inventory first and name the specific breakage (missing files, scope collision, version skew between components, hooks pointing nowhere). Prefer the installer's repair/reinstall path over manual surgery. Preserve user modifications by backing them up and re-applying or reporting the diff.

## Pitfalls

- **Installing twice at different scopes** and then debugging why the old version wins. Check for this in inventory, every time.
- **Silent overwrite of local tweaks.** If the user edited installed files, an update eats those edits unless you surface them in the preview.
- **Strictest hooks by default.** Blocking hooks on a first install create a bad first hour. Start standard; let the user tighten.
- **Declaring success from exit code 0.** Installers can succeed while the harness fails to discover anything. Verification means the harness sees it.
- **Asking twenty questions.** Two real choices, one preview, one confirmation. Everything else is your job.
