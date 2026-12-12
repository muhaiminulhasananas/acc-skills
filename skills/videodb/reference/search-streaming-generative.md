# Search, Streaming, and Generative Media, In Depth

## Index before search — the prerequisite everything hangs on

Search only sees what an index contains. Spoken-word index for
speech, scene index for visuals; indexing is the metered, slower
step, search is cheap and repeatable. Index once, persist IDs,
search many times.

### Spoken-word index

```python
video.index_spoken_words(force=True)  # idempotent: skips if already indexed
text = video.get_transcript_text()
stream_url = video.add_subtitle()
```

Parameters: `language_code` (None = auto), `segmentation_type`
(`SegmentationType.sentence` default, or `llm` for semantic
segmentation), `force` (skip-if-exists), `callback_url` (async
notification). Without `force=True`, re-indexing an indexed video
raises "Spoken word index for video already exists" — pipelines
should always pass `force=True` unless re-indexing is the explicit
intent.

### Scene index

```python
from videodb import SceneExtractionType
try:
    scene_index_id = video.index_scenes(
        extraction_type=SceneExtractionType.shot_based,
        prompt="Describe the scene, people, actions, and on-screen text.")
except Exception as e:
    match = re.search(r"id\s+([a-f0-9]+)", str(e))
    scene_index_id = match.group(1) if match else (_ for _ in ()).throw(e)
```

`index_scenes` has no `force` parameter and raises when an index
already exists; extracting the existing ID from the error is the
supported idempotency path. Other parameters: `extraction_config`,
`metadata`, `model_name`, `name`, `scenes`, `callback_url`. A video
can carry multiple scene indexes (different prompts/models) — name
them, persist IDs, and pass `scene_index_id` to search so results
come from the index you think they do. Extraction types:
`shot_based` (visual boundaries; general/action), `time_based`
(fixed intervals; uniform sampling, static content), `transcript`
(speech boundaries; talking heads).

Prompt craft for scene indexing decides search quality later: ask
for the attributes future queries will use (people, actions,
objects, on-screen text, setting), in consistent vocabulary.
Re-indexing with a better prompt is a new index, not an edit.

## Search types

- **Semantic** (`SearchType.semantic` + `IndexType.spoken_word`):
  natural-language meaning over transcript. Default choice.
- **Keyword** (`SearchType.keyword`): exact term matching — names,
  codes, quoted phrases semantic search might paraphrase away.
- **Scene** (`SearchType.semantic` + `IndexType.scene`, optionally
  `scene_index_id`, `filter` for metadata): visual content. Use
  `score_threshold=0.3` or higher to filter low-relevance noise;
  tune upward when results feel padded, downward when known moments
  are missed, and record the threshold with the results.
- **LLM** (`SearchType.llm`): LLM-powered search where available.
- **Collection** (`coll.search`): semantic across all videos;
  keyword/scene raise `NotImplementedError` — iterate videos for
  those. `namespace="rtstream"` targets live streams.

Every search call handles the no-results exception as an empty set
(see api-catalog.md). Query craft: one concept per query, concrete
nouns over abstractions, and multiple targeted queries merged and
deduped beats one compound query for highlight work.

## Working with results

```python
shots = results.get_shots()          # list[Shot]: start/end/text/score
stream_url = results.compile()       # all shots as one stream
results.play()                       # open compiled stream
shot_stream = shots[0].generate_stream()  # single hit
```

Evidence discipline: report timestamps and matched text with any
claim drawn from search; a shot's `text` is the transcript evidence,
its `search_score` is relevance, not truth. Dedupe overlapping
shots, sort by start, and decide boundary padding deliberately
before compiling or building a timeline. Extracting clips = segment
streams (`video.generate_stream(timeline=[(start, end)])`) or
timeline assets; compiling is for viewing, manifests are for record.

Search + compile pipeline: index → search per topic → merge/dedupe
shots → optional section labels at cumulative offsets → timeline →
stream. Cross-collection work repeats per collection and merges
with collection identity preserved in the manifest.

