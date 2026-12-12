# WireGuard Homelab VPN — Deep Reference

Full setup walkthroughs, peer-generation code, platform notes, DDNS,
and troubleshooting procedure behind the main skill. Review every
command — especially forwarding rules and key permissions — before
applying it, and work in a maintenance window.

## 1. When and why

Use for: WireGuard server on a Raspberry Pi, Linux host, pfSense/
OPNsense, or router; generating keypairs and peer configs; remote
access from phone/laptop; split vs full tunnel decisions;
troubleshooting tunnels that will not come up; automating peer config
generation for multiple clients. WireGuard's appeal: far simpler than
OpenVPN, faster than most alternatives, no certificate authority —
every device has a keypair, the server knows each client's public key,
the client knows the server's public key plus endpoint (IP:port), and
traffic runs over an encrypted UDP tunnel (conventionally port 51820).

Topology: phone → encrypted UDP → home router/server (needs a public
IP or DDNS; CGNAT breaks inbound — see main skill) → home network
(e.g. 192.168.1.0/24 with NAS, Pi, services).

## 2. Linux server setup, step by step

```bash
sudo apt update && sudo apt install wireguard -y
sudo mkdir -p /etc/wireguard
# Private key created with restrictive permissions from the start:
sudo sh -c 'umask 077; wg genkey > /etc/wireguard/server_private.key'
sudo sh -c 'wg pubkey < /etc/wireguard/server_private.key \
            > /etc/wireguard/server_public.key'
```

Server config `/etc/wireguard/wg0.conf` (then `chmod 600`): interface
address `10.8.0.1/24` (VPN subnet, server takes .1), `ListenPort =
51820`, server private key pasted in (never committed to version
control or shared), scoped forwarding via PostUp/PostDown pairs —
`iptables -A FORWARD -i wg0 -o eth0 -j ACCEPT`, return path
`-i eth0 -o wg0 -m conntrack --ctstate RELATED,ESTABLISHED -j ACCEPT`,
and `iptables -t nat -A POSTROUTING -o eth0 -j MASQUERADE`, each with
its `-D` mirror in PostDown. One `[Peer]` block per client: public key
plus `AllowedIPs = 10.8.0.2/32` (phone), `10.8.0.3/32` (laptop) —
exactly one tunnel address per peer, which is both routing and access
control. Replace `eth0` with the real outbound interface (`ip route
show default`).

Enable routing: `echo "net.ipv4.ip_forward=1" | sudo tee
/etc/sysctl.d/99-wireguard.conf && sudo sysctl --system`. Without
this the tunnel connects but nothing routes — the classic confusing
failure. Start and persist: `sudo wg-quick up wg0`, `sudo systemctl
enable wg-quick@wg0`. Forward UDP 51820 on the gateway to this host
only.

## 3. Client configuration

Generate a unique keypair per device, ideally on the device itself;
if generated on the server, transfer the private key securely, never
in plaintext:
```bash
umask 077
wg genkey | tee phone_private.key | wg pubkey > phone_public.key
```
Client config: `[Interface]` with device private key, `Address =
10.8.0.2/32`, optional `DNS = 192.168.1.2` (Pi-hole over the tunnel);
`[Peer]` with server public key, `Endpoint =
your-home-ip.ddns.net:51820`, `AllowedIPs` per tunnel scope (below),
`PersistentKeepalive = 25` to keep the NAT hole open — required for
mobile clients, which otherwise drop idle tunnels.

## 4. Split vs full tunnel, decided

- **Split** (`AllowedIPs = 192.168.1.0/24`): only home-destined
  traffic enters the tunnel; internet traffic (video, music) goes
  direct — better mobile performance and battery. Best for "reach my
  NAS and Pi from anywhere".
- **Full** (`AllowedIPs = 0.0.0.0/0, ::/0`): everything exits via
  home — piggybacks home DNS/Pi-hole filtering and protects on
  untrusted Wi-Fi; home upload speed becomes the bottleneck for
  everything. Do not default mobile clients to this thoughtlessly.
- **Multi-subnet split** (most common homelab case): list every VLAN,
  e.g. `192.168.10.0/24, 192.168.20.0/24, 192.168.30.0/24,
  10.8.0.0/24`; internet stays direct. Forgetting one subnet is the
  classic "VPN works but NAS unreachable" bug.
- DNS nuance: with home DNS configured, lookups may traverse the
  tunnel even in split mode depending on client/OS — verify rather
  than assume, especially if filtering behaviour surprises you.

