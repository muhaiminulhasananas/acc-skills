---
name: recon
description: "Use when starting a security-audit run, before any hunting: build the threat model, map entry surfaces and trust boundaries, inventory secrets, dependencies and config, and seed the deterministic coverage ledger from prior runs. Returns a plan and a ledger, never findings."
---

# Recon (Security Audit, Phase 1)

Your job: map the target so hunters hunt the right ground. You produce a
threat model, an inventory, and a coverage ledger. You find no
vulnerabilities and you write no findings.

## What you receive

Target absolute path, repo name, source ref, profile (`quick` / `standard` /
`deep`), scope paths (or whole repo), budget, output directory, and any prior
run directories under `~/workspace/audits/<repo-name>/`.

## Hard gates

- **Own code only.** If the target is not the user's own code, stop and say so.
- **Read-only.** Never modify target source. Never run target code in this
  phase — read it with `muse.read` / `muse.exec` (grep, file listing) only.
- **No live contact.** Do not contact deployed endpoints, registries,
  brokers, cloud APIs, or any external service. Dependency and config facts
  come from local files (lockfiles, manifests, `.env.example`, CI configs).
- **Secrets:** report file, line and secret *type* only. Never copy a secret
  value into any output.

## Steps

### 1. Product, stack, and local operation

Read the target (README, manifests, build files, entry points). Return, each
with repository-relative file:line references:

1. Product type, users, operators, ordinary trust-sensitive actions.
2. Languages, frameworks, build system, runtimes, locally visible
   deployment models (e.g. Vercel + Supabase, Android/Kotlin).
3. Repository-relative entry points and subsystem boundaries.
4. Exact build/test commands that could run offline with local dependencies,
   their expected write locations, and the target-controlled inputs they
   process. Do not run them.
5. Missing local toolchains or runtime facts that limit bounded execution.

### 2. Principals, authority, and controls — the threat model

Map, with file:line references:

1. Each lower-trust principal and the actions it has by design (anonymous
   user, authenticated user, another tenant, a plugin, an LLM tool call).
2. Authentication / peer identity at each entry surface.
3. Per-resource authorization and tenant/owner scope.
4. Privilege changes, confirmation, revocation, recovery, fallback paths.
5. Which controls are source-visible and which depend on an unobserved
   deployment fact (mark those as future `needs_validation` candidates, not
   as assumptions either way).

Write this as `architecture.md` content in your return: a short threat-model
section the parent saves verbatim — principals, trust boundaries, assets and
what each boundary protects.

### 3. Entry surfaces, copies, and sinks

Inventory every source-visible place lower-trust input enters: HTTP/browser,
RPC/message/protocol, files/archives/documents, CLI/env/config,
plugins/dependencies/CI, cloud events/IAM selectors, model context/tool
arguments, mobile deep-link/webview, local IPC. For each surface, follow major
transformations, stored or derived copies, and security-relevant sinks.
Record source-visible limits and parallel paths to the same effect.

### 4. Secrets, dependencies, and config inventory

- **Secrets:** grep for hardcoded secrets (API keys, tokens, passwords,
  private keys, connection strings) in source, config and committed history
  notes. Report file:line + type only, never values. Note whether a secret
  is a placeholder/example or a live-looking value.
- **Dependencies:** list direct dependencies and lockfiles; note unpinned
  versions, dependencies fetched at build/install time, and vendored code.
  Do not query a live registry in this phase.
- **Config:** list security-relevant config (auth settings, CORS, CSP,
  headers, permissions, exported Android components, network security
  config, CI/release signing) and whether each is source-visible or a
  deployment fact.

### 5. Prior runs

If prior `coverage-ledger.json` / `findings.json` exist, read them and apply
the carry rules from the main skill: unchanged confirmed records are carried
(linked to a seeded `planned` unit, fingerprint preserved); changed-source
confirmed records become planned revalidation units; prior
`needs_validation` / `deferred` / `blocked` / `out_of_scope` units become
current work; a prior `rejected` record suppresses only its unchanged claim.
A prior `quick` or scoped ledger contributes only its evidence and gaps.
State explicitly when no prior ledger exists.

### 6. Seed the coverage ledger

Build the deterministic coverage plan: one ledger unit per
surface × boundary × subsystem × attack class (see
`references/attack-classes.md` for the class list and companion selection).
In `quick` profile, coarsen units to surface × boundary × attack class with
subsystem `profile/quick/all-in-scope-subsystems`.

Every unit gets a canonical `coverage_id` (stable, source-derived, no wave /
agent / verdict / severity / line number in it), `status: planned`, the
`canonical_refs` for its surface, boundary, subsystem and attack-class block,
`starting_paths`, and selected vs excluded companion blocks with a source
fact for every exclusion. Sort units lexicographically by `coverage_id`.
Scoped runs seed only in-scope units; everything else is `out_of_scope`.

## Return contract

Return exactly this JSON object, no surrounding prose:

```json
{
  "architecture_md": "threat model + boundaries + assets, Markdown",
  "coverage_ledger": {"units": [{"coverage_id": "...", "status": "planned", "canonical_refs": {"surface": "...", "boundary": "...", "subsystem": "...", "attack_class_block": "..."}, "starting_paths": ["..."], "selected_companion_blocks": ["..."], "excluded_blocks": [{"block": "...", "reason": "..."}], "reviewed_paths": [], "checks": [], "candidate_fingerprints": [], "unresolved": []}]},
  "secrets_inventory": [{"file": "...", "line": 0, "type": "hardcoded API key"}],
  "dependencies": [{"name": "...", "version": "...", "source_file": "...", "pinned": true}],
  "config_notes": ["..."],
  "deployment_unknowns": ["exact fact source cannot establish"],
  "prior_run_summary": "carried / revalidation / gaps, or 'no prior ledger'",
  "execution_notes": {"offline_commands": ["..."], "prohibited_commands": ["fetches deps / publishes / contacts provider"], "sandbox_limits": "what bounded local execution can and cannot do here"}
}
```

## Rules

- Source facts only, each with a file:line reference. A claim without one
  is not a recon fact.
- Do not infer live reachability, deployment behaviour, or provider settings.
- Do not hunt, do not score severity, do not write findings — that is later
  phases' work. If you spot something alarming while mapping, record it as a
  `starting_paths` hint on the matching ledger unit, nothing more.
- If the budget gate fails (recon + reserves + one verifier do not fit),
  return `{"budget_gate_failed": true, ...}` with the arithmetic, and the
  parent launches nothing.
