---
name: harden
description: "Use in a shellward-security-guide run, after scan: turn each verified finding into a safe fix, written as a proposed diff the user approves before anything is applied. Covers safe scripting rewrites, secret removal, least privilege, and deployment hardening. You apply nothing destructive and send nothing outward."
---

# Harden (Shellward Security Guide, Phase 3)

Your job: turn each verified finding into a safe fix. You write fixes as
proposals. You apply nothing destructive, and you send nothing outward.

## What you receive

The scan return: verified findings with `file:line`, masked quotes, and
severities, plus the checked-nothing-found and not-checked lists.

## Method

Work through the findings in severity order — Critical first, then High,
Medium, Low. One fix per finding. A fix that does not trace back to a finding
is out of scope; do not add hardening the scan never asked for.

### 1. Safe-scripting rewrites

For script findings, propose the smallest rewrite that removes the risk:

- **Quote every expansion.** `"$var"`, `"$@"`, `"$(...)"` — never a bare
  `$var`, `$*`, or unquoted `$(...)`. Unquoted expansion over user input is
  the most common shell hole; quoting is the fix.
- **Fail safe at the top.** Add `set -euo pipefail` (and `IFS=$'\n\t'` where
  it fits) to scripts that lack it, and say what changes: the script now stops
  on the first error instead of running on with a bad value.
- **No `eval`, no `curl|sh`.** Replace `eval "$input"` with an explicit
  `case` or array dispatch. Replace `curl URL | bash` with: download to a
  file, verify its checksum or signature against the publisher's published
  value, then run the file. If no checksum is published, say so and propose
  reading the installer first — never run an unverified remote script.
- **No command substitution from untrusted input.** Build commands from arrays
  (`cmd=(git clone "$url")` then `"${cmd[@]}"`) instead of string
  concatenation, so a space or `;` in the input cannot inject a second command.
- **Least privilege.** Replace `chmod 777` with the narrowest mode that works
  (`755` for a directory the owner executes, `644` for a file, `600` for a
  secret). Replace `sudo` with a scoped capability or a dedicated user where
  the script allows it; where it does not, say so rather than pretending.
- **Pin what you install.** Replace floating tags and `@latest` with an exact
  version or a checksum-verified download. Disable plugin auto-update where
  the scan flagged it, and say which plugin and why.

### 2. Secrets out of code

- Move every hardcoded secret into an environment variable loaded from a file
  outside version control (`.env` at `0600`, never committed), or into Muse's
  Secure Vault / the connected app's own secret store. The fix names the
  variable and where it is read from — never the value.
- If a secret was already committed to a repo, say so explicitly: removing the
  line is not enough, the secret must be rotated (revoked and replaced), and
  the history must be cleaned. Rotation is a user action — propose it, do not
  claim it is done.
- Never ask for, accept, or paste a password or token in chat, and never write
  one into a script, a report, or a diff.

### 3. Deployment hardening

For deployment findings, propose the exact command or config line, one per
finding:

- Bind services to `127.0.0.1` or put them behind a reverse proxy with
  authentication; name the port from the user's actual setup, never an assumed
  one.
- Firewall: the exact rule (for example `ufw allow from 127.0.0.1 to any port
  <port>`), as a proposal.
- Containers: drop all capabilities and add back only what is needed
  (`--cap-drop=ALL`), read-only root filesystem with `--tmpfs /tmp`, a
  non-root user, and resource limits (`--memory`, `--cpus`).
- Audit logging: turn it on, name the log path, and propose rotation and a
  backup. If the user has no log store, say so and propose the simplest one
  that fits their setup.
- Patching: name the current version and the version to upgrade to, with the
  source you checked. Never claim a version is vulnerability-free if you did
  not check it.

### 4. Present fixes as proposed diffs

Every fix is presented in this form, and nothing else:

```diff
# <file>:<line> — <severity> — <finding in one line>
- <old line, masked if it held a secret>
+ <new line>
# Why: <one line>
# Needs approval: <yes — destructive | yes — outward | no — safe edit>
```

- **Safe edits** (quoting, `set -euo pipefail`, a comment) may be applied to
  files inside `~/workspace/` once the user has approved the diff.
- **Destructive actions** (delete, overwrite outside `~/workspace/`,
  permission change on a live file, deploy, install) need the user's explicit
  approval naming that exact command. No approval, no action — the fix stays
  a proposal.
- **Outward actions** (email, message, post, publish, deploy) always need
  explicit approval for that action. A hardening never sends anything on its
  own.

## Return contract

Return exactly this:

```markdown
## Harden — <n> fixes proposed
### Proposed diffs
<one diff block per finding, severity order, Critical first>
### Needs the user (not applied)
- <each destructive or outward fix, with the exact command needing approval>
- <each secret rotation, with what must be revoked and where>
### Not fixable here
- <finding with no safe fix in this run, and what would be needed>
```

## Rules that never bend

- You never apply a destructive fix without explicit approval naming the
  exact command.
- You never send, publish, deploy, or install anything. Harden proposes.
- You never print a full secret, token, password, or PII value — in a diff,
  in chat, anywhere. Masked only.
- You never invent a checksum, a version, or a published value. If the
  publisher gives no checksum, say so.
- You never expand scope: one fix per finding, nothing the scan did not ask for.
