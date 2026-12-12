# Signed Patch Release — Worked Case Study

A concrete maintainer-release procedure (from the ECC repository's `ECC-031`
follow-up) showing the strict end of release management: when Git tag
identity, npm provenance, GitHub Release, and announcement evidence must all
line up, generic `gh release create` habits are not enough. Adapt the
invariants; refresh every fact before mutating anything.

## Contract and invariants

Milestone `M0` in the ECC 2.2 release train. Contract: ship one exact,
verified artifact; keep release evidence and canonical state authoritative;
never blur shipped behaviour with future plans. The gate: close the unsigned
`v2.2.0` exception by releasing a new signed `2.2.x` patch from exact green
`main`.

Non-negotiables:
- Never move, recreate, or reuse `v2.2.0`.
- The patch tag is a **signed annotated tag** on exact green `origin/main`.
- Publish only the archive the release workflow packed and verified.
- Any non-`E404` npm lookup failure blocks (absence must be proven, errors
  are not absence).
- No manual `latest` promotion, no replacing release assets, no different
  bytes under the same version.
- Product wording (Itô/Nasiko in the original) bounded to shipped behaviour.

## State to refresh before mutating (snapshot: 2026-08-31)

At snapshot time: `v2.2.0` live and `latest` but `git tag -v v2.2.0` reported
`error: no signature found`; `main` at
`a104765bf20fd1480a3dd30f514f18f73ca80b8a`; exact-main CI run `33429642769`
and CodeQL run `33429641766` green; no remote tag, Release, or npm publication
for `2.2.1`; `package.json` on `main` still `2.2.0`, so a reviewed
version-prep change must land before tagging. Refresh commands:

```bash
git fetch origin main --tags
git rev-parse origin/main
gh run view 33429642769 --repo affaan-m/ECC --json status,conclusion,url
gh run view 33429641766 --repo affaan-m/ECC --json status,conclusion,url
gh release view v2.2.0 --repo affaan-m/ECC --json tagName,targetCommitish,publishedAt,url
git ls-remote --tags origin 'refs/tags/v2.2.0*'
git tag -v v2.2.0
npm view ecc-universal dist-tags --json
```

## Procedure

**1. Reconfirm the release surface.** Tag target = exact `origin/main`;
required hosted checks green on that commit; no overlapping release-surface
PR/hotfix pending; record the exact SHA. Check open PRs and recent main runs,
fast-forward local main, confirm clean tree and `HEAD == origin/main`. Stop
if they differ, any required run is red/pending, or a new merge materially
changes patch contents.

**2. Choose and prove the version unused.** Expected `2.2.1` unless taken:
no remote tag (`git ls-remote --tags origin "refs/tags/v${VERSION}*"`, no
GitHub Release (`gh release view`), npm returns `E404`
(`npm view "ecc-universal@${VERSION}" version`). Any other npm error blocks.

**3. Version-prep PR.** Branch from exact main; bump release metadata; add
reviewed notes at `docs/releases/<version>/release-notes.md` and a runbook at
`docs/releases/<version>/launch-runbook.md`; merge; wait for fresh main CI +
CodeQL on the merged commit. Do **not** use the repo's one-shot
`scripts/release.sh` here — it commits, tags, and pushes together, bypassing
the required merge → exact-main-green → signed-tag boundary. PAT access is
not sufficient: the operator needs a local signing identity. Minimum prep
checks: `node tests/plugin-manifest.test.js`,
`node tests/scripts/build-opencode.test.js`,
`node tests/ci/release-packed-artifact-workflow.test.js`.

**4. Wait for exact main green again.** The merged prep commit is now the only
taggable commit; re-verify runs, fetch, fast-forward, `HEAD == origin/main`.

**5. Create and push the signed tag** from a clean checkout of that commit:
`git tag -s "v${VERSION}" -m "ECC ${VERSION}" HEAD`, verify locally with
`git tag -v` *before* pushing `refs/tags/v${VERSION}`. Required proof: clean
worktree, `HEAD == origin/main`, signature verifies.

**6. Watch the release workflow** (`.github/workflows/release.yml`), which
must: prove tag commit = `origin/main`; validate version/manifests; run IOC
and payload checks; pack one archive and record SHA-256; verify that exact
archive on Linux, macOS, Windows; publish to npm under `staged` with
provenance; read back `dist.integrity` and compare to the tested archive;
promote the verified version to `latest`; create the GitHub Release from the
reviewed notes. Any step failure stops the train — no manual workarounds.

**7. Public readback and canaries.** `npm view ecc-universal dist-tags`,
version + `dist.integrity`, `gh release view` (tag/name/draft/prerelease/
publishedAt/url), `gh api repos/affaan-m/ECC/releases/latest --jq .tag_name`,
and `npx --yes ecc-universal@${VERSION} setup --help` plus `@latest`. Run the
runbook's clean-install, doctor, repair, uninstall, and rollback canaries;
verify the Claude marketplace path still installs
(`/plugin marketplace add https://github.com/affaan-m/ECC`, then
`/plugin install ecc@ecc`).

**8. Announcement verification.** Exactly one Announcements Discussion for the
tag, using the Release body and URL; Discord delivery evidenced by workflow
receipt; no duplicates.

**9. Evidence and close-out.** Complete the evidence record with actual SHAs,
workflow URLs, release URL, npm integrity, announcement state; update ticket
and release docs; keep `v2.2.0` documented as the historical unsigned
exception; mark `ECC-031` resolved only when the signed patch is public and
every gate has evidence.

## Transferable lessons

Exact-commit discipline (tag only the green commit you verified) · prove
absence before publishing (E404 vs error) · sign and verify before push ·
one artifact, packed once, verified everywhere, integrity read back from the
registry · staged-then-promote dist-tags · announcements and evidence are
release steps, not afterthoughts · historical exceptions stay documented,
never quietly rewritten.
