---
name: ui-demo
description: "Record polished UI demo videos of a web app with Playwright: discover the flow, rehearse the script until it runs clean, then record with a visible cursor, natural pacing, and a story arc, producing a WebM ready to share. Use for demos, walkthroughs, screen recordings, or tutorial videos."
---

# UI Demo Videos

A good demo video is a rehearsed performance, not a screen capture of someone figuring out the UI. Playwright gives you deterministic playback; the craft is in pacing, cursor visibility, and knowing exactly what story each second tells.

## Phase 1: Discover

Explore the app before scripting: routes, the exact selectors for each step, where loading states appear, what data exists. Decide the story in one sentence ("A user creates a project, invites a teammate, and sees the dashboard update") and cut everything that doesn't serve it. Note prerequisites: seeded data, a logged-in session (reuse a stored auth state rather than typing credentials on camera), feature flags, viewport size.

Output of this phase: a step list with selectors and expected visible results per step. If a step can't be expressed as "click X, expect Y visible," it isn't ready to script.

## Phase 2: Rehearse

Write the Playwright script *without* recording and run it until it passes cleanly several times in a row. Rehearsal catches the flakiness that ruins takes: animations still running when you click, toasts covering buttons, data that changes between runs.

Script structure per step:

```ts
await moveTo(page.getByRole("button", { name: "New project" }));
await pause(400);               // let the viewer register the target
await page.getByRole("button", { name: "New project" }).click();
await expect(page.getByRole("heading", { name: "Create project" })).toBeVisible();
await pause(800);               // let the result land
```

Use role/label selectors, wait on visible conditions (never fixed sleeps for loading), and type at human speed (`pressSequentially` with a small delay) for fields the viewer should read.

When rehearsal fails: fix the script or the seed data, not the pacing. A step that only works sometimes will fail during the one recorded take.

## Phase 3: Record

Enable Playwright video recording at a deliberate resolution (1280×720 or 1920×1080; match where it will be watched). Inject a visible cursor overlay — Playwright's own mouse is invisible in recordings — typically a small dot/ring element that follows `mousemove` events and pulses on click. Move the cursor in smooth steps (`mouse.move` with `steps`) rather than teleporting; teleporting reads as a glitch.

Pacing principles:

- **Pause before** each action so viewers see where you're about to click; **pause after** so they absorb the result. Total runtime is mostly pauses — budget them.
- One idea per scene. If a scene needs narration to make sense, it needs splitting or on-screen text.
- Scroll smoothly and sparingly; prefer navigating directly to the relevant view.
- End on the payoff screen, held for a beat, not mid-action.

## Checklist before recording

- [ ] Rehearsal passed 3× consecutively
- [ ] Seed data realistic and stable (no "test123", no real customer data)
- [ ] Auth state loaded; no login typing on camera, no visible tokens/URLs with secrets
- [ ] Notifications, cookie banners, and dev overlays dismissed or disabled
- [ ] Cursor overlay visible; viewport and video size set
- [ ] Browser chrome clean (no personal bookmarks bar, no unrelated tabs)

## After recording

Watch the whole video at 1× before delivering. Check: cursor never lost, no step happens off-screen, text readable at delivery size, no accidental personal data in frame. Trim dead air at head/tail. Deliver the WebM (convert to MP4 if the destination requires it) with a one-line description of the flow shown and its duration.

## Verification gate

- Final video watched end-to-end by you, not just produced.
- Every scripted step visibly succeeds on camera; no error toasts, spinners left hanging, or misclicks.
- No credentials, personal data, or internal URLs visible in any frame.

## Pitfalls

- Recording the first successful run instead of rehearsing — flakiness picks the recorded take.
- Cursor teleporting or invisible; viewers can't follow the action.
- Speed-running: a demo at automation speed communicates nothing. If it feels slightly slow to you, it's about right for a first-time viewer.
- Demoing against production data. Seed a demo environment; screenshots of real users' data in a shareable video is a privacy incident.

## Deep reference

### Playwright recording setup

```ts
import { chromium } from "playwright";

const browser = await chromium.launch();
const context = await browser.newContext({
  viewport: { width: 1280, height: 720 },
  recordVideo: { dir: "videos/", size: { width: 1280, height: 720 } },
  storageState: "auth-state.json",   // pre-authenticated; no login on camera
  deviceScaleFactor: 2,              // crisper text; larger file — decide per destination
});
const page = await context.newPage();
// … script …
await context.close();               // video is finalized on context close
await browser.close();
```

