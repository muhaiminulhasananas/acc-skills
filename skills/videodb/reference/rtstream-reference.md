# VideoDB RTStream and Capture Reference (working notes)

Verify method names/parameters against installed SDK; operational discipline below is version-independent.

## Registering live sources

```python
# shape only
rt = coll.connect_rtstream(url="rtsp://camera.local/stream", name="front-door")
rt.start()          # begin ingestion/recording
# ... later
rt.stop()
segments = rt.get_segments()   # recorded/indexed segments
```

RTMP push sources, RTSP pull sources, and desktop capture sessions share the pattern: register → start → index/alert → stop/export. Credentials in RTSP URLs are secrets: inject from env, never commit, redact in logs (URL userinfo).

## Indexing live content

Spoken/scene indexing over rolling segments; search covers indexed past, with ingestion lag — communicate lag ("searchable up to ~1 minute ago") in UIs. Segment boundaries affect shot timestamps; cite segment + offset consistently.

## Alerts

```python
# shape only
alert = rt.create_alert(
    condition="person entering restricted area",
    webhook_url=os.environ["ALERT_WEBHOOK"],
)
```

Condition craft: specific, observable, time-bounded where relevant. Trial period measuring false positives before operational reliance. Webhook receiver: verify authenticity if signing supported, idempotent handling (duplicate deliveries), fast 200 + async processing, dead-letter logging.

## WebSocket event listener (own implementation pattern)

```python
import asyncio, json, os, random
# connect wss endpoint with auth header from env
# subscribe to stream events; persist each event JSONL to state dir
# on disconnect: backoff 1s -> 60s with jitter, resume, dedupe by event id
# SIGINT/SIGTERM: close cleanly, flush file
```

State directory: `XDG_STATE_HOME/videodb` or `~/.local/state/videodb`, created with restrictive permissions; `--clear` option for new sessions in CLI wrappers. Events file append-only; rotation by date/size.

## Desktop capture sessions

Start capture (screen/window scope, consent visible), stream/index events, search session ("error dialog", "settings page"), export clips. Exclude sensitive windows by procedure; pause for credential entry; retention + access control per capture.md.

## Reliability checklist

Stream-down detection + alerting · reconnect behavior tested by killing source · clock/timestamp basis documented · alert delivery tested end-to-end with benign trigger · quota monitoring for always-on streams (24/7 indexing costs real money — index selectively, e.g. motion/speech-triggered where supported) · retention/deletion automated.

## Security checklist

Authorized sources only · RTSP credentials secret-managed · collection access scoped · webhook authenticated · recordings retention-limited · faces/voices treated as sensitive personal data · audit searches/exports.
