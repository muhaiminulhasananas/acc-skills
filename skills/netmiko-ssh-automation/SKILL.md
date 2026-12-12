---
name: netmiko-ssh-automation
description: Write and review Python Netmiko automation for network devices — authorized read-only collection first, explicit inventory, vault-sourced credentials, timeouts, bounded concurrency, structured parsing with raw evidence kept, and config changes only behind dry-run, backup, and rollback. Use when scripting SSH access to routers, switches, or firewalls with Netmiko.
---

# Netmiko automation without breaking the network

SSH automation fails dangerously in two ways: it touches devices it was never
authorized to touch, and a "small" config push becomes an outage with no way
back. Structure every script so the safe path is the default path.

## Authorization and scope, before code

- Work only against an explicit, reviewed inventory (named hosts from the
  team's source of truth). Never expand a target into a CIDR sweep, and never
  add "just one more subnet" without the owner's approval.
- Confirm you are authorized for the devices *and* the action class: read-only
  collection, config change, and saving to startup are three separate
  permissions.
- Credentials come from a vault, environment, or interactive prompt — never
  from source code, committed inventory files, logs, or exception messages.
  Examples use documentation-range addresses (192.0.2.0/24) and placeholder
  names.

## Read-only collection pattern

Default to `send_command()` with show commands. Set every timeout explicitly;
Netmiko defaults are generous enough to hang a batch for a long time.

```python
import os
from getpass import getpass
from netmiko import ConnectHandler
from netmiko.exceptions import (
    NetmikoAuthenticationException,
    NetmikoTimeoutException,
    ReadTimeout,
)

def device_params(host: str) -> dict:
    return {
        "device_type": "cisco_ios",
        "host": host,
        "username": os.environ.get("NET_USER") or input("Username: "),
        "password": os.environ.get("NET_PASS") or getpass("Password: "),
        "conn_timeout": 10,
        "auth_timeout": 20,
        "banner_timeout": 15,
    }

def collect(host: str, command: str) -> dict:
    try:
        with ConnectHandler(**device_params(host)) as conn:
            return {"host": host, "ok": True,
                    "output": conn.send_command(command, read_timeout=45)}
    except (NetmikoAuthenticationException, NetmikoTimeoutException,
            ReadTimeout) as exc:
        # Report the failure class, not the exception text: it can echo
        # banners, prompts, or worse.
        return {"host": host, "ok": False, "error": type(exc).__name__}
```

Only enter enable mode when the task requires it and the secret is supplied
the same vaulted way; many show commands do not need it.

## Batching without hammering AAA

Fan out with a thread pool, but keep workers low (single digits) unless you
know the device estate and AAA servers tolerate more. Collect per-device
results as they finish; one dead host must not abort or stall the whole run,
and the summary must name failures explicitly rather than silently omitting
them.

## Parsing: structured output plus raw evidence

`use_textfsm=True` (or TTP/Genie) is a convenience, not proof. When no
template matches, Netmiko returns the raw string — handle that branch instead
of crashing or treating it as empty. Whenever parsed data drives a decision
(pass/fail, change/no-change), store the raw output alongside it so a human
can audit a parser mismatch. Templates age as firmware changes; a parser that
suddenly returns zero rows usually means the output format moved, not that
the device emptied.

## Config changes: a separate, gated path

A change run needs all of the following, in order:

1. **Approved change window and peer-reviewed command list.** The exact
   commands are reviewed before the run, not generated on the fly.
2. **Dry-run by default.** Without an explicit operator flag (e.g.
   `APPLY=1` set deliberately for this run), print the candidate commands and
   exit.
3. **Backup first.** Capture the relevant running-config sections (ideally a
   full `show running-config`, stored access-controlled — configs contain
   secrets) before touching anything.
4. **Rollback snippet written in advance**, specific enough to paste under
   pressure, including how to restore management access if the change cuts
   your own session.
5. **Apply, then verify behavior** — interface state, adjacency, reachability,
   the actual service — not merely "commands were accepted". Capture
   after-state evidence next to the before-state.
6. **Save last, separately.** `save_config()` happens only after verification
   and approval. An unsaved change that survives verification is recoverable
   by reload; a saved bad change is not.

Watch for prompts mid-config (confirmations, warnings) — use Netmiko's
handling deliberately rather than blindly sending "yes", and check the
returned output for `% Invalid` / error markers per command; `send_config_set`
returning does not mean every line took.

## Review checklist

- Inventory explicit and authorized; no range scanning.
- No credentials in code, logs, or error output; enable secret handled like a
  password.
- Connect/auth/read timeouts all set; concurrency bounded.
- Failures isolated per device and reported by name.
- Parser fallback keeps raw output.
- Config path gated by dry-run flag, backup, rollback, verification, and a
  separate save step.

## Pitfalls

- Treating a successful SSH login as authorization to change things.
- Saving config in the same breath as pushing it.
- Logging full running-configs to shared/CI systems without redaction.
- Retrying authentication failures in a loop and locking the account via AAA.
- Assuming one vendor's command syntax or prompt behavior transfers to another
  `device_type`.
