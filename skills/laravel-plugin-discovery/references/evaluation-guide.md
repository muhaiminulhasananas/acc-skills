# Laravel Package Discovery — Evaluation Guide

Depth reference: the LaraPlugins.io MCP surface, filter semantics, health
bands, compatibility matrices, and the judgement layer that turns search
results into a defensible adoption recommendation.

## 1. When this applies

Finding a package for a feature ("auth", "permissions", "admin panel"),
answering "what package should I use for…", checking whether a package is
still maintained, verifying Laravel/PHP compatibility, or assessing health
before adding a dependency. Always keep two non-package alternatives on the
table: a framework feature that already does it (Laravel ships auth scaffolding,
queues, notifications, policies…) and building the small thing yourself.

## 2. The MCP source: LaraPlugins.io

Configure the server in `~/.claude.json` under `mcpServers`:

```json
"laraplugins": {
  "type": "http",
  "url": "https://laraplugins.io/mcp/plugins"
}
```

No API key or authentication is required; it is a free community service. If
the MCP is not configured in the current environment, say so and fall back to
Packagist/GitHub checks manually — do not pretend the catalog was queried.

### SearchPluginTool
Search by keyword, health band, vendor, and version compatibility.

| Parameter | Type | Notes |
|---|---|---|
| `text_search` | string, optional | Keyword, e.g. "permission", "admin", "api" |
| `health_score` | string, optional | `Healthy`, `Medium`, `Unhealthy`, or `Unrated` |
| `laravel_compatibility` | string, optional | `"5"` … `"13"` |
| `php_compatibility` | string, optional | `"7.4"`, `"8.0"`–`"8.5"` |
| `vendor_filter` | string, optional | e.g. "spatie", "laravel" |
| `page` | number, optional | Pagination — check beyond page 1 before concluding |

### GetPluginDetailsTool
Detailed metrics, readme content, and version history for one package.

| Parameter | Type | Notes |
|---|---|---|
| `package` | string, required | Full Composer name, e.g. `spatie/laravel-permission` |
| `include_versions` | boolean, optional | Include version history in the response |

## 3. Workflows

**Finding packages**: search with feature keywords, apply health + version
filters up front, review names/descriptions/health indicators, shortlist 2–3.
**Evaluating one package**: get details, read health score, last activity,
supported Laravel/PHP versions, vendor risk indicators, version cadence.
**Checking compatibility**: search with `laravel_compatibility` set to the
project's version, or pull details for the specific package and read its
support matrix. Confirm against the package's own `composer.json` constraints
before installing — catalog badges can lag a release.

## 4. Filter semantics and recommendations

### Health bands
| Band | Meaning | Production guidance |
|---|---|---|
| `Healthy` | Active maintenance, recent updates | Preferred default |
| `Medium` | Occasional updates, may need attention | Acceptable with eyes open; check issue responsiveness |
| `Unhealthy` | Abandoned or rarely maintained | Avoid; fork-and-own only deliberately |
| `Unrated` | Not yet assessed | Treat as unknown, not as safe; do manual checks |

### Laravel versions
`13` latest · `12` current stable · `11` still widely used · `10` legacy but
common · `5`–`9` deprecated. Match the target project's version exactly, and
also check the *next* version if an upgrade is planned this year — adopting a
package that blocks the framework upgrade is a hidden cost.

### Combining filters (the normal case)
```ts
SearchPluginTool({
  text_search: "permission",
  health_score: "Healthy",
  laravel_compatibility: "12"
})
```
Add `php_compatibility` when the project's PHP is pinned older than current.

## 5. Reading responses

Search results give package name, brief description, health indicator, and
Laravel support badges — enough to shortlist, not enough to adopt. Details
add: health score (numeric or band), last activity date, Laravel and PHP
compatibility matrices, vendor risk/trust indicators, and recent version
history. Read version history for *cadence and breakage*: frequent patch
releases with changelogs signal care; a single release three years ago with a
"Healthy" badge is a contradiction to investigate, not trust.

## 6. Worked examples

- **Authentication packages**: `SearchPluginTool({text_search:
  "authentication", health_score: "Healthy"})` surfaces candidates such as
  `spatie/laravel-permission`, `laravel/breeze`, `laravel/passport` — note
  these solve different problems (authorization vs scaffolding vs OAuth);
  the recommendation must first pin down which problem the user has.
- **Admin panel on Laravel 12**: `text_search: "admin panel",
  laravel_compatibility: "12"` — then compare the survivors on health and
  vendor before naming one.
- **Package details**: `GetPluginDetailsTool({package:
  "spatie/laravel-permission", include_versions: true})` returns health, last
  activity, version support, vendor reputation, and release timeline.
- **Vendor sweep**: `vendor_filter: "spatie", health_score: "Healthy"` lists a
  known vendor's healthy catalog — useful when standardising on one vendor's
  conventions, risky if it becomes vendor lock-in by default.

## 7. Scenario map

| Scenario | Approach |
|---|---|
| "What package for auth?" | Clarify authN vs authZ vs OAuth, then search "auth" + Healthy |
| "Is vendor/package still maintained?" | Details call; health + last activity + version cadence |
| "Need Laravel 12 packages" | `laravel_compatibility: "12"` on every search |
| "Find admin panel packages" | Search "admin panel", compare top 3 on health/vendor |
| "Check vendor reputation" | Vendor-filtered search + details risk indicators |

## 8. Judgement layer beyond the catalog

The catalog answers health and compatibility; adoption also needs: license
(MIT expected; anything else needs explicit sign-off), dependency footprint
(what else it pulls in), security advisory history, test coverage signals,
whether it publishes config/migrations you must maintain across upgrades, and
exit cost (how much of your code will speak its API). Prefer known vendors
(spatie, laravel, and peers) for production, but verify per-package — a famous
vendor also has abandoned experiments.

## 9. Pitfalls

Recommending from search snippets without a details call · matching Laravel
version but forgetting PHP · treating `Unrated` as fine · ignoring pagination
(the best fit may be page 2) · adopting for a feature the framework already
ships · forgetting the upgrade path (next Laravel major) · quoting health
without the date it was checked.

## 10. Verification checklist

MCP actually queried (or fallback declared) · filters include health +
project Laravel/PHP versions · shortlist compared via details calls ·
license/footprint/exit cost checked · framework-native and build-it options
considered · recommendation names version constraints to pin and the date
health was verified.

Related: laravel-patterns, laravel-tdd, laravel-security, documentation-lookup
(Context7) for general library docs.
