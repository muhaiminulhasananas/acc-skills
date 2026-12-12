# VideoDB API Catalogue (complete working reference)

Every object, method, parameter, enum, and exception in the Python
SDK surface this skill relies on, with return types and the pitfalls
attached to each. Verify signatures against the installed SDK
version before a paid run — hosted APIs drift, and this catalogue
records the shape the workflows in `SKILL.md` were built against.

## Connection

```python
import videodb
conn = videodb.connect()          # reads VIDEO_DB_API_KEY from env
conn = videodb.connect(api_key="…")  # explicit; prefer env/secret store
```

Missing/invalid key raises `AuthenticationError` at connect time.
Get a key from the VideoDB console (free tier exists; check current
upload limits there rather than trusting any number written here —
plan limits change, and `generate_video()` / `create_collection()`
failing with "Operation not allowed" or "maximum limit" means a
plan gate, which you report to the user instead of retrying).

| Method | Returns | Notes |
|---|---|---|
| `conn.get_collection(collection_id="default")` | `Collection` | Default collection when no ID given |
| `conn.get_collections()` | `list[Collection]` | All collections on the account |
| `conn.create_collection(name, description, is_public=False)` | `Collection` | Plan-gated on some tiers |
| `conn.update_collection(id, name, description)` | `Collection` | Rename/redescribe |
| `conn.check_usage()` | `dict` | Account usage stats; check before bulk jobs |
| `conn.upload(source, media_type, name, ...)` | `Video\|Audio\|Image` | Upload into default collection |
| `conn.record_meeting(meeting_url, bot_name, ...)` | `Meeting` | Meeting bot recording |
| `conn.create_capture_session(...)` | `CaptureSession` | See capture-reference.md |
| `conn.get_capture_session(id)` | `CaptureSession` | Retrieve by ID |
| `conn.generate_client_token()` | `str` | Client-side auth token for capture client |
| `conn.youtube_search(query, result_threshold, duration)` | `list[dict]` | Search YouTube for ingest candidates |
| `conn.transcode(source, callback_url, mode, ...)` | `str` job ID | See Transcode below |
| `conn.get_transcode_details(job_id)` | `dict` | Job status/details |
| `conn.connect_websocket(collection_id)` | `WebSocketConnection` | Real-time events; `ws.connection_id`, `ws.receive()` async iterator |
| `conn.create_event(event_prompt, label)` | `str` event_id | Detection event for alerts |
| `conn.list_events()` | `list` | All detection events |

### Transcode

Server-side resolution/quality/aspect change. `source` is a
(preferably downloadable) video URL; `callback_url` is required and
receives completion; returns a job ID to poll with
`get_transcode_details`.

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `source` | `str` | required | URL of video to transcode |
| `callback_url` | `str` | required | Completion webhook |
| `mode` | `TranscodeMode` | `economy` | `economy` or `lightning` (speed/cost) |
| `video_config` | `VideoConfig` | `VideoConfig()` | Encoding settings below |
| `audio_config` | `AudioConfig` | `AudioConfig()` | Audio settings below |

`VideoConfig` fields: `resolution` (target height px, `None` =
source), `quality` (default 23; lower = higher quality),
`framerate` (`None` = source), `aspect_ratio` (`"16:9"`, `"9:16"`,
…), `resize_mode` (`ResizeMode.crop` default, `fit`, or `pad` —
crop loses edges, fit letterboxes inside, pad adds bars; choose by
whether content at the edges matters). `AudioConfig`: `mute`
(bool, default `False`). Transcode vs reframe decision: transcode
changes encoding/resolution of a file; `video.reframe()` changes
aspect ratio of an ingested video with smart object tracking. For
social-platform aspect changes on library videos, reframe; for
delivery encodes of arbitrary URLs, transcode.

## Collections

```python
coll = conn.get_collection()
print(len(coll.get_videos()))
```

| Method | Returns | Notes |
|---|---|---|
| `coll.get_videos()` / `get_video(video_id)` | `list[Video]` / `Video` | Library listing / fetch |
| `coll.get_audios()` / `get_audio(audio_id)` | `list[Audio]` / `Audio` | |
| `coll.get_images()` / `get_image(image_id)` | `list[Image]` / `Image` | |
| `coll.upload(url=None, file_path=None, media_type=None, name=None)` | `Video\|Audio\|Image` | URL (incl. YouTube), local file; type inferred or explicit |
| `coll.search(query, search_type, index_type, score_threshold, namespace, scene_index_id, ...)` | `SearchResult` | Semantic only — keyword/scene raise `NotImplementedError` |
| `coll.generate_image(prompt, aspect_ratio="1:1")` | `Image` | Ratios `1:1 9:16 16:9 4:3 3:4`; optional `callback_url` |
| `coll.generate_video(prompt, duration=5)` | `Video` | Duration integer 5–8s; plan-gated |
| `coll.generate_music(prompt, duration=5)` | `Audio` | |
| `coll.generate_sound_effect(prompt, duration=2)` | `Audio` | Optional `config` dict |
| `coll.generate_voice(text, voice_name="Default")` | `Audio` | Text-to-speech |
| `coll.generate_text(prompt, model_name="basic", response_type="text")` | `dict` | LLM; result at `["output"]`; tiers `basic/pro/ultra`; `response_type="json"` gives dict output |
| `coll.dub_video(video_id, language_code)` | `Video` | e.g. `"es"`, `"fr"`, `"de"` |
| `coll.record_meeting(meeting_url, bot_name, ...)` | `Meeting` | |
| `coll.create_capture_session(...)` / `get_capture_session(...)` | `CaptureSession` | |
| `coll.connect_rtstream(url, name, ...)` | `RTStream` | RTSP/RTMP ingest |
| `coll.get_rtstream(id)` / `list_rtstreams(limit, offset, status, name, ordering)` | `RTStream` / list | Paginate large lists |
| `coll.make_public()` / `make_private()` | `None` | Visibility; public means public — confirm intent |
| `coll.delete_video/audio/image(id)` | `None` | Destructive; confirm ID first |
| `coll.delete()` | `None` | Deletes the collection; destructive |

