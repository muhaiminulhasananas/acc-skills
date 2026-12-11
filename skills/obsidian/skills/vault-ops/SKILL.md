---
name: vault-ops
description: Guide the user through Obsidian CLI and Headless commands — exact commands for them to run in their own terminal for vault operations, Sync and Publish — with the safety rules. Use whenever the user asks about the Obsidian CLI, syncing or publishing a vault, or running vault commands. Do NOT use to claim Muse ran these commands — Muse cannot run them; the user runs them. Never ask for the user's Obsidian password.
---

# Vault Ops — commands the USER runs (Obsidian)

Muse cannot run the Obsidian CLI or Headless: both need the Obsidian desktop app or the user's Obsidian account. My part is to give the user exact commands to run in their own terminal, and the safety rules around them. Never claim a command ran, a sync happened, or a vault published — unless the user says they ran it.

## Obsidian CLI (`obsidian`)

Needs the desktop app open. Check first: `obsidian help`. If the command is missing, point to https://help.obsidian.md/cli to turn it on — and warn them not to install the unrelated npm package `obsidian-cli`. The CLI exits 0 even when a command fails, so read its output before believing it worked.

```bash
obsidian read file="My Note"
obsidian create name="New Note" content="# Hello" open
obsidian append file="My Note" content="New line"
obsidian rename path="folder/note.md" name="New name"
obsidian move path="folder/note.md" to="archive/"
obsidian delete path="folder/note.md"
obsidian search query="search term" limit=10
obsidian daily:read
obsidian daily:append content="- [ ] New task"
obsidian property:set name="status" value="done" file="My Note"
obsidian tasks daily todo
obsidian tags sort=count counts
obsidian backlinks file="My Note"
```

Rules: use `rename`/`move`, not filesystem `mv`, so Obsidian updates links. `delete` moves to trash — never `permanent` unless the user asks. Put `vault="Name"` first when targeting a vault (`obsidian vault="My Vault" search query="TODO"`). Output flags (`--copy`, `--json`, `--md`) go AFTER the command name. Long content (>4 KB) or text with backslashes goes in the file directly, not in `content=`.

## Obsidian Headless (`ob`) — Sync & Publish

Needs Node.js 22+ and an active Sync/Publish subscription. Check: `ob --help`. `ob` only syncs and publishes files — to read or change notes, edit the files directly.

**Log in:** the user runs `ob login` in their own terminal — it prompts for email, password and 2FA. Never ask for their password, never pass `--password`. `ob logout` clears stored credentials.

**Sync:**

```bash
ob sync-list-remote
ob sync-list-local
ob sync-setup --vault "Research" --path ~/vaults/research
ob sync --path ~/vaults/research
ob sync-status --path ~/vaults/research
```

Before the first sync: ask the user to back up the vault folder. Don't mix desktop Sync and Headless Sync for the same vault on the same device (conflicts). For an encrypted vault, `sync-setup` prompts for the encryption password — the user enters it. `--continuous` runs until stopped — start it in the background.

**Publish:**

```bash
ob publish-list-sites
ob publish-setup --site my-notes --path ~/vaults/research
ob publish --path ~/vaults/research --dry-run
ob publish --path ~/vaults/research --yes
```

Only notes with `publish: true` are included. Always run `--dry-run` first and show the user the changes; pass `--yes` only after they approve. `--all` includes every file — only when the user asks.

## Return contract

Return: the exact commands for the user to run, in order, plus what each one will do and what to check afterwards. Never report a sync, publish or CLI change as done — only the user can confirm that.
