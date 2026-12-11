---
name: claude-code-video-toolkit
description: "Use when the user wants a video made or edited with AI tools — a promo, explainer, product demo, sprint review, talking-head video, social short, or parody short — from brief to finished MP4: script and shot list, AI-generated footage and images, voiceover and music, composition in Remotion, HyperFrames or moviepy, render, quality check and publish. Do NOT use for animating a live website (use frontend-design), for a single quick media conversion with no video project around it (run ffmpeg directly), or for downloading or reusing someone else's video (copyright and platform rules put that out of scope)."
---

# Claude Code Video Toolkit (Muse)

Take a video from one sentence to a finished MP4: the agent writes the script, generates the voiceover, music and visuals, composes the scenes, renders, checks the render, and hands over a file that plays. This is a Muse-native rebuild of Digital Samba's `claude-code-video-toolkit` (MIT), restructured into five phases with fixed budgets, verification gates and an approval gate before anything leaves the machine. The original assumes Claude Code plus a cloned repo, `uv`, and cloud-GPU endpoints with API keys. This version routes first to what is actually connected here — the Runway connector for AI footage, voice and music, FFmpeg in this VM for media work, and the local Remotion / HyperFrames / moviepy skills for composition — and treats the original's Modal/RunPod path as an optional route that needs keys and setup the user does not have yet.

## The pipeline

```
brief → NARRATE → SCORE → GENERATE → COMPOSE → RENDER → REVIEW → publish
```

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Brief & plan | `skills/brief-plan/SKILL.md` | Brief, template and brand, acts, script, shot list, `project.json`, cost and time budgets |
| 2. Generate assets | `skills/generate-assets/SKILL.md` | AI footage and images (Runway first; LTX-2/FLUX/Qwen-image via cloud GPU only if set up), identity rules, contact-sheet every clip |
| 3. Audio | `skills/audio/SKILL.md` | Voiceover, music, sound effects, audio-anchored timelines, ducking, captions |
| 4. Compose & render | `skills/compose-render/SKILL.md` | Remotion / HyperFrames / moviepy composition, design rules, FFmpeg prep and platform exports |
| 5. Review & publish | `skills/review-publish/SKILL.md` | QC gates, contact-sheet critique (max 3 rounds), publish only with explicit approval |

Dispatch: one `subagent.spawn` per phase, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; phase 2 and phase 3 may overlap once the shot list exists, because audio durations anchor the scene timing. A subagent's "success" report is never evidence on its own — read the files it wrote, the check output, and the render report before the next phase starts.

## Project state — one file, always current

Every video project lives in `~/workspace/video-projects/<name>/` and carries a `project.json`:

```json
{
  "name": "shop-example-promo",
  "phase": "assets",
  "format": "9:16",
  "fps": 30,
  "duration_s": 30,
  "brand": "shop-example",
  "language": "bn",
  "scenes": [{ "id": "01-title", "vo_file": "audio/scenes/01-title.mp3", "vo_duration_s": 4.2, "status": "planned" }],
  "budget": { "runway_credits": 50, "max_rerolls_per_clip": 2, "max_critique_rounds": 3 },
  "sessions": []
}
```

Phase values: `planning → assets → audio → editing → rendering → review → complete`. The phase advances only when its gate passes (see each sub-skill). If the user edited files outside the conversation, reconcile intent against what exists on disk before overwriting anything — never hand-edit back a change the user made.

## Tool map (Muse)

- **Runway connector** (`/opt/hatch/bin/runway-mcp`): `generate_video`, `generate_multishot_video`, `generate_product_marketing_video`, `edit_video`, `expand_video`, `upscale_video`, `remove_video_background`, `generate_image`, `generate_music`, `generate_sound_effect`, `generate_speech`. Media calls ask the user for approval on every call and spend Runway credits — run `show_plans_and_credits` first when a request may exceed the balance, and check `get_task` before reporting any generation as done. Never repeat a failed or timed-out generation without checking `get_task` or `list_recent` first.
- **FFmpeg 8.1 in this VM**: conversion, trim, concat, resize, compression, audio extraction, subtitles burn-in, platform exports. Verify with `ffmpeg -version` before any media phase.
- **Composition**: `remotion-best-practices` for long-form, design-heavy video; `hyperframes-cli` for HTML-composition video; `moviepy` (Python, PIL text overlays) for sub-30 s spots and deterministic text on AI footage. Never apply one framework's rules to another.
- **Design**: the video-design rules inside `skills/compose-render/SKILL.md` — colour by act, one data accent, five type sizes, contact-sheet critique. `frontend-design` is a web skill; it does not decide how a video looks.
- **Transcripts**: `video-transcript-downloader` covers only the user's own content and study material.

## Budgets — fixed before generation starts

| Budget | Default cap | What happens at the cap |
|---|---|---|
| Re-rolls per AI clip | 2 | Keep the best take, or cut the shot; do not keep generating |
| Critique rounds | 3 | Ship the best render, list the remaining flaws plainly |
| Music variations | 4 | Pick the best of the four, do not generate more |
| Voiceover takes per scene | 3 | Keep the best take, fix the rest with phonetic spelling or an edit |
| Cloud-GPU spend (if that route is used) | Stated per project, in dollars | Stop and ask before spending past it |