Upload inputs: direct media URL, YouTube URL
(`https://www.youtube.com/watch?v=VIDEO_ID`), or local `file_path`.
Record the returned media ID immediately in your own store — it is
the handle for every later operation, and re-uploading to "find" a
video wastes quota.

## Video object

Properties: `id`, `collection_id`, `name`, `description`, `length`
(seconds, float), `stream_url` (default stream), `player_url`
(embed), `thumbnail_url`.

| Method | Returns | Notes |
|---|---|---|
| `video.generate_stream(timeline=None)` | `str` | Optional `[(start, end), …]` segment list; repeat calls without args return the cached URL |
| `video.play()` | `str` | Opens stream in browser, returns player URL |
| `video.index_spoken_words(language_code=None, force=False)` | `None` | `force=True` makes it idempotent (skips if indexed); also `segmentation_type` (`sentence`/`llm`), `callback_url` |
| `video.index_scenes(extraction_type, prompt, extraction_config, metadata, model_name, name, scenes, callback_url)` | `str` scene_index_id | **No `force`** — raises if an index exists; extract the ID from the error |
| `video.index_visuals(prompt, batch_config, ...)` | `str` | Visual index |
| `video.index_audio(prompt, model_name, ...)` | `str` | Audio index with LLM |
| `video.get_transcript(start=None, end=None)` | `list[dict]` | Timestamped segments |
| `video.get_transcript_text(start=None, end=None)` | `str` | Plain text |
| `video.generate_transcript(force=None)` | `dict` | |
| `video.translate_transcript(language, additional_notes)` | `list[dict]` | |
| `video.search(query, search_type, index_type, filter, **kwargs)` | `SearchResult` | Raises on no results; see Search parameters |
| `video.add_subtitle(style=SubtitleStyle())` | `str` stream URL | Requires spoken-word index first |
| `video.generate_thumbnail(time=None)` | `str\|Image` | |
| `video.get_thumbnails()` | `list[Image]` | |
| `video.extract_scenes(extraction_type, extraction_config)` | `SceneCollection` | |
| `video.reframe(start, end, target, mode, callback_url)` | `Video\|None` | `None` + webhook when async |
| `video.clip(prompt, content_type, model_name)` | `str` stream URL | Prompt-generated clip from the video |
| `video.insert_video(video, timestamp)` | `str` | |
| `video.download(name=None)` | `dict` | Download info |
| `video.delete()` | `None` | Destructive |

### Reframe parameters

| Parameter | Type | Default | Meaning |
|---|---|---|---|
| `start` / `end` | `float\|None` | `None` | Segment bounds (None = video bounds) |
| `target` | `str\|dict` | `"vertical"` | `"vertical"` 9:16, `"square"` 1:1, `"landscape"` 16:9, or `{"width": int, "height": int}` |
| `mode` | `ReframeMode` | `smart` | `simple` centre crop vs `smart` object tracking |
| `callback_url` | `str\|None` | `None` | Async completion webhook |

Always prefer reframing a short segment (`start=0, end=60`):
full-length synchronous reframe can block/time out. For full-length,
pass `callback_url` and treat the `None` return as "accepted", not
failure. Smart mode costs more and can still lose a fast subject at
frame edges — spot-check the result at several timestamps.

## Audio and Image objects

Audio: `id`, `collection_id`, `name`, `length`;
`generate_url()` (signed playback URL), `get_transcript(start, end)`,
`get_transcript_text(start, end)`, `generate_transcript(force)`,
`delete()`.

Image: `id`, `collection_id`, `name`, `url` (may be `None` for
generated images — always use `generate_url()` for a reliable signed
URL), `generate_url()`, `delete()`. The `url is None` case is the
classic generated-thumbnail bug: code that stores `image.url` works
for uploads and breaks for generations.

## Search parameters and results

```python
results = video.search(
    query="product demo",
    search_type=SearchType.semantic,    # semantic | keyword | scene | llm
    index_type=IndexType.spoken_word,   # spoken_word | scene
    result_threshold=None,              # max results
    score_threshold=None,               # min relevance (0.3+ for scenes)
    dynamic_score_percentage=None,
    scene_index_id=None,                # via **kwargs; target one scene index
    filter=[],                          # metadata filters (scene search)
)
```

