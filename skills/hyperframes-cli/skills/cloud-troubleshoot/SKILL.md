---
name: hyperframes-cli-cloud-troubleshoot
description: "Use when local rendering is not the answer or something failed — sign in and render in the HeyGen cloud, deploy Lambda or Cloud Run rendering, check usage and upgrade the CLI, use project history, or work through the failure table for Chrome, heavy pages, blank codecs, slow renders, blocked captures, and tight disk. Do NOT use for local rendering — that is the preview-render phase. Phase 5 of hyperframes-cli — runs when local rendering is not the answer, or when something fails."
---

# Cloud-Troubleshoot (HyperFrames CLI, Phase 5)

Spend the user's money only with approval, and fix what broke instead of working around it. Cloud rendering is the answer to "render without local Chrome/FFmpeg/AWS" — Lambda and Cloud Run only when the user owns that infrastructure.

## Steps

1. **Sign in before any cloud path.** Run `npx hyperframes auth login` (OAuth 2.0 + PKCE, opens the browser) or `auth login --api-key` for CI/headless (pipe the key: `echo "$HEYGEN_API_KEY" | npx hyperframes auth login --api-key`). Check `npx hyperframes auth status`: exit 0 means signed in and verified; exit 1 means not signed in — the normal offline state, not a command failure. Never paste, print, or store an API key in chat or in a file; keys resolve via env var or the `~/.hyperframes/credentials` store. `auth logout` clears the stored credential.
2. **Render in the cloud only with approval and the cost stated.** Run `npx hyperframes cloud render` (zip, upload, render on HeyGen infrastructure, download). On a paid plan the final render is `cloud render --fps <data-fps> --quality high -o <path>` (cloud defaults to 30 fps and `standard` quality; `high` is local `delivery`'s equivalent). On Free, render locally unless the user asks for cloud. A fractional frame rate, or a frame that is not 16:9, 9:16, or 1:1, renders locally. If the cloud render is refused or fails, render locally and tell the user why. Use `--dry-run --json` first to inspect the archive (200 MB limit, compressed size, ten largest files) without authenticating, uploading, or spending credits; add narrow `.hyperframesignore` rules for generated outputs only — never ignore `index.html`, a composition, fonts, images, audio, video, scripts, or manifests merely because they are large. Pass `--idempotency-key "$(uuidgen)"` so a retry cannot bill twice (the zip upload is not idempotent). Use `--no-wait` with `--callback-url` for fire-and-forget, and `cloud get <render_id>` / `cloud list` / `cloud delete` to manage renders.
3. **Use Lambda only when AWS ownership is explicit.** Run `npx hyperframes lambda deploy` (needs AWS credentials, AWS SAM CLI, `bun`), then `lambda render ./my-project --width 1920 --height 1080 --wait`, then `lambda destroy` when done. Use `--output-resolution 4k` to supersample — setting `--width 3840 --height 2160` against a 1920-authored composition silently produces 1080p. For batches, `lambda render-batch` with a JSONL file (each line needs a non-empty `outputKey`); `--dry-run` prints `would-invoke` rows without calling AWS. `lambda destroy` leaves the S3 bucket (`Retain`) — delete it manually if the storage should go too. Do not re-issue `lambda render` blindly on a non-retryable error (`ChromeBinaryUnavailableError`, `FFMPEG_VERSION_MISMATCH`, `PLAN_HASH_MISMATCH`): re-deploy instead.
4. **Use Cloud Run only when GCP ownership is explicit.** Run `npx hyperframes cloudrun deploy --project <gcp-project> --region us-central1` (needs authenticated `gcloud`, billing enabled, Terraform 1.5+, Docker or Cloud Build), then `cloudrun render ./project --width 1920 --height 1080 --wait`, then `cloudrun destroy`. Both render commands require `--width` and `--height`; formats are `mp4`, `mov`, `png-sequence`, `webm`. Do not rely on `--strict-variables` for `cloudrun render-batch` — it accepts the flag but does not validate batch rows; validate the JSONL variable objects against the composition schema before dispatch.
5. **Check usage and upgrade deliberately.** Run `npx hyperframes usage --json` at the start of a video workflow and again before rendering; report the window (`usedPercent`, `remainingPercent`, `resetsAt`) or the unknown state (`status: "unknown"`, token-free `reason`) without guessing allowance — usage is a snapshot, it does not reserve allowance or estimate the next video's cost. Run `npx hyperframes upgrade --check --json` to compare versions; pass a `_meta.updateNotice` to the user once per conversation, in your own words, at a natural pause — updating is theirs to decide. For a project's pinned scripts, run `npx hyperframes@latest upgrade --project` (always unpinned, or the project stays frozen).
6. **Work the failure table before inventing a workaround.** Chrome missing or won't start: `npx hyperframes browser ensure`; `doctor --json` always exits 0, gate on `.ok`. A heavy page not ready in time: raise `--timeout` on `check` or `snapshot`. An unusual codec looks blank: keep `--proxy` on (the default). Render slow on Linux: the summary's second line says `screenshot` + `software gpu` — the slow path. `capture` fails or writes `BLOCKED.md`: take nothing from its partial files; retry into a new `-o` folder. Disk tight: `clean --dry-run`, then `clean`; never delete `.hyperframes` (it holds history). If Chrome dies instantly inside an agent sandbox (macOS seatbelt blocks Chromium's Mach port bootstrap), that is a host-level block, not a HyperFrames problem: state the blocker, deliver the checked composition, and render via `--docker`, cloud, or the user — never build a substitute rasterizer.
7. **Run `benchmark` to pick the fastest acceptable preset.** Run `npx hyperframes benchmark` (5 preset configurations, default 3 runs each) and report render speed vs output file size. It finds the fastest acceptable preset for the machine; it is not a single-render stage breakdown.

## Example

**Input:** "Render this in the cloud — my machine can't handle it."

**Output:** `auth status` checked (signed in, paid plan shown); cost stated and approval obtained; `cloud render --dry-run --json` inspected the archive (under 200 MB); `cloud render --fps 30 --quality high -o out.mp4 --idempotency-key <uuid>` run; output downloaded and verified with `ffprobe`; if refused, local render with the reason told.

**Input:** "Render fails with a Chrome error."

**Output:** `doctor --json` run and gated on `.ok`; Chrome entry failed; `browser ensure` run to fetch the pinned build; `doctor` re-run; render retried only after the gate passed — the failure table followed, no workaround invented.

## Return contract

Return to the coordinator: auth state (signed in / offline, billing snapshot), the cloud path chosen and why (cloud / lambda / cloudrun / local) with the approval obtained and cost stated, the render result (render id, output, verification), the `usage --json` snapshot, and any failure with the table row applied and its outcome. If a blocker cannot be fixed here (sandbox Chrome block, missing credentials), return the blocker and the handover (docker, cloud, or the user) — never a substitute rasterizer.

## Rules that never bend

- **Every cloud render needs approval first, with the cost stated.** On Free, render locally unless asked.
- **Never paste, print, or store an API key.** Keys resolve via env var or the credentials store.
- **Pass `--idempotency-key` on cloud renders.** A blind retry bills twice.
- **Never delete `.hyperframes`.** It holds project history.
- **Never build a substitute rasterizer.** On a blocked-browser host the deliverable is the checked composition plus the blocker note.
- **Never ignore an asset merely because it is large.** `.hyperframesignore` takes only verified-unneeded generated outputs.
