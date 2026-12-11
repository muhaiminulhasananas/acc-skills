# Reusable Templates — GitHub Actions Templates

Start from the closest template below and adapt it to the Phase 1 stack facts. Every template follows the fixed structure in the main skill: explicit triggers, least-privilege permissions, pinned actions, lockfile-keyed caching, frozen installs, a timeout on every job, and a failure-notification step. Replace the bracketed placeholders with the Phase 1 facts. Never deliver a template unchanged without checking each placeholder against Phase 1.

## 1. Node test + build

```yaml
name: ci
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: pnpm
      - run: pnpm install --frozen-lockfile
      - run: pnpm run lint
      - run: pnpm test
      - run: pnpm build
      - name: Upload coverage
        uses: codecov/codecov-action@v4
        with:
          files: ./coverage/lcov.info
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job test failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: swap `pnpm` for `npm` with `npm ci` and `cache: npm`, or `yarn` with `yarn install --frozen-lockfile` and `cache: yarn`, per Phase 1. The `cache:` input on `setup-node` keys on the lockfile hash; when Phase 1 found no lockfile, replace it with an explicit `actions/cache@v4` step and flag the missing lockfile in the handoff. The `lint` step is included only when Phase 1 found a lint script; otherwise drop it and say so in the handoff. The coverage upload is included only when the repo produces coverage output; private repos need a `CODECOV_TOKEN` secret (name only, added by the user) — public repos do not.

## 2. Node deploy to Vercel

```yaml
name: deploy
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: deploy-main
  cancel-in-progress: false
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: pnpm
      - run: pnpm install --frozen-lockfile
      - run: pnpm test
      - run: pnpm build
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job test failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
  deploy:
    needs: [test]
    if: github.ref == 'refs/heads/main'
    runs-on: ubuntu-latest
    timeout-minutes: 15
    environment: production
    permissions:
      contents: read
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: pnpm
      - run: pnpm install --frozen-lockfile
      - run: pnpm build
      - run: npx vercel deploy --prod --token="${{ secrets.VERCEL_TOKEN }}" --yes
        env:
          VERCEL_ORG_ID: ${{ secrets.VERCEL_ORG_ID }}
          VERCEL_PROJECT_ID: ${{ secrets.VERCEL_PROJECT_ID }}
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job deploy failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Secrets to add (names only): `VERCEL_TOKEN`, `VERCEL_ORG_ID`, `VERCEL_PROJECT_ID` — GitHub → Settings → Secrets and variables → Actions. This is the ShopExample deploy shape.

## 3. Android Gradle test + assembleRelease (ExampleApp shape)

```yaml
name: android-ci
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: android-ci-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-java@v4
        with:
          distribution: temurin
          java-version: "17"
          cache: gradle
      - run: ./gradlew testDebugUnitTest --no-daemon
      - run: ./gradlew assembleRelease --no-daemon
      - uses: actions/upload-artifact@v4
        with:
          name: app-release
          path: app/build/outputs/apk/release/*.apk
          retention-days: 7
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job test failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: no deploy job — the ExampleApp APK is built in AI Studio and delivered by hand, so there is no deploy target to gate on. Adjust `java-version` and the Gradle tasks to the Phase 1 facts. The `cache: gradle` input keys on the Gradle wrapper files.

## 4. Reusable workflow (workflow_call)

```yaml
name: reusable-test
on:
  workflow_call:
    inputs:
      node-version:
        required: false
        type: string
        default: "20"
    secrets:
      NPM_TOKEN:
        required: true
permissions:
  contents: read
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: ${{ inputs.node-version }}
          cache: pnpm
      - run: pnpm install --frozen-lockfile
      - run: pnpm test
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job test failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Caller workflow (in the calling repo, `.github/workflows/ci.yml`):

```yaml
name: ci
on:
  push:
    branches: [main]
jobs:
  call-test:
    uses: <owner>/<repo>/.github/workflows/reusable-test.yml@v1
```

Note: the caller pins the reusable workflow to a tag or SHA in real use (`@v1` or a commit SHA), never to a moving branch, when the workflow is shared across repos. The `secrets:` block in `workflow_call` declares every secret the reusable workflow needs (`NPM_TOKEN` here); the caller passes each one as `secrets: NPM_TOKEN: ${{ secrets.NPM_TOKEN }}`. When the reusable workflow lives in the same repo, the caller uses the local form instead:

