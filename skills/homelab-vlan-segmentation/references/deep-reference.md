# VLAN Segmentation — Deep Reference

Platform walkthroughs (UniFi, pfSense/OPNsense, MikroTik), a worked
household example, and port mechanics behind the main skill. All rules
shown add isolation; none remove existing protections. Apply changes
in a maintenance window and verify connectivity between segments after
each step before moving on.

## 1. When and why

First-time VLAN setup; isolating IoT (bulbs, cameras, TVs) from trusted
devices; guest Wi-Fi that cannot reach home devices; explaining VLANs;
trunk/access port and SSID-to-VLAN configuration; troubleshooting
inter-VLAN routing or firewall rules. The flat-network failure mode:
everything on 192.168.1.0/24, so a compromised smart TV can reach the
NAS and every PC. Segmented, the TV is blocked from trusted and server
subnets and guests get internet only. This is typically the most
impactful security upgrade available to a home network — provided
firewall rules accompany the VLANs (section 6).

## 2. Design template and worked household

```
VLAN  Name        Subnet           Gateway        Purpose
10    trusted     192.168.10.0/24  192.168.10.1   PCs, phones, laptops
20    iot         192.168.20.0/24  192.168.20.1   Smart-home devices
30    servers     192.168.30.0/24  192.168.30.1   NAS, Pi, self-hosted
40    guest       192.168.40.0/24  192.168.40.1   Visitor Wi-Fi
99    management  192.168.99.0/24  192.168.99.1   Switch/AP web UIs
```

Worked example — 3-bedroom house, UniFi Dream Machine + 8-port switch
+ 2 APs: Trusted holds MacBook/iPhones/iPad; IoT holds thermostat,
Hue, doorbell, smart TVs; Servers holds Synology NAS (192.168.30.10)
and Pi-hole (192.168.30.2); Guest is visitor Wi-Fi, internet only.
SSIDs: "Home" → VLAN 10 (strong password, trusted only), "IoT" → VLAN
20 (separate password), "Guest" → VLAN 40 (simple shareable password).
Switch ports: 1 trunk to router (tagged 10,20,30,40,99); 2 trunk to
APs (tagged 10,20,40 — AP tags per SSID); 3–4 access VLAN 30 (NAS,
Pi-hole, untagged); 5–8 access VLAN 10 (wired workstations). Firewall
intent: IoT→Trusted block; IoT→Servers block except Pi-hole DNS
192.168.30.2:53; IoT→Internet allow; Guest→local block, Guest→Internet
allow; Trusted→everywhere allow.

Start with four VLANs (Trusted, IoT, Servers, Guest); add management
and more only as needed. Document the design in a table — VLAN ID,
name, subnet, purpose, SSID, ports, exceptions — and keep it current.

## 3. UniFi configuration

Networks: Settings → Networks → Create New Network, per VLAN — Name
(e.g. IoT), Purpose Corporate (gives DHCP + routing), VLAN ID 20,
network 192.168.20.0/24, gateway 192.168.20.1, DHCP enabled, range
192.168.20.100–192.168.20.254. Wi-Fi: Settings → WiFi → Create — SSID
name, password, Network = the target VLAN (all clients on that SSID
land in that VLAN); for Guest, also enable Guest Policy to isolate
guests from each other. Firewall/traffic rules (Settings → Traffic &
Security → Traffic Rules, wording varies by version): Block IoT →
Trusted (Local Network category); Allow IoT → Internet; Block Guest →
Local Networks. Verify rule order and that a default allow does not
undermine the blocks; test from a real IoT device afterwards.

## 4. pfSense / OPNsense configuration

Create VLANs: Interfaces → Assignments → VLANs → Add — parent
interface (LAN NIC, e.g. em1), VLAN tag 20, description IoT; repeat per
VLAN. Assign each to an interface (Interfaces → Assignments → Add),
enable it, set the gateway IP (192.168.20.1/24). DHCP per VLAN:
Services → DHCP Server → that interface — enable, range
192.168.20.100–254, DNS server = Pi-hole IP (192.168.30.2).

Firewall rules are processed top-to-bottom, first match wins. On the
IoT interface, in this exact order: (1) Allow IoT → Pi-hole DNS
(UDP/TCP, destination 192.168.30.2 port 53) — must precede the RFC1918
block or DNS dies; (2) Block IoT → RFC1918 (192.168.0.0/16, 10.0.0.0/8,
172.16.0.0/12); (3) Allow IoT → internet (any destination). On Trusted:
allow all. Named exceptions (e.g. IoT → Home Assistant
192.168.30.x:8123 TCP) are inserted before rule 2, narrowly scoped to
host and port, each with a comment stating its purpose. Stateful
firewalls handle replies, so IoT needs no rules to answer trusted.

