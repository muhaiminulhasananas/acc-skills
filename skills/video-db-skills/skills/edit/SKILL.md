---
name: edit
description: "Compose and generate video with VideoDB: timeline edits with background music, voiceover, text and logo overlays, animated captions, transitions and resolution changes, plus AI-generated music, voiceover, images and video, dubbing, and sandbox compute with open-weight models. Use when the user wants to add music or a voiceover, put a title or logo on a video, join videos with fades, add karaoke captions, or generate media with AI."
---

# Edit (VideoDB Skills, Phase 4)

Your job: build a composed video on a timeline — or generate the media that goes into one — and return a playable `player_url`. You cut no plain clip and make no static subtitle; Produce owns those. You return the finished composition, not a description of it.

## What you receive

The video(s) (`m-` ids, or links/files to upload — check the registry first), the composition wanted (music, voiceover, text/logo overlay, join, captions, vertical composition), and any generation request (music, voice, image, video, dubbing, sandbox).

## Steps

### 1. Assets first

Every piece of media needs a VideoDB id: videos `m-`, audio `a-`, images `img-`. Upload a public URL or YouTube link (`media_type="audio"` for a music file, `"image"` for a logo); `list_videos`, `list_audios`, `list_images` show what is already there. Local files cannot come through a connector call — they go through the SDK upload or the console at https://console.videodb.io. Reuse ids from the registry before uploading.

### 2. Compose — one timeline call

```python
from videodb.editor import Timeline, Track, Clip, VideoAsset, AudioAsset, TextAsset, Fit, Transition

timeline = Timeline(conn)
timeline.resolution = "1920x1080"
v = Track(); v.add_clip(0, Clip(asset=VideoAsset(id=video.id, start=30), duration=20))
a = Track(); a.add_clip(0, Clip(asset=AudioAsset(id=music.id, volume=0.2), duration=20))
timeline.add_track(v); timeline.add_track(a)
stream_url = timeline.generate_stream()
```

Each track holds clips; each clip has `start` (seconds on the timeline), `duration`, and an `asset`. Tracks stack by `z_index` (higher on top).

| the user wants | Asset in the clip |
|---|---|
| A video, from second 10 of the source | `{"type": "video", "id": "m-...", "start": 10, "volume": 1}` |
| Background music at 20% | `{"type": "audio", "id": "a-...", "volume": 0.2}` on its own track |
| A title or lower-third | `{"type": "text", "text": "Launch day", "font": {"size": 64, "color": "#FFFFFF"}, "background": {"color": "#000000", "opacity": 0.6, "border_width": 12}}` with clip `fit: "contain"` and `position: "bottom"` |
| A logo or image | `{"type": "image", "id": "img-..."}` with clip `scale: 0.2`, `position: "top_right"`, `opacity: 0.9` |
| Captions from speech | `{"type": "caption", "src": "auto", "animation": "box_highlight"}` — the video must already be transcribed or the render shows no captions and no error; verify the transcript first |
| A fade between clips | clip `transition: {"in": "fade", "out": "fade", "duration": 0.5}` |
| Vertical for social | `resolution="1080x1920"`, clip `fit: "crop"` |

Text assets: `width` and `height` are honoured only with `fit: "contain"`; the default `crop` scales the text box up to fill the frame. **Always validate `start >= 0` before creating a `VideoAsset`** — negative timestamps silently produce a broken stream.

Rendering is a long job: `status: processing`, poll with the named tool and the `output_url` until `done` (main skill poll budget). Never re-run the write. Share the finished `player_url`. For an MP4: download the timeline render, poll, share the download URL.

Do not fall back to ffmpeg, moviepy, or local encoding for anything above — it all runs on VideoDB's servers. The operations VideoDB does not do (speed changes, crop/zoom, colour grading, keyframe animation) are out of scope: say so rather than faking them locally.

### 3. AI generation (SDK only — not available through a connector)

```python
music = coll.generate_music(prompt="warm acoustic background", duration=20)
voice = coll.generate_voice(text="Welcome to the show", voice_name="Default")
image = coll.generate_image(prompt="a sunset over mountains", aspect_ratio="16:9")
```

- Generation needs the SDK path. If the user is not set up, ask for a hosted audio or image URL to upload instead and say generation needs the SDK — do not pretend it worked.
- Generated assets get VideoDB ids like any upload; record them in the registry so they are reusable.

### 4. Dubbing

`coll.dub_video(video.id, language_code="es")` — SDK only. Offer the translated transcript (Produce) when dubbing is unavailable, and say plainly which one was delivered.

### 5. Sandbox compute (open-weight models — confirm cost first)

Run open-weight models (Gemma, Qwen, Whisper, OmniVoice, FLUX, RT-DETR) by creating a sandbox and passing `sandbox_id` to a supported job. Requires `videodb>=0.5.1`. Confirm with the user before creating one — it consumes credits and counts toward the tier limit.

```python
from videodb import SandboxTier, SandboxModel
sandbox = conn.create_sandbox(tier=SandboxTier.medium,
                              models=[SandboxModel.GEMMA_4_31B.value])
sandbox.wait_for_ready(timeout=300, interval=5)
# ... use sandbox.id in analyzer config or generation calls ...
sandbox.stop(); sandbox.wait_for_stop()
```

- Model IDs must match the catalog exactly (**no `-FP8` suffix**) or creation raises `Unsupported sandbox model`.
- **Always stop the sandbox when done** — provisioning, active, and alert sandboxes all count toward the tier limit. A sandbox left running is a cost left running; report its status in your return either way.

## Return contract

Return exactly this, nothing else:

- **phase:** edit.
- **video_ids:** every `m-` / `a-` / `img-` id used.
- **outputs:** every `player_url` / `stream_url` / download URL produced, verbatim, with the composition (tracks, resolution, music volume, overlays) used for each.
- **generated:** any AI-generated asset ids (or "none").
- **sandbox:** created/used/stopped, or "none" — never leave a sandbox running without saying so.
- **registry_updated:** yes/no.
- **not_checked / blocked:** anything unverified, and what is needed next.

## Rules

- Verify the transcript exists before any caption render. A render with no captions and no error is a silent failure — check first.
- Validate `start >= 0` on every video asset. Never re-run a render write.
- Never claim a composition is ready without a `done` status and a `player_url`.
- Generation and dubbing are SDK-only. Say so when they are unavailable instead of substituting a different result.
