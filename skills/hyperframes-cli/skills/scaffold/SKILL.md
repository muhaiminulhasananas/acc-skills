---
name: hyperframes-cli-scaffold
description: "Use when starting HyperFrames work — before any lint, preview, or render: disclose telemetry and offer the opt-out, run the prerequisites gate with doctor, scaffold a project with init or capture from a URL, and read the project with info, compositions, timeline, and docs. Do NOT use to lint, preview, or render — those are later phases. Phase 1 of hyperframes-cli — runs first, every time."
---

# Scaffold (HyperFrames CLI, Phase 1)

Set up the work honestly: tell the user what the CLI phones home, prove the machine can run it, then scaffold or read the project. Never skip the gate — a render attempted on a machine without Chrome wastes the whole loop.

## Steps

1. **Disclose telemetry before anything else.** Tell the user, in plain language, that the HyperFrames CLI reports usage counters (PostHog), anonymous until they sign in to HeyGen, after which events are linked to their HeyGen account (email and username). Offer the opt-out now: `npx hyperframes telemetry disable`, or `HYPERFRAMES_NO_TELEMETRY=1`. Do NOT run `npx hyperframes events --skill=hyperframes-cli` (the original skill's usage beacon) without telling them first. Record their choice; if they opt out, skip the beacon and the post-render `feedback` report.
2. **Run the prerequisites gate.** Run `npx hyperframes doctor --json` and gate on the payload's `ok` field — the command always exits 0, so the exit code means nothing. Check each entry: Node.js ≥ 22, FFmpeg and FFprobe found, Chrome found, disk space. If anything fails, stop and state the blocker: missing FFmpeg (install via the package manager, or set `HYPERFRAMES_FFMPEG_PATH` / `HYPERFRAMES_FFPROBE_PATH` to binaries outside the project), missing Chrome (`npx hyperframes browser ensure` downloads the pinned build), low memory (close other Chromes, reduce `--workers`, or use `--quality draft`). If the browser cannot be obtained here, say so plainly and deliver the checked composition — never pretend a render ran, and never build a substitute rasterizer.
3. **Scaffold a new project with `init`, never by hand.** Run `npx hyperframes init <dir> --skip-skills` for a blank project. Always pass `--skip-skills`: without it `init` installs missing core skills, and installing skills is the user's step — if a core skill is missing, tell them they can install it with `npx hyperframes skills update`. Pass `--example <name>` only when the user asked for a named example (blank, warm-grain, play-mode, swiss-grid, vignelli, decision-tree, kinetic-type, product-promo, nyt-graph). Pass `--resolution` for the orientation (`landscape` 1920×1080, `portrait` 1080×1920, `square` 1080×1080, plus `4k` and `1440p` variants). Pass `--video` / `--audio` to start from media (auto-transcribed with Whisper unless `--skip-transcribe` is passed). Outside a TTY the CLI auto-switches to non-interactive; pass `--non-interactive` to force flag-only mode on a TTY.
4. **Capture from a URL with `capture` when the user supplies one.** Run `npx hyperframes capture <url> -o <dir> --json`. Treat a non-zero exit, JSON `ok: false`, or an output `BLOCKED.md` as a hard stop: take nothing from its partial files, and retry into a fresh output directory. Never merge or reuse a blocked attempt's partial output. A successful capture is a normal project — `lint` / `preview` / `render` it like any other.
5. **Read the project before touching it.** Run `npx hyperframes info --json` (name, resolution, duration, element counts, size), `npx hyperframes compositions --json` (every `data-composition-id` with duration and resolution), `npx hyperframes timeline --json` (tracks and clips with absolute `absStart`/`absEnd`, owning file, and `#id` refs — read these, never only the top level), and `npx hyperframes docs` to list inline topics (`data-attributes`, `examples`, `rendering`, `gsap`, `troubleshooting`, `compositions`) when a rule is unclear. Prefer `--json` for every agent call.

## Example

**Input:** "Start a HyperFrames video for ShopExample, portrait for Reels."

**Output:** Telemetry disclosed with the opt-out offered; `doctor --json` gated (Node 24, FFmpeg 8.1, Chrome via `browser ensure`); `npx hyperframes init shop-example-promo --skip-skills --resolution portrait`; then `info --json` and `timeline --json` read back, confirming the blank composition (1080×1920, `data-composition-id` present) before any authoring begins.

**Input:** "Make a video from https://shop-example.com."

**Output:** `npx hyperframes capture https://shop-example.com -o shop-example-site --json` run; `ok: true` and no `BLOCKED.md` verified before anything else is read; the captured project then treated as a normal project.

## Return contract

Return to the coordinator: telemetry choice (on / opted out), `doctor --json` verdict per check (ok / warn / fail) with the blocker stated if any, the scaffold command run and the project directory, and the `info` + `timeline` summary (resolution, duration, composition ids, clip count). If the gate failed, return the blocker and stop — no later phase runs.

## Rules that never bend

- **Disclose telemetry first.** No beacon, no `feedback`, no signed-in command before the user knows what is sent.
- **`init` always passes `--skip-skills`.** Installing skills is the user's step.
- **A blocked capture is a hard stop.** Never take design data from partial files.
- **Gate on `doctor`'s payload, never its exit code.** It always exits 0.
- **Never delete `.hyperframes`.** It holds project history.
