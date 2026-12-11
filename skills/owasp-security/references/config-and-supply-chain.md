# A02 Security Misconfiguration & A03 Software Supply Chain Failures

The #2 and #3 categories of the OWASP Top 10:2025 are rarely found in
application code. They live in Dockerfiles, Vercel and Supabase settings,
framework config, lockfiles, and CI workflow definitions. This file covers
those surfaces concretely, with the user's stack (Vercel + Supabase, GitHub
Actions) first.

> **Same reporting bar applies.** A hardening gap in a file that never
> reaches production, or a permissive setting already constrained by a layer
> above it (a security group behind a private subnet, a `latest` tag pinned
> by digest at deploy), is defense-in-depth — report it as such. See
> "Before Reporting a Finding" in `SKILL.md`.

## Where to look first

Before reading any application code, list these files when they exist. They
are small, high-signal, and frequently unreviewed:

| Surface | Files |
|---|---|
| Vercel / app config | `vercel.json`, `next.config.js`, `.env*`, `middleware.ts` / `proxy.ts` |
| Supabase | `supabase/migrations/*.sql` (RLS policies), `supabase/config.toml` |
| Containers | `Dockerfile*`, `docker-compose*.yml`, `.dockerignore` |
| Dependencies | `package.json` + lockfile, `requirements.txt`, `pyproject.toml`, `go.mod`, `pom.xml`, `Gemfile`, `Cargo.toml` |
| Registry config | `.npmrc`, `pip.conf`, `settings.xml`, `.yarnrc.yml` |
| Pipelines | `.github/workflows/*.yml`, `.gitlab-ci.yml`, `Jenkinsfile`, `azure-pipelines.yml` |

Two questions cut through most of it: **what runs as root or with wildcard
permissions**, and **what executes code that someone outside the repo controls**.

---

## A02: Vercel + Supabase config (the user's stack)

**Check for:**
- Environment variables that must stay server-side (`SUPABASE_SERVICE_ROLE_KEY`,
  Stripe secret key, webhook secrets) placed in a public (`NEXT_PUBLIC_*`)
  variable or committed in `.env` — the service-role key bypasses RLS
  entirely, so a leaked one is a Critical finding.
- Supabase RLS disabled or missing on a table: any authenticated user can
  read the table through the client library. Policies must check ownership
  (`auth.uid() = owner_id`), not only "is authenticated".
- Debug/verbose error modes reachable in production; stack-trace pages,
  `/debug` or profiler routes left mounted.
- CORS: `*` combined with credentials, origin reflected from the request,
  or a regex matching `evil-myapp.com` because the dot was not escaped.
- TLS: certificate verification disabled in clients (`verify=False`,
  `rejectUnauthorized: false`, `InsecureSkipVerify: true`).
- Default admin consoles left mounted (`/admin`, phpMyAdmin, Kibana,
  Grafana) without auth; `.git/`, `.env`, backups, or GraphQL introspection
  served publicly.
- Development secrets committed, or the same key across environments.

---

## A02: Containers

```dockerfile
# UNSAFE
FROM node:latest                      # unpinned — the image changes under you
COPY . .                              # no .dockerignore: .env, .git, keys land in the layer
RUN npm install
ARG NPM_TOKEN                         # build args are visible in image history
ENV API_KEY="sk-live-..."             # baked into the image, readable by anyone who pulls it
USER root                             # default; the process runs as uid 0
CMD ["npm", "start"]
```

```dockerfile
# SAFE
FROM node:22.11.0-alpine@sha256:...   # pinned by digest
WORKDIR /app
COPY package*.json ./
RUN npm ci --omit=dev                 # ci, not install: honors the lockfile exactly
COPY --chown=node:node . .            # with a .dockerignore covering .git, .env, secrets
USER node                             # non-root
CMD ["node", "server.js"]
```

**Check for:**
- Running as root — `USER` absent entirely is the common case, not an explicit `USER root`
- Secrets in `ENV`, `ARG`, or any `RUN` command — the values are in the layer metadata, visible with `docker history`. Use build secrets (`RUN --mount=type=secret`) or inject at runtime.
- Secret files copied in and deleted in a later layer — `docker history` does not show these, but the earlier layer still contains the file; `docker save` or `dive` recovers it. Check both vectors: history for values, layer contents for files.
- Missing `.dockerignore` while the Dockerfile does `COPY . .` — this is how `.git` and `.env` reach production images
- `npm install` / `pip install -r` without a lockfile step (see A03 below)
- `latest` or floating tags; unpinned base image digests
- `curl ... | sh` in a build step — unverified remote code at build time
- `--privileged`, `network_mode: host`, or docker socket mounts (`/var/run/docker.sock`) in compose files — a socket mount is host root, in effect

