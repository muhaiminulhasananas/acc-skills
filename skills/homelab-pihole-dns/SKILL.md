---
name: homelab-pihole-dns
description: Run Pi-hole as home DNS filtering — safe installation, static addressing, blocklist management, local DNS records, optional encrypted upstream, DHCP integration, and troubleshooting broken resolution. Use when the task explicitly involves Pi-hole.
---

# Pi-hole DNS Filtering

Pi-hole answers DNS for the whole network and refuses to resolve known
ad/tracker domains. Because every device depends on it, the engineering
is mostly about failure modes: when Pi-hole stops, does the household
lose the internet, and how fast can you revert?

## Before installing

- **Static address first.** Give the host a DHCP reservation or static IP
  and confirm it survives reboot. A DNS server whose address changes
  takes the network down with it.
- **Wired, always-on host.** Ethernet beats Wi-Fi for infrastructure; a
  small UPS helps if outages are common.
- **Know your rollback.** Write down the current router DHCP/DNS settings
  before changing them. Rollback is: point DHCP DNS back at the gateway,
  renew client leases. Practice saying it before you need it at 11 pm.
- Warn the household: brief DNS hiccups during cutover are normal.

## Installation

Docker or bare metal both work; follow Pi-hole's current documentation
for your OS/version, inspect any installer before running it, and prefer
signed packages over piping scripts into a shell. A minimal Compose
service needs: the DNS port (53/udp+tcp) and web UI published, a
persistent volume for configuration, `NET_ADMIN` only if Pi-hole will
also serve DHCP, and a restart policy. Set a strong admin password and
keep the admin UI LAN-only — never port-forward it.

Choose upstream resolvers deliberately: a privacy-respecting public
resolver, your ISP's, or a local recursive resolver (Unbound) if you want
no third-party upstream at all. Encrypted upstream (DNS-over-HTTPS/TLS
via a local proxy such as cloudflared, or Unbound with TLS) protects
queries from the ISP path; if you install a proxy binary, pin the version
and verify its checksum/signature from the vendor's release notes.

## Rollout without tears

1. Point **one test device** at Pi-hole manually. Browse, stream, join a
   work VPN, update apps — look for breakage.
2. Then change the router's DHCP to hand out Pi-hole as DNS. Clients pick
   it up as leases renew; force renewal on key devices to verify.
3. Only consider Pi-hole-as-DHCP-server if the router cannot set custom
   DNS. If you do: disable router DHCP *first*, then enable Pi-hole's —
   two DHCP servers handing out conflicting leases is a classic outage.
4. Decide on redundancy honestly: a second Pi-hole is the clean answer.
   Listing a public resolver as "secondary DNS" defeats filtering
   unpredictably, because clients use both. If uptime matters more than
   strict filtering, that trade-off should be explicit, not accidental.

## Blocklists and local records

Start with the default list; add curated lists one at a time, checking
the query log for false positives after each. More lists is not better —
aggressive lists break shopping checkouts, app logins, and firmware
updates, and the household will blame "the internet". When something
breaks: check the query log for the device, whitelist the specific domain
(or use per-client groups to exempt a work laptop), and note why.

Local DNS records make infrastructure pleasant: `nas.home.arpa`,
`pi.home.arpa`, service names via CNAMEs. Keep the local domain
consistent with the router's, and remember Pi-hole only answers for
clients actually using it.

Update gravity (blocklists) on a schedule — weekly is typical — and keep
Pi-hole itself updated; check release notes for breaking changes before
major upgrades, and back up the config (Teleporter export) first.

## Troubleshooting

- **Nothing resolves:** is the host up and reachable at its reserved IP?
  Is something else already bound to port 53? Check `pihole status` and
  the FTL log; test from a client with `nslookup example.com <pi-ip>`.
- **One site/app broken:** query log filtered by client and time; look
  for blocked domains the app needs; whitelist narrowly.
- **Filtering seems bypassed:** the device may use hard-coded DNS or
  DNS-over-HTTPS in the browser/app; check whether it queries Pi-hole at
  all. Some devices require firewall redirection of outbound port 53 —
  a deliberate, documented choice, not a default.
- **Slow resolution:** upstream latency or an overloaded host; test
  upstream directly and check host load/temperature (SD-card wear on
  Raspberry Pi hosts is a real failure mode — logs accelerate it).
- **After a power cut, DNS is down:** host did not auto-start, address
  changed, or SD card corrupted. Fix the cause; keep the router-DNS
  rollback documented where someone else can find it.

## Verification gate

- [ ] Pi-hole host on a reserved/static address, wired, auto-starts on boot
- [ ] Test device validated before network-wide DHCP change
- [ ] Rollback to gateway DNS documented and understood
- [ ] Admin UI LAN-only with a strong password; config backed up
- [ ] Blocklists curated; false-positive process (query log → whitelist) known
- [ ] Gravity updates scheduled; local records resolve from clients

## Pitfalls

- Installing first, assigning a static IP later — in that order, once.
- Enabling Pi-hole DHCP while router DHCP still runs.
- Adding every blocklist found on a forum, then whitelisting for weeks.
- Single Pi-hole, no fallback plan, household fully dependent.
- Exposing the admin interface or DNS resolver to the internet (an open
  resolver will be abused for amplification attacks).

## Deep reference

See `references/deep-reference.md` for worked examples, decision tables, edge cases, and verification procedures that expand this skill.
