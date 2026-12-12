---
name: platform-factory
description: Build deterministic OCI images with SBOM/provenance evidence and run them as hardened containers or microVMs using the Platform Factory (pf) CLI, keeping its freeze lock in sync after dependency changes. Use when a repo contains .platform-factory/ or freeze.lock.json, when the user runs or asks about pf commands (detect, plan, freeze, build, verify, run, launch), or wants reproducible OCI builds without a Docker daemon.
---

# Platform Factory

`pf` (Platform Factory) is a single binary that turns a compiled executable
into a deterministic OCI image, attaches supply-chain evidence (SBOM,
provenance, signatures, policy), and runs the result as a hardened
container or a KVM/HVF microVM — no Docker daemon or external SBOM/signing
tools needed for the core path. It complements registries, CI, and
orchestrators; it does not replace them. Consult the project's CLI guide
for exact flags before relying on memory.

## Core loop

```bash
pf detect ./my-app            # inspect a native executable (JSON out)
pf init --language node .     # scaffold pf.yaml (load the language plugin first)
pf plan                       # show the project plan
pf project freeze             # pin dependencies -> .platform-factory/freeze.lock.json
pf build                      # deterministic OCI image
pf verify .platform-factory/image   # release gate: digests, diff_ids, platforms
pf run --runtime podman .platform-factory/image
pf diff                       # compare two builds
pf sbom PATH...               # reproducible SBOM
```

`pf launch --publish` freezes if needed, builds, verifies, publishes, and
starts the workload in one step — outward-facing, so it needs the user's
explicit authorization for that target.

## Rules

1. **Freeze after every dependency change.** Editing a manifest
   (`package-lock.json`, `go.sum`, `requirements.txt`, `Cargo.lock`,
   `pom.xml`, …) makes the freeze lock stale. Re-run `pf project freeze`
   before `pf build`; never hand-edit `freeze.lock.json`.
2. **`pf verify` is the gate.** A build is not done until verify passes.
   In CI, make it a required step and archive SBOM + provenance.
3. **Inspect before detecting directories.** Classifying a native binary
   doesn't execute it, but directory detection runs loaded language-plugin
   inspection commands. Treat plugins and project config as executable
   configuration: review before `detect`/`plan`/`freeze`/`build` on an
   untrusted checkout.
4. **Ambiguity stops the line.** `pf detect` exits 2 when a directory
   matches several ecosystems. Only pass `--accept-ambiguous` after the
   user confirms which ecosystem is intended.
5. **No secrets in build inputs** — inputs land in the image and its
   evidence.
6. **Callbacks are opt-in.** Hooks only run when an explicit absolute
   config path is provided via environment; never point it at a file you
   haven't reviewed, and don't let a cloned repo activate executables.
7. **Authorization scope.** Before publish/deploy/launch/run, name the
   target, image reference, and effects. Reuse authorization already given
   for that scope; ask when the action exceeds it. Prefer `--dry-run`
   where available; never add `--yes` to skip an approval not yet given.

## Freeze-guard hook

A companion editor/agent hook keeps the lock honest: after an edit to a
dependency manifest it reminds you to freeze; before a build/publish/launch
command it warns when a manifest is newer than the lock (and can deny in
strict mode). It never executes `pf` itself and fails open. If you set up
an equivalent guard, keep those properties: remind/warn, don't mutate.

## Good practice

- Build the executable statically when possible (e.g. Go:
  `CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build -trimpath -ldflags='-s -w'`)
  for a small, reproducible image.
- Choose container vs microVM from isolation needs and host support, not
  habit.
- Use extension/policy analyzers offline before reaching for network tools.

## Pitfalls

- Building right after `npm install` / `go get` without freezing.
- Shipping an image that never passed `verify`.
- Silencing exit code 2 with `--accept-ambiguous` unexamined.
- Treating a green build as proof of provenance — check the evidence.

## Verification gate

- [ ] Freeze lock is newer than every dependency manifest.
- [ ] `pf verify` passes on the exact image reference being shipped/run.
- [ ] SBOM and provenance exist and match the image digest.
- [ ] Publish/launch target and authorization confirmed before running.


## Command map and activation detail

Activate when the repo contains `.platform-factory/` or `freeze.lock.json`,
the user runs or asks about `pf`/`platform-factory` (detect, plan, freeze,
build, verify, run, launch), the task is reproducible OCI builds,
SBOM/provenance evidence, or microVM execution of a legacy/dynamically
linked binary, or you edit a dependency manifest in such a project. The tool
is a single Go binary (github.com/CYPT71/platform-factory; full reference in
its `docs/cli-guide.md`): deterministic OCI image from a compiled executable,
native SBOM/provenance/signatures/policy, hardened container or KVM/HVF
microVM run, no Docker daemon/BuildKit/syft/cosign for the core path. It
plugs into an existing stack; it does not replace Kubernetes, CI
orchestrators, or registries. `pf plan` emits the project plan
(`platform-factory.dev/project-plan/v1`); `pf init --language node .`
requires the language plugin loaded first (`pf plugin load node`);
`pf launch --publish --yes` is the one-step freeze→build→verify→publish→
start path and therefore outward-facing; `pf sbom PATH...` produces a
reproducible SBOM natively; `pf extensions list` / `pf extensions analyze`
run offline policy checks (AI, data, gateway, Kubernetes, supply-chain
analyzers).

## Freeze-guard hook, precisely

The companion plugin (`platform-factory-guard`, in the project's
`integrations/claude-code`, Node.js 18+; install via
`/plugin marketplace add CYPT71/platform-factory` then
`/plugin install platform-factory-guard@platform-factory`) runs beside other
hooks:

| Event | Trigger | Behaviour |
|---|---|---|
| PostToolUse | Edit/Write/MultiEdit on a dependency manifest | remind to run `pf project freeze` |
| PreToolUse | Bash running `pf build\|publish\|launch\|deploy` | warn if a manifest is newer than the freeze lock; deny when `PF_GUARD_STRICT=1` |

It never executes `pf`, recognises `pf.yaml` as well as `.platform-factory/`
as project markers, ignores the per-user plugin directory as a marker, and
fails open; `PF_GUARD=off` disables it. Callbacks/hooks in `pf` itself run
only when `PLATFORM_FACTORY_HOOKS_CONFIG` points at an explicit absolute
file, so a cloned repo cannot activate executables — never point it at an
unreviewed file.

## Decision and verification detail

Container vs microVM is chosen from isolation requirements and host support;
this workflow certifies no sandbox tier and replaces no capability/evidence
policy. Static builds (`CGO_ENABLED=0 GOOS=linux GOARCH=amd64 go build
-trimpath -ldflags='-s -w'`) keep images small and reproducible. Worked
sequence after a dependency change: `npm install left-pad && pf project
freeze && pf build && pf verify .platform-factory/image` — building
immediately after install, hand-editing the lock, silencing detect's exit 2
with `--accept-ambiguous`, or shipping without `verify` are the canonical
mistakes. Verify checks digests, diff_ids, and platforms strictly; archive
SBOM and provenance with the release; confirm the verified digest is the
digest actually published/run. Related: `docker-patterns` when a Dockerfile
remains, `deployment-patterns` for rollout, `kubernetes-patterns` for
cluster execution, `security-review` for supply-chain/secret handling.
