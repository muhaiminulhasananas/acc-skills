---
name: hyperframes-cli-preview-render
description: "Use when a HyperFrames composition is ready to be seen or shipped — open it in Studio with preview, play it through the lightweight player, render it locally or in Docker, run batch renders from variables, verify the output file, share it for review, publish it, or send feedback after a verified render. Do NOT use to fix check failures or edit the timeline — preview and render only. Phase 4 of hyperframes-cli — runs after checks pass and the user approves."
---

# Preview-Render (HyperFrames CLI, Phase 4)

Show the video, then ship it — in that order. Preview is the review surface; render happens only after the user approves. Passing checks alone is not a reason to render.

## Steps

1. **Open Studio with `preview` and hand over the project URL.** Run `npx hyperframes preview --background` (explicit persistent session; bare `preview` auto-creates one in a non-TTY agent shell). Verify the printed URL returns HTTP 200, keep it alive for the whole review, and stop it explicitly with `npx hyperframes preview --stop` afterward. Hand over the Studio project URL, never the source `index.html` path: `http://localhost:<port>/#project/<project-name>` with the actual port and project directory name. A dead URL has one of two causes — the `#project/<project-name>` hash is missing, or the server is not actually running — check both before handing it back. The desktop app cannot edit a project while its preview runs; `npx hyperframes open` stops the background preview before handing the project over.
2. **Answer "change this" with Studio context, never a screenshot guess.** Run `npx hyperframes preview --context --json --context-fields selection` to get the selected element's source file, composition path, timeline time, `data-hf-id` / selector target, bounding box, text content, and thumbnail URL. Prefer `selection.target.hfId` when present; fall back to `selection.target.selector` only when no stable `data-hf-id` exists. If `selection` is `null`, check `errors.selection.code`: `no-selection` means ask the user to click the element in Studio and rerun; `preview-not-running` means start Studio first; `ambiguous-preview-server` means rerun with one listed `--port`. Ask only for the slices needed (`selection`, `lint`); use `--context-detail full` only when the edit genuinely needs computed styles or editable text-field metadata.
3. **Use `play` when Studio is heavier than needed.** Run `npx hyperframes play` (port 3003) to serve the composition through the embeddable `<hyperframes-player>` web component — no editor, no panels. It reports a plain `http://localhost:<port>` URL with no `#project/<name>` fragment. Use it for a preview link or a quick watch.
4. **Render locally only after approval.** Run `npx hyperframes render --quality looks -o out.mp4` (`draft` while iterating, `looks` for the first real encode, `delivery` for final delivery). Default output is timestamped (`renders/<project>_<YYYY-MM-DD>_<HH-MM-SS>.mp4`) so runs never clobber each other; pass `--output` for a stable name. Use `--docker` for byte-identical output across hosts, `--format webm` for transparent WebM, `--format gif` for inline autoplay (fps capped at 30, prefer `--fps 15`, no audio), `--format png-sequence` for AE/Nuke/Fusion ingest, and `--format hls` for an HLS VOD directory. Render a specific sub-composition with `-c compositions/intro.html`. A 30 s film renders in a minute or two — run it in the foreground; detach only a render longer than the tool timeout (`HYPERFRAMES_RENDER_DETACHED=1`, own group, output to a log) and wait with `until grep -qE 'Render (complete|failed)' render.log; do sleep 5; done` — never `pgrep -f`, which matches its own loop. Read the summary's second line: `screenshot` + `software gpu` on Linux means the slow path (BeginFrame did not run).
5. **Run batch renders from variables.** Declare the schema on the composition root with `data-composition-variables` (a JSON array of `{id, type, label, default}`), then run `npx hyperframes render --batch rows.json --output "renders/{name}.mp4" --strict-variables` (`rows.json` holds an array of variable objects, or an object with a `rows` array). Never combine `--batch` with `--variables` or `--variables-file`. The command writes `manifest.json` in the output directory; completion means no failed rows and every output exists, is non-empty, and has a plausible duration. `--batch-fail-fast` stops scheduling after the first failure; without it independent rows keep running.
6. **Verify the output before calling it done.** Confirm the file is non-empty and its `ffprobe` duration matches the root `data-duration`, then look at decoded frames. A code read is never a PASS. If the output is wrong, return to the check phase — do not re-render blindly.
7. **Share for review only with explicit consent.** Run `npx hyperframes share --public` only when the user explicitly wants anyone with the link to access the review; first sign in with `npx hyperframes auth login`. Other first-share choices are `--team`, `--invite-only`, and `--private`. Read `hyperframes share --status --json`: `ready: true` is required before calling the video ready to watch. Re-running `share` retrieves the existing link; `share --update` explicitly renders and uploads changed content.
8. **Publish and send feedback.** Run `npx hyperframes publish` to upload the project's source and return a stable hosted URL (private by default; `--public` allows anyone with the URL to view it; `--yes` skips only the confirmation prompt). After a verified render, send one `feedback --rating <0-10>` (plus a `--comment` for anything the user asked for that HyperFrames cannot do) — unless telemetry is off or the user opted out. For a bug or friction, capture the reproduction packet first: rerunnable command (relative paths only), expected vs actual, exact error (absolute paths stripped from stack traces), outcome, workaround, and a `COMPOSITION_STRUCTURE:` block for a rating ≤ 7 visual defect. Feedback goes to a public channel — redact absolute paths, user and project names in paths, secrets, and credentials. Use `--file-issue` only with consent: it publishes a minimal reproduction to a public URL.

## Example

**Input:** "Show me the ShopExample promo and render it if it looks good."

**Output:** `preview --background` opened, URL verified 200, Studio link `http://localhost:3002/#project/shop-example-promo` handed over; the user reviewed and approved; `render --quality looks -o out.mp4` run; output verified non-empty with `ffprobe` duration matching `data-duration`; decoded frames read; one `feedback --rating 10` sent.

**Input:** "Render this template for 50 names."

**Output:** Variables declared on the composition root; `rows.json` written with 50 rows; `render --batch rows.json --output "renders/{name}.mp4" --strict-variables` run; `manifest.json` checked — no failed rows, every output non-empty with a plausible duration.

## Return contract

Return to the coordinator: the preview URL handed over (with the `#project/<name>` hash) and its HTTP 200 check, the Studio context used for any deictic edit, the render command run with quality/format/output, the verification result (file size, `ffprobe` duration vs `data-duration`, frames read), the share/publish URL if any, and the `feedback` rating sent. If the user has not approved, return the preview URL and stop — no render.

## Rules that never bend

- **Never render merely because checks pass.** Preview first, wait for approval, then render.
- **Never claim a render ran here.** Only a verified output file counts.
- **Share only with explicit consent.** `--yes` is not audience consent.
- **Feedback goes to a public channel.** Redact paths, names, secrets, and credentials.
- **A code read is never a PASS.** Decoded frames are read after every render.