## Streaming and playback

Stream generation sources: a video (`video.generate_stream()`), a
segment list (`timeline=[(10, 30), (60, 90)]` — fastest clip
streaming, no Timeline object), search results (`compile()`), a
timeline composition, an RTStream window, a subtitle-burned video
(`add_subtitle()` URL already includes subtitles). `video.play()`
opens the player and returns its URL; `player_url` is the embed
form. Repeat `generate_stream()` without arguments returns the
cached URL rather than recompiling.

Audio playback: `audio.generate_url()` signed URL. Image display:
`image.generate_url()` (never trust `image.url` for generated
images). Treat all generated URLs as expiring artifacts: store IDs,
regenerate on demand, and never bake a stream URL into a durable
document as the only reference.

Workflows: search-to-stream (above); multi-video stream (inline
assets from several videos with label overlays); conditional
assembly (try search for specific content, fall back to full video
only when that fallback is designed and logged — silent fallback
turns "not found" into wrong content delivered confidently); live
event recap (upload recording → index → generate music/title image
→ search keynote/demo moments, top 5 shots each → timeline with
title overlay, section labels at offsets, music overlay → stream).

## Generative media

All generation is collection-level and metered; capture returned IDs
immediately. Check usage/plan gates before batch generation.

### Image

`coll.generate_image(prompt, aspect_ratio="1:1", callback_url=None)`
→ `Image`; ratios `1:1`, `9:16`, `16:9`, `4:3`, `3:4`. Use
`image.generate_url()` for the signed URL. Thumbnails from prompt:
generate at the delivery ratio, overlay or publish via the ID.

### Video

`coll.generate_video(prompt, duration=5)` → `Video`; duration is an
integer 5–8 seconds. Plan-gated on some tiers. Generated video then
behaves like any library video: stream, index, timeline.

### Music, sound effects, voice

`generate_music(prompt, duration=5)` → `Audio`;
`generate_sound_effect(prompt, duration=2, config={})` → `Audio`;
`generate_voice(text, voice_name="Default")` → `Audio`. Narration
workflow: transcript → `generate_text` script → `generate_voice` →
timeline overlay (mind `disable_other_tracks`: narration usually
replaces programme audio, music usually mixes). Generated music
under an edit: match duration to the timeline or loop with fades;
there is no volume control at timeline level.

### Text generation (LLM)

`coll.generate_text(prompt, model_name="basic", response_type="text")`
→ dict with `["output"]`; tiers `basic`/`pro`/`ultra`;
`response_type="json"` returns structured dict output. It is
collection-level and has **no automatic access to video content**:
fetch `video.get_transcript_text()` (or scene descriptions from an
index) and pass context in the prompt. Scene analysis pattern:
index scenes → collect descriptions → transcript for spoken context
→ `generate_text` with both, asking for the structure you need.
Long transcripts need chunking/summarization strategy; stuffing an
hour of transcript into one prompt degrades answers and costs
tokens — retrieve relevant shots first, then generate over those.

### Dubbing and translation

`coll.dub_video(video_id, language_code)` → new `Video` in the
target language (`"es"`, `"fr"`, `"de"`, …);
`video.translate_transcript(language, additional_notes)` →
translated timestamped segments for subtitle workflows. Verify
dubbed output for timing drift and name/number accuracy before
publishing; translation of numbers, names, and negations is where
errors hide.

## Quality, ethics, cost

- Generated media is labelled as generated wherever it is published;
  voice cloning/dubbing of real people needs their consent and
  platform-policy compliance.
- Prompts are inputs with provenance: record prompt, model tier,
  parameters, and returned ID for every generated asset.
- Budget: generation + indexing dominate cost; check
  `conn.check_usage()`, prefer short segments for reframe/generate
  experiments, and cache by prompt+parameters in your own store to
  avoid paying twice for the same asset.
- Verification: play generated/compiled streams, check duration,
  audio presence/muting, caption accuracy on names/numbers, and
  aspect ratio at delivery size before reporting done.