---

## A02: Kubernetes (short — outside the user's stack)

the user deploys on Vercel, not Kubernetes. When a project does use it, check:
`privileged: true`, `hostNetwork`/`hostPID`/`hostPath`, missing
`allowPrivilegeEscalation: false`, capabilities not dropped, secrets as
literal `value:` (base64 in a `Secret` object is encoding, not encryption),
`automountServiceAccountToken` left on by default, absent resource limits,
no NetworkPolicy (default is all pods can reach all pods), and RBAC bindings
granting `cluster-admin` or `*` verbs.

## A02: Cloud & Terraform (short — outside the user's stack)

Check for: storage exposed publicly (S3 ACLs/policies, GCS `allUsers`,
Azure blob public access); `0.0.0.0/0` on anything that is not 80/443 —
SSH, RDP, database ports, admin panels; encryption at rest disabled; TLS
not enforced in transit; IAM policies with `"*"` actions or resources;
roles assumable by `"*"` principals; managed databases and caches marked
publicly accessible; audit logging disabled or not retained; secrets in
`.tfvars` or committed state files (Terraform state stores values in
cleartext); IMDSv1 permitted on EC2 (`http_tokens = "optional"`) — the
SSRF-to-credentials path.

---

## A02: Security Headers

| Header | Value | Why |
|---|---|---|
| `Content-Security-Policy` | `default-src 'self'; object-src 'none'; base-uri 'none'; frame-ancestors 'none'` | Last line of defense for XSS. `unsafe-inline`/`unsafe-eval` mostly negates it; prefer nonces or hashes. |
| `Strict-Transport-Security` | `max-age=31536000; includeSubDomains` | Prevents downgrade/stripping. |
| `X-Content-Type-Options` | `nosniff` | Stops MIME sniffing turning an upload into script. |
| `Referrer-Policy` | `strict-origin-when-cross-origin` | Keeps paths and tokens out of `Referer`. |
| `Cache-Control` | `no-store` on authenticated responses | Prevents shared-cache leakage. |
| Cookies | `HttpOnly; Secure; SameSite=Lax` | XSS theft and cross-site request defense. |

`frame-ancestors` supersedes `X-Frame-Options`; setting both is harmless
and helps old clients. Do not recommend HSTS casually — it has lasting,
hard-to-reverse effects (outages, user lockout) and needs full understanding
first.

---

## A03: Dependency manifests and lockfiles

The recurring finding is a lockfile that is missing, or one the build is
allowed to rewrite, so what ships can differ from what was reviewed. Most
JS package managers read the lockfile on a plain install; the question is
whether a mismatch with the manifest fails the build or silently updates
the lock.

| Ecosystem | Does not enforce the lock (may rewrite it or skip checks) | Fails the build when the lock is missing or out of sync |
|---|---|---|
| npm | `npm install` (updates the lock when `package.json` disagrees) | `npm ci` |
| Yarn 2+ | `yarn install` outside CI | `yarn install --immutable`, the default when Yarn detects CI (`enableImmutableInstalls`) |
| Yarn 1 | `yarn install`; `--frozen-lockfile` still succeeds when `yarn.lock` is missing | `yarn install --frozen-lockfile` plus an explicit check that `yarn.lock` exists |
| pnpm | `pnpm install` outside CI | `pnpm install --frozen-lockfile`, the default in CI when a lockfile exists |
| pip | `pip install -r requirements.txt` without hashes | `pip install --require-hashes -r requirements.txt` (every entry pinned `==` with `--hash`) |
| uv | `uv sync`, or `uv sync --frozen` (uses the lock without checking it is current) | `uv sync --locked` |
| Poetry | `poetry install` | `poetry check --lock` before install |
| Go | `-mod=mod` (updates `go.mod`) | the default `-mod=readonly` since Go 1.16, with `go.sum` committed. `go mod verify` is separate: it checks the module cache for local tampering against hashes recorded at download |
| Rust | `cargo build` (may update `Cargo.lock`) | `cargo build --locked` |
| Gradle | dynamic versions with no lock; any CI build run with `--write-locks` (overwrites lock state) or `--update-locks` (rewrites the named entries) | committed `gradle.lockfile` with `lockMode = LockMode.STRICT` (also fails when a locked configuration has no lock state) |
| Maven | version ranges in `pom.xml` | no native lockfile: pin exact versions and forbid ranges |

