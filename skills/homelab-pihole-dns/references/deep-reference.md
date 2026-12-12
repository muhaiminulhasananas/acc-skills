# Pi-hole DNS — Deep Reference

Installation detail (Docker and bare metal), network cutover methods,
blocklists, encrypted upstream, local records, and troubleshooting
commands behind the main skill. Pi-hole is network-wide DNS filtering
on a Raspberry Pi or any Linux host: every device gets ad/malware
domain blocking with no browser extension. Flow: device asks Pi-hole;
blocked domains return a null response (0.0.0.0) so the ad never
loads; allowed domains forward to the upstream resolver.

## 1. When to use

Installing Pi-hole; configuring it as the network DNS server; adding
or managing blocklists; DNS-over-HTTPS upstream; local DNS records
(`nas.home.lan` style); troubleshooting devices that lose internet
after installation; running Pi-hole alongside or instead of DHCP.
Because every device depends on it, failure-mode engineering dominates:
static addressing, rollback, redundancy.

## 2. Docker installation (recommended)

Docker makes updates and backups straightforward. Compose shape:

```yaml
services:
  pihole:
    image: pihole/pihole:<pinned-release-tag>
    container_name: pihole
    ports:
      - "53:53/tcp"
      - "53:53/udp"
      - "80:80/tcp"            # web admin
    environment:
      TZ: "America/New_York"
      WEBPASSWORD: "${PIHOLE_WEBPASSWORD}"   # from .env, not inline
      PIHOLE_DNS_: "1.1.1.1;1.0.0.1"
      DNSMASQ_LISTENING: "all"
    volumes:
      - "./etc-pihole:/etc/pihole"
      - "./etc-dnsmasq.d:/etc/dnsmasq.d"
    restart: unless-stopped
    cap_add:
      - NET_ADMIN              # only if Pi-hole will serve DHCP
```

Replace `<pinned-release-tag>` with a current release tag; avoid
`latest` for long-lived DNS infrastructure so upgrades are deliberate
and reviewable. Put `PIHOLE_WEBPASSWORD` in a `.env` beside the compose
file, `chmod 600`, out of git — never the password directly in compose.
Admin UI at `http://<pi-ip>/admin`, LAN-only, never port-forwarded;
never expose the resolver itself to the internet (open resolvers get
abused for amplification attacks). Variable names change between
Pi-hole major versions — check current docs for your tag.

## 3. Bare-metal installation

Static IP first — a DNS server whose address changes takes the network
down. On Raspberry Pi OS, `/etc/dhcpcd.conf` gains e.g. `interface
eth0`, `static ip_address=192.168.3.2/24`, `static
routers=192.168.3.1`, `static domain_name_servers=192.168.3.1` (or use
a DHCP reservation on the router — equally valid, easier to manage).
Download and inspect the installer before running it; prefer the
package/installer path documented for your OS/version over piping a
script into a shell:

```bash
curl -sSL https://install.pi-hole.net -o pi-hole-install.sh
less pi-hole-install.sh        # review before proceeding
bash pi-hole-install.sh
```

Interactive choices: network interface (eth0 wired, recommended);
upstream DNS (Cloudflare or default, changeable later); confirm static
IP; install web admin (recommended); note the admin password shown at
the end. Wired, always-on host; small UPS if outages are common; SD
cards wear under logging — a real failure mode on Pi hosts.

## 4. Pointing the network at Pi-hole (three methods)

**Method 1, router DHCP (recommended):** router DHCP settings → DNS
server = Pi-hole IP (e.g. 192.168.3.2). Secondary DNS: leave blank for
strict blocking, or use a second Pi-hole. A public fallback (1.1.1.1)
improves availability during rollout but bypasses blocking because
clients query both — if used, make that trade-off explicit and
temporary. Devices pick it up on lease renewal; force renewal by
reconnecting Wi-Fi or `sudo dhclient -r && sudo dhclient` on Linux.
Validate on one manually-configured test device first (browse, stream,
work VPN, app updates) before the network-wide change, and write down
the old settings — rollback is pointing DHCP DNS back at the gateway.

**Method 2, per-device DNS** for testing: Windows adapter IPv4
properties; macOS System Settings → Network → Details → DNS; Linux
`/etc/resolv.conf` or NetworkManager.

