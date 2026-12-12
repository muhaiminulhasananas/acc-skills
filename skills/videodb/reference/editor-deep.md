# VideoDB Timeline Editing, In Depth

## Two timeline APIs — pick one per composition

| | `videodb.timeline.Timeline` | `videodb.editor.Timeline` (Editor API) |
|---|---|---|
| Import | `from videodb.timeline import Timeline` | `from videodb.editor import Timeline as EditorTimeline` |
| Assets | `VideoAsset`, `AudioAsset`, `ImageAsset`, `TextAsset` | `CaptionAsset`, `Clip`, `Track` |
| Methods | `add_inline()`, `add_overlay()` | `add_track()` with `Track`/`Clip` |
| Best for | Video composition, overlays, multi-clip editing | Caption/subtitle styling with animations |

Do not mix assets across APIs: `CaptionAsset` works only with the
Editor API; the asset classes work only with the timeline API.
Prerequisites for both: an ingested video (and, for captions,
spoken words indexed with `force=True` so re-runs are idempotent).

## Core model (timeline API)

Inline track = sequential video. Overlays = audio/image/text at
**absolute** timestamps from timeline start. There is no
overlay-to-clip binding: rearranging inline clips does not move
their overlays, so compute overlay times from the final clip order,
and recompute them whenever the order changes. Overlay positioning
bugs after a re-edit are almost always stale absolute timestamps.

```python
from videodb.timeline import Timeline
from videodb.asset import VideoAsset, AudioAsset, ImageAsset, TextAsset, TextStyle

timeline = Timeline(conn)
timeline.add_inline(VideoAsset(asset_id=video_a.id))
timeline.add_inline(VideoAsset(asset_id=video_b.id, start=10, end=30))  # trim
timeline.add_overlay(0, TextAsset(text="The End", duration=3,
                                  style=TextStyle(fontsize=36)))
stream_url = timeline.generate_stream()
```

Validate before constructing: `start >= 0`, `end > start`,
`end <= video.length`. Negative timestamps silently produce broken
streams — the failure surfaces at playback, far from the cause.

## Asset parameters

### VideoAsset

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `asset_id` | `str` | required | Video media ID |
| `start` | `float` | `0` | Trim start, seconds |
| `end` | `float\|None` | `None` | Trim end (`None` = full) |

No `speed` parameter exists: no slow-motion, fast-forward, reverse,
or time remapping. Inline track accepts `VideoAsset` only.

### TextAsset + TextStyle

`TextAsset(text, duration, style=TextStyle(...))`, overlaid at a
timestamp (title at `t=0` for an opening card). Text is static for
its full duration — no fade, movement, or animation; one style per
asset, no mixed bold/italic/colour inside a block. Animated captions
belong to `CaptionAsset`.

| TextStyle field | Default | Meaning |
|---|---|---|
| `fontsize` | `24` | px |
| `fontcolor` | `"black"` | CSS name or hex |
| `fontcolor_expr` | `""` | Dynamic colour expression |
| `alpha` | `1.0` | Opacity 0.0–1.0 |
| `font` | `"Sans"` | Family |
| `box` | `True` | Background box on/off |
| `boxcolor` | `"white"` | Box colour |
| `boxborderw` | `"10"` | Box border width |
| `boxw` / `boxh` | `0` / `0` | Box size overrides |
| `line_spacing` | `0` | |
| `text_align` | `"T"` | Alignment within box |
| `y_align` | `"text"` | Vertical alignment reference |
| `borderw` / `bordercolor` | `0` / `"black"` | Text border |
| `expansion` | `"normal"` | Text expansion mode |
| `basetime` | `0` | Base time for time expressions |
| `fix_bounds` | `False` | |
| `text_shaping` | `True` | |
| `shadowcolor` / `shadowx` / `shadowy` | `"black"` / `0` / `0` | Shadow |
| `tabsize` | `4` | Spaces per tab |
| `x` | `"(main_w-text_w)/2"` | Horizontal position expression |
| `y` | `"(main_h-text_h)/2"` | Vertical position expression |

Position expressions are evaluated against the main frame
(`main_w/main_h`) and text size (`text_w/text_h`); the defaults
centre the text. For lower-thirds, set `y` near the bottom with an
explicit margin and test at the delivery resolution — expressions
scale, fixed pixel offsets do not.

### AudioAsset

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `asset_id` | `str` | required | Audio media ID |
| `disable_other_tracks` | `bool` | `True` | Mutes other audio when True |
| `fade_in_duration` | `float` | `0` | Seconds, max 5 |
| `fade_out_duration` | `float` | `0` | Seconds, max 5 |

No `volume` parameter: audio is full volume or muted via
`disable_other_tracks`. Background music under speech therefore
needs `disable_other_tracks=False` and a source track already mixed
at a sane level — generate or pre-mix accordingly, because the
timeline cannot duck it for you.