No budget is ever raised silently. State the cost before spending it: Runway credits from `show_plans_and_credits`, cloud-GPU dollars from the original's per-tool table (LTX-2 clip ~$0.23, voiceover ~$0.01, image ~$0.02).

## Worked examples

**Example 1 — ShopExample promo, 9:16.** Input: "Make a 30-second promo for ShopExample — fashion first, then medicine, then gadget accessories, 9:16 for Reels." Output: brief-plan writes `project.json` (format 9:16, 1080×1920, 30 fps, 3 acts, one per category, brand colours from the ShopExample brand); generate-assets produces 3 Runway clips (one per act) plus a title card image, each contact-sheeted; audio generates a Bengali voiceover per scene and an upbeat-tech music bed ducked to 15% under the voice; compose-render builds it in Remotion with one left edge for every title and the brand colour only on the narrated item; review-publish runs the QC gates, fixes the top three findings, renders `out/shop-example-promo.mp4`, verifies it with `ffprobe` (non-empty, 30 s, 1080×1920), and hands over the file. Nothing is posted anywhere without the user asking for that.

**Example 2 — HSC Chemistry explainer in Bengali.** Input: "Explain periodic trends in a 60-second video for my Chemistry exam." Output: brief-plan writes the script in Bengali (exam preparation is always in Bengali), with every number checked against the source chapter; generate-assets makes a chart scene and one b-roll clip; audio generates Bengali narration first so scene durations come from the real audio; compose-render puts deterministic text on screen with moviepy + PIL (AI models garble Bengali letterforms, so no generated frame carries text); review-publish checks that every spoken number matches the on-screen number before the render is handed over.

**Example 3 — fix an existing video.** Input: "This clip freezes halfway through and the music drowns the voice." Output: review-publish diagnoses first (ffprobe the file, find the frozen stretch, measure loudness), compose-render fixes with FFmpeg (trim or replace the frozen frames, re-mix music to 15% under voice), and the fixed file is verified by watching the repaired stretch — never by reading the command again.

## Routing — what this skill does NOT do

- **AI-generated footage** is Runway here; the original's LTX-2/FLUX/Qwen-image route needs a Modal or RunPod endpoint plus keys (HuggingFace, acemusic) — documented in `skills/generate-assets/SKILL.md`, never set up without the user asking.
- **Code-driven video in React** belongs to `remotion-best-practices`; **HTML-composition video** to `hyperframes-cli`. This skill plans the video and routes the build; it does not re-teach either framework.
- **A single conversion** (GIF to MP4, resize one file) is ffmpeg directly, not a five-phase project.
- **Downloading or reusing someone else's video** is out of scope — copyright and platform rules. The user's own footage and study material are in scope.
- **Publishing** is a separate, approved step in phase 5. This skill never uploads, posts, or messages on its own.

## Rules that never bend

- **Never claim a render ran here.** A code read is never a PASS. Only a verified output file counts: non-empty, `ffprobe` duration and dimensions match the brief, and the repaired or generated stretch was actually watched or contact-sheeted.
- **Audio anchors the timeline.** Scene durations come from real voiceover durations, never from guesses. Generate the voiceover first, read `manifest.json`, then set scene lengths in frames (`duration_s × fps`).
- **Text on screen is deterministic.** AI video and image models cannot render text reliably — Bengali letterforms included. Names, prices, numbers and captions go on with moviepy + PIL or Remotion overlays, never inside a generated frame.
- **Contact-sheet every AI clip.** About one generated clip in three has a wrong face, a stray logo, or garbled text. Check every clip with a contact sheet before it enters the edit; a clip that was not checked does not ship.
- **Approval before anything leaves the machine.** Publishing, uploading, posting, messaging, and any spend past the stated budget all need the user's explicit approval first. Generation inside the project needs no approval per clip; the credit check happens once, up front.
- **Never invent assets.** Missing logos, photos, audio, or fonts are flagged `[NEED: ...]`, never filled in with a guess.
- **No secrets in chat or in skill files, ever.** API keys and tokens live in the user's own `.env` or connector flow, never pasted in chat and never written into a project file that ships.
- **Consent rules for people.** Clone only the user's own voice or a designed voice, never a real person's voice without that person's consent. Animate a real person's photo only with their consent, and keep videos starring real people internal unless every person in them agrees to a public post. No customer names, hostnames, secrets or internal URLs on screen — secrets are a blurred bar or `••••`.
- **Watermark removal only on the user's own content.** Never strip another creator's watermark or provenance mark.
- **Preserve user changes.** If the user edited the project outside the conversation, build on the edits — never overwrite them silently.
- **Bengali for study work.** HSC Chemistry explainers and any exam preparation are written and narrated in Bengali.

## What this skill is not

- It does not deploy cloud GPUs or obtain API keys — the Modal/RunPod route is documented, not executed, until the user asks for it.
- It does not render video in this VM unless the prerequisites gate passes (FFmpeg present; Node 24 present for Remotion/HyperFrames; Chrome via `browser ensure` for HyperFrames).
- It does not publish to YouTube, TikTok, Instagram or Facebook by itself — the user does not want Instagram or Facebook connected, and every publish needs his explicit approval.
- It does not generate video footage with AI and also invent the script — the script is written and approved first, then footage serves it.
