# Wordlists & Rate Budgets (ffuf)

Wordlist guidance for this skill. All SecLists paths assume SecLists is
installed; if it is not, install it first (see below) — never invent
wordlist entries.

## Install SecLists

```bash
git clone https://github.com/danielmiessler/SecLists.git /opt/SecLists
# Kali: sudo apt install seclists
```

Then reference lists as `/opt/SecLists/Discovery/...`.

## Which list for which job

| Job | List | Approx. size |
|---|---|---|
| Quick first pass (directories) | `Discovery/Web-Content/common.txt` | ~4.6k |
| Standard directories | `Discovery/Web-Content/directory-list-2.3-medium.txt` | ~220k |
| Large directories | `Discovery/Web-Content/directory-list-2.3-big.txt` | ~1.2M |
| Raft directories/files | `Discovery/Web-Content/raft-large-directories.txt`, `raft-large-files.txt` | large |
| API endpoints | `Discovery/Web-Content/api/api-endpoints.txt`, `common-api-endpoints-mazen160.txt` | small–medium |
| Subdomains | `Discovery/DNS/subdomains-top1million-5000.txt` | 5k |
| Parameter names | `Discovery/Web-Content/burp-parameter-names.txt` | ~2.5k |
| Backup / config files | `Discovery/Web-Content/backup-files-only.txt`, `Common-DB-Backups.txt` | small |
| Numeric IDs (own app) | generated: `scripts/ffuf_helper.py wordlist -o ids.txt -s 1 -e 1000` | capped |

**Ladder rule:** quick → standard → large. A large list is never the first
run on a production URL. Password/username lists are intentionally absent:
this skill does not do login brute force.

## Extensions by stack

| Stack | `-e` extensions |
|---|---|
| Vercel / Next.js (ShopExample) | `.js,.json,.txt,.bak,.old` |
| PHP | `.php,.phtml,.txt,.bak,.old` |
| ASP.NET | `.asp,.aspx,.txt,.bak,.old` |
| Node / static | `.js,.json,.map,.txt` |
| Any | `.bak,.backup,.old,.save,.tmp,.swp,.log,.sql` (backup sweep only) |

## Rate budgets

| Environment | Rate | Threads | Max time/job | Recursion |
|---|---|---|---|---|
| Production (own live app) | `-rate 2` | `-t 10` | 120s | depth 1 |
| Staging / preview | `-rate 10` | `-t 20` | 300s | depth 2 |
| Local | no limit | `-t 40` | 300s | depth 2 |

If the baseline shows a WAF or challenge page, drop to `-rate 1 -t 5` or
do not run at all. A block is never answered with more threads.

## Baseline sizes worth knowing

- A 404 page usually has one consistent size — record it in Phase 1 and
  filter on it (`-fs <size>`) in addition to `-ac`.
- An empty response is 0 bytes; a default server page is often a fixed
  size (e.g. ~1433 bytes on IIS). Neither is a finding on its own.
- Always run the baseline request first (Phase 1). Guessing the 404 size
  from memory is how false positives happen.