**Method 3, Pi-hole as DHCP server** (when the router cannot set
custom DNS): disable router DHCP first, then enable Pi-hole DHCP
(Settings → DHCP). Two DHCP servers hand out conflicting leases — a
classic outage. Advantage: hostname resolution works automatically as
devices register names.

## 5. Blocklist management

Admin → Adlists → add list, then Tools → Update Gravity to download
and compile. Commonly used lists: StevenBlack hosts (the default,
200k+ domains,
`https://raw.githubusercontent.com/StevenBlack/hosts/master/hosts`),
Blocklist Project malware (`https://blocklistproject.github.io/Lists/malware.txt`)
and tracking (`…/Lists/tracking.txt`). Add lists one at a time and
watch the Query Log for false positives; aggressive lists break
checkouts, logins, and firmware updates, and the household blames "the
internet". False positive: whitelist the specific domain (Admin →
Whitelist), or use per-client groups to exempt a work laptop, and note
why. Dashboard → Query Log shows the live query stream with
block/allow status per client — review it occasionally; it reveals
what devices actually do. Schedule weekly gravity updates (`pihole
-g`); stale lists miss new ad/malware domains. Back up config
(Teleporter export) before major upgrades and read release notes.

## 6. DNS-over-HTTPS upstream

DoH encrypts upstream queries so the ISP cannot see resolved names.
Classic setup: cloudflared as local DoH proxy. Prefer Cloudflare's
package repository for signed packages; if downloading a binary, pin
the release version and verify its checksum/signature from the
release notes before installing to `/usr/local/bin/cloudflared`.
Config `/etc/cloudflared/config.yml`: `proxy-dns: true`,
`proxy-dns-port: 5053`, upstreams `https://1.1.1.1/dns-query` and
`https://1.0.0.1/dns-query`. Install as a service (`sudo cloudflared
service install`, start + enable), then point Pi-hole at it: Settings
→ DNS → custom upstream `127.0.0.1#5053`, uncheck other upstreams.
Alternatives: DNS-over-TLS, or a local recursive resolver (Unbound)
for no third-party upstream at all. Choose upstream deliberately:
privacy-respecting public resolver, ISP resolver, or local recursion.

## 7. Local DNS records

Admin → Local DNS → DNS Records, e.g. `nas.home.lan → 192.168.30.10`,
`pi.home.lan → 192.168.30.2`, `grafana.home.lan → 192.168.30.3`,
`proxmox.home.lan → 192.168.30.4`; subdomains via CNAME records
(`portainer.home.lan → pi.home.lan`). Suffix note: `.home.lan` is
widely used and works, but the IETF-reserved local suffix is
`.home.arpa` (RFC 8375) — prefer it for standards compliance. Avoid
`.local`, which conflicts with mDNS/Bonjour. Keep the local domain
consistent with the router's; Pi-hole only answers clients actually
using it. Verify from a client: `ping nas.home.arpa`, open the service
by name.

## 8. Troubleshooting commands and anti-patterns

```bash
pihole -q example.com     # is it blocked, and by which list?
pihole -w example.com     # whitelist immediately
pihole status             # is pihole-FTL running?
dig @192.168.3.2 google.com   # test DNS directly against Pi-hole
pihole restartdns
pihole -t                 # live tail of queries (or Query Log by client)
pihole -g                 # gravity update: refresh blocklists
```

Nothing resolves: host up at its reserved IP? Something else bound to
port 53? FTL log? One site broken: query log by client/time, whitelist
narrowly. Filtering bypassed: device uses hard-coded DNS or in-app
DoH — check whether it queries Pi-hole at all; firewall redirection of
outbound port 53 is a deliberate, documented choice, not a default.
Slow: upstream latency or overloaded/overheating host; test upstream
directly. After a power cut: host did not auto-start, address changed,
or SD card corrupted — fix the cause, keep rollback documented where
someone else can find it.

Anti-patterns: single Pi-hole with no recovery path (documented router
fallback during setup; two Pi-holes for real redundancy; public
fallback only with eyes open); installing before static IP; enabling
Pi-hole DHCP while router DHCP runs; never updating gravity. Best
practices: static/reserved address first; second Pi-hole over public
secondary for strict blocking; DoH upstream; local records for all
services; periodic Query Log review. Related: homelab-network-setup,
homelab-vlan-segmentation, homelab-wireguard-vpn.
