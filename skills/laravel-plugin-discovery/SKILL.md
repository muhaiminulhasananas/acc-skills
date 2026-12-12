---
name: laravel-plugin-discovery
description: Discover and evaluate Laravel packages — search catalogs such as LaraPlugins.io (via MCP when available) or Packagist, then judge health, maintenance, security, and Laravel/PHP compatibility before recommending adoption. Use when choosing a Laravel package.
---

# Laravel Plugin Discovery

Finding a package is easy; adopting one is a long-term dependency decision.
Evaluate health and fit before recommending, and always offer the
"build it / use framework feature" alternative.

## Workflow
1. **Define the need precisely**: capability, Laravel + PHP versions, must-have
   features, license constraints, self-hosted vs SaaS. Check first whether
   Laravel already ships it (auth, queues, notifications, Cashier, Scout…).
2. **Search**: LaraPlugins.io MCP tools if connected (search by keyword,
   filter by Laravel version/health), otherwise Packagist + GitHub. Record
   the query and filters so results are reproducible.
3. **Shortlist 2–4 candidates** and evaluate each:
   - Compatibility: `composer.json` constraints vs your Laravel/PHP versions;
     test-install in a scratch app (`composer require` dry-run) — metadata
     claims lag reality.
   - Maintenance: last release/commit, open issues and response pattern,
     bus factor, CI presence, test suite.
   - Adoption: downloads trend, stars relative to age, who else uses it.
   - Security: advisories (`composer audit`), handling of user input/auth,
     dependency tree size it drags in.
   - License and cost: MIT vs paid tiers, what the free tier withholds.
   - Exit cost: data formats, config surface, how hard removal would be.
4. **Recommend with evidence**: table comparing candidates on the criteria
   above, a clear pick (or "none — build thin wrapper"), and the first
   integration step. Flag stale data: catalog health scores are signals,
   not verdicts; verify against the repo itself.

## Example evaluation line
"Package X: supports Laravel 11/12 + PHP 8.2 (verified in composer.json),
last release 6 weeks ago, 40 open issues with maintainer replies, MIT,
adds 3 dependencies, no advisories. Package Y: higher downloads but no
release in 14 months and pins an old Guzzle — rejected."

## Pitfalls
- Recommending by star count alone; abandoned packages keep their stars.
- Ignoring transitive dependencies and version conflicts until install day.
- Adopting a package for 30 lines of code you could own.
- Trusting a catalog score without checking the repository.

## Verification gate
Compatibility verified from package metadata or a scratch install, not
marketing copy; maintenance/security checked with dates; alternatives
including framework-native and build-it considered; recommendation states
risks and exit cost. Installing into the real project only on user approval.

## Reference

See [references/evaluation-guide.md](references/evaluation-guide.md) — LaraPlugins MCP tools and parameters, health bands, version matrices, workflows, worked examples, judgement layer. Read it before running this skill on anything non-trivial; the checklist there is part of the procedure, not optional background.