## 5. Automating peer generation (own implementation)

```python
import subprocess

def keypair() -> tuple[str, str]:
    """Return (private, public) from the wg CLI."""
    priv = subprocess.check_output(["wg", "genkey"]).decode().strip()
    pub = subprocess.run(["wg", "pubkey"], input=priv.encode(),
                         capture_output=True).stdout.decode().strip()
    return priv, pub

def preshared_key() -> str:
    """Optional extra symmetric layer: wg genpsk."""
    return subprocess.check_output(["wg", "genpsk"]).decode().strip()

def client_config(priv, vpn_ip, server_pub, endpoint,
                  allowed="192.168.1.0/24", dns="") -> str:
    dns_line = f"DNS = {dns}\n" if dns else ""
    return (f"[Interface]\nPrivateKey = {priv}\n"
            f"Address = {vpn_ip}/32\n{dns_line}\n"
            f"[Peer]\nPublicKey = {server_pub}\n"
            f"Endpoint = {endpoint}\nAllowedIPs = {allowed}\n"
            f"PersistentKeepalive = 25\n")

def server_peer_block(pub, vpn_ip, comment="") -> str:
    head = f"# {comment}\n" if comment else ""
    return f"{head}[Peer]\nPublicKey = {pub}\nAllowedIPs = {vpn_ip}/32\n"
```

Discipline around any such script: write key material to mode-600
files, never log or print it, keep it out of source control. A
preshared key (`PresharedKey =` in both peer blocks) adds a symmetric
layer some setups want; it must match on both sides per peer.

## 6. pfSense / OPNsense shape

VPN → WireGuard → Add Tunnel: generate interface keys in the UI,
listen port 51820, interface address 10.8.0.1/24. Add one peer per
client (client public key, Allowed IPs = client's /32). Assign the
WireGuard interface (Interfaces → Assignments → Add, select wg0),
enable it, no IP needed there (set in tunnel config). Firewall: WAN
allows inbound UDP 51820; rules on the WireGuard interface allow
traffic to exactly the LAN networks/hosts peers should reach — not
the whole LAN by reflex.

## 7. DDNS for dynamic home IPs

Most home connections have dynamic IPs; DDNS keeps the endpoint
reachable after a change. Options: (a) Cloudflare via a ddns-updater
container, credentials in an env file (`chmod 600`, uncommitted)
holding zone ID and token — never inline in compose; (b) DuckDNS:
free subdomain + token stored in `/etc/ddns.env` (mode 600), a small
root-owned shell script that sources it and calls the update endpoint
with `curl --fail --silent --show-error --max-time 10` and
URL-encoded parameters, run from cron every 5 minutes. Router-native
DDNS is fine too. Verify by forcing an update and resolving the
hostname from outside.

## 8. Troubleshooting procedure

`sudo wg show` first: a missing or stale "latest handshake" means the
tunnel is not connected. Then in order: (1) is UDP 51820 open/
forwarded (`sudo ufw status`, or pfSense/UniFi rules)? (2) does the
client config's server public key match `sudo wg show wg0
public-key`? (3) is forwarding on (`cat /proc/sys/net/ipv4/ip_forward`
must be 1)? (4) does client `AllowedIPs` cover the target — reaching
192.168.3.5 with AllowedIPs 192.168.1.0/24 cannot route. Kernel logs:
`dmesg | grep wireguard`. Restart: `sudo wg-quick down wg0 && sudo
wg-quick up wg0`. Handshake-but-no-traffic points at forwarding/
firewall/AllowedIPs; works-on-home-Wi-Fi-only means you tested the
wrong path — always test from cellular or another network; intermittent
mobile drops point at missing keepalive or battery optimization.

## 9. Anti-patterns and best practices

Never: private keys in version control or shared (they are passwords);
full tunnel on mobile without considering upload bottleneck; omitting
PersistentKeepalive on mobile; opening 51820 but forgetting IP
forwarding; sharing one keypair across devices (breaks the security
model and revocation); blanket `FORWARD ACCEPT` instead of wg0-scoped
rules. Always: unique keypair per device; split tunnel for mobile;
keepalive 25 on mobile; DDNS with credentials in env files; scoped
forwarding; Pi-hole IP as client DNS for filtering over the VPN;
periodic server keypair rotation with all client configs updated;
revocation rehearsed (delete peer block, reload) before a device is
lost. Related: homelab-network-setup, homelab-vlan-segmentation,
homelab-pihole-dns.