```yaml
jobs:
  call-test:
    uses: ./.github/workflows/reusable-test.yml
    with:
      node-version: "20"
    secrets:
      NPM_TOKEN: ${{ secrets.NPM_TOKEN }}
```

The local form needs no version pin (it reads the file from the same checkout).

## 5. Scheduled health check

```yaml
name: health-check
on:
  schedule:
    - cron: "0 8 * * *"
  workflow_dispatch:
permissions:
  contents: read
jobs:
  check:
    runs-on: ubuntu-latest
    timeout-minutes: 10
    steps:
      - uses: actions/checkout@v4
      - uses: actions/setup-node@v4
        with:
          node-version: "20"
          cache: pnpm
      - run: pnpm install --frozen-lockfile
      - run: pnpm test
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job check failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Note: the `cron` time is UTC. Convert the user's Asia/Dhaka time to UTC before writing it (08:00 Asia/Dhaka is 02:00 UTC).

## 6. GitLab CI twin (Node test + build)

The GitLab twin of template 1. Same stages, same commands, GitLab variables in place of GitHub secrets.

```yaml
stages:
  - test
  - build

test:
  stage: test
  image: node:20
  cache:
    key:
      files:
        - pnpm-lock.yaml
    paths:
      - .pnpm-store
  script:
    - pnpm install --frozen-lockfile
    - pnpm test
  rules:
    - if: $CI_PIPELINE_SOURCE == "push"
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"

build:
  stage: build
  image: node:20
  cache:
    key:
      files:
        - pnpm-lock.yaml
    paths:
      - .pnpm-store
  script:
    - pnpm install --frozen-lockfile
    - pnpm build
  rules:
    - if: $CI_PIPELINE_SOURCE == "push"
    - if: $CI_PIPELINE_SOURCE == "merge_request_event"
```

Differences from the GitHub version, stated in every handoff: GitLab uses `rules:` instead of `on:` triggers, and GitLab caching uses `cache: key: files:` instead of `actions/cache`. A deploy stage adds `environment: production` and the same branch rule (`- if: $CI_COMMIT_BRANCH == "main"`).

## 7. Matrix test (Node, multiple versions)

Tests the same code against several Node versions in parallel. Use when the user asks for multi-version testing or the repo supports more than one Node version.

```yaml
name: matrix-test
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: matrix-test-${{ github.ref }}
  cancel-in-progress: true
jobs:
  test:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    strategy:
      matrix:
        node-version: [18.x, 20.x]
      fail-fast: true
    steps:
      - uses: actions/checkout@v4
      - name: Use Node.js ${{ matrix.node-version }}
        uses: actions/setup-node@v4
        with:
          node-version: ${{ matrix.node-version }}
          cache: pnpm
      - run: pnpm install --frozen-lockfile
      - run: pnpm run lint
      - run: pnpm test
      - name: Upload coverage
        uses: codecov/codecov-action@v4
        with:
          files: ./coverage/lcov.info
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job test failed on Node ${{ matrix.node-version }}: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: the matrix is bounded — at most 3 versions unless the user asked for more, and the versions come from Phase 1 (engines field, README, or the user), never invented. `fail-fast: true` is the default; set it to `false` only when the user wants every version's result even after one fails. The lint and coverage steps follow the template 1 notes (drop them when the repo has no lint script or no coverage output).

## 8. Matrix build (Python, multiple OS and versions)

The Python equivalent of template 7, across operating systems and Python versions. Use when the repo is Python and the user asks for multi-OS or multi-version testing.

