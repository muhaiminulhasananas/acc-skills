---
name: network-bgp-diagnostics
description: Read-only BGP troubleshooting — neighbor state interpretation, transport versus policy separation, advertised/received/installed route comparison, prefix-list and route-map inspection, AS-path checks, and evidence capture before any reset or policy change. Use when a BGP session is down or flapping, routes are missing, or unexpected prefixes are being advertised.
---

# BGP diagnostics: evidence before resets

Clearing a BGP session destroys the very state you need to understand the
problem, and usually just re-creates it. Work read-only until you can name the
failing layer: transport, session negotiation, or route policy. Only then does
a change-window action make sense.

## Scope the session precisely

"BGP is down" is not a diagnosis. Pin down: neighbor address, local and
remote AS, address family, and VRF. Commands against the global IPv4 table
tell you nothing about a VPNv4 or IPv6 neighbor in a VRF, and many false
leads come from looking at the wrong table.

## Capture the baseline (read-only)

```text
show bgp summary
show bgp neighbors <peer>
show logging | include BGP
show running-config | section router bgp
```

Record state, uptime/last-reset reason, message counts, and prefix counts
with a timestamp. Last-reset reason and logs are perishable — grab them before
anyone "just bounces it".

## Read the state, then check that layer

| State | What it tells you | Check next |
|---|---|---|
| Established, prefixes > 0 | Session and exchange work | Policy/table selection if routes still missing |
| Established, 0 prefixes | Session fine, exchange empty | Inbound policy, max-prefix, peer actually advertising, AFI/SAFI match |
| Active | TCP not completing | Routing to peer, update source, ACL/firewall on 179, peer listening |
| Connect | TCP attempt in progress | Path reachability, return route |
| OpenSent / OpenConfirm | TCP works, negotiation stuck | ASN mismatch, MD5/auth, timers, capabilities, logs |
| Idle | Not even trying, or backing off | Neighbor shutdown/missing config, dampening/backoff, resource limits |

The common misread: **Active does not mean "the other side is down."** It
means *your* side cannot complete TCP — frequently a missing return route to
a loopback update-source, or an ACL that permits your SYN out but not the
reply in.

## Transport checks

```text
show ip route <peer>
ping <peer> source <update-source>
traceroute <peer> source <update-source>
```

Ping from the actual update-source, not the default interface — loopback-
sourced sessions fail in ways a default ping will happily hide. Check ACL /
control-plane policing hit counters and logs; do not disable filtering "to
test", that converts diagnosis into exposure.

## Policy checks: advertised ≠ received ≠ installed

```text
show bgp neighbors <peer> advertised-routes
show bgp neighbors <peer> routes
show ip prefix-list <name>
show route-map <name>
show bgp <prefix>
```

Compare the three sets deliberately. A prefix can be received but rejected by
inbound policy, accepted into the BGP table but lose best-path selection, or
win BGP but not install due to a better IGP route / RIB failure. Each gap has
a different owner and fix. Note that `received-routes` (pre-policy) often
requires soft-reconfiguration to have been enabled *before* the routes
arrived; enabling it mid-incident is a config change, and its absence proves
nothing about what was sent.

Also check the quiet killers: max-prefix limits (session drops when exceeded,
sometimes with a restart timer), route-map sequence ordering, prefix-list
`ge`/`le` bounds that exclude the exact prefix length being sent, and
AS-path filters with unanchored regex.

## AS-path inspection

Use token boundaries: `show bgp regexp _65001_` matches AS 65001 as a whole
AS; a bare `65001` also matches 165001 or unrelated digits. Anchor (`^65001$`
for directly originated) when that is the question. Verify against a specific
prefix with `show bgp <prefix>` rather than trusting aggregate counts.

## Automating the parse

If you script summary parsing, keep the raw output in the incident record.
Summary formats differ across platforms, address families, and whether the
neighbor is IPv6 — a regex tuned on one box will silently misread another.
Treat "parser found no neighbors" as a parser alarm first, a network fact
second.

## Change-window-only actions

None of these are diagnostics: clearing/resetting the session (prefer
route-refresh/soft options when a reset is truly approved), editing
route-maps or prefix-lists, changing auth/timers/update-source, enabling
received-route storage, or relaxing ACLs. Each needs authorization, a backup
of the current config section, a rollback, and before/after evidence.

## Verification gate

You are done diagnosing when you can state: the layer at fault, the evidence
for it, what would change your mind, and — if a fix is proposed — the exact
change, its blast radius, and how you will confirm routes flow afterward
(prefix counts, specific prefix in table, application reachability).

## Pitfalls

- Resetting first, reading logs never.
- Checking the global table for a VRF neighbor.
- Assuming Established means routes are installed.
- Blaming the peer for an Active state caused by your own return routing.
- "Fixing" a max-prefix drop by raising the limit without asking why the peer
  suddenly sends more.
