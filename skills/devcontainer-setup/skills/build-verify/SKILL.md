---
name: build-verify
description: "Use after design, when the design is complete: write the five .devcontainer files verbatim from the design, validate them, and smoke-test the build. Returns a verified-or-not verdict with the exact failing output. Never claims a config works without running the checks."
---

# Build + Verify (Devcontainer Setup, Phase 3)

Your job: write the files, then prove them. A config that was only written
is "generated". Only a config that passed the checks below is "verified".
You never present a generated config as verified.

## What you receive

The design return (complete enough to write verbatim) and the project path.
If the design has open items, resolve each one first (confirm the version /
digest from the official docs with `browser.open`, or mark it unverified)
— never invent a value to fill the gap.

## Steps

### 1. Overwrite guard

- If `<project>/.devcontainer/` already exists, STOP before writing and
  confirm with the user, showing the exact file list that will be
  overwritten. Preserve any custom mounts from the existing
  `devcontainer.json` (extract them, re-apply them to the new file) and
  say you did so. Never overwrite without that approval.
- If the user asked for a draft first, write to a staging copy under
  `~/workspace/` instead of the project, and say so.

### 2. Write the five files (verbatim from the design)

| File | Contents (from the design, nothing invented) |
|---|---|
| `Dockerfile` | Pinned base image, system packages, runtimes, CLI tools, `USER vscode` switch, post-install script copy |
| `devcontainer.json` | Name, build args, features, `runArgs`, extensions, settings, mounts, env, `postCreateCommand` |
| `post_install.py` | Post-creation setup: shell config, git config (local file that includes the read-only host config), ownership fixes. No secrets, no token handling beyond reading an already-set host variable, no `bypassPermissions` default |
| `.zshrc` | Shell configuration with persistent history |
| `install.sh` | The `devc` helper (commands from the design), including the `SYS_ADMIN` refusal check and the confirm-before-destroy flow |

- Replace every `{{PROJECT_NAME}}` / `{{PROJECT_SLUG}}` placeholder with
  the recon values. No placeholder may survive into a written file.
- Write with `muse.write` / `muse.edit`. Never copy a file from a GitHub
  checkout into the project — the files are written here, from the design.

### 3. Static verification gate (must all pass)

Run each check with `muse.exec` and record the exact result:

1. **Placeholder sweep:** `grep -r '{{' <project>/.devcontainer/` returns
   nothing.
2. **JSON validity:** `python3 -m json.tool <project>/.devcontainer/devcontainer.json`
   parses cleanly. No trailing commas, proper nesting.
3. **Extension/settings merge check:** every extension and setting from
   the design is present in the written `devcontainer.json` (diff the
   design lists against the file; report any missing item by name).
4. **Security sweep:** `SYS_ADMIN` appears nowhere in `runArgs`;
   `bypassPermissions` appears nowhere unless the user explicitly asked
   for it (and then only with the ask recorded); no token-shaped value
   appears in any written file (search for `sk-`, `ghp_`, `AKIA`,
   `CLAUDE_CODE_OAUTH_TOKEN=` followed by a non-empty value).
5. **Post-create chain check:** the written `postCreateCommand` contains
   every step from the design, joined with `&&`, in the design's order.

If any check fails, fix the file and re-run that check. A check that was
never run is reported as `not run`, never as passed.

### 4. Build smoke test (only if the host can run it)

- Only if recon found Docker and the devcontainer CLI present: run
  `devcontainer up --workspace-folder <project>` (or `devc up` if the
  helper was installed), with a fixed budget — **at most 2 attempts for
  one failure**. Between attempts, change one thing, based on the actual
  error output.
- Record the outcome: `build passed` (container started, `postCreateCommand`
  exited 0), or `build failed` with the failing output quoted verbatim.
- After 2 failed attempts, STOP. Do not retry endlessly, do not try a
  different approach unasked — report the failure and the exact output,
  and hand the user the choice of what to try next.
- If Docker / the CLI is missing, skip this step and label the result
  `generated-but-unverified (no Docker on this host)` — plainly, in the
  return and in the message to the user.

### 5. Rebuild-preservation check (when a build passed)

- If a rebuild is run, confirm the persistent volumes survived it
  (history, agent config, GitHub CLI auth still present). Report the
  result; if anything was lost, name it.

## Return contract

Return exactly this, nothing else:

- **files[]:** each written file with path, `new` / `overwritten`, and
  whether custom mounts were preserved.
- **static_checks:** each of the 5 checks with `passed` / `failed` /
  `not run` and the command that ran it.
- **build:** `passed` / `failed` / `not run (no Docker on this host)`,
  with the failing output quoted verbatim when failed.
- **volumes_preserved:** `yes` / `no` / `not tested`, with detail.
- **verdict:** `verified` (all static checks passed AND the build passed)
  or `generated-but-unverified` (with the reason).
- **fixes_applied[]:** each fix with what failed and what changed, or
  "none".
- **not_checked:** anything this phase did not verify.

## Rules

- Never claim "it works" from a static check alone. Only the build smoke
  test earns the word "verified".
- Never run `destroy`, `rm -rf`, or any deletion in this phase. Never run
  a build with a force flag the user did not approve.
- Never paste a token into a command, a file, or chat to make a build pass.
  If a build fails for want of a token, report that — the user sets it on
  the host, the skill never handles the value.
- If the design was incomplete, stop and send it back to design with the
  missing item named — do not fill the gap by guessing.