```yaml
name: python-matrix
on: [push, pull_request]
permissions:
  contents: read
concurrency:
  group: python-matrix-${{ github.ref }}
  cancel-in-progress: true
jobs:
  build:
    runs-on: ${{ matrix.os }}
    timeout-minutes: 20
    strategy:
      matrix:
        os: [ubuntu-latest, macos-latest, windows-latest]
        python-version: ["3.10", "3.11", "3.12"]
      fail-fast: true
    steps:
      - uses: actions/checkout@v4
      - name: Set up Python ${{ matrix.python-version }}
        uses: actions/setup-python@v5
        with:
          python-version: ${{ matrix.python-version }}
      - name: Install dependencies
        run: |
          python -m pip install --upgrade pip
          pip install -r requirements.txt
      - name: Run tests
        run: pytest
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job build failed on ${{ matrix.os }} / Python ${{ matrix.python-version }}: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: the short `on: [push, pull_request]` form is expanded to the explicit branch-scoped form from the fixed structure when the workflow is delivered (Phase 2 writes triggers explicitly, per the main skill). The OS and Python-version lists come from Phase 1; the default above is 3 OS × 3 versions = 9 jobs, so shrink it (fewer OS or versions) when the user did not ask for the full grid — every extra combination costs runner minutes. `pip install -r requirements.txt` is replaced with the project's real install (Poetry, `pip install -e .`) per Phase 1.

## 9. Docker build and push to GHCR

Builds the container image and pushes it to the GitHub Container Registry. Use when the repo has a `Dockerfile` and the user asks for an image build or a registry push.

```yaml
name: docker-build-push
on:
  push:
    branches: [main]
    tags: ["v*"]
  pull_request:
    branches: [main]
env:
  REGISTRY: ghcr.io
  IMAGE_NAME: ${{ github.repository }}
permissions:
  contents: read
  packages: write
concurrency:
  group: docker-${{ github.ref }}
  cancel-in-progress: true
jobs:
  build:
    runs-on: ubuntu-latest
    timeout-minutes: 30
    steps:
      - uses: actions/checkout@v4
      - name: Log in to Container Registry
        uses: docker/login-action@v3
        with:
          registry: ${{ env.REGISTRY }}
          username: ${{ github.actor }}
          password: ${{ secrets.GITHUB_TOKEN }}
      - name: Extract metadata
        id: meta
        uses: docker/metadata-action@v5
        with:
          images: ${{ env.REGISTRY }}/${{ env.IMAGE_NAME }}
          tags: |
            type=ref,event=branch
            type=ref,event=pr
            type=semver,pattern={{version}}
            type=semver,pattern={{major}}.{{minor}}
      - name: Build and push
        uses: docker/build-push-action@v5
        with:
          context: .
          push: ${{ github.event_name != 'pull_request' }}
          tags: ${{ steps.meta.outputs.tags }}
          labels: ${{ steps.meta.outputs.labels }}
          cache-from: type=gha
          cache-to: type=gha,mode=max
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job build failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: `packages: write` is the one permission this template adds — it is the minimum the push needs, and it is named in the handoff. The push is guarded so a pull request builds the image but never pushes it (`push: ${{ github.event_name != 'pull_request' }}`); the original pattern pushed unconditionally, which would publish images from unreviewed PR code. `GITHUB_TOKEN` is the built-in token, not a secret the user must add. `cache-from` / `cache-to: type=gha` reuses the GitHub Actions cache for image layers.

## 10. Security scan (Trivy + Snyk, SARIF upload)

Scans the repo for vulnerabilities on every push and weekly on a schedule, and uploads the results to GitHub's Security tab. Use when the user asks for a security scan or a vulnerability check.

```yaml
name: security-scan
on:
  push:
    branches: [main]
  pull_request:
    branches: [main]
  schedule:
    - cron: "0 2 * * 1"
  workflow_dispatch:
permissions:
  contents: read
  security-events: write
concurrency:
  group: security-scan-${{ github.ref }}
  cancel-in-progress: true
jobs:
  security:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    steps:
      - uses: actions/checkout@v4
      - name: Run Trivy vulnerability scanner
        uses: aquasecurity/trivy-action@0.28.0
        with:
          scan-type: "fs"
          scan-ref: "."
          format: "sarif"
          output: "trivy-results.sarif"
      - name: Upload Trivy results to GitHub Security
        uses: github/codeql-action/upload-sarif@v3
        with:
          sarif_file: "trivy-results.sarif"
      - name: Run Snyk Security Scan
        uses: snyk/actions/node@0.4.0
        env:
          SNYK_TOKEN: ${{ secrets.SNYK_TOKEN }}
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job security failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: `security-events: write` is required for the SARIF upload and is the minimum for it — without it the upload fails with a permissions error, so Phase 3 checks for it. The Snyk step is included only when the user asked for Snyk (it needs a `SNYK_TOKEN` secret, name only, added by the user); Trivy alone is the default. The weekly schedule (`0 2 * * 1`, Monday 02:00 UTC) catches new vulnerabilities in dependencies even when no code changed. For a Python repo replace `snyk/actions/node@0.4.0` with `snyk/actions/python@0.4.0` per Phase 1.

## 11. Deploy to Kubernetes (EKS, OIDC)

Deploys to a Kubernetes cluster on AWS EKS. Use when the repo has `k8s/` manifests and the user names the cluster.

```yaml
name: deploy-k8s
on:
  push:
    branches: [main]
  workflow_dispatch:
