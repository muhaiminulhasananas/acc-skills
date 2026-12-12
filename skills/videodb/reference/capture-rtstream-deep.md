# RTStream Deep Reference: Live Ingest, AI Pipelines, Alerts

RTStreams are live sources — RTSP/RTMP feeds or capture-session
channels — that record continuously and accept AI pipelines
(transcription, audio/visual indexing, alerts) while recording.
Use cases: meeting capture with summarization, screen-activity
tracking, live event detection on camera feeds, searchable live
archives. Sources: `coll.connect_rtstream(url, name, ...)` for
RTSP/RTMP; `session.get_rtstream("mic"|"screen"|"system_audio")`
from a capture session, then `coll.get_rtstream(rts["rtstream_id"])`
for the full object.

## Collection-level RTStream methods

| Method | Returns | Notes |
|---|---|---|
| `coll.connect_rtstream(url, name, ...)` | `RTStream` | Create from RTSP/RTMP URL |
| `coll.get_rtstream(id)` | `RTStream` | Existing stream |
| `coll.list_rtstreams(limit, offset, status, name, ordering)` | `list[RTStream]` | Filter/paginate |
| `coll.search(query, namespace="rtstream")` | `RTStreamSearchResult` | Search across streams |

## RTStream methods

| Method | Returns | Notes |
|---|---|---|
| `rtstream.start()` / `stop()` | `None` | Begin/end ingestion |
| `rtstream.generate_stream(start, end)` | `str` | Playback URL for a recorded window; **Unix timestamps** |
| `rtstream.export(name=None)` | `RTStreamExportResult` | Permanent video |
| `rtstream.index_visuals(prompt, batch_config, ...)` | `RTStreamSceneIndex` | Visual AI analysis |
| `rtstream.index_audio(prompt, batch_config, ...)` | `RTStreamSceneIndex` | Audio LLM summarization |
| `rtstream.list_scene_indexes()` | `list[RTStreamSceneIndex]` | |
| `rtstream.get_scene_index(index_id)` | `RTStreamSceneIndex` | |
| `rtstream.search(query, ...)` | `RTStreamSearchResult` | Indexed content |
| `rtstream.start_transcript(ws_connection_id, engine)` | `dict` | Live transcription |
| `rtstream.get_transcript(page, page_size, start, end, since)` | `dict` | Paged transcript |
| `rtstream.stop_transcript(engine)` | `dict` | |

Starting/stopping and windows:

```python
rtstream.start()
start_ts = time.time()
time.sleep(60)                      # recording…
end_ts = time.time()
stream_url = rtstream.generate_stream(start=start_ts, end=end_ts)
rtstream.stop()
export_result = rtstream.export(name="Meeting Recording 2026-01-15")
```

Timestamps here are wall-clock Unix time, not media-relative
seconds — the single most common RTStream bug is passing `0`/`60`
and getting an empty or wrong window. Record `time.time()` at the
moments you care about, in the same clock domain, and allow a few
seconds of ingest latency before generating a stream for a window
that just ended.

Export result properties: `video_id`, `stream_url` (HLS),
`player_url`, `name`, `duration`. After export, the video is a
normal library video: index spoken words (`force=True`), search,
compile highlights.

## AI pipelines and batch configuration

Both index methods return an `RTStreamSceneIndex` and accept
`prompt`, `batch_config`, `model_name` (`mini`/`basic`/`pro`/
`ultra` for visuals), `name`, and `ws_connection_id` for live
results. The prompt defines what the model extracts — ask for
structured JSON when downstream code parses it, and keep vocabulary
aligned with future search/alert queries.

Audio batching (`index_audio`): segment by `{"type": "word",
"value": N}` (every N words), `{"type": "sentence", "value": N}`,
or `{"type": "time", "value": seconds}`. Examples: every 50 words
for dense speech summaries; every 30 seconds for meeting cadence.

Visual batching (`index_visuals`): only `type: "time"` is supported,
with `value` = window seconds and `frame_count` = frames extracted
per window. Example: `{"type": "time", "value": 2, "frame_count":
5}` — 5 frames every 2 seconds. Frame count and window size trade
cost against temporal resolution: screen-content changes (slide
flips, code edits) need denser sampling than a static camera.