`filter` is an explicit named parameter; `scene_index_id` passes
through `**kwargs`. Scene search = `SearchType.semantic` with
`IndexType.scene`. **No matches raises `InvalidRequestError("No
results found")`** — always wrap search in try/except and treat that
as an empty result set, distinguishing it from real errors by
message/type so genuine failures are not swallowed as "no hits".

`SearchResult`: `get_shots()` → `list[Shot]`, `compile()` → stream
URL of all shots, `play()` → opens compiled stream. `Shot`:
`video_id`, `video_length`, `video_title`, `start`, `end` (seconds),
`text` (matched content), `search_score`, `generate_stream()`,
`play()`. Shots can overlap; dedupe/sort by start before building a
timeline, and pad boundaries slightly when a cut mid-sentence would
be jarring — then re-check total duration.

Collection search is semantic-only across all videos in the
collection; for keyword or scene search, iterate videos. Namespace
`coll.search(query, namespace="rtstream")` searches RTStreams and
returns `RTStreamSearchResult`.

## Meeting object

Properties: `id`, `collection_id`, `status`, `video_id` (after
completion), `bot_name`, `meeting_title`, `meeting_url`,
`speaker_timeline`, `is_active` (initializing/processing),
`is_completed`. Methods: `refresh()` → updated `Meeting`;
`wait_for_status(target_status, timeout=14400, interval=120)` →
bool (poll; defaults are 4h/2min — set explicit values matching
your job's real deadline instead of inheriting them blindly).

## Timeline and editor (summary; detail in editor-deep.md)

`from videodb.timeline import Timeline`; assets from `videodb.asset`
(`VideoAsset`, `AudioAsset`, `ImageAsset`, `TextAsset`, `TextStyle`).
`timeline.add_inline(asset)` sequences video on the main track;
`timeline.add_overlay(start, asset)` overlays audio/image/text at an
absolute timestamp; `timeline.generate_stream()` compiles.
The separate Editor API (`videodb.editor`: `Timeline`, `Track`,
`Clip`, `CaptionAsset`, `FontStyling`, …) is track-based and owns
animated captions. **Do not mix assets between the two APIs.**

## Enums and constants

```python
from videodb import (
    SearchType,          # semantic, keyword, scene (may need paid plan), llm
    IndexType,           # spoken_word, scene
    SceneExtractionType, # shot_based, time_based, transcript
    SegmentationType,    # sentence, llm
    Segmenter,           # word, sentence, time
    MediaType,           # video, audio, image
    TranscodeMode,       # economy, lightning
    ResizeMode,          # crop, fit, pad
    ReframeMode,         # simple, smart
    RTStreamChannelType,
    SubtitleStyle, SubtitleAlignment, SubtitleBorderStyle,
    TextStyle,           # also: from videodb.asset import TextStyle
)
```

`SubtitleStyle(font_name="Arial", font_size=18,
primary_colour="&H00FFFFFF", bold=False, …)` — ASS-style colour
strings (`&H00FFFFFF` white); check the installed class for the full
field list. `TextStyle(fontsize=24, fontcolor="black",
boxcolor="white", font="Sans", text_align="T", alpha=1.0, …)` —
full parameter table in editor-deep.md.

Scene extraction choice: `shot_based` splits on visual shot
boundaries (general purpose, action content); `time_based` fixed
intervals (uniform sampling, long static content); `transcript`
speech-driven boundaries (talking-head material where visuals barely
change).

## Exceptions

```python
from videodb.exceptions import (
    AuthenticationError,   # missing/invalid VIDEO_DB_API_KEY
    InvalidRequestError,   # bad URL, unsupported format, bad params, no results
    RequestTimeoutError,   # server took too long
    SearchError,           # searching before indexing, invalid search type
    VideodbError,          # base class: server/network/generic
)
```

Catch narrowly: `AuthenticationError` → fix credentials, never
retry-loop; `InvalidRequestError` with "No results found" → empty
set; other `InvalidRequestError` → fix the request; timeouts →
check whether the job actually landed before resubmitting (a
resubmitted upload/index is a second paid operation); `SearchError`
→ index first. Already-indexed handling: spoken words use
`force=True`; scene index errors carry the existing ID — extract
with `re.search(r"id\s+([a-f0-9]+)", str(e))` and reuse it rather
than failing the pipeline.

## Cost, quota, and lifecycle discipline

- `conn.check_usage()` before bulk ingest/generation; generation
  and indexing are the metered operations, search is comparatively
  cheap — budget accordingly.
- Index once, search many: persist `scene_index_id`s and media IDs
  in your own store keyed by source identity.
- Stream URLs are generated artifacts; store media IDs and
  regenerate URLs rather than persisting URLs that may expire.
- Deletes are destructive and immediate: confirm collection/video ID
  and ownership before calling; `make_public()` likewise.
- Negative timestamps on a Timeline silently produce broken streams:
  validate `start >= 0` and `end > start` before constructing assets.
