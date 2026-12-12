# VideoDB Live Streams (RTStream) and Desktop Capture

## Sources

- **RTSP/RTMP live feeds:** cameras, broadcast encoders, meeting streams.
- **Desktop capture sessions:** screen recording/perception for support, QA, training, agent observation.

Only connect sources the user owns or is authorized to monitor/record. State what will be recorded, indexed, retained, and who can search it before starting — cameras and desktops capture people, credentials on screen, and private content.

## Workflow

Register stream → start ingestion/recording → near-real-time indexing (spoken/scene) → search recent past ("when was X mentioned/shown?") → alerts on conditions → export segments as clips. Verify method names (`connect_rtstream`, capture session APIs) against installed SDK version.

## Alerts and event listening

Conditions: spoken keywords/phrases, scene descriptions, combinations with time windows. Delivery: webhook to your service or WebSocket listener process.

Listener discipline (own implementation): connect with auth from env, subscribe to events, persist events append-only to state directory (XDG_STATE_HOME or configured), reconnect with exponential backoff + jitter on drop, log gaps, graceful shutdown on SIGINT/SIGTERM, dedupe events by ID across reconnects. Alert conditions narrow: "person" in a busy scene spams; "person entering restricted zone after hours" is an alert. Test with benign trigger before relying operationally; measure false-positive rate in a trial period.

## Desktop perception use cases

Support/QA: record session, search "error dialog", clip reproduction steps. Training: index demonstrations, searchable chapters. Agent observation: screenshots/events for workflow understanding — with explicit user consent, visible recording indicator where possible, pause/exclude sensitive windows, retention limits.

## Reliability

Live sources drop: RTSP reconnect, encoder restarts, network partitions. Design for gaps: timestamp continuity checks, alert on stream-down itself, recorded segments indexed after recovery. Clock discipline: source timestamps vs ingestion timestamps — know which your search results use.

## Privacy and retention

Retention policy per stream (days), access control on collection, deletion workflow, audit of searches/exports. Faces/voices are biometric-adjacent data; legal/policy review for workplace/public monitoring. Desktop capture: exclude password managers/private chats by procedure or tooling.

## Pitfalls

Unauthorized sources · alert spam from broad conditions · listener dying silently on disconnect · no retention limit · searching live index before segments indexed · treating detection as identification (scene labels ≠ who someone is).
