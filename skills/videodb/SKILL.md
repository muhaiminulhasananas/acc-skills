---
name: videodb
description: "Work with video and audio through the VideoDB Python SDK: ingest files, URLs, and RTSP/RTMP streams; index speech and scenes for timestamped search; generate playable clips and HLS streams; transcode, reframe, subtitle, overlay, and dub via timeline edits; monitor live streams and desktop capture with alerts. Use for video search, clipping, transcription, streaming, or live monitoring."
---

# VideoDB

VideoDB treats video as queryable data: ingest it, index what was said and shown, then search by meaning and get back playable moments with timestamps. Edits are timeline compositions rendered as streams, so most operations return a playable URL rather than a file to download.

> SDK surfaces evolve. Confirm method names against the installed `videodb` package version / current docs before writing code against them, and never hard-code an API key — read it from the environment (`VIDEO_DB_API_KEY`).

## Setup

```bash
pip install videodb
export VIDEO_DB_API_KEY="…"   # from the VideoDB console; keep out of code and git
```

```python
import os
from videodb import connect

conn = connect(api_key=os.environ["VIDEO_DB_API_KEY"])
coll = conn.get_collection()  # default collection; use named ones per project
```

## Ingest

Upload from a URL (including YouTube), a local file, or register a live RTSP/RTMP feed as an RTStream:

```python
video = coll.upload(url="https://example.com/talk.mp4")
video = coll.upload(file_path="./recording.mp4")
```

Ingest is asynchronous for large media — check the video's status/length before indexing, and handle upload failures (unsupported codec, unreachable URL) explicitly instead of assuming success.

## Index, then search

Search requires an index; indexing is one-time per video per type:

- **Spoken words:** transcribe and index speech for semantic + keyword search. Re-indexing an already-indexed video errors unless forced — catch that and reuse the existing index.
- **Scenes:** index visual content for queries like "whiteboard with diagram." Scene indexing has no force flag; if an index exists, extract/reuse its ID rather than failing the workflow.

```python
video.index_spoken_words()
results = video.search("quarterly revenue guidance")
for shot in results.get_shots():
    print(shot.start, shot.end, shot.text)
print(results.play())  # playable stream of the matching moments
```

Search with no matches raises an exception rather than returning empty — wrap it and treat "no results" as an empty result set. For scene search, set a score threshold (0.3 is a sane floor) to filter low-relevance noise, and tune it against known queries rather than trusting defaults.

## Streams and clips

Generate HLS stream URLs for whole videos, search results, or time ranges; they play in standard players without render waits. For a permanent clip, export/download the segment. Prefer streaming for review workflows (fast, no storage) and files for delivery.

## Timeline editing

Compose edits as a timeline of assets: video segments, audio (voiceover/music), subtitles generated from the transcript, image/text overlays. Typical jobs:

- **Subtitles:** generate from the spoken-word index, style, and burn in or attach.
- **Dubbing/voiceover:** replace or layer audio tracks per segment.
- **Highlights:** search → collect shots → timeline of those segments → stream.

Keep segment boundaries on sentence/scene edges where possible; mid-word cuts sound broken even when timestamps are "correct."

## Transcode and reframe

Transcode server-side for resolution/quality changes. Reframe aspect ratio for social formats — presets vertical (9:16), square (1:1), landscape (16:9), or custom dimensions with subject-aware cropping. Reframe a short segment synchronously for review; full-length reframes run async and deliver via webhook — design the code for that instead of blocking on a result that returns `None`.

## Live streams and desktop capture

RTStreams ingest live RTSP/RTMP (cameras, broadcasts) and desktop capture sessions. Once connected you can record, index in near-real-time, search what just happened, and set up alerts on detected events (spoken keywords, scene descriptions) delivered via webhook/websocket. For monitoring use cases:

- Define alert conditions narrowly; an alert on "person" in a busy scene is a spam generator.
- Handle reconnects: live sources drop. Listener code should reconnect with backoff and log gaps rather than dying silently.
- Privacy: cameras and desktop capture record people. Only connect sources the user owns or is authorized to monitor, and say what will be recorded/indexed before starting.

## Generative media

