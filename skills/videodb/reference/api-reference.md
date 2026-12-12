# VideoDB API Reference (working notes)

Confirm signatures against the installed `videodb` SDK version; this file records the operational shape, error behavior, and parameter discipline, not a frozen spec.

## Connection and collections

```python
import os
from videodb import connect
conn = connect(api_key=os.environ["VIDEO_DB_API_KEY"])
coll = conn.get_collection()                    # default
coll = conn.create_collection(name="project-x") # named, per project/customer
colls = conn.get_collections()
```

Collections isolate media/indexes — one per project/customer/environment. API key from environment/secret manager only; never in code, notebooks committed to git, or logs.

## Upload / ingest

```python
video = coll.upload(url="https://…/talk.mp4")          # URL incl. YouTube
video = coll.upload(file_path="./recording.mp4")       # local file
audio = coll.upload(url="https://…/podcast.mp3")       # audio assets
videos = coll.get_videos(); video = coll.get_video(video_id)
```

Attributes to check: `video.id`, `video.length` (seconds), `video.name`, stream URL generation. Large uploads async — poll status before indexing. Failures: unreachable URL, unsupported codec/container, quota. Record video IDs in your DB; searching by name is not an identity strategy.

## Indexing

```python
video.index_spoken_words()                 # transcript + semantic/keyword index
scene_index_id = video.index_scenes()      # visual scene index
```

Spoken-words re-index: errors if exists unless force flag used — catch and reuse. Scene index: no force; extract existing index ID from error/reuse. Indexing is async for long media; search before completion returns nothing/errors — check index status. Cost/time scale with duration: index what you'll search.

## Search

```python
from videodb.exceptions import InvalidRequestError
try:
    results = video.search("pricing announcement")
except InvalidRequestError:
    results = None  # no matches
shots = results.get_shots() if results else []
for s in shots:
    print(s.start, s.end, s.text, s.score)
stream_url = results.play() if results else None
```

Collection-level search across videos where supported. Scene search with `index_id` + score threshold (≥0.3 starting point). Keyword vs semantic modes where exposed. Shots carry timestamps — the evidence link back to source.

## Transcript and subtitles

```python
transcript = video.get_transcript()        # segments with start/end/text
subtitle_url = video.generate_subtitle()   # asset for players/editing
```

Transcript segments power chaptering, quote extraction, caption styling. Speaker diarization availability varies — check before promising speaker labels.

## Timeline / editor

Compose assets (video segments, audio, images, text/subtitles) on a timeline; render to stream/file. See editor.md. Segment boundaries on sentence/scene edges.

## Transcode / reframe

```python
video.transcode(...)      # resolution/quality; async for long media
reframed = video.reframe(start=10, end=40, target="vertical")  # segment sync
# full-length: async, result via webhook, returns None initially
```

Presets vertical 9:16, square 1:1, landscape 16:9, custom dimensions. See streaming.md/editor.md.

## Generative

Generate audio (voiceover/music/SFX) and images for timeline assets. See generative.md. Disclosure/licensing discipline applies.

## RTStream / capture

Register RTSP/RTMP live sources and desktop capture sessions; record, index, search, alert. See capture.md. WebSocket event listener pattern for alerts with reconnect/backoff; persist events to state dir, not repo.

## Error taxonomy

InvalidRequestError (no results, bad params) · auth errors (key/collection) · quota/rate limit (backoff, report) · async job failures (poll status, surface reason) · network (retry bounded, idempotency awareness on upload — check collection before re-uploading duplicates). Log IDs + operation, never the API key.

## Quotas and cost discipline

Upload/index/search/generation consume quota/money by duration/usage. Batch thoughtfully, cache stream URLs/results in your app layer where terms allow, delete test media, set alerts on usage. Estimate cost before bulk ingest of archives; pilot on a sample.

## SDK usage discipline

Pin SDK version; read changelog on upgrades (method renames, async behavior). Wrap SDK calls in your own service layer: retries with backoff for transient errors, timeouts, structured logging (operation, video/collection IDs, duration), metrics. Async jobs (index/transcode/reframe/generate) tracked in your DB with status polling/webhooks and user-visible progress. Idempotency: check-before-create for uploads/collections to survive retries without duplicates.

## Data lifecycle

Retention per collection, deletion API usage when content must be removed (privacy requests, rights expiry), export-before-delete where archival required. Access control: API keys scoped per environment, collections per customer/tenant, signed stream URLs short-lived. Audit log of searches/exports for sensitive archives.

## Testing with VideoDB

Mock SDK in unit tests (recorded response shapes), integration tests against sandbox collection with small fixture videos, contract checks after SDK upgrades. Never run tests against production collections; test media deleted in teardown; quota alerts on test accounts.
