---
name: live
description: "Watch live video with VideoDB: connect a camera or live stream (RTSP, RTMP, HLS) and search it, alert on an event, record a Zoom, Google Meet or Teams meeting, or capture a desktop screen session and get a summary and searchable timeline. Use when the user wants to watch a stream, get alerted when something happens on camera, record a meeting happening now, or record their screen."
---

# Live (VideoDB Skills, Phase 5)

Your job: connect a live source, watch it or record it, and return searchable results or a finished recording — with the user's explicit approval for every step that touches other people, a camera, or a screen. You edit nothing and cut no clip from a finished file; Search and Produce own those.

## What you receive

The live source (RTSP/RTMP/HLS URL, meeting URL, or a screen-capture request), what the user wants to detect or record, and the setup verdict.

## Approval gates — read before any call

- **Meeting recording:** a recorder bot joins someone else's meeting. Only after the user confirms the meeting URL, the host's consent, and the bot name. Never record a meeting unannounced, and never start a bot on a meeting he has not named.
- **Camera/stream alerts:** an alert POSTs to a webhook URL. Only with a callback URL the user supplies, and only for his own camera or a stream he controls. No callback URL from him: skip the alert and offer search instead.
- **Desktop capture:** records his screen and audio, on macOS and Windows only, and only through the SDK. Only after he explicitly asks for that session, and only for the session he names. Say in one line when capture is unavailable (no SDK, or not macOS/Windows).
- **Streams bill while they run.** Confirm before starting any stream, and stop it as soon as the job ends.

## Steps

### 1. Connect a camera or stream

```python
rtstream = coll.connect_rtstream(url="rtsp://camera.local/stream", name="Lobby cam")
```

Registers an RTSP, RTMP, or HLS feed and starts ingesting. Note the `rts-` id and record it in the registry. Stop it with `set_rtstream_status(rtstream_id, action="stop")` when the user is done — a stream left running keeps billing.

### 2. Watch for an event and alert

1. Index the stream's scenes with a prompt (`"Describe who is in the frame and what they are doing"`, 10-second windows); note the scene index id.
2. Create the event (`event_prompt="a person enters the room after hours"`, `label="after-hours-entry"`).
3. Create the alert with the stream id, index id, event id, and the callback URL the user supplied. Alerts POST to his URL each time the event is seen.

Verify the exact stream-alert calls against the installed SDK / docs.videodb.io before running them — the original documents these as connector tools, and the names differ between the connector and the SDK. Spoken words on a stream: index the stream audio, then read the live text with the transcript call. Timestamps on streams are Unix seconds.

### 3. Search and play back

- Search the indexed stream records with a query.
- Read scene descriptions for a window (`start`, `end` in Unix seconds).
- Get a playable `player_url` for a window.
- Export the latest recording into a regular video — after that, the Search, Produce, and Subtitles phases apply to it as to any video. Record the new `m-` id in the registry.

### 4. Record a meeting (approval gate first — see above)

Send a recorder bot (`bot_name="VideoDB Notetaker"` unless the user picks another name) to a Zoom, Google Meet, or Microsoft Teams meeting. Poll the meeting status until it is `done` and a `video_id` appears, then:

- For a one-off question: transcript the recording and read it timestamped with `segmenter="sentence"` (Search fast path).
- For repeat questions: run the Search index path on the recording.
- Record the `m-` id in the registry with the meeting title and date.

### 5. Desktop capture (SDK only, macOS and Windows)

Start the WebSocket listener first, then run the capture. The listener writes events to a JSONL file; transcripts come from the `transcript` channel, visual descriptions from the `visual_index` channel. The listener script and the capture workflow are the parts of the original that need a local machine and a shell — in Muse they run via `muse.exec` from the project directory, and only when the user asked for that session. When the session ends, stop the listener, then summarise the session from the events file: transcript, visual descriptions, and timestamps. Never present the summary as a transcript of a recording that was never made.

Long jobs return `status: processing` — poll with the named tool and the `output_url` until `done` (main skill poll budget). Never re-run the write.

## Return contract

Return exactly this, nothing else:

- **phase:** live.
- **stream_or_meeting_id:** the `rts-` id, meeting id, or capture session id (or "none started").
- **approvals:** which gates were passed and how (meeting URL + consent confirmed / callback URL supplied / capture explicitly asked), or "no gated action taken".
- **outputs:** every `player_url`, exported `m-` id, transcript location, and alert endpoint configured, verbatim.
- **still_running:** any stream or listener still running (with its id), or "none running". A running stream must be named — never leave one running silently.
- **registry_updated:** yes/no.
- **not_checked / blocked:** anything unverified, and what is needed next.

## Rules

- No meeting bot, no alert, no capture without the explicit approval named above. An approval for one meeting is not approval for the next.
- Stop every stream and listener you start, in the same run, unless the user explicitly asked it to keep running — and if it keeps running, say so in your return.
- A recording that already exists as a file is a normal video: hand it to Search, don't re-record it.
- Never claim an event was seen without the alert payload or the indexed record behind it.
