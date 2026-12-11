---
name: homelab-network-readiness
description: Assess readiness before changing a home network — VLAN segmentation, local DNS filtering, or VPN remote access — with inventory, trust-zone planning, lockout prevention, and a staged rollback plan. Use before touching router, firewall, DHCP, or DNS settings.
---

# Homelab Network Readiness

Home network changes fail in one characteristic way: the operator locks
themselves out of the equipment they were configuring, at night, with the
household offline. Readiness work exists to make that impossible. This
skill is deliberately read-only: it produces an inventory, a plan, and a
rollback path. Execution belongs to the setup skills, after approval.

## Safety rules that override enthusiasm

- **No change without a way back.** Before any step, name how it is undone
  (config backup, exported settings, known-good values) and confirm you
  can still reach the gateway admin if the step goes wrong.
- **Keep a management path.** Know which port/SSID your admin machine uses
  and ensure it stays on a network that can reach gateway, switch, and AP
  management throughout. Same-room or wired console access beats hope.
- **Never expose management to the internet** — gateway, NAS, hypervisor,
  DNS, and switch admin UIs stay LAN-only; remote access goes through VPN.
- **One variable at a time.** New VLAN, new DNS, and new VPN in one
  evening means three suspects when something breaks.
- **Test on one client** before rolling a change to a whole DHCP scope.

## Inventory first

Record, from the actual equipment (not memory): gateway model/firmware
and whether it supports inter-VLAN routing + firewall rules; switch model
and VLAN/tagging support per port; AP models and SSID-to-VLAN mapping;
current subnets, DHCP scopes and reservations; current DNS path; ISP
connection type, public IP vs CGNAT (decides whether inbound VPN can work
at all); and every device that must keep working (work laptops, medical
or security devices, anything with a hard-coded IP).

Flag capability gaps plainly: a gateway without inter-VLAN firewalling
can create VLANs that still talk freely — segmentation in name only.

## Plan trust zones by purpose

Typical zones: **trusted** (personal devices), **servers** (NAS, DNS,
home automation hubs), **IoT** (bulbs, cameras, TVs — assume hostile),
**guest** (internet only), **management** (equipment UIs, reachable only
from trusted). For each zone write: subnet, who joins it, what it may
reach (default: nothing local), and the named exceptions (IoT → DNS
server port 53; trusted → printer; VPN clients → servers only). Default-
deny between zones with explicit exceptions is the whole point; an
allow-all "temporary" rule will be forgotten.

Check the physical layer matches the plan: trunk ports (tagged, multiple
VLANs) to APs and between switches, access ports (untagged, one VLAN) to
end devices, and a native/untagged VLAN that is *not* the management VLAN.

## DNS change readiness

- Resolver (Pi-hole/AdGuard/Unbound) gets a reserved/static address first.
- It resolves public names and local names (`home.arpa`) in testing.
- A fallback path exists during transition: keep the gateway able to
  resume DNS duty, and know the exact DHCP option to revert.
- One test client or one VLAN first; watch for breakage in captive
  portals, work VPNs, firmware updates, and streaming apps that hard-code
  resolvers.
- Decide which zones may bypass filtering and write down why.

## Remote-access readiness

- Endpoint is patched and maintained; only the VPN port is forwarded, to
  the VPN service alone.
- CGNAT/public-IP and dynamic-DNS situation understood before promising
  inbound access; if behind CGNAT, plan a relay-based alternative.
- Per-device peer keys, revocable individually; VPN clients land in a
  restricted zone with only the routes they need — VPN ≠ trusted LAN.
- Connection logging exists so "who connected when" is answerable.

## Staged change sequence (template)

1. Snapshot current config (export + screenshots of key pages); note
   current IP/DHCP/DNS values.
2. Reserve infrastructure addresses.
3. Create the new zone/VLAN empty; verify admin access unchanged.
4. Move one test client; validate DHCP, DNS, routing, internet, and that
   blocked paths are actually blocked.
5. Add narrow firewall exceptions; retest both allowed and denied flows.
6. Migrate one low-risk device group; soak; then the rest.
7. Add VPN last, with the narrowest routes that satisfy the need.
8. Document final state, exceptions, and rollback steps in the platform's
   own UI vocabulary.

Warn the household before steps that drop connectivity, and schedule them
when an outage is tolerable — not during someone's work call.

## Verification gate (readiness sign-off)

- [ ] Inventory complete; capability gaps named
- [ ] Zone plan with default-deny and named exceptions written down
- [ ] Admin/management path preserved at every stage; console fallback known
- [ ] Config backup taken and rollback steps documented before changes
- [ ] DNS fallback and one-client test planned
- [ ] CGNAT/VPN feasibility confirmed; no management UI internet-exposed

## Pitfalls

- Segmenting before knowing which switch ports and SSIDs carry what.
- Pointing every DHCP scope at a new resolver before testing fallback.
- Copying commands from another vendor/firmware without checking syntax.
- Treating "VLANs created" as "network segmented" without firewall rules.
- Doing the change remotely, through the very connection being reconfigured.
