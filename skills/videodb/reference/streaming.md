# VideoDB Streaming and Playback

## Model

Streams are generated on demand as HLS-compatible URLs playable in standard players (hls.js, Video.js, native Safari, mobile players). Edits, search results, and compositions stream without render/export waits. Prerequisite: media uploaded to a collection; search streams additionally require indexing.

## Stream types

- **Whole video:** `video.generate_stream()` / play URL for the asset.
- **Time range:** segment stream start→end for clips/highlights review.
- **Search results:** `results.play()` — matched shots concatenated as playable stream.
- **Timeline composition:** editor output stream (subtitles/overlays/dubbing applied).
- **Live/RTStream:** live playback + recorded segments searchable after indexing.

Stream URLs may be signed/expiring — generate at playback time in your app, don't hard-code into pages/documents as permanent links. Export/download files for archival/delivery permanence.

## Player integration

HLS via hls.js on Chrome/Firefox, native on Safari/iOS. Handle manifest load errors with retry + regenerate URL (expiry). Adaptive bitrate depends on transcoded renditions; transcode for resolution ladders where audience bandwidth varies. Captions: attach generated subtitle track (WebVTT) as text track; style per player. Analytics: player events (play, quartile, complete) in your app layer; VideoDB stream generation is not view analytics.

## Transcode

Server-side resolution/quality/aspect changes. Use for: delivery renditions (1080/720/480), format normalization, bitrate caps for mobile. Async for long media — poll/webhook completion. Keep original asset; transcodes are derivatives with their own IDs/URLs.

## Reframe

Aspect conversion with subject-aware cropping: presets vertical (9:16), square (1:1), landscape (16:9), custom WxH. Segment reframe synchronous for review; full-length async via webhook (initial return None — design for it). Verify subject tracking at multiple timestamps; multi-person scenes may need manual segment choices. Safe zones for platform UI overlays when reframing for social.

## Performance and cost

Stream generation is fast but not free; cache generated URLs for their validity window in app layer. Search-result streams for review, exported clips for publishing. Monitor quota on bulk operations (archive transcode/reframe jobs).

## Pitfalls

Treating stream URL as permanent storage · blocking on async transcode/reframe · reframing full video synchronously · captions assumed burned-in when they're a sidecar track (or vice versa) · no player error handling for expired URLs.
