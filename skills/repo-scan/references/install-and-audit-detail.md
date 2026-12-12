# Repo Scan: Installation Safety and Audit Detail

## What the external tool is for

Package managers each see only their own ecosystem. The gap this
audit fills is cross-stack: C/C++, Java/Android, iOS
(Objective-C/Swift), and Web (TypeScript/JavaScript/Vue) in one pass,
answering three questions no single ecosystem tool answers together —
how much of this tree is actually ours, what third-party code is
embedded directly in source (not declared in any package manager),
and what is dead weight. Typical triggers: taking over a large legacy
codebase and needing a structural overview; preparing for a major
refactor (what is core, duplicate, dead); auditing vendored
dependencies; preparing architecture decision records for a monorepo
reorganization.

The pointer skill itself does not run a scan. It installs the
external repo-scan skill from a pinned, reviewable commit; after
installation you reload the agent harness and invoke `repo-scan`
again. Treating "installed" as "scanned" is the first failure mode.

## Pinned installation, done safely

Installing a third-party skill means running someone else's
instructions and code inside your agent. The safe sequence, and why
each step exists:

1. **Pin an exact commit**, never a moving branch. The reviewed
   reference pin is commit
   `2742664ebcad1450c208eda0ae45d3c17fad5dd8` of
   `github.com/haibindev/repo-scan`; record whatever pin you use so
   the install is reproducible and auditable later.
2. **Clone into a scratch directory first** (partial clone,
   `--filter=blob:none --no-checkout`, then detached checkout of the
   pin) inside a private temp directory under the install parent, so
   staging, backup, and target share one filesystem and renames are
   atomic.
3. **Review before approving**: read the staged source — scripts,
   hooks, network calls, anything reaching for credentials or
   uploading code. If anything is opaque or reaches beyond the
   audit's purpose, stop and report instead of installing.
4. **Require an explicit typed confirmation** (`install`) naming the
   exact target directory
   (`${CLAUDE_CONFIG_DIR:-$HOME/.claude}/skills/repo-scan`) before
   anything is replaced. No confirmation, no write.
5. **Take an exclusive lock** (a lock directory created with plain
   `mkdir`, which fails if it already exists) so two concurrent
   installs cannot interleave; a second installer exits with a clear
   message instead of corrupting the tree.
6. **Stage, then swap**: export the pinned tree into a staging
   directory (e.g. `git archive <pin> | tar -xf -`), move any existing
   installation aside as a backup, then move staging into place.
   Moves must refuse to nest into an existing destination — use
   `mv -T` where available, and probe for its support first, because
   plain `mv src dst` silently creates `dst/src` when `dst` exists,
   which is exactly the corruption this dance prevents.
7. **Roll back on failure**: if the swap fails, restore the backup;
   if rollback also fails or the target was recreated underneath you,
   keep the temp directory, print where the previous installation is
   preserved, and exit non-zero. Never delete the only copy of the
   previous install on a failure path.
8. **Clean up via trap**: temp staging removed on exit, lock released
   (and a failure to release reported, not swallowed), unless a
   recovery path deliberately kept the data.

Edge cases worth checking in any installer you write or review:
symlink at the target path (move the link, never follow it into
someone else's directory); target parent not existing (create it
before staging); interrupted install leaving a stale lock (verify no
installer is running before removing it by hand); filesystem without
atomic rename across devices (stage under the install parent, not
`/tmp`, when they differ).

## Capabilities to expect from the audit

| Capability | What it means in practice |
|---|---|
| Cross-stack scanning | C/C++, Java/Android, iOS (OC/Swift), Web (TS/JS/Vue) classified in one pass |
| File classification | Every file tagged project code, third-party, or build artifact |
| Library detection | 50+ known libraries (FFmpeg, Boost, OpenSSL, …) with version extraction from headers, directory names, license files, version markers |
| Four-level verdicts | Core Asset / Extract & Merge / Rebuild / Deprecate, per module |
| HTML reports | Interactive dark-theme pages with per-module drill-down, reviewable asynchronously |
| Monorepo support | Hierarchical scanning: summary plus per-sub-project reports, cross-module duplicate detection |