| Indexing | `type` options | `value` | Extra keys |
|---|---|---|---|
| Audio | `word`, `sentence`, `time` | words / sentences / seconds | — |
| Visual | `time` only | seconds | `frame_count` |

## Transcription

`start_transcript(ws_connection_id, engine)` streams speech-to-text
to the `transcript` WebSocket channel; `get_transcript(page,
page_size, start, end, since)` pages stored transcript (use `since`
for incremental polling without re-reading history);
`stop_transcript(engine=None)` ends it. Transcript, audio index,
and visual index are complementary: transcript is verbatim speech,
audio index is summarized meaning, visual index is what was shown.
Summaries built only from transcript miss everything that was
displayed but not said.

## RTStreamSceneIndex

Properties: `rtstream_index_id`, `rtstream_id`, `extraction_type`
(`time` or `transcript`), `extraction_config`, `prompt`, `name`,
`status` (`connected`, `stopped`).

| Method | Returns | Notes |
|---|---|---|
| `index.get_scenes(start, end, page, page_size)` | `dict` | Indexed scenes in window |
| `index.start()` / `stop()` | `None` | Resume/pause indexing |
| `index.create_alert(event_id, callback_url, ws_connection_id)` | `str` alert_id | |
| `index.list_alerts()` | `list` | |
| `index.enable_alert(alert_id)` / `disable_alert(alert_id)` | `None` | |

Manage indexes explicitly: list them before creating new ones
(duplicate pipelines double cost and event volume), stop indexes
whose purpose ended, and record index IDs with their prompts —
an unnamed index with a forgotten prompt produces scenes nobody can
interpret.

## Events and alerts

Detection events are defined once, then bound to indexes as alerts:

```python
event_id = conn.create_event(event_prompt="A person enters the frame",
                             label="person-entered")
events = conn.list_events()
scene_index = rtstream.index_visuals(prompt="…", batch_config={...},
                                     ws_connection_id=ws_id)
alert_id = scene_index.create_alert(event_id=event_id,
                                    callback_url="https://example.com/hook",
                                    ws_connection_id=ws_id)
alerts = scene_index.list_alerts()
scene_index.disable_alert(alert_id)
scene_index.enable_alert(alert_id)
```

Delivery: WebSocket for real-time dashboards/live UI; webhook
(<1s) for server-to-server automation. Alert payloads carry the
stream/player URLs for the detected window. Alert hygiene: an
over-broad event prompt fires constantly and trains everyone to
ignore it — tune the prompt, test against recorded footage, and
disable rather than delete while tuning so history stays comparable.
False-positive rate is part of the deliverable, not an afterthought.

## WebSocket integration

Channels: `transcript` (start_transcript), `scene_index`
(index_visuals), `audio_index` (index_audio), `alert`
(create_alert), plus `capture_session` lifecycle. The listener
pattern (JSONL persistence, ws-ID/PID files, backoff reconnect) is
specified in capture-reference.md; an own implementation ships as
`scripts/ws_listener.py` in this skill.

## Complete workflow: record → export → search

```python
rtstream.start()
time.sleep(1800)  # 30-minute meeting; in practice, event-driven stop
stream_url = rtstream.generate_stream(start=start_ts, end=time.time())
export_result = rtstream.export(name="Weekly Standup Recording")
rtstream.stop()
video = coll.get_video(export_result.video_id)
video.index_spoken_words(force=True)
try:
    results = video.search("action items and next steps")
    highlights = results.compile()
except InvalidRequestError:
    highlights = None  # no matches: report, don't fabricate
```

Order matters: generate the immediate playback URL while recording
if users need it, export for permanence, stop ingestion when done
(an unstopped RTStream keeps recording and billing), then index and
search the exported video. Every long-lived resource — stream,
index, transcript, alert, listener — needs an explicit stop owner
in the runbook.

## Reliability checklist

- Unix timestamps for windows; ingest-latency allowance.
- Stop what you start: streams, indexes, transcripts, alerts,
  capture client, listener — in the documented order.
- Persist IDs (stream, index, alert, exported video) with prompts
  and batch configs for reproducibility.
- Webhook endpoints authenticated and idempotent; alert delivery
  can repeat.
- Privacy: live capture of people/screens needs consent, notice,
  retention limits, and access control on exports and event logs.