permissions:
  contents: read
  id-token: write
concurrency:
  group: deploy-k8s-main
  cancel-in-progress: false
jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    environment: production
    steps:
      - uses: actions/checkout@v4
      - name: Configure AWS credentials
        uses: aws-actions/configure-aws-credentials@v4
        with:
          role-to-assume: ${{ secrets.AWS_ROLE_TO_ASSUME }}
          aws-region: ap-southeast-1
      - name: Update kubeconfig
        run: |
          aws eks update-kubeconfig --name production-cluster --region ap-southeast-1
      - name: Deploy to Kubernetes
        run: |
          kubectl apply -f k8s/
          kubectl rollout status deployment/my-app -n production
          kubectl get services -n production
      - name: Verify deployment
        run: |
          kubectl get pods -n production
          kubectl describe deployment my-app -n production
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job deploy failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: credentials use OIDC (`id-token: write` + `role-to-assume`), not long-lived AWS keys — the original pattern used static `AWS_ACCESS_KEY_ID` / `AWS_SECRET_ACCESS_KEY` secrets, which stay valid if leaked; OIDC issues a short-lived token per run. The static-key form is the fallback only when the user's AWS account has no OIDC provider, and the handoff must say so. The cluster name, region, namespace, and deployment name come from Phase 1 (the `k8s/` manifests and the user), never from the example values above. `rollout status` blocks until the rollout finishes or fails, so a bad deploy fails the job instead of passing silently. The deploy job has no `needs:` here because this template deploys on its own; when it follows a test/build workflow, Phase 2 adds `needs: [test]` and the branch gate from the fixed structure.

## 12. Tag-triggered production deploy with approval gate

Deploys only when the user pushes a version tag (`v1.2.3`), behind the `production` environment approval gate, and notifies on success. Use when the user asks for release deploys or production approval gates.

```yaml
name: deploy-production
on:
  push:
    tags: ["v*"]
  workflow_dispatch:
permissions:
  contents: read
concurrency:
  group: deploy-production
  cancel-in-progress: false
jobs:
  deploy:
    runs-on: ubuntu-latest
    timeout-minutes: 20
    environment:
      name: production
      url: https://app.example.com
    steps:
      - uses: actions/checkout@v4
      - name: Deploy application
        run: |
          echo "Deploying to production..."
          # Deployment commands here, per Phase 1 (Vercel, server, or Play track)
      - name: Notify Slack
        if: success()
        uses: slackapi/slack-github-action@v1
        with:
          webhook-url: ${{ secrets.SLACK_WEBHOOK }}
          payload: |
            {
              "text": "Deployment to production completed successfully!"
            }
      - name: Notify on failure
        if: failure()
        run: |
          echo "Job deploy failed: ${{ github.server_url }}/${{ github.repository }}/actions/runs/${{ github.run_id }}" >> "$GITHUB_STEP_SUMMARY"
```

Notes: the `environment` block is the approval gate — GitHub holds the run until a reviewer approves it in the `production` environment settings; Phase 4 confirms the environment and its reviewers exist before handover. The `url:` is the real app URL from Phase 1, never the example URL above. The Slack step runs only on success and only when the user approved Slack as the destination by name — otherwise drop it and keep the summary failure step. The deploy commands themselves come from Phase 1 (the same Vercel / server / Play commands the other templates use); this template only adds the tag trigger and the gate around them.
