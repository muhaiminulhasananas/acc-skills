# VideoDB Workflows, Testing, and Cost Discipline

## Choosing the right primitive (decision tables)

Ingest source:

| Source | Route | Notes |
|---|---|---|
| Public media URL | `coll.upload(url=…)` | Direct file URL preferred |
| YouTube | `coll.upload(url="https://www.youtube.com/watch?v=…")` | Or `conn.youtube_search` to find candidates first |
| Local file | `coll.upload(file_path=…)` | Record returned ID + source hash |
| Live RTSP/RTMP | `coll.connect_rtstream(url, name)` | Start/stop ownership explicit |
| Desktop screen/mic | Capture session + client | macOS client; consent; lifecycle order |
| Meeting | `record_meeting(meeting_url, bot_name)` | Poll `wait_for_status` with real deadlines |
| Nothing yet | `generate_video/image/music/voice` | Plan gates; prompt provenance |

Find moments:

| Need | Index | Search |
|---|---|---|
| Spoken content, meaning | Spoken words | Semantic |
| Exact name/code/phrase | Spoken words | Keyword |
| Visual content | Scenes (named prompt) | Semantic + scene index, threshold 0.3+ |
| Across a library | Per-video indexes | Collection semantic; per-video for keyword/scene |
| Live feeds | RTStream pipelines | Namespace search, then per-stream |
| Structured extraction | Scenes/transcript | Retrieve shots → `generate_text(response_type="json")` |

Shape output:

| Need | Primitive | Watch out |
|---|---|---|
| Play whole video | `generate_stream()` / `player_url` | Cached URL on repeat calls |
| Play segments | `generate_stream(timeline=[(s,e),…])` | Validate bounds |
| Edited composition | Timeline inline + overlays | Absolute overlay times; no transitions |
| Animated captions | Editor API `CaptionAsset` | ASS colour order; index first |
| Burned subtitles | `add_subtitle(style)` | URL includes subtitles |
| Aspect change | `reframe` segment/async | Smart vs simple; verify framing |
| Encode change | `transcode` + configs | Callback required; poll job |
| File out | `download()` | Verify size/checksum after transfer |

## End-to-end recipes

### Meeting search to highlights

Record or upload → index spoken words (`force=True`) → search
decisions/action items/topics → dedupe overlapping shots, sort →
timeline with title card and section labels at cumulative offsets →
stream + manifest (timestamps, matched text, scores). Report
no-match topics explicitly; never pad a reel with irrelevant shots
to hit a duration.

### Archive Q&A (RAG over video)

Catalogue collections with media/index IDs → collection semantic
search for candidate videos → per-video search for evidence shots →
`generate_text` over retrieved transcript/scene text only, with
citations as (video_id, start, end) → answer distinguishes evidence
from inference. Chunk long transcripts by retrieval, not by blind
splitting; an answer without timestamped evidence is a summary of
the model's priors, not of the archive.

### Bulk archive ingestion

Preflight `check_usage()` and plan limits → ingest in batches with
per-item state (source, media ID, index IDs, status) persisted
outside the platform → index spoken words for all, scenes where
visual search is a stated need → failures retried by state, not by
re-uploading successes → spot-check search on known phrases per
batch. Idempotency keys are your source identity (URL/hash), since
re-upload creates a second paid copy.

### Moderation / review queues

Scene-index prompt per policy category + keyword lists for speech →
search/alert into a queue with shot evidence → human verdict →
feedback tunes prompts/thresholds. Measure precision on reviewed
items; a queue nobody trusts gets ignored, which is worse than a
smaller honest one.

### Live event recap

Upload/connect → index → generate title image and music → search
keynote/demo topics (top shots each) → timeline: title overlay,
section labels at offsets, music overlay mixed → stream → verify
duration/audio/captions → publish with manifest.

### Social cutdowns

Find the moment (search) → reframe short segment vertical/square
(smart mode) → captions via add_subtitle or CaptionAsset → verify
subject stays framed and text is legible at delivery size → export
per platform ratio from the same source segment, not from each
other's outputs.

## Error handling checklist

| Situation | Signal | Response |
|---|---|---|
| Missing/invalid key | `AuthenticationError` | Fix env/secret; no retry loop |
| Already indexed (speech) | "already exists" | `force=True` in pipelines |
| Scene index exists | Error carrying ID | Extract ID, reuse |
| No search matches | `InvalidRequestError: No results found` | Empty set; report as such |
| Search before index | `SearchError` | Index first, then search |
| Reframe timeout | Long synchronous call | Short segment, or async + callback |
| Plan gate | "Operation not allowed" / "maximum limit" | Report limit; do not retry |
| Timeout mid-job | `RequestTimeoutError` | Check state before resubmitting |
| Broken stream | Negative/out-of-range timestamps | Validate asset bounds pre-build |
| Muted edit | `disable_other_tracks` default True | Set False for music-under-speech |
| Missing thumbnail URL | Generated `image.url is None` | `generate_url()` |
| Collection keyword search | `NotImplementedError` | Per-video search instead |

Retry policy: retry transport failures with backoff only where the
operation is idempotent or state-checked; uploads, generation, and
index creation are paid side effects — verify whether the first
attempt landed before paying for a second.

## Testing strategy

Unit (fakes, no quota): request-building, no-results handling,
existing-index ID extraction, timestamp validation, overlay offset
arithmetic, shot dedupe/sort, manifest shape, prompt compilation,
cost estimation. These catch the glue bugs that dominate real
failures.

Integration (small known media, recorded quota): upload a short
clip with known speech/visuals → index → search present and absent
phrases → compile → segment stream → reframe 10s vertical →
subtitle → one small generation → delete test media. Assert
durations, URL presence, caption text on known words.

Live drills (staging): capture session lifecycle including export
wait; RTStream start/window/export/stop; alert firing on recorded
footage; listener disconnect/reconnect with history preserved;
webhook receipt idempotency. Each drill ends with every long-lived
resource stopped and the stop verified.

## Cost and quota management

- Metered: ingest/storage, indexing, generation, dubbing,
  transcode/reframe compute, live pipeline minutes. Cheap: search,
  metadata reads, stream generation.
- `check_usage()` before bulk work; estimate per-item cost × count
  and state it before running.
- Cache by identity: media by source hash/URL, indexes by
  (video, prompt, model), generations by (prompt, parameters),
  transcripts by video. Persist IDs in your own store.
- Prefer short segments for experiments; full-length reframe and
  generation are where budgets go to die.
- Stop live resources promptly; an idle RTStream/index/transcript
  is a meter running.
- Delete test media and obsolete indexes by recorded ID, with
  confirmation — cleanup is cost control, but deletion is
  irreversible.

## Data lifecycle and privacy

Collections default private; `make_public()` is an explicit,
reviewed decision. Capture/RTStream material inherits the
sensitivity of the room/screen it recorded: consent, notice,
minimum channels, retention limits, access control on exports,
transcripts, and event JSONL (state dir mode 0700). Generated
voice/dubbing of real people requires consent and policy
compliance; generated media is labelled as generated. Deletion
requests must reach derived artifacts too: indexes, transcripts,
exports, event logs, and your own catalogue rows.

## Verification gate (any VideoDB deliverable)

- IDs recorded: collection, media, indexes, generated assets, jobs.
- Stream plays; duration matches manifest; audio/captions verified.
- Timestamps/evidence cited for search-derived claims.
- Cost/quota impact stated; live resources stopped.
- No public visibility, deletion, or paid resubmission without
  explicit intent and state check.