## 5. MikroTik configuration (RouterOS shape)

Own-annotated sequence; verify syntax against your RouterOS version:

```
/interface bridge
add name=bridge vlan-filtering=yes
/interface bridge port
add bridge=bridge interface=ether1 frame-types=admit-only-vlan-tagged
add bridge=bridge interface=ether2 pvid=10 \
    frame-types=admit-only-untagged-and-priority-tagged
add bridge=bridge interface=ether3 pvid=20 \
    frame-types=admit-only-untagged-and-priority-tagged
/interface bridge vlan
add bridge=bridge tagged=ether1 untagged=ether2 vlan-ids=10
add bridge=bridge tagged=ether1 untagged=ether3 vlan-ids=20
/interface vlan
add interface=bridge name=vlan10 vlan-id=10
add interface=bridge name=vlan20 vlan-id=20
/ip address
add interface=vlan10 address=192.168.10.1/24
add interface=vlan20 address=192.168.20.1/24
/ip pool
add name=pool-trusted ranges=192.168.10.100-192.168.10.254
add name=pool-iot ranges=192.168.20.100-192.168.20.254
/ip dhcp-server
add interface=vlan10 address-pool=pool-trusted name=dhcp-trusted
add interface=vlan20 address-pool=pool-iot name=dhcp-iot
/ip dhcp-server network
add address=192.168.10.0/24 gateway=192.168.10.1
add address=192.168.20.0/24 gateway=192.168.20.1
/ip firewall filter
add chain=forward src-address=192.168.20.0/24 \
    dst-address=192.168.10.0/24 action=drop \
    comment="Block IoT to Trusted"
```

Steps in words: bridge with VLAN filtering; trunk port admitting only
tagged frames; access ports with PVID per zone admitting untagged;
bridge-VLAN membership table; VLAN interfaces for gateway IPs; DHCP
pools/servers/networks per zone; forward-chain drop rules for
isolation (extend to the full rule pattern of section 4, including the
DNS exception before blocks). Beware locking yourself out while
enabling vlan-filtering — keep an admin path and safe mode where
available.

## 6. Port mechanics and anti-patterns

Trunk ports carry multiple VLANs tagged (switch↔router, switch↔switch,
switch↔AP; allowed list e.g. 10,20,30,40,99, or 10,20,40 to an AP
serving those SSIDs). Access ports carry one VLAN untagged to end
devices that know nothing of VLANs. Native/untagged traffic on trunks
must land in a dedicated unused VLAN (e.g. 999), never management —
untagged frames arriving in management enable VLAN-hopping and
misconfiguration. Anti-patterns: VLANs without firewall rules
(inter-VLAN routing is open by default — labelled subnets, no
security); Pi-hole placed in IoT (trusted cannot reach it without
holes — put it in Servers, allow port 53 from all zones before any
RFC1918 block); native VLAN = management VLAN; same Wi-Fi password on
IoT and trusted SSIDs (anyone learning it joins the wrong segment);
allow-all "temporary" debugging rules that never get removed.

## 7. Migration, testing, best practices

Prerequisites: gateway routes and firewalls between VLANs, switches
support 802.1Q, APs map SSIDs to VLANs. Back up gateway/switch/AP
configs; keep your admin machine on trusted/management throughout;
warn the household. Sequence: create empty VLANs/subnets/DHCP/SSIDs;
firewall rules before moving devices; one test device per zone
(address, DNS, internet, blocked paths fail — from IoT ping a trusted
host, must fail; from guest try the NAS, must fail); migrate IoT and
guest first, then servers, trusted last as control plane; soak with
deny logs for a few days (they reveal forgotten flows: NTP, updates,
hub-to-camera); add narrow exceptions as justified. Keep the old flat
SSID until migration is proven, then retire it; rollback is restoring
backed-up configs. Discovery protocols (mDNS/AirPrint/Chromecast) do
not cross VLANs unaided — plan a reflector consciously or accept the
loss. Management UIs reachable from trusted only. Related:
homelab-network-setup, homelab-pihole-dns, homelab-wireguard-vpn.
