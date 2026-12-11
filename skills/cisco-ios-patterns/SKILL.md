---
name: cisco-ios-patterns
description: Review and plan Cisco IOS / IOS-XE work safely — configuration modes, read-only show-command evidence collection, wildcard-mask and ACL placement checks, interface hygiene, and change-window verification with rollback. Use when reading, writing, or reviewing IOS/IOS-XE config or preparing a network change.
---

# Cisco IOS / IOS-XE Patterns

Network changes fail loudly and lock you out quietly. The discipline here: capture state read-only, review the exact candidate config, protect management access, change the minimum, verify, and only then save.

## Modes and the two configs

```text
Router> enable
Router# show running-config
Router# configure terminal
Router(config)# interface GigabitEthernet0/1
Router(config-if)# description UPLINK-TO-CORE
Router(config-if)# no shutdown
Router(config)# end
Router# show running-config interface GigabitEthernet0/1
```

`running-config` is live memory; `startup-config` survives reload. A command being accepted proves nothing about behaviour — validate first, then `copy running-config startup-config` only for an approved, verified change. Examples in this skill are patterns, not paste-ready production config: confirm platform, interface names, and current state on the actual device.

## Collect evidence read-only

Prefer targeted sections over full dumps — configs contain secrets, customer names, and topology that don't belong in tickets or public tools.

```text
show version · show inventory · show logging
show running-config | section interface | line vty | router bgp
show ip interface brief · show interfaces status
show vlan brief · show mac address-table · show spanning-tree
show ip route · show ip protocols · show ip access-lists
show route-map · show ip prefix-list
show processes cpu sorted · show memory statistics
```

Sanitise anything you share: credentials, SNMP communities, keys, public IPs, customer identifiers.

## Wildcard masks: the classic footgun

ACLs and many routing statements take **wildcard** masks (inverted subnet masks):

```text
255.255.255.255 → 0.0.0.0      255.255.255.252 → 0.0.0.3
255.255.255.0   → 0.0.0.255    255.255.0.0     → 0.0.255.255
```

A subnet mask pasted where a wildcard belongs matches far more traffic than intended. Recompute every mask in a reviewed config by hand; don't eyeball it.

```text
ip access-list extended WEB-IN
 10 permit tcp 192.0.2.0 0.0.0.255 any eq 443
 999 deny ip any any log
```

Every ACL ends in an implicit deny. An explicit logged deny helps observe misses — after confirming logging volume is safe for the device and the collector.

## ACL placement review

Before applying, answer in writing:

- Direction: `in` or `out`, on which interface, filtering whose traffic?
- Is management access (jump host / management subnet) explicitly permitted *before* any deny that could catch it?
- Are routing protocols, DNS, NTP, monitoring, and required application flows permitted?
- Can hit counters be observed from a planned test source?
- Rollback command ready, and console/out-of-band access confirmed working?

Never troubleshoot by removing ACLs, route policies, or authentication. Read counters, logs, and route state first.

## Interface hygiene

```text
interface GigabitEthernet0/1
 description UPLINK-TO-CORE
 switchport mode trunk
 switchport trunk allowed vlan 10,20,30
 switchport trunk native vlan 999
 no shutdown
```

Explicit mode, explicit allowed VLANs, documented native VLAN, meaningful description. On routed interfaces, verify mask, peer addressing, and routing-process participation — link-up is not forwarding-correct. Shut down unused ports and park them in a dead VLAN per local policy.

## Change-window sequence

1. Capture before-state matched to the change (interface section, counters, neighbours, routes, ACL hits).
2. Diff candidate config against current; review masks, direction, and management permits.
3. Confirm rollback and out-of-band access.
4. Apply the smallest change; watch logging for state changes.
5. Re-run the same checks; compare against before-state. For ACLs, verify hit counters from the planned test source rather than generic ping. For routing, verify neighbour state and the specific prefixes.
6. Save to startup only after verification passes; record what changed, evidence, and rollback in the change ticket.

## Verification gate

- [ ] Before/after evidence pairs exist for everything touched
- [ ] Wildcard masks recomputed; ACL direction and management permit checked
- [ ] No protection disabled as a diagnostic shortcut
- [ ] Running vs startup state intentional and recorded

## Pitfalls

Generated config applied without a device-specific diff; saving before validating; subnet mask in wildcard position; ACL on the wrong direction; full unsanitised configs pasted into external tools; assuming interface naming from another platform.