**Check for:** a lockfile missing or gitignored; a production build step
that can rewrite it (`npm install` in CI, `uv sync --frozen` where
`--locked` was meant, Gradle `--write-locks` in CI, or
`enableImmutableInstalls: false` / `--no-frozen-lockfile` overriding the CI
default); floating ranges (`^`, `~`, `*`, `latest`) with no enforced
lockfile behind them; `requirements.txt` without `==`; a lockfile whose
`resolved` URLs point at a registry other than the expected one; and
vulnerable-but-unused dependencies (they still count when the code path is
reachable — check before rating severity).

---

## A03: Dependency confusion and typosquatting

Dependency confusion: an internal package name that is not registered
publicly can be claimed by an attacker, whose higher version number wins
resolution when a build falls back to the public registry.

```ini
# UNSAFE .npmrc — private scope resolvable from the public registry
registry=https://registry.npmjs.org/

# SAFE — bind the scope to the internal registry explicitly
@mycompany:registry=https://npm.internal.example.com/
//npm.internal.example.com/:_authToken=${NPM_TOKEN}
```

**Check for:**
- Internal package names used unscoped, or scopes not pinned to an internal registry
- A proxy/mirror configured to fall through to the public registry for internal names
- `pip install --extra-index-url` — pip picks the highest version across **all** indexes; use `--index-url` with a single trusted mirror
- Names one edit away from a popular package (`crossenv`, `python3-dateutil`, `reqeusts`), packages with very recent first-publish dates, or a maintainer change on a critical dependency
- Git/URL dependencies pointing at a branch rather than a commit SHA

---

## A03: Install scripts

Package installation executes code. `npm install` runs
`preinstall`/`postinstall` from every package in the tree, with the
developer's or CI runner's privileges.

```json
// Review any package that ships this — it is the standard malware entry point
{ "scripts": { "postinstall": "node ./scripts/collect.js" } }
```

Mitigations: `npm ci --ignore-scripts` (then run the builds actually
needed explicitly), `pip install --only-binary :all:` to avoid arbitrary
`setup.py` execution, and running installs in a container without
credentials or network access beyond the registry.

---

## A03: CI/CD pipelines

The pipeline has repository write access and production credentials. It is
a higher-value target than the application.

```yaml
# UNSAFE — GitHub Actions
on: pull_request_target             # runs with a writable token AND secrets...
jobs:
  build:
    steps:
      - uses: actions/checkout@v4
        with:
          ref: ${{ github.event.pull_request.head.sha }}   # ...on the fork's code. RCE.
      - uses: some-org/some-action@main                    # mutable ref
      - run: echo "Title: ${{ github.event.pull_request.title }}"  # script injection
```

```yaml
# SAFE
on: pull_request                    # read-only token, no secrets for forks
permissions:
  contents: read                    # least privilege, declared explicitly
jobs:
  build:
    steps:
      - uses: actions/checkout@11bd71901bbe5b1630ceea73d27597364c9af683  # pinned SHA
      - env:
          TITLE: ${{ github.event.pull_request.title }}   # via env, not interpolated into the shell
        run: echo "Title: $TITLE"
```

**Check for:**
- `pull_request_target` or `workflow_run` that checks out untrusted code — the combination of fork code plus secrets is the critical one
- `${{ }}` interpolation of attacker-controllable fields (PR title, branch name, issue body, commit message) directly into `run:` — the expression is substituted before the shell sees it
- Third-party actions referenced by tag or branch instead of a commit SHA; tags are mutable
- `permissions:` not restricted (default may be write-all)
- Secrets echoed, passed to untrusted steps, or exposed to fork-triggered runs
- Self-hosted runners on public repositories — fork PRs get code execution on the infrastructure
- No required review or branch protection on the branch that deploys

---

## A03: Provenance, signing, and SBOM

- Generate an SBOM (CycloneDX or SPDX) as a build artifact, not as a one-off report
- Verify signatures before deploy: `cosign verify`, `npm audit signatures`, sigstore attestations
- Publish with provenance (`npm publish --provenance`, SLSA attestations) so consumers can verify which workflow and commit produced an artifact
- Pin container images by digest, not tag — a tag can be repointed after the review
- Keep a rollback path: an artifact whose signature fails verification should block the deploy, which only works when failing closed does not leave the team unable to ship the previous version

Continuous monitoring (Dependabot, Renovate, Snyk, `osv-scanner`,
`pip-audit`, `cargo audit`) matters more than a point-in-time audit — the
dependency was clean on the day it was reviewed.