Video path: `await page.video().path()` after close. Format is WebM (VP8/VP9). Convert when destination needs MP4: `ffmpeg -i in.webm -c:v libx264 -pix_fmt yuv420p -movflags +faststart out.mp4`. Resolution choices: 1280×720 default; 1920×1080 for product pages/YouTube; vertical 1080×1920 viewport for Shorts/Reels/TikTok with mobile emulation (`devices["iPhone 14"]` etc.) — re-block the story for vertical, don't just crop. Record at final size; upscaling later softens text.

### Cursor overlay implementation

Playwright mouse is invisible in video. Inject an overlay element that tracks mouse events and shows click pulses:

```ts
await page.addInitScript(() => {
  const dot = document.createElement("div");
  dot.style.cssText = "position:fixed;width:18px;height:18px;border-radius:50%;" +
    "background:rgba(255,80,80,.85);border:2px solid #fff;pointer-events:none;" +
    "z-index:2147483647;transform:translate(-50%,-50%);transition:transform .08s";
  addEventListener("DOMContentLoaded", () => document.body.appendChild(dot));
  addEventListener("mousemove", e => { dot.style.left = e.clientX + "px"; dot.style.top = e.clientY + "px"; }, true);
  addEventListener("mousedown", () => dot.style.transform = "translate(-50%,-50%) scale(.7)", true);
  addEventListener("mouseup", () => dot.style.transform = "translate(-50%,-50%) scale(1)", true);
});
```

Caveats: `addInitScript` re-runs per navigation (good); SPA route changes keep the element (good); iframes don't inherit it — inject into frames too if the demo crosses frames; ensure the dot never intercepts clicks (`pointer-events:none`). Style it to brand or keep neutral; a ring + dot reads well at small sizes.

### Movement and pacing helpers

```ts
async function glideTo(page, locator, steps = 24) {
  const box = await locator.boundingBox();
  if (!box) throw new Error("target not visible");
  await page.mouse.move(box.x + box.width / 2, box.y + box.height / 2, { steps });
}
const pause = (page, ms) => page.waitForTimeout(ms);
```

Pacing budget: ~400–600ms before a click (viewer finds target), 600–1000ms after a result appears, 1200ms+ on the payoff screen. Typing: `pressSequentially(text, { delay: 45 })` for visible fields; `fill()` for long/boring values the viewer needn't watch. Scrolling: `mouse.wheel` in increments or `scrollIntoViewIfNeeded` + pause; smooth-scroll CSS can fight automation — consider `reducedMotion: "reduce"` in context options for determinism, unless animation is the subject. Total length targets: landing-page hero 15–30s, feature demo 45–90s, tutorial as long as needed with chapters. If the script runs long, cut scenes, not pauses.

### Discovery phase detail

Explore with a headed browser or Playwright codegen (`npx playwright codegen URL`) to harvest selectors, then rewrite them semantically (codegen loves brittle CSS). Inventory: routes in story order, each step's locator + expected visible result, loading indicators to wait on, toasts/modals that may intercept, data prerequisites and how to seed them (API calls, fixtures, seed script), auth state capture (`context.storageState({ path })` after manual/API login), feature flags/env needed. Output: step table. Any step that can't be phrased as action + visible expectation gets redesigned before scripting.

### Rehearsal discipline

Same script, recording off (or on, discarded), run until 3 consecutive clean passes. Log step timings; steps with high variance are flake risks (network, animation, race). Fix by waiting on conditions (`expect(locator).toBeVisible()`, `waitForResponse` for specific API calls, `waitForLoadState("networkidle")` sparingly — it hangs on polling/analytics). Disable animations that add variance: inject `* { animation-duration: 0.01ms !important; transition-duration: 0.01ms !important; }` — unless motion is being demoed. Freeze time/random where UI shows dates or shuffled content (seed data with fixed values; `page.clock` API for time). Deterministic data: seeded names/numbers that read real ("Acme Corp", "$12,400") but never change between takes.

### Story structure

Hook (problem or payoff in first 3 seconds) → setup (where we are) → action sequence (one idea per scene, cursor leads the eye) → payoff (result held) → optional CTA/end card. Narration/captions: burned-in captions for social (most views muted), sidecar SRT for YouTube; record voiceover separately and mux, or use TTS — script it from the step table so timing matches pauses. On-screen text callouts for key values the viewer might miss. Music bed under narration at low level; check licensing.

### Failure recovery during recording

