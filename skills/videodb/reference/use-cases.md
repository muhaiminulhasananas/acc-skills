# VideoDB Use Cases and Workflow Recipes

## Capability map

| Goal | Approach |
|---|---|
| Find moments in video | Index spoken words/scenes → search → compile clips |
| Create highlights | Search multiple topics → build timeline → generate stream |
| Add subtitles | Index spoken words → `add_subtitle()` or CaptionAsset |
| Record screen + AI | Capture session → AI pipelines → export video |
| Monitor live streams | Connect RTSP → index scenes → create alerts |
| Reformat for social | `reframe()` to target aspect ratio |
| Combine clips | Timeline with multiple assets → generate stream |
| Resize/re-encode | `conn.transcode()` with VideoConfig/AudioConfig |
| Voiceover/music/SFX/thumbnail | `generate_voice/music/sound_effect/image` |
| Dub/translate | `dub_video()` / `translate_transcript()` |
| Ask questions of an archive | Retrieve shots → `generate_text` over evidence |

## Video search and highlights

**Highlight reels.** Index once; search per topic; merge, dedupe,
sort shots; label sections at cumulative offsets; timeline; stream.
Keep the manifest (video_id, start, end, topic, score) — the reel
must be explainable shot by shot.

**Searchable video libraries.** Bulk-ingest into collections by
domain/owner; index spoken words for everything, scenes where
visuals matter; persist media and index IDs in your own catalogue
with source provenance. Collection semantic search for discovery,
per-video keyword/scene search for precision. Re-indexing policy:
new prompt/model = new named scene index, old one kept until
consumers migrate.

**Extract specific clips.** Segment streams
(`generate_stream(timeline=[(start, end)])`) for viewing/sharing;
timeline assets when clips join an edit; `download()` when a file
must leave the platform. Pad boundaries for sentence completeness
and verify the clip starts/ends where intended.

## Video enhancement

**Professional polish.** Subtitles (styled via SubtitleStyle or
CaptionAsset animation), title/label text overlays, logo image
overlay, generated music mixed under programme audio
(`disable_other_tracks=False`, pre-mixed level — no timeline volume
control), hard cuts only (no transitions exist; design edits that
cut cleanly).

**AI-enhanced content.** Generated thumbnails at delivery ratio,
narration from transcript-derived scripts, dubbing for other
languages, scene-description-driven chaptering. Label generated
material; verify names/numbers in captions, narration, and dubs.

## Real-time capture (desktop/meeting)

**Screen + audio recording with AI.** Capture session with mic,
display, system audio channels; `store=True` only where persistence
is intended; transcript + visual/audio indexes live; export on stop.
The capture process stays alive and signal-stopped; listener stops
last (capture-reference.md).

**Meeting capture with summarization.** `record_meeting` bot or
capture session; speaker timeline from the Meeting object;
transcript + audio index for decisions/action items; search the
export for commitments. Consent and notice for participants are
prerequisites, not paperwork after the fact.

**Screen activity tracking.** Visual index with a prompt naming the
applications/activities of interest; query the JSONL event log for
mentions; summarize per interval. Minimum-necessary channels and
retention limits — this is surveillance-shaped tooling even when
the intent is benign self-tracking.

**Post-session processing.** Export → index → search/compile →
generate_text summary over retrieved evidence → publish stream +
manifest. Automate as a pipeline keyed by exported video ID so
re-runs are idempotent (`force=True`, existing-index reuse).

## Live stream intelligence (RTSP/RTMP)

**Connect external streams.** `connect_rtstream` per camera/feed;
start/stop under explicit ownership; windows by Unix timestamp;
export notable windows to permanent video.

**Real-time event detection.** Visual index + detection event +
alert (webhook for automation, WebSocket for dashboards). Tune
event prompts against recorded footage; measure false positives;
disable while tuning.

**Live stream search.** Namespace search across RTStreams for
"which feed showed X", then per-stream search and window streams
for evidence.

## Content moderation and safety

**Automated content review.** Scene index prompts describing the
policy categories; search/alert on matches; human review of flagged
shots with timestamps and matched text as evidence. Scores are
triage signals, not verdicts.

**Profanity detection.** Spoken-word index + keyword search for the
term list; transcript evidence per hit; subtitle/dub workflows must
not reintroduce flagged language. Keyword lists need context review
— quoted, educational, and reclaimed usage are not violations by
string match alone.

## Platform integration

**Social media formatting.** `reframe` vertical/square/landscape or
custom dimensions; short segments synchronously, full-length async
with callback; smart mode for moving subjects, simple centre crop
for static centred content; spot-check edges.

**Transcode for delivery.** `conn.transcode` with resolution,
quality (default 23, lower is better), framerate, aspect ratio,
resize mode (crop/fit/pad), audio mute; economy vs lightning mode
by deadline; poll job details; verify output specs.

**Shareable links.** Player URLs for embedding, stream URLs for
players, signed URLs for audio/images. Regenerate from IDs rather
than persisting URLs; public collections only by explicit decision.

## Desktop perception (agent use)

An agent with capture running can answer "what was on screen /
said in the last five minutes" from the JSONL event log: transcript
channel for speech, visual_index for screen content, filtered by
`unix_ts` window and keyword. Bound the window, cite timestamps,
and remember the log is only as complete as the listener's uptime —
absence of an event is not proof of absence on screen.

## Canonical prompt-to-workflow mapping

- "Find where they discuss pricing" → spoken-word index (force) →
  semantic search → shots with timestamps/text → compile.
- "Make a 60s highlight reel" → multi-topic search → dedupe/sort →
  timeline with title/labels → stream + manifest.
- "Vertical version for social" → reframe segment or async
  full-length → verify subject framing.
- "Record my screen and summarize" → listener → capture session →
  pipelines → stop/export → summary over evidence.
- "Alert me when a person enters" → RTStream → visual index →
  event → alert webhook/WebSocket.
- "Add subtitles" → index → add_subtitle (styled) or CaptionAsset.
- "Narrate this in Spanish" → dub_video; verify timing/names.
- "Thumbnail + music for this edit" → generate_image/music → IDs →
  timeline overlays.

## Testing and verification for VideoDB workflows

- Unit-test your glue with fakes: no-results exception → empty set;
  existing scene index error → ID extraction; negative timestamp
  rejection; overlay offset arithmetic; manifest generation.
- Integration-test against a small known video: index, search a
  phrase known to exist and one known not to, compile, reframe a
  short segment, generate one small asset. Record quota consumed.
- Before delivery: stream plays, duration matches manifest, audio
  present/not muted as intended, captions accurate on names/numbers,
  aspect/resolution as specified, IDs and prompts recorded, no
  public visibility or deletion performed without explicit intent.
- Failure drills: missing API key, plan-gated call, timeout
  mid-index (check state before resubmitting), listener disconnect
  (backoff reconnect, history preserved unless `--clear`).

## Workflow summary

Ingest or connect → index (spoken/scene/live pipelines) → search or
alert → compose (timeline/compile/reframe/transcode) → generate
assets as needed → deliver stream + manifest → stop live resources
→ verify. Every arrow that costs money or creates a long-lived
resource gets an ID recorded and an owner for stopping it.
