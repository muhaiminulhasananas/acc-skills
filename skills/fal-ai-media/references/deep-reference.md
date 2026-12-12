# fal.ai Media Generation — Deep Reference

Model catalogue shape, MCP tools, parameter tables, and cost workflow
behind the main skill. **Drift-prone:** model IDs, pricing, inputs, and
MCP tool names change quickly — search/fetch current model metadata
before promising a specific model, parameter, output format, or cost.
Names below are the classic reference set, not a guarantee of current
availability.

## 1. Activation and MCP setup

Activate for text-to-image, image editing, text/image-to-video,
speech/music/sound generation — "generate image", "create video",
"text to speech", "make a thumbnail", or similar. The fal.ai MCP
server must be configured, e.g. in `~/.claude.json`:

```json
"fal-ai": {
  "command": "npx",
  "args": ["-y", "fal-ai-mcp-server"],
  "env": { "FAL_KEY": "YOUR_FAL_KEY_HERE" }
}
```

Get a key from fal.ai; keep it in config/env, never in prompts,
filenames, or shared links. MCP tools: `search` (find models by
keyword), `find` (model details/parameters), `generate` (run a model),
`result` (async generation status), `status` (job status), `cancel`
(cancel a running job), `estimate_cost`, `models` (list popular),
`upload` (upload files as inputs).

## 2. Image generation

**Nano Banana 2 (fast)** — quick iterations, drafts, text-to-image,
image editing. `generate(app_id: "fal-ai/nano-banana-2", input_data:
{prompt: "a futuristic cityscape at sunset, cyberpunk style",
image_size: "landscape_16_9", num_images: 1, seed: 42})`.

**Nano Banana Pro (high fidelity)** — production images, realism,
typography, detailed prompts. `app_id: "fal-ai/nano-banana-pro"`,
e.g. prompt "professional product photo of wireless headphones on
marble surface, studio lighting", `image_size: "square"`,
`guidance_scale: 7.5`.

Common parameters: `prompt` (string, required); `image_size` one of
`square`, `portrait_4_3`, `landscape_16_9`, `portrait_16_9`,
`landscape_4_3`; `num_images` 1–4; `seed` any integer for
reproducibility; `guidance_scale` 1–20, higher follows the prompt more
literally. Verify per-model parameters with `find` before relying on
any of these.

**Image editing:** upload the source first (`upload(file_path:
"/path/to/image.png")`), then generate with `image_url` set to the
uploaded URL plus an edit prompt ("same scene but in watercolor
style") for inpainting/outpainting/style-transfer style work. Editing
preserves composition — the right path for product shots and
character consistency. Only transform media the user has rights to.

## 3. Video generation

**Seedance 1.0 Pro (ByteDance)** — text-to-video and image-to-video
with high motion quality: `app_id: "fal-ai/seedance-1-0-pro"`, prompt
"a drone flyover of a mountain lake at golden hour, cinematic",
`duration: "5s"`, `aspect_ratio: "16:9"`, `seed: 42`.
**Kling Video v3 Pro** — text/image-to-video with native audio:
`app_id: "fal-ai/kling-video/v3/pro"`, e.g. ocean waves on a rocky
coast, `duration: "5s"`, `aspect_ratio: "16:9"`.
**Veo 3 (Google DeepMind)** — generated sound plus high visual
quality: `app_id: "fal-ai/veo-3"`, e.g. Tokyo street market at night
with crowd noise in the prompt, `aspect_ratio: "16:9"`.

**Image-to-video:** same models with `image_url` of an uploaded still
and a motion prompt ("camera slowly zooms out, gentle wind moves the
trees", `duration: "5s"`). This produces more controlled results than
pure text-to-video — approve the still first, then animate it.
Parameters: `prompt` required; `duration` `"5s"`/`"10s"`;
`aspect_ratio` `"16:9"`/`"9:16"`/`"1:1"`; `seed`; `image_url` for
image-to-video. Longer/higher-resolution/audio-synced runs cost
multiples more — earn them with an approved storyboard.

## 4. Audio generation

**CSM-1B** — conversational text-to-speech: `app_id: "fal-ai/csm-1b"`,
`input_data: {text: "Hello, welcome to the demo. Let me show you how
this works.", speaker_id: 0}`. Sample one sentence first to check
voice/language fit before generating a full script.
**ThinkSound** — video-to-audio: `app_id: "fal-ai/thinksound"`,
`{video_url: …, prompt: "ambient forest sounds with birds chirping"}`
for ambience/effects matched to picture.

**ElevenLabs via API (no MCP)** for professional voice synthesis —
own-annotated shape: POST to
`https://api.elevenlabs.io/v1/text-to-speech/<voice_id>` with
`xi-api-key` from the environment and JSON `{text, model_id:
"eleven_turbo_v2_5", voice_settings: {stability: 0.5,
similarity_boost: 0.75}}`, write the response bytes to `output.mp3`.
Check status before writing; an error body saved as .mp3 is a classic
silent failure.

**VideoDB generative audio** (if configured): `coll.generate_voice(
text=…, voice="alloy")`, `coll.generate_music(prompt="upbeat
electronic background music", duration=30)`,
`coll.generate_sound_effect(prompt="thunder crack followed by rain")`.
Check music licensing terms against the intended use.

## 5. Cost estimation and model discovery

Estimate before generating, especially video:
`estimate_cost(estimate_type: "unit_price", endpoints:
{"fal-ai/nano-banana-pro": {"unit_quantity": 1}})`. Discovery:
`search(query: "text to video")`, `find(endpoint_ids:
["fal-ai/seedance-1-0-pro"])`, `models()`. Workflow discipline: draft
on lower-cost models (Nano Banana 2 class), switch to Pro tiers for
finals; cap attempts per concept; confirm with the user before a run
an order of magnitude above the drafts; record model, prompt, seed,
settings, and cost with the delivered file so results are reproducible
and licensing questions answerable.

## 6. Prompt craft and quality control

Describe subject, action, environment, lighting, camera/framing, and
style in that order; one clear focal subject per generation. Video
prompts: descriptive but concise, focused on motion and scene — state
camera movement explicitly ("slow push-in") or the model invents it.
Positive rewriting ("empty street") often beats negative prompts ("no
people") where negatives are weakly supported. Text in images: keep
short, quote exactly, verify spelling at full size, regenerate rather
than accept near-miss lettering. Inspect output like an editor:
hands/faces/text artifacts, brand colours, audio sync, loop points,
caption-safe margins. Change one variable per iteration (prompt, seed,
model) so you know what helped; use `seed` for reproducible iteration.

## 7. Rights, safety, related skills

Do not generate deceptive likenesses of real people or pass AI output
off as documentary footage; check the model's licence for commercial
use before client delivery. Related: `tasteforge-video` (offline taste
distillation/modality planning — its endpoint candidates and manifests
are reference-only, not submitted jobs or saved Fal workflows, and a
handoff does not authorize upload or generation; use a separately
authorized provider workflow and verify the current endpoint schema
before executing), `videodb` (video processing/editing/streaming),
`video-editing`, `content-engine` (social content creation).
Verification gate: output inspected at full size, brief checked item
by item, cost/settings recorded, licence fit confirmed.
