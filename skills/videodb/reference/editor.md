# VideoDB Timeline Editing

## Model

Edits are timeline compositions: tracks of assets (video segments, audio, images, text/subtitles) with start/duration, rendered as stream or exported file. Non-destructive — source assets unchanged; iterate by recomposing.

## Building a timeline

```python
from videodb import connect
# from videodb.editor import Timeline, Track, Clip ... (verify imports per SDK version)
timeline = Timeline(conn)
# add video segments (video_id, start, end), overlay audio/image/text tracks
stream_url = timeline.generate_stream()
```

Verify class names/parameters in installed SDK. Segment selection from search shots, transcript ranges, or manual timestamps; boundaries on sentence/scene edges.

## Common edits

- **Highlights reel:** search shots → timeline segments → stream/export. Hook segment first for social.
- **Subtitles:** generate from transcript, style (font, size, position, background), burn in for social or sidecar track for players. Check names/numbers against audio; ASR errors in captions are public errors.
- **Overlays:** logo/watermark image track, lower-third text, title cards. Safe zones per destination.
- **Dubbing/voiceover:** replace or duck original audio, add generated/recorded voice track aligned to segments; lip-sync expectations set honestly for translated dubbing.
- **Music/SFX:** generated or licensed audio bed under dialogue, level-checked.
- **Trim/split/merge:** segment arithmetic; crossfades where supported, hard cuts otherwise (often cleaner).

## Generative assets in edits

Voiceover, music, SFX, images generated via SDK (see generative.md) become timeline assets. Disclosure where platform/policy requires; never fabricate footage of real events.

## Export

Stream for review/approval; export file (MP4) for publishing/archival. Export settings: resolution, aspect, captions burned vs sidecar. Watch exported file end-to-end before delivery — timeline preview ≠ export proof.

## Pitfalls

Mid-word segment cuts · subtitle ASR errors unreviewed · overlay covering captions/faces · audio levels unchecked on phone speaker · assuming preview stream equals exported file · music licensing ignored.
