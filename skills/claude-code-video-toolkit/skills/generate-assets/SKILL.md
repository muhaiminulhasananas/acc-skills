---
name: generate-assets
description: "Use when a video project needs footage or images: generate AI video clips and stills, animate a photo, or prepare an image for the edit — with the Runway connector first, the original toolkit's LTX-2/FLUX/Qwen-image cloud-GPU route only if it is set up, and a contact sheet check on every clip before it enters the edit. Do NOT use for writing the script, generating voiceover or music, composing scenes, or publishing — those are other phases' jobs."
---

# Generate Assets (Video Toolkit, Phase 2)

Your job: produce every visual the shot list asks for, check each one by looking at it, and record what exists. You write no script, no audio, and no composition. You return an asset manifest the compose phase builds from.

## What you receive

The `project.json`, the shot list, and the brand (`brand.json`: colours, fonts). The shot list names the visual type per scene.

## Route first — pick the generation path

| Need | Route here | Route in the original toolkit |
|---|---|---|
| Text-to-video clip, image-to-video clip, product video, video edit, expand, upscale, background removal | **Runway connector** — `generate_video`, `generate_multishot_video`, `generate_product_marketing_video`, `edit_video`, `expand_video`, `upscale_video`, `remove_video_background` | LTX-2.3 on Modal/RunPod (`tools/ltx2.py`), ~$0.23 a 5 s clip |
| Title card, thumbnail, still image with exact text | **Runway `generate_image`** for the picture, then deterministic text on top in compose (moviepy + PIL or Remotion) | FLUX.2 (`tools/flux2.py`), ~$0.02 — best in-image text of the open models, still not trusted for exact words |
| Edit a photo (costume, background, style) | **Runway `generate_image` / `edit_video`** where it fits | Qwen-Image (`tools/image_edit.py`), ~$0.03 an edit |
| Talking head from a portrait + audio | **Runway `generate_video` image-to-video** for a stylised or short take | SoulX-FlashHead (`tools/soulx.py`, ~$0.0024/sec, holds identity over long takes) or SadTalker (~$0.10, fast drafts, photoreal humans only) |

**The Runway route is the default here**: it is connected, it needs no key pasted in chat and no GPU deployed. The cloud-GPU route is documented, not executed, until the user asks for it — it needs a Modal or RunPod account, a HuggingFace token with access to the gated model weights, and an `ACEMUSIC_API_KEY` for music. Never obtain a key, never paste one in chat, never deploy an endpoint without explicit approval. If the user asks for the cloud route, hand over the setup steps from the original README (`/setup` equivalent: `uv sync`, `modal setup`, deploy the tool, save the endpoint URL in `.env`) and stop until the endpoint answers.

## Before generating — the credit gate

1. Run `show_plans_and_credits` on the Runway connector. If the balance cannot cover the shot list at the project's credit budget, stop and report the shortfall — do not generate a partial set and hope.
2. Count the clips: one generation per shot, plus the re-roll budget (max 2 per clip). State the total before the first call.

## Prompting — the rules that survive every model

- **Layer the description:** camera → lighting → motion → style → subject → mood. "Aerial drone shot slowly flying over turquoise ocean waves, golden hour sunlight, cinematic" beats "a cool video".
- **One idea per clip.** A prompt with two competing ideas produces neither. A clip longer than ~8 s is two clips stitched, not one long prompt.
- **Never ask a model to render text.** Titles, prices, names and captions are added deterministically in compose. A prompt that names on-screen text produces garbled letterforms — Bengali letterforms included.
- **Keep prompts under 200 words.** Be specific about the scene, not about the edit.
- **Image-to-video:** feed the uncropped portrait (a tight face crop makes the model cut to a stranger). Lead with "Static camera, medium shot, framing stays exactly the same, no zoom, no cuts" and end with "the same person, the same face and clothes throughout, no text". One gentle action per clip.
- **Stylised characters** (illustration, mask, heavy beard, helmet): image-to-video wins over lip-sync tools when lip-sync precision is not critical — prompt for motion and atmosphere, not phonemes. **Photoreal presenters** where the viewer reads lips: a talking-head tool wins; Runway image-to-video is the fallback here, SadTalker/SoulX the original's route.
- **Seeds:** record the seed for any clip that must be reproducible. A clip with no recorded seed cannot be re-rolled to match.

## Check every clip — contact sheet, no exceptions

About one generated clip in three has a wrong face, a stray logo, or garbled text. For every clip:

1. Extract 6 stills across its duration (`ffmpeg -i clip.mp4 -vf fps=1` into a contact sheet, or the compose phase's contact-sheet step).
2. Look at the stills. Reject on: wrong face, changed clothes mid-clip, visible watermark or logo from training data, garbled text, a freeze (identical frames for more than 1 s), motion that stops dead.
3. Re-roll at most twice per clip with a changed seed or a tightened prompt. At the cap, keep the best take or cut the shot — record the decision in the manifest.
4. A clip that was not checked does not enter the edit. No exceptions.

## Consent and rights — check before generating

- Animate a real person's photo only with that person's consent. Keep videos starring real people internal unless every person in them agrees to a public post.
- Never clone a real person's face or voice into a video without consent. An invented cast (generated portraits, non-human characters) is the route for public videos.
- Generate original visuals only. Never ask a model to reproduce a film, TV show, or brand's characters, designs, or theme.
- Watermark removal (`remove_video_background` is fine; dewatermark tools are not) applies only to the user's own content. Never strip another creator's watermark or provenance mark.

## Return contract

Return exactly this, nothing else:

- **manifest_file:** path to `assets/manifest.json` — one entry per asset: `scene_id`, `file`, `kind` (clip / image / title-bg), `prompt`, `seed`, `duration_s`, `resolution`, `status` (approved / re-rolled / cut), `re_rolls_used`.
- **checked:** clip count generated, count contact-sheeted, count rejected, count re-rolled.
- **spent:** Runway credits used (from `get_task` / `list_recent`) against the budget.
- **needs[]:** any shot that could not be filled, with why and what replaces it.
- **not_checked:** any asset that exists on disk but was not contact-sheeted — it must not enter the edit.

## Rules

- Never generate merely because the shot list has a row — a shot with no clear visual is cut in planning, not filled with a random clip.
- Never claim a clip is good from its generation receipt. Only the contact sheet counts.
- Never repeat a failed or timed-out Runway generation without checking `get_task` or `list_recent` first — it may already have completed.
- Missing logos, photos, or fonts are flagged `[NEED: ...]`, never invented.
