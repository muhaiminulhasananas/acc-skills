---
name: homelab-vlan-segmentation
description: Segment a home network into trusted, IoT, guest, server, and management VLANs — switch trunk/access ports, SSID mapping, and default-deny inter-VLAN firewall rules on UniFi, pfSense/OPNsense, MikroTik, or similar. Use when isolating IoT/guest traffic from trusted devices.
---

# VLAN Segmentation at Home

VLANs split one physical network into separate broadcast domains; firewall
rules decide what may cross between them. Both halves are required —
VLANs without firewall rules are just labeled subnets that still talk
freely, and rules without a clear zone design become spaghetti.

## Design before configuring

Start with four or five zones; more can come later.

| Zone | Example subnet | Who | May reach |
|---|---|---|---|
| Trusted | 10.10.10.0/24 | laptops, phones | everything local, internet |
| Servers | 10.10.30.0/24 | NAS, DNS, hubs | internet (updates); replies to allowed flows |
| IoT | 10.10.20.0/24 | bulbs, cameras, TVs | internet + DNS only |
| Guest | 10.10.40.0/24 | visitors | internet only |
| Management | 10.10.99.0/24 | switch/AP/gateway UIs | nothing initiates; trusted may administer |

Write the allowed-flow list explicitly, including the unglamorous ones:
every zone → DNS server (port 53, and only to that server); trusted →
printer/IoT control ports where needed; IoT hubs that must initiate to
devices (place the hub deliberately, or allow the narrow ports). mDNS/
AirPrint/Chromecast discovery does not cross VLANs by itself — plan an
mDNS reflector if casting/printing across zones matters, and accept its
security trade-off consciously.

Prerequisites check (see `homelab-network-readiness`): gateway does
inter-VLAN routing *and* firewalling, switches support 802.1Q tagging,
APs map SSIDs to VLANs. Back up gateway/switch/AP configs, know which
port your admin machine is on, keep it on trusted/management throughout,
and warn the household — expect brief drops per SSID/port change.

## Port and SSID mechanics

- **Trunk ports** carry multiple VLANs tagged: gateway↔switch,
  switch↔switch, switch↔AP.
- **Access ports** carry one VLAN untagged: end devices. Set the port's
  untagged/native VLAN to the device's zone.
- **Native VLAN hygiene:** untagged traffic on trunks should land in a
  dedicated, unused VLAN (e.g. 999) — never management. Untagged frames
  arriving in management is both a misconfiguration magnet and a hopping
  risk.
- **SSIDs:** one per zone that needs Wi-Fi (trusted, IoT, guest), each
  mapped to its VLAN, each with a *different* strong password. Same
  password everywhere invites devices onto the wrong segment.
- **DHCP per VLAN** on the gateway: pool, gateway address, DNS pointing
  at your resolver, reservations for infrastructure.

## Firewall rules: default-deny, named exceptions

Order matters (first match wins on most platforms). On each restricted
zone's interface, the pattern is:

1. Allow DNS to the resolver's IP only (before any block rules).
2. Allow specific named exceptions (e.g. IoT → hub port).
3. Block traffic to all private/RFC1918 ranges (other zones).
4. Allow internet (non-private destinations).

On trusted, allow initiation to other zones as needed; stateful
firewalls handle replies automatically, so IoT does not need rules to
answer trusted. Management UIs accept connections only from trusted (or a
single admin host). Log denied inter-zone traffic during the first week —
the logs reveal the flows you forgot (NTP, update servers, a hub phoning
a camera).

Platform notes, briefly: UniFi — create networks, map SSIDs, use traffic/
firewall rules between networks; pfSense/OPNsense — create VLAN
interfaces on the parent NIC, assign, enable DHCP per interface, rules
per interface tab; MikroTik — bridge with VLAN filtering, tagged/untagged
port membership, VLAN interfaces for gateway IPs, then firewall filter
rules. Syntax differs per vendor/firmware; verify against your version's
docs rather than pasting another platform's commands.

Where services live matters: Pi-hole in Servers with port-53 allowed
from all zones (not in IoT, where trusted cannot reach it without holes);
NAS in Servers, reachable from trusted, invisible to IoT/guest; cameras
in IoT with no route to trusted, viewed via the NVR/hub you explicitly
allow.

## Migration sequence

1. Create VLANs, subnets, DHCP, SSIDs — empty. Confirm admin access intact.
2. Firewall rules in place *before* moving devices.
3. Move one test device per zone; verify address, DNS, internet, and
   that blocked paths fail (from IoT, ping a trusted host — must fail;
   from guest, try the NAS — must fail).
4. Migrate IoT and guest first (lowest risk), then servers, keeping
   trusted stable as your control plane.
5. Soak for a few days watching deny logs; add narrow exceptions as
   justified. Document the final table: VLAN ID, name, subnet, SSID,
   port assignments, exceptions.

Rollback: configs backed up at step 0; worst case, restore gateway/
switch config and reconnect devices to the original SSID/ports. Keep the
old flat SSID available until migration is proven, then retire it.

## Verification gate

- [ ] From IoT and guest, trusted/server/management addresses unreachable
      (tested, not assumed); internet and DNS work
- [ ] Trusted reaches required services; management UIs trusted-only
- [ ] Native VLAN on trunks is an unused VLAN; SSID passwords differ
- [ ] DHCP correct per zone; infrastructure on reservations
- [ ] Deny logs reviewed; every allow rule has a named purpose
- [ ] Design table and rollback documented

## Pitfalls

- Creating VLANs, skipping firewall rules, declaring victory.
- Allow-all "temporary" rules during debugging that never get removed.
- Locking yourself out by moving your admin port/SSID mid-change.
- Forgetting discovery protocols (mDNS) and blaming devices.
- Putting the DNS resolver where half the zones cannot reach it.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
