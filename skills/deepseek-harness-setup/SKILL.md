---
name: deepseek-harness-setup
description: Install a Claude-Code-style skill/hook library onto the DeepSeek Harness (DSH) — native skill roots, the command-hook bridge, profile patch mounting, and debugging why skills or hooks do not appear. Use when setting up such a library on DSH or diagnosing a DSH session that misses skills/hooks.
---

# DeepSeek Harness Setup

Goal: skills discovered natively, command hooks running through the first-party bridge, and verification that proves both — DSH config composition can silently drop entries.

> Paths/event support reflect one known-good setup and drift between versions. Confirm against the installed DSH docs, and only link a reviewed, pinned library checkout — its hooks run with your privileges.

## Concepts

- **Skills need no conversion.** DSH reads `SKILL.md` frontmatter from native roots. Project roots (`.dsh/`, `.agents/`) outrank the user root (`~/.dsh/skills/`); a same-named project skill shadows yours — check shadowing before debugging anything else.
- **Hooks need translation** via the `@deepseek-ai/dsh-hooks-claude-code` bridge mounted in a profile. A generator converts the library's hooks file to bridge format: normalising tool-name matchers, inlining the plugin-root path (the bridge does not export it), preserving timeouts, skipping events the bridge cannot represent.
- **Some surfaces don't port.** Slash commands are a Claude Code mechanism — on DSH use skills. Agent definitions may not dispatch natively; treat as prompt guidance until verified.

## Workflow

1. **Link skills** (symlinks keep updates trivial), skipping names shadowed by higher-priority roots:
   `ln -s /path/to/library/skills/<name> ~/.dsh/skills/<name>`
2. **Generate bridge hook config** with the library's generator, e.g.
   `node scripts/dsh/generate-hooks-config.js --root /path/to/library --out ~/.dsh/hooks-bridge.json`
   Note events reported unbridgeable (historically pre-compact, tool-failure, session-end class events); workflows needing those need another mechanism.
3. **Mount in the profile** (`~/.dsh/profiles/<profile>/cordis.patch.yml`) as a bare insert:

   ```yaml
   - insert:
       - id: hooks-bridge
         name: "@deepseek-ai/dsh-hooks-claude-code"
         config:
           configPath: /absolute/path/to/hooks-bridge.json
   ```

   Loader traps: plain top-level `- id:` entries are silently dropped; `insert` under a non-group id is rejected; first-party bridge packages need no extra dependency entry.
4. **Verify by composing, then live.** Dump composed config; bridge id present **and stderr empty** (compose can exit 0 while dropping entries). Then trigger a known hook in a real session — config presence is not proof it fires.
5. **Verify skills live** by invoking one by name; if missing, check shadowing and frontmatter before reinstalling.

## Updating

Linked skills follow the checkout. Regenerate hook config after pulling and whenever the checkout moves (absolute paths are embedded); relink if locations changed. Re-run compose + live-trigger verification after every update.

## Debugging

| Symptom | First checks |
|---|---|
| Skill not listed | Shadowed? Frontmatter parses? Symlink target exists? |
| Hooks never fire | Bridge id in dump? Compose stderr? Event bridgeable? |
| Wrong hook paths | Checkout moved — regenerate |
| CLI ok, desktop not | Separate runtime/discovery — verify independently |

## Safety

Read the generated hook config once before first use; diff the library on update like any dependency executing shell commands in your sessions.