### ImageAsset

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `asset_id` | `str` | required | Image media ID |
| `width` / `height` | `int\|str` | `100` | Display size |
| `x` / `y` | `int` | `80` / `20` | Position px from left/top |
| `duration` | `float\|None` | `None` | Display seconds |

Logo overlays: top-right for the first N seconds is
`add_overlay(0, ImageAsset(..., duration=10))` with x computed from
frame width minus logo width minus margin. Static image overlays
can approximate picture-in-picture; live video-on-video cannot be
done at all.

## Captions: two methods

Method 1, subtitle workflow (simplest): index spoken words, then
`video.add_subtitle()` (optionally `style=SubtitleStyle(...)`)
returns a stream URL with subtitles burned in. It uses the timeline
API internally.

Method 2, Editor API (advanced styling/animation):

```python
from videodb.editor import Timeline as EditorTimeline, Track, Clip, CaptionAsset

caption = CaptionAsset()  # src="auto" uses the spoken-word index
track = Track()
track.add_clip(start=0, clip=Clip(asset=caption, duration=video.length))
editor_tl = EditorTimeline(conn)
editor_tl.add_track(track)
stream_url = editor_tl.generate_stream()
```

| CaptionAsset parameter | Default | Meaning |
|---|---|---|
| `src` | `"auto"` | `"auto"` or base64 ASS string |
| `font` | `FontStyling()` | Name, size, bold, italic, … |
| `primary_color` | `"&H00FFFFFF"` | ASS-format colour |
| `secondary_color` | `"&H000000FF"` | ASS-format colour |
| `back_color` | `"&H00000000"` | ASS-format colour |
| `border` | `BorderAndShadow()` | Border/shadow styling |
| `position` | `Positioning()` | Alignment and margins |
| `animation` | `None` | e.g. `box_highlight`, `reveal`, `karaoke` |

ASS colours are `&HAABBGGRR` (alpha, blue, green, red) — writing
RGB hex into them swaps red and blue, a bug that looks like a
styling choice until someone checks brand colours.

## Complete workflows

### Highlight reel with title card

Search for key moments, dedupe/sort shots, overlay a title at t=0,
append each clip inline, generate the stream. Section labels are
`TextAsset` overlays at the running timeline offset — maintain the
offset as you append clips (`offset += shot.end - shot.start`), or
labels drift from their sections.

```python
results = video.search("product announcement", search_type=SearchType.semantic)
shots = sorted(results.get_shots(), key=lambda s: s.start)
timeline = Timeline(conn)
timeline.add_overlay(0, TextAsset(text="Highlights", duration=3,
                                  style=TextStyle(fontsize=36)))
for shot in shots:
    timeline.add_inline(VideoAsset(asset_id=video.id,
                                   start=shot.start, end=shot.end))
stream_url = timeline.generate_stream()
```

Wrap the search for the no-results exception; an empty highlight
reel should be a reported outcome, not a crash or a silent
full-video fallback (unless fallback is the designed behaviour —
see conditional assembly in search-streaming-generative.md).

### Logo overlay with background music

Main video inline; music overlay at 0 with
`disable_other_tracks=False` to mix with programme audio; logo
image overlay top-right, `duration=10`. Check the music length
against the timeline length: a 5-second generated track under a
60-second edit ends abruptly unless looped by repeating the overlay
at successive offsets (with fades ≤5s at joins to hide seams).

### Multi-clip montage from multiple videos

Inline assets may come from different videos/collections the
account can access; overlays (labels per section) use cumulative
offsets. Keep a manifest of (video_id, start, end, label, offset)
beside the generated stream URL so the edit is reproducible and
auditable — the stream URL alone does not record how it was built.

## Limitations and constraints (design around them)

Not possible: transitions/effects (all cuts are hard cuts — no
crossfade/wipe/dissolve); video-on-video PiP; speed/playback
control; crop/zoom/pan (`reframe` is aspect conversion only); video
filters/colour grading; animated `TextAsset`; mixed styling in one
text block; blank/solid-colour clips or standalone title cards
(text/image overlays need a `VideoAsset` beneath them); audio volume
control; keyframe animation of overlay properties.

Constraints: audio fades capped at 5s each; overlay timestamps
absolute; inline track video-only; no overlay-to-clip binding.
Generated media (`generate_music`, `generate_sound_effect`,
`generate_voice`, `generate_image`) can be used as timeline assets
immediately — generate, capture the returned ID, then overlay.

## Compiling and verification

`generate_stream()` compiles server-side and returns the URL.
Verify before delivery: total duration equals sum of inline clips;
overlays land inside the timeline; captions present where speech
exists; audio not muted unintentionally (`disable_other_tracks`
default is the usual culprit); stream plays at the delivery
resolution. Keep the manifest; regenerate rather than trusting a
stored URL to live forever.
