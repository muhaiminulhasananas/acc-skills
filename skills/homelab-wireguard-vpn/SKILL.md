---
name: homelab-wireguard-vpn
description: Set up WireGuard remote access to a home network — per-device keys, server and peer configuration, split vs full tunnel routing, DDNS, firewall scoping, and troubleshooting handshakes. Use when adding VPN access from phone/laptop to home services.
---

# WireGuard Remote Access

WireGuard gives each device its own keypair and a tunnel interface with
explicit routing: `AllowedIPs` decides what enters the tunnel, which is
both its routing table and its access control. The design work is
deciding how much of your network each peer may reach — default to the
least that satisfies the need.

## Before you start

- **Reachability:** inbound WireGuard needs a public IP (or a relay).
  Check whether the gateway WAN address is public or behind ISP CGNAT;
  behind CGNAT, port forwarding cannot work and you need a different
  architecture (e.g. a small VPS relay or a mesh VPN service).
- **Address plan:** pick a tunnel subnet that collides with nothing —
  not the LAN, not common hotel/café ranges. E.g. `10.8.0.0/24`, server
  `.1`, one address per peer.
- **Rollback:** note current firewall/port-forward state; the change is
  additive (one UDP port forward to the WireGuard host) and removable.
- Warn the household only if gateway restarts are involved; usually none are.

## Keys and peer discipline

Generate a unique keypair per device — phone, laptop, tablet each get
their own. Private keys never leave their device, never enter git, chat,
or screenshots; config files holding them get `0600` permissions. Sharing
one keypair across devices breaks revocation (lose a phone, rekey
everything) and confuses routing. Revoking a peer = deleting its
`[Peer]` block and reloading; rehearse that before you need it.

## Server shape (Linux example)

```ini
# /etc/wireguard/wg0.conf  (chmod 600)
[Interface]
Address = 10.8.0.1/24
ListenPort = 51820
PrivateKey = <server private key>
# Scoped forwarding: only tunnel traffic, only where intended.
PostUp = iptables -A FORWARD -i wg0 -o eth0 -j ACCEPT; iptables -A FORWARD -i eth0 -o wg0 -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT; iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE
PostDown = iptables -D FORWARD -i wg0 -o eth0 -j ACCEPT; iptables -D FORWARD -i eth0 -o wg0 -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT; iptables -t nat -D POSTROUTING -o eth0 -j MASQUERADE

[Peer]  # phone
PublicKey = <phone public key>
AllowedIPs = 10.8.0.2/32
```

Adapt interface names (`ip route show default`), enable IP forwarding
(`net.ipv4.ip_forward=1`, persisted), start with `wg-quick up wg0` and
enable on boot. On pfSense/OPNsense/router firmware, the same concepts
appear as tunnel + peer entries plus firewall rules on the WireGuard
interface — allow VPN clients to the specific LAN hosts/ports they need,
not the whole LAN by reflex. Forward UDP 51820 (or your chosen port)
from the gateway to the WireGuard host only; nothing else gets forwarded.

Prefer routed access with firewall rules over NAT where the platform
allows; where NAT is used, understand that LAN devices see the server's
address, which affects logging and per-device rules.

## Client config and tunnel scope

```ini
[Interface]
PrivateKey = <device private key>
Address = 10.8.0.2/24
DNS = 10.10.30.5          # home resolver: filtering + local names

[Peer]
PublicKey = <server public key>
Endpoint = vpn.example.com:51820
AllowedIPs = 10.10.30.0/24, 10.8.0.0/24   # split tunnel: home only
PersistentKeepalive = 25                  # mobile/NAT traversal
```

- **Split tunnel** (`AllowedIPs` = home subnets): only home traffic uses
  the tunnel; everything else goes direct. Right default for phones —
  fast, battery-friendly, still reaches NAS/services and home DNS for
  those routes. Note DNS behavior: with a home DNS set, lookups may
  travel the tunnel even in split mode depending on client/OS.
- **Full tunnel** (`0.0.0.0/0, ::/0`): all traffic exits via home. Right
  on untrusted Wi-Fi or when you want home filtering everywhere; cost is
  your home upload speed for everything.
- Include every home subnet the peer should reach — the classic bug is
  `AllowedIPs = 192.168.1.0/24` while the NAS lives on another VLAN.
- `PersistentKeepalive = 25` on mobile/NAT'd clients; not needed on the
  server side for peers with stable endpoints.

Dynamic home IP: use DDNS (router feature or a provider client) with
credentials in a secrets file (`chmod 600`, never committed), and point
`Endpoint` at the hostname.

## Troubleshooting

`wg show` is the first stop: no recent handshake means packets are not
arriving or keys mismatch — check UDP forward, endpoint hostname/IP,
server public key in the client, and that the server is listening.
Handshake but no traffic: IP forwarding off, firewall forwarding rules
missing, or `AllowedIPs` not covering the target subnet. Works on LAN
Wi-Fi but not remotely: you tested the wrong path — always test from
cellular/another network. Intermittent drops on mobile: keepalive
missing or aggressive battery optimization killing the client.

## Verification gate

- [ ] Unique keypair per device; private keys `0600`, nowhere in git/chat
- [ ] Only the WireGuard UDP port forwarded, to the VPN host alone
- [ ] Peer `AllowedIPs` scoped to needed subnets; firewall limits LAN reach
- [ ] Tested from an external network: handshake fresh, services reachable,
      non-allowed hosts unreachable
- [ ] DDNS (if needed) updates correctly; revocation procedure known
- [ ] Server starts on boot; config backed up securely

## Pitfalls

- Full tunnel on mobile by default, then blaming WireGuard for slow everything.
- Blanket `FORWARD ACCEPT` instead of rules scoped to the tunnel interface.
- One shared keypair for all devices; lost phone = full rekey.
- Testing only from home Wi-Fi and discovering CGNAT at the airport.
- Exposing extra services "while I'm at it" — the VPN is the door; keep
  every other port closed.

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