## Depth levels

Depth is measured in files actually read per module, which keeps the
cost honest on huge trees:

| Level | Files read | Use case |
|---|---|---|
| `fast` | 1–2 per module | Quick inventory of huge directories; monorepos with 100+ modules |
| `standard` | 2–5 per module | Default first audit; full dependency + architecture checks |
| `deep` | 5–10 per module | Adds thread safety, memory management, API consistency; run incrementally on modules flagged for refactoring |
| `full` | All files | Pre-merge comprehensive review |

State which depth ran. A `fast` inventory must never be quoted as if
it were a `deep` review, and findings from sampled files are
hypotheses about the module, not facts about every file in it.

## How the audit proceeds

1. **Classify the repo surface** — enumerate files, tag each as
   project code, embedded third-party code, or build artifact.
2. **Detect embedded libraries** — directory names, headers, license
   files, and version markers identify bundled dependencies and
   likely versions; a vendored copy with no version marker is itself
   a finding.
3. **Score each module** — group files by module/subsystem and assign
   one of the four verdicts from ownership, duplication, and
   maintenance cost.
4. **Highlight structural risks** — dead-weight artifacts, duplicated
   wrappers, outdated vendored code, modules that should be
   extracted, rebuilt, or deprecated.
5. **Produce the report** — concise summary plus the interactive HTML
   output with per-module drill-down.

Verdict decision table:

| Evidence | Verdict |
|---|---|
| Ours, used, maintained, no duplicate | Core Asset |
| Ours but duplicated across sub-projects | Extract & Merge |
| Ours, critical, but unmaintainable/obsolete stack | Rebuild |
| Unused, superseded, or artifact masquerading as source | Deprecate |
| Third-party, current, declared | Keep (note version) |
| Third-party, ancient or undeclared | Flag: upgrade/replace/vendor-properly decision needed |

## What findings look like (illustrative scale)

On a 50,000-file C++ monorepo, a scan of this kind has surfaced:
FFmpeg 2.x (2015 vintage) still in production; the same SDK wrapper
duplicated three times; 636 MB of committed `Debug`/`ipch`/`obj`
build artifacts; and a classification of 3 MB project code against
596 MB third-party. The lesson is the ratio: teams routinely believe
they maintain a codebase that is, by bytes, almost entirely other
people's code and build output. Report both file counts and bytes —
either alone misleads (many tiny files vs a few huge binaries).

## Doing the equivalent audit directly

When the external tool adds no clear value, the same audit can be run
read-only with ordinary commands: inventory by language/type with
sizes; manifests and lockfiles for declared dependencies; header and
license greps for embedded ones; entry-point and exposure listing;
configuration and secrets hygiene (report location and type only,
never reproduce secret values); test/lint wiring; large binaries in
history. Scanning never executes the target repo's code — no install
scripts, tests, or Makefiles without explicit approval — and the
repo must be byte-identical afterwards (`git status` clean if it was
clean before).

## Pitfalls

- Installing from a branch tip instead of a reviewed pin.
- Approving installation without reading what will run.
- Counting vendored/generated code as the project's own assets.
- Quoting a discovered secret into the report; redact and recommend
  rotation.
- Treating absence of findings in sampled areas as proof about
  unscanned ones.
- Running two authorities for the same inventory (tool report plus a
  hand-maintained list) until they disagree.

## Verification gate

- Pinned commit, depth level, and exclusions stated in the report.
- Every finding cites a real path verified by opening it; headline
  numbers show the command or method that produced them.
- Classification totals reconcile: project + third-party + artifacts
  account for the enumerated tree.
- Target repo unchanged after the scan.
