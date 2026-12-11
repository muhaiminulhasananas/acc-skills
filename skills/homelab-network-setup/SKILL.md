---
name: homelab-network-setup
description: Plan or fix a home/homelab network — gateway, switch and access-point roles, IP addressing, DHCP reservations, DNS, cabling, and Wi-Fi placement. Use for new setups, ISP-router upgrades, double-NAT or unstable Wi-Fi problems, or preparing for VLANs, Pi-hole, NAS, or VPN.
---

# Homelab Network Setup

A good home network is boring: one device routes, addresses are
predictable, Wi-Fi reaches where people sit, and future projects (VLANs,
local DNS, VPN) slot in without renumbering everything. Plan addressing
and roles before buying hardware.

## Assign roles, one device each

- **Gateway/router:** routing, firewall, DHCP, DNS handout. Exactly one.
  If the ISP box must stay, put it in bridge/passthrough mode when
  possible; otherwise accept double NAT knowingly and document it —
  double NAT breaks inbound VPN/port forwarding and complicates gaming
  and hosting.
- **Switch:** wired distribution; managed if VLANs are ever planned,
  PoE if access points/cameras will hang off it.
- **Access points:** Wi-Fi only. Consumer routers reused as APs must have
  DHCP disabled and be wired LAN-to-LAN (or true AP mode) — a second DHCP
  server on the network causes intermittent, maddening failures.

Before changing anything on a live network: export/screenshot current
settings, note the admin path, and warn the household. Keep a rollback:
the old router, unmodified, can be swapped back in minutes.

## IP plan that leaves room to grow

Use private ranges that will not collide with VPN peers or common
defaults. Avoid `192.168.1.0/24` if remote access is planned — every
hotel and café uses it, and overlapping subnets break VPN routing.
Something like `10.10.0.0/24` (trusted) with room for `10.10.20.0/24`
(IoT), `10.10.30.0/24` (servers), `10.10.40.0/24` (guest) keeps future
VLANs a configuration change, not a renumbering project.

Within each subnet, reserve structure:

| Range | Use |
|---|---|
| `.1` | gateway |
| `.2`–`.49` | infrastructure: switch, APs, DNS, NAS, servers (reservations) |
| `.50`–`.199` | DHCP pool for clients |
| `.200`–`.254` | spare / future static assignments |

Anything you SSH into, bookmark, monitor, or port-forward gets a DHCP
reservation (preferred — one place to manage) or a static address inside
the reserved range. Dynamic addresses for NAS/DNS/home-automation hubs
guarantee future "it just stopped working" mysteries.

## DHCP and DNS

One DHCP server, handing out: correct gateway, DNS server(s), and local
domain (`home.arpa` is the reserved choice for home networks). Start with
the gateway as DNS; introduce a local resolver (Pi-hole etc.) later as a
deliberate step with a fallback (see `homelab-pihole-dns`). Local names
for infrastructure (`nas.home.arpa`) beat memorized IPs — set them in the
gateway/resolver, not in per-device hosts files.

## Cabling and Wi-Fi

- Wired backhaul for APs beats mesh whenever Ethernet can be run; mesh is
  the fallback for rentals and impossible walls.
- Place APs centrally and high, away from metal enclosures and the
  microwave; two modest APs usually beat one powerful router in a corner.
  More transmit power is not more coverage — clients must talk back.
- Label both ends of every cable and keep a simple port map. Future-you
  debugging at midnight will be grateful.
- Put gateway, switch, DNS host, and NAS on a small UPS if outages are
  common; network gear sips power and a UPS rides out most blips.
- Cat6 is plenty for home runs; spend effort on pathways and termination
  quality instead of exotic cable.

## Common fixes

- **Intermittent "connected, no internet":** suspect a rogue second DHCP
  server or DNS pointing at a dead resolver before suspecting the ISP.
- **Devices cannot see each other:** AP client isolation, guest SSID, or
  a router-as-AP doing NAT — check role assignment.
- **Slow Wi-Fi in one room:** measure with a wired test first to separate
  ISP speed from Wi-Fi; then channel congestion (use 5/6 GHz, narrower
  channels in dense areas) and AP placement.
- **Port forwarding does nothing:** double NAT or CGNAT — check whether
  the gateway's WAN address is a public IP.

## Example: beginner upgrade path

1. Keep ISP gateway; add a managed PoE switch and one wired AP; disable
   ISP Wi-Fi (or keep as fallback during transition).
2. Set reservations for NAS, Pi, and servers; adopt `home.arpa` names.
3. Verify no duplicate DHCP; test coverage room by room.
4. Later, in order: local DNS, then VLAN segmentation, then VPN — each
   with the readiness checks in `homelab-network-readiness`.

## Verification gate

- [ ] Exactly one router/NAT and one DHCP server on the network
- [ ] IP plan documented; infrastructure on reservations; VPN-safe ranges
- [ ] Local names resolve; DNS path known with a fallback
- [ ] Wired speed test confirms ISP throughput; Wi-Fi tested where used
- [ ] Config backed up; rollback (old gear/settings) available
- [ ] No admin interfaces exposed to the internet

## Pitfalls

- Buying mesh nodes to fix a placement/cabling problem.
- Static IPs scattered inside the DHCP pool, colliding with clients.
- Renumbering the whole LAN for a cosmetic reason, breaking every
  reservation, bookmark, and firewall rule.
- Changing gateway, DNS, and Wi-Fi in one session with no backup and
  the household mid-workday.