The SDK can generate audio (voiceover, music, sound effects) and imagery to fill timeline gaps. Generated assets are for enhancement, not for fabricating footage of real events; label/disclose per platform policy.

## Error handling checklist

- No-results search → empty set, not a crash.
- Already-indexed → reuse index.
- Async jobs (reframe, transcode, indexing) → poll or webhook; surface status to the user instead of hanging.
- Rate limits / quota → back off, report, don't retry in a tight loop.
- Invalid API key / collection → fail fast with a clear message; don't echo the key in logs.

## Verification gate

- Ingested video reports expected duration; index exists before searching.
- Search returns shots whose timestamps, when played, actually contain the queried moment (spot-check at least one).
- Edited/reframed output plays end-to-end; subtitles in sync; aspect ratio correct.
- Live alert path tested with a benign trigger before relying on it.

## Pitfalls

- Searching before indexing finishes and concluding "no results."
- Treating stream URLs as permanent storage; export what must persist.
- Blocking synchronously on async operations.
- Indexing everything by default — indexing costs time and money; index what you'll search.

## Reference files

- `reference/api-reference.md` — connection, collections, upload, errors, quotas
- `reference/search.md` — indexing, spoken/scene/collection search, query craft
- `reference/streaming.md` — HLS streams, transcode, reframe, player integration
- `reference/editor.md` — timeline composition, subtitles, overlays, dubbing
- `reference/capture.md` — RTStream live feeds, desktop capture, alerts, privacy
- `reference/generative.md` — generated assets and use-case catalog

## Worked example: meeting search to highlights

```python
video = coll.upload(url=meeting_url)
video.index_spoken_words()
shots = []
for q in ["decision", "action item", "deadline", "budget approved"]:
    try:
        shots += video.search(q).get_shots()
    except InvalidRequestError:
        pass
# dedupe overlapping shots, sort by start, build timeline, generate stream
```

Report highlights with timestamps + transcript snippets; human approves before export/sharing. Names/numbers in snippets verified against audio.

## Worked example: archive Q&A

Collection of lectures indexed spoken+scene. User query → collection search → top shots with source video + timestamps → playable segment links as citations. Answer grounded in retrieved transcript text; if search returns nothing relevant, say so rather than answering from general knowledge dressed as archive content.

## Decision tables

| Need | Mechanism |
|---|---|
| Find spoken moments | spoken-word index + search |
| Find visual moments | scene index + threshold |
| Playable review link | generated HLS stream |
| Permanent deliverable | export file |
| Social vertical clip | segment reframe + captions |
| Live alert | RTStream + webhook/websocket listener |
| Narration/music gap | generative audio asset |
| Multi-video archive query | collection search with citations |

## More patterns

### Bulk archive ingestion

Pilot sample first (formats, indexing quality, cost per hour). Batch upload with ID mapping persisted (source path/URL ↔ video ID), resumable (skip already-ingested by checksum/source ID), index selectively by value, progress + failure log, quota alerts. Metadata (title, date, speakers, rights) stored in your system keyed by video ID — search results are only as useful as the metadata joining them to context.

### RAG over video

Retrieve shots via search → ground answers in transcript snippets with timestamp citations → playable segment links as evidence. Guardrails: answer only from retrieved content for archive questions, state when retrieval finds nothing, ASR error awareness for names/numbers, access control inherited from collection permissions (don't leak restricted video content through answers).

### Moderation/review queues

Keyword + scene search triage → human review queue with segment links → decisions recorded with timestamps. Automation flags, humans judge; false-positive rate measured; appeals need the exact segment evidence.

### Cost and quota management

Estimate per-hour ingest+index cost from pilot; cache search/stream results in app layer; delete test media; separate collections for prod/test; usage alerts before bulk jobs; generation assets reused not regenerated.

## Deep-dive references

- `reference/api-catalog.md`
- `reference/editor-deep.md`
- `reference/search-streaming-generative.md`
- `reference/capture-reference.md`
- `reference/capture-rtstream-deep.md`
- `reference/use-cases.md`
- `reference/workflows-testing-cost.md`
- `scripts/ws_listener.py`
- `reference/quick-reference.md`
