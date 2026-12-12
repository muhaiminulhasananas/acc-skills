# Capture Reference: Sessions, Channels, Events

Desktop capture records screen + audio with real-time AI processing.
Currently macOS only for the desktop client. This file is the
code-level contract; `capture.md` is the operational workflow and
shutdown sequence. Read both before running a session — most capture
failures are lifecycle mistakes, not API mistakes.

## WebSocket events

Connect first, start pipelines second: AI pipeline methods take the
WebSocket `connection_id`, and events emitted before you connect are
events you do not receive.

```python
ws_wrapper = conn.connect_websocket()
ws = await ws_wrapper.connect()
ws_id = ws.connection_id
async for message in ws.receive():
    handle(message)
```

| Channel | Source | Content |
|---|---|---|
| `capture_session` | Session lifecycle | Status changes |
| `transcript` | `start_transcript()` | Speech-to-text |
| `visual_index` / `scene_index` | `index_visuals()` | Visual analysis |
| `audio_index` | `index_audio()` | Audio analysis |
| `alert` | `create_alert()` | Alert notifications |

Session lifecycle events:

| Event | Status | Key data |
|---|---|---|
| `capture_session.created` | `created` | — |
| `capture_session.starting` | `starting` | — |
| `capture_session.active` | `active` | `rtstreams[]` |
| `capture_session.stopping` | `stopping` | — |
| `capture_session.stopped` | `stopped` | — |
| `capture_session.exported` | `exported` | `exported_video_id`, `stream_url`, `player_url` |
| `capture_session.failed` | `failed` | `error` |

Wait for `active` before starting AI pipelines (the RTStream list
arrives with it), and for `exported` before tearing down the
listener (final video URLs arrive with it). A `failed` event's
`error` is the diagnosis; do not retry blindly over it.

## Event persistence (JSONL)

The listener pattern persists every event as one JSON line, stamped
with receipt time, so other processes can query history without
holding the socket:

- State directory: `$VIDEODB_EVENTS_DIR`, else
  `$XDG_STATE_HOME/videodb`, else `~/.local/state/videodb`
  (mode `0700` — events can contain transcript/screen content).
- Files: `videodb_events.jsonl` (events), `videodb_ws_id`
  (connection ID for pipeline calls), `videodb_ws_pid` (listener PID).
- `--clear` truncates old events at first connection — right for a
  new session, wrong for a reconnect that must keep history.
- Each stored event gains `ts` (ISO) and `unix_ts` receipt stamps;
  channel defaults from `event` when `channel` is absent.

Reading events back:

```python
events_path = Path.home() / ".local" / "state" / "videodb" / "videodb_events.jsonl"
cutoff = time.time() - 600
transcripts, recent, visual = [], [], []
for line in events_path.open(encoding="utf-8"):
    event = json.loads(line)
    if event.get("channel") == "transcript":
        transcripts.append(event)
    if event.get("unix_ts", 0) > cutoff:
        recent.append(event)
    if event.get("channel") == "visual_index" and \
            "code" in event.get("data", {}).get("text", "").lower():
        visual.append(event)
```

Query patterns this enables: transcripts from the last N minutes,
visual-index events mentioning a keyword, session state from the
latest lifecycle event. Rotate or clear the file between sessions
by policy; an ever-growing JSONL of screen descriptions is a
privacy liability with a search feature.

## CaptureSession (server side)

| Method | Returns | Notes |
|---|---|---|
| `conn.create_capture_session(end_user_id, collection_id, ws_connection_id, metadata)` | `CaptureSession` | Pass the listener's ws ID |
| `conn.get_capture_session(capture_session_id)` | `CaptureSession` | |
| `conn.generate_client_token()` | `str` | Auth for the desktop client |
| `session.id` | `str` | |
| `session.get_rtstream(type)` | `list[RTStream]` | `type`: `"mic"`, `"screen"`, `"system_audio"` |

After the session is active, retrieve RTStreams per channel type and
start transcript/index pipelines on each (see
capture-rtstream-deep.md). Save session ID + RTStream IDs to a file
other scripts can read; do not rely on process memory across the
long-lived capture process and short-lived control scripts.

## CaptureClient (desktop side)

```python
from videodb.capture import CaptureClient
client = CaptureClient(token=client_token)
await client.request_permission("microphone")
await client.request_permission("screen_capture")
channels = await client.list_channels()
await client.start_capture_session(session_id, selected_channels,
                                   primary_video_channel_id)
# … keep the process alive …
await client.stop_capture()
await client.shutdown()
```

| Method | Notes |
|---|---|
| `request_permission(type)` | `"microphone"`, `"screen_capture"`; OS prompts on first use |
| `list_channels()` | `Channels` grouped by type |
| `start_capture_session(id, channels, primary_video_channel_id)` | Begin streaming selected channels |
| `stop_capture()` | Graceful stop; export follows |
| `shutdown()` | Release client resources |

**The client process must stay alive for the whole capture.** It
runs the local recorder binary; if the Python process exits, the
recorder is killed and capture stops silently. Run capture as a
long-lived background process with signal handling
(`asyncio.Event` + SIGINT/SIGTERM), write a PID file (overwritten
every run), and stop it by signal so `stop_capture()` +
`shutdown()` run in the handler.

## Channels

`list_channels()` returns groups: `channels.mics`,
`channels.displays`, `channels.system_audio`. Each group has
`.default` (or `None`) and `.all()`. Each channel: `id`, `type`
(`"mic"`, `"display"`, `"system_audio"`), `name`, and `store` —
set `store = True` on channels to persist as video; unstored
channels stream for AI processing without becoming library media.
Choosing channels is a privacy decision: screen + system audio +
mic captures everything, including notifications and other people's
voices. Capture the minimum the task needs, tell participants, and
mind retention of exported video and event logs.

## Session lifecycle, end to end

1. Start WebSocket listener (`--clear` for a new session); wait for
   the ws-ID file.
2. Read ws ID; create capture session; generate client token.
3. Init client; request permissions; list/select channels; set
   `store` deliberately.
4. Start session; wait for `capture_session.active`; save session
   info (IDs) for other scripts.
5. Keep the capture process alive (signal-driven); PID file written.
6. Start AI pipelines per RTStream from a separate script.
7. Process events per use case (log activity, summarize, alert).
8. Stop by SIGTERM → `stop_capture()` → `shutdown()`.
9. Wait for `capture_session.exported`; record video ID/URLs.
10. Stop the listener last. Killing it before export loses the
    final URLs.

Shutdown order is the contract: session stop, export wait, listener
stop. Reversing it is the standard way to lose the recording's
identity while keeping its cost.

## Reliability and security checklist

- Listener auto-reconnects with exponential backoff and resumes
  appending; dedupe by event identity where double-processing
  matters.
- Client token and API key stay in env/secret store; the ws ID is
  not a credential but still identifies a live session — treat
  state files as private (`0700` directory).
- Permissions denied (mic/screen) surface as start failures: check
  OS privacy settings before debugging code.
- Exported video and transcripts inherit the sensitivity of what
  was on screen; apply the same retention/access rules as the
  source material.
