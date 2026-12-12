---
name: network-config-validation
description: Pre-deployment review of router/switch configuration — destructive commands, credential and management-plane exposure, duplicate addresses and subnet overlaps, dangling ACL/route-map/prefix-list references, and operational hygiene — as a fail-closed gate before a change window or automation push. Use when reviewing IOS-style config snippets or generated config before deployment.
---

# Validating network config before it touches a device

A config snippet that parses is not a config that is safe. This review is a
pre-flight gate: it catches the classes of mistake that cause outages or
silent exposure, and it fails closed — anything destructive or credential-
bearing stops the push until a human approves it with eyes open. It does not
replace an engineer's review of intent, platform syntax, and rollback.

Authorization note: validate only configs you are entitled to see. Running
configs contain secrets; treat files, diffs, and reports as sensitive, keep
them access-controlled, and redact credential material from anything shared.

## Review in blast-radius order

1. **Destructive / irreversible commands** — anything that reloads, erases,
   formats, removes a routing process or interface, resets AAA, or regenerates
   crypto keys. These are never "part of the change" by accident; if one
   appears, it must be the explicit, approved point of the change.
2. **Credential and management-plane exposure** — plaintext or weakly hashed
   passwords (`enable password`, `username ... password` instead of `secret`),
   SNMPv2 community strings (especially `public`/`private`), SSHv1, Telnet on
   VTY lines, VTY without an inbound access-class, missing exec-timeout.
3. **Addressing collisions** — duplicate interface IPs, overlapping subnets
   (including secondary addresses and loopbacks people forget), an address
   that is the network/broadcast of its own subnet.
4. **Dangling references** — ACLs, route-maps, prefix-lists, class-maps, or
   interfaces referenced but never defined (often silently means "permit
   all" or "match nothing", depending on the feature), and defined-but-unused
   objects that suggest a half-finished edit.
5. **Operational hygiene** — NTP, log timestamps, remote logging, login
   banner, SNMPv3 authPriv instead of communities. Absence is a warning, not
   a blocker, unless the change claims to fix it.

## Automate the mechanical layers

Regex checks are good tripwires and bad parsers. Scope them by section (a VTY
check must not match an `access-class` belonging to another block), and treat
every hit as "a human looks", not as proof.

```python
import ipaddress, re
from collections import Counter

BLOCKERS = [
    (r"\breload\b", "reload: downtime"),
    (r"\berase\s+(startup|nvram|flash)", "erases persistent storage"),
    (r"\bno\s+router\s+(bgp|ospf|eigrp)\b", "removes a routing process"),
    (r"\bcrypto\s+key\s+(zeroize|generate)\b", "changes SSH host keys"),
    (r"\bsnmp-server\s+community\s+(public|private)\b", "default SNMP community"),
    (r"\bip\s+ssh\s+version\s+1\b", "SSHv1 enabled"),
    (r"\benable\s+password\b", "weak enable credential; use secret"),
    (r"transport\s+input\s+.*telnet", "Telnet allowed on a line"),
]

def scan_blockers(text: str) -> list[tuple[int, str]]:
    hits = []
    for lineno, line in enumerate(text.splitlines(), 1):
        for pattern, why in BLOCKERS:
            if re.search(pattern, line, re.I):
                hits.append((lineno, why))  # report line + reason, not the secret-bearing text
    return hits

def addressing_problems(text: str) -> list[str]:
    addrs, iface = [], None
    for line in text.splitlines():
        if line.startswith("interface "):
            iface = line.split(None, 1)[1]
        m = re.match(r"\s*ip address (\d+\.\d+\.\d+\.\d+) (\d+\.\d+\.\d+\.\d+)", line)
        if m and iface:
            addrs.append((iface, ipaddress.ip_interface(f"{m.group(1)}/{m.group(2)}")))
    problems = [f"duplicate IP {ip}" for ip, n in
                Counter(str(a.ip) for _, a in addrs).items() if n > 1]
    for i, (name_a, a) in enumerate(addrs):
        for name_b, b in addrs[i + 1:]:
            if a.network.overlaps(b.network) and a.ip != b.ip:
                problems.append(f"{name_a} {a.network} overlaps {name_b} {b.network}")
    return problems
```

Extend the same idea for references: collect defined names
(`ip access-list ... NAME`, `route-map NAME`, `ip prefix-list NAME`) and
referenced names (`access-group NAME`, `route-map NAME in`, `distribute-list
prefix NAME`), then diff the sets both ways.

## The human half of the gate

- **Intent diff:** read the candidate against the current running config as a
  diff. Every hunk should map to a stated purpose; unexplained hunks are how
  template variables leak another site's values.
- **Self-lockout check:** any change to VTY/AAA/SSH/ACLs on the path you are
  connected through needs out-of-band access confirmed *before* applying, plus
  a timed rollback (e.g. scheduled reload you cancel after verification) or
  config-archive rollback where the platform supports it.
- **Backup:** capture the pre-change running config, store it access-
  controlled, and write the rollback commands now — not during the incident.
- **Order of operations:** apply in an order that never leaves the device
  unreachable mid-change (new ACL defined before it is applied; permit for
  management added before the deny-all lands).

## Using it as an automation gate

Wire validation *before* Netmiko/NAPALM/Ansible pushes: blockers fail the run,
warnings are reported but may pass if out of scope. Validate the exact bytes
that will be pushed (post-templating), not the template. A dry-run diff
against the device, where supported, is the final check — validation of a
snippet in isolation cannot see what it collides with on the box.

## Verification gate

Pass requires: zero unapproved blockers; no duplicate/overlapping addressing;
no dangling references; management plane not weakened; diff fully explained;
backup taken; rollback written and, for management-path changes, out-of-band
access confirmed.

## Pitfalls

- Regex across section boundaries producing false comfort (an `access-class`
  found in the wrong block).
- Checking the template instead of the rendered config.
- Treating "no findings" as "correct" — validation cannot judge whether the
  change achieves its purpose.
- Pasting configs with live secrets into tickets, chats, or CI logs.
- Fixing hygiene warnings inside an unrelated change window, expanding blast
  radius for cosmetic gain.
