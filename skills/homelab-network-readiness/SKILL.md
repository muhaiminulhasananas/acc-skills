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


## Inventory questions (ask verbatim, record answers)

| Area | Questions |
|---|---|
| Internet edge | Modem/ONT model? ISP router bridged or still routing (double NAT)? |
| Gateway | What routes, firewalls, serves DHCP, terminates VPNs? |
| Switching | Which ports are uplinks, access, trunks, unmanaged? |
| Wi-Fi | Which SSIDs map to which networks? APs wired or mesh? |
| Addressing | Subnets today? Ranges that would conflict with VPN sites? |
| DNS/DHCP | Which service hands out leases and resolver addresses now? |
| Management | How does the operator reach gateway/switch/AP after each change? |
| Recovery | What can be reverted locally if DNS/DHCP/VLAN/VPN breaks? |

No copy-paste router/firewall/VPN configuration until platform, current
topology, rollback path, console access, and maintenance window are all
known; no firewall/NAT/VLAN/DHCP/VPN commands without a confirmed platform
and rollback procedure. Out-of-band or same-room console access is required
before touching management VLANs, trunk ports, firewall default policies, or
DHCP/DNS settings. Keep a working path back to the internet before pointing
the whole network at a new resolver or VPN route, and treat IoT, guest,
camera, and lab-server networks as distinct trust zones until the operator
explicitly merges them.

## Zone defaults and capability checks

| Zone | Contents | Default policy |
|---|---|---|
| Trusted | laptops, phones, admin workstations | shared services; management only when needed |
| Servers | NAS, home automation, lab hosts, DNS resolver | narrow inbound flows from trusted clients |
| IoT | TVs, plugs, cameras, speakers | internet + explicit exceptions only |
| Guest | visitor devices | internet-only, no LAN reachability |
| Management | gateway, switches, APs, controllers | trusted admin devices only |
| VPN | remote clients | same as or narrower than trusted |

Before recommending VLAN IDs/subnets confirm: gateway does inter-VLAN
routing *and* firewalling; switch supports the needed tagged/untagged port
behaviour; APs map SSIDs to VLANs; the operator knows which port they are
connected through during the change; management stays reachable after trunk
and SSID changes. Moving the admin workstation off the only reachable
management network is the classic self-lockout.

## DNS and VPN evidence

Resolver introduction order: reserved address → resolves public DNS and
local `home.arpa` names → gateway/second resolver kept as temporary
fallback → one client or one VLAN tested → bypass exceptions documented with
reasons → blocking checked against captive portals, work VPNs, firmware
updates, medical/security devices. Validation evidence to collect: expected
DHCP lease; expected resolver handed out; public lookup succeeds; local
`home.arpa` lookup succeeds; blocked test domain blocked only where
intended; gateway/DNS admin unreachable from guest and IoT.

VPN modes: split tunnel to one subnet (remote admin for NAS/lab; keep routes
narrow), split tunnel to trusted services (selected apps by IP/DNS; needs
precise firewall rules), full tunnel (untrusted networks/travel; more
bandwidth and DNS responsibility), overlay VPN (identity controls; still
needs ACL review). Before any port forwarding confirm: endpoint patched and
maintained; forwarded port reaches only the VPN service, never an admin UI;
dynamic DNS, public-IP behaviour, and ISP CGNAT status understood; peer
keys revocable without rebuilding the network; logs/status show who
connected and when. Options include WireGuard, Tailscale, ZeroTier, OpenVPN,
and router-native VPN; resolvers include Pi-hole, AdGuard Home, Unbound.
Anti-patterns: temporary allow-all rules forgotten in place; VPN treated as
full trusted-LAN access; NAS/DNS/router/hypervisor management published to
the internet. Neighbours: `homelab-network-setup`,
`network-config-validation`, `network-interface-health`.