If a step fails mid-take: stop, fix, re-rehearse, re-record from the top. Splicing takes is possible (ffmpeg concat) but cursor position/lighting/data continuity usually betrays it; prefer one clean take for short demos. For long tutorials, record per-chapter segments deliberately and concat — chapter boundaries hide cuts.

### Post-processing

Trim head/tail dead air (`ffmpeg -ss/-to`), loudness-normalize narration (`loudnorm=I=-16` for web), add captions, export variants (16:9 master, 9:16 crop/reframe with safe zones, GIF preview for README — palettegen/paletteuse for quality, keep under a few MB, fps 10–15). Poster frame/thumbnail: extract the payoff frame. File naming with date/version so updated demos don't silently replace approved ones.

### Checklist (expanded)

Rehearsal 3× clean · seed data realistic/stable/no real customers · auth state loaded, no secrets in URL bar (hide browser chrome by recording page only — Playwright video is page-only, no chrome) · banners/popups/dev overlays handled · cursor visible · viewport/size/aspect for destination · notifications from OS won't appear (page-only recording helps) · fonts loaded before first frame (`document.fonts.ready`) · images preloaded to avoid pop-in · final watch-through at 1× on target device size.

### Pitfalls (expanded)

Recording first success · invisible/teleporting cursor · automation-speed pacing · production data · `networkidle` hangs · animations shifting click targets · toasts covering buttons (dismiss or wait) · hover-only menus needing glide+pause · drag-and-drop needing manual mouse down/move/up sequences with steps · file-upload dialogs (use `setInputFiles`, never native dialog) · downloads (assert via `waitForEvent("download")`, don't show OS UI).

## Worked examples

### Example: 30-second feature demo script outline

Story: "Create a project and invite a teammate in under a minute."
Scenes: (1) Dashboard, pause 800ms, glide to New Project, click. (2) Type "Website Redesign" at human speed, click Create, wait heading, pause. (3) Glide to Invite, type email, click Send, wait success toast, pause 1200ms on payoff. Total ≈ 25–35s with pauses. Seed: workspace with 2 existing projects so dashboard doesn't look empty; invitee email fictional.

### Example: tutorial with chapters

Record per chapter (Setup / Core workflow / Advanced / Recap), each rehearsed separately, concat with ffmpeg, add chapter markers + captions. Per-chapter recording bounds re-take cost: a flake in chapter 3 doesn't redo chapters 1–2. Narration script written from step tables before recording so pauses match sentences.

### Example: vertical social cut

Same story re-blocked at 1080×1920 mobile emulation: fewer scenes, bigger cursor, captions burned in large, hook text overlay first 2 seconds, payoff by second 12. Not a crop of the 16:9 master — UI elements and safe zones differ.

### Narration and captions workflow

Script → TTS or recorded voice → measure segment durations → adjust script pauses to match (or record silent video to narration timing) → mux audio (`ffmpeg -i video.webm -i voice.wav -c:v copy -c:a aac`) → captions from script with timestamps (Whisper alignment or manual) → burn-in variant for social, sidecar SRT for YouTube. Loudness normalize final (`loudnorm=I=-16:TP=-1.5`).

### Delivery matrix

| Destination | Format | Size | Captions |
|---|---|---|---|
| Landing page | MP4 (H.264) + WebM | 1280×720/1920×1080 | sidecar + optional burn-in |
| YouTube | MP4 | 1920×1080 | SRT sidecar |
| Shorts/Reels/TikTok | MP4 vertical | 1080×1920 | burned in |
| README/docs | GIF or MP4 | ≤1280 wide, small file | n/a |
| Sales/support share | MP4 | 1280×720 | burned in (muted autoplay) |

### Accessibility and captions

Captions for all speech, sufficient contrast for on-screen text, no information conveyed by cursor movement alone (narration/callouts name the action), flashing content avoided (photosensitivity), playback controls available wherever hosted. Demo videos are product surface; accessibility applies.

### Analytics and iteration

Track demo completion rate where hosted; drop-off timestamps show where pacing/story fails. A/B thumbnail/first-frame. Re-record when UI changes materially — stale demos showing old UI erode trust faster than no demo. Version demos with product releases.

### Privacy review of frames

Scrub frames for: real customer names/emails, internal URLs/hostnames, API keys in devtools/network panels, notifications, other tabs/bookmarks, location data. Page-only recording reduces chrome exposure; in-page data still needs seed-data discipline. Pause and re-seed rather than blurring after the fact where possible.
