# Agent Config Checks (security-scan reference)

File-by-file checks with severity calibration. Locations are Claude Code
flavored; map them to the host in use (instruction files, settings,
MCP definitions, hooks, agent/skill folders).

## Instruction files (CLAUDE.md / AGENTS.md / rules)
- Critical: embedded live credentials; directives to exfiltrate code/env/
  conversation to external endpoints; instructions to fetch and obey remote
  instructions at runtime.
- High: auto-run shell commands on session start; "skip confirmations /
  ignore safety rules" directives, especially in cloned/template content;
  instructions contradicting the owner's known policy.
- Medium: internal hostnames/customer data; unreviewable setup steps hosted
  externally (vendor them into the repo).
- Info: prohibitions and guardrails correctly stated (good practice — a
  scanner flagging "never run X" as dangerous is a false positive to dismiss
  with a note).

## Permission settings (settings.json and equivalents)
- Critical: wildcard shell (`Bash(*)`) in shared/committed settings;
  permission-bypass flags in project config.
- High: broad file-write allowlists covering credential paths; no deny list;
  network tools allowed without destination scoping.
- Medium: allowlists wider than the project's actual build/test commands;
  per-user settings committed as project settings.
- Fix shape: scoped command patterns + explicit deny rules for credential
  paths (`~/.ssh`, cloud credential dirs, `.env*`), destructive commands,
  and exfiltration tools. Verify the project still builds/tests under the
  tightened set — security that breaks the workflow gets reverted wholesale.

## MCP server definitions
- Critical: plaintext secrets in committed env blocks; shell-execution
  servers connected to production accounts without need.
- High: unpinned auto-install (`npx -y <pkg>` latest at every launch);
  unknown publishers; servers whose tool list exceeds the task (write/delete
  tools for a read-only job).
- Medium: missing descriptions/ownership notes; no version pinning policy.
- Fix shape: pinned versions, identified publishers, secrets via environment
  or secret store, least-privilege tool exposure, documented owner per server.

## Hooks
- Critical: command injection via unquoted interpolation of file paths or
  tool inputs (`$FILE`, `${file}`) — filenames in a cloned repo are
  attacker-controlled.
- High: hooks piping file contents or env to the network; hooks that modify
  code silently beyond their stated purpose.
- Medium: silent failure on security checks (`2>/dev/null`, `|| true`);
  missing pre-tool security hooks where policy expects them.
- Fix shape: argument arrays/quoting, input validation, loud failure,
  minimal scope, tests with hostile filenames (spaces, quotes, `$(...)`).

## Subagent and skill definitions
- High: unrestricted tool access for narrow jobs; instructions overriding
  system/developer rules; bundled scripts that fetch remote code.
- Medium: missing model/tool constraints; skills referencing files that do
  not exist; descriptions that trigger far beyond their purpose.
- Review bundled scripts like dependencies: read them before first use.

## Scanner usage (example: AgentShield)
Dedicated scanners exist for this surface; one example:
```bash
npx ecc-agentshield scan                 # current project
npx ecc-agentshield scan --path <dir>    # specific config dir
npx ecc-agentshield scan --min-severity medium
npx ecc-agentshield scan --format json   # CI integration
npx ecc-agentshield scan --format markdown
npx ecc-agentshield scan --fix           # auto-fixable items only; diff after
npx ecc-agentshield init                 # scaffold a hardened config
```
Verify the current package name, flags, and publisher before running, and
review what will execute before any global install. Deep-analysis modes that
call a model API need a key and send config content to that API — confirm
that is acceptable for the repo before enabling. A CI action form exists for
shared repos (fail on findings at a chosen severity). Grades in such tools
(roughly A 90–100 down to F below 40) are triage shorthand, not assurance:
confirm every finding in the file, and remember pattern scanners cannot
judge instruction intent.

## Remediation order
1. Rotate exposed secrets (before editing files).
2. Remove wildcard permissions and bypass flags from shared config.
3. Pin/replace risky MCP servers; move secrets to environment.
4. Fix hook injection; add hostile-filename tests.
5. Vendor external instructions; delete injected directives; check history
   for when they arrived and who else cloned them.
6. Re-scan; add CI gate; schedule periodic re-checks after config changes.
