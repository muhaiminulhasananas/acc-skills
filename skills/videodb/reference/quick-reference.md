# VideoDB Quick Reference: Setup, Inputs/Outputs, Canonical Tasks

## What this skill covers

Perception, memory, and actions for video, live streams, and
desktop sessions, in five families:

- **Desktop perception** — start/stop a session capturing screen,
  mic, and system audio; stream live context; store episodic session
  memory; real-time alerts on what is spoken/shown; session
  summaries, searchable timeline, playable evidence links.
- **Ingest + stream** — file or URL in, playable web stream link
  out; transcode/normalize codec, bitrate, fps, resolution, aspect.
- **Index + search** — visual, spoken, keyword indexes; exact
  moments with timestamps and playable evidence; clips from results.
- **Timeline editing + generation** — subtitles (generate,
  translate, burn in), text/image/branding overlays, motion
  captions, background music, voiceover, dubbing, programmatic
  composition and export.
- **Live streams + monitoring** — RTSP/live feeds with real-time
  visual and spoken understanding emitting events/alerts.

Common inputs: local file path, public URL, RTSP URL; desktop
capture requests (start/stop/summarize); desired operations (context
for understanding, transcode spec, index spec, search query, clip
ranges, timeline edits, alert rules). Common outputs: stream URL;
search results with timestamps and evidence links; generated assets
(subtitles, audio, images, clips); event/alert payloads; desktop
session summaries and memory entries.

## Setup

```bash
pip install "videodb[capture]" python-dotenv
# If the capture extra fails on Linux:
pip install videodb python-dotenv
```

The user sets `VIDEO_DB_API_KEY` themselves — exported in the
terminal or in the project's `.env` file. Get a key from
console.videodb.io (free tier available; check current limits
there). **Do not read, write, or handle the API key yourself**;
always let the user set it. A missing key raises
`AuthenticationError` at `videodb.connect()`.

Running code: work from the project directory and load env first.

```python
from dotenv import load_dotenv
load_dotenv(".env")
import videodb
conn = videodb.connect()
coll = conn.get_collection()
print(f"Videos: {len(coll.get_videos())}")
```

Do not write a script file when a short inline command works. For
inline `python -c`, format properly with semicolons; beyond ~3
statements use a heredoc (`python << 'EOF' … EOF`) so the code stays
readable and reviewable.

## Quick reference snippets

Upload (URL, YouTube, local file):

```python
video = coll.upload(url="https://example.com/video.mp4")
video = coll.upload(url="https://www.youtube.com/watch?v=VIDEO_ID")
video = coll.upload(file_path="/path/to/video.mp4")
```

Transcript and subtitles (index first; `force=True` is idempotent):

```python
video.index_spoken_words(force=True)
text = video.get_transcript_text()
stream_url = video.add_subtitle()
```

Search inside a video (no results raises — always handle):

```python
from videodb.exceptions import InvalidRequestError
try:
    results = video.search("product demo")
    shots = results.get_shots()
    stream_url = results.compile()
except InvalidRequestError:
    shots = []
```

Scene search (no `force`; reuse the existing index ID from the
error; threshold filters noise):

```python
from videodb import SearchType, IndexType, SceneExtractionType
try:
    scene_index_id = video.index_scenes(
        extraction_type=SceneExtractionType.shot_based,
        prompt="Describe people, actions, setting, on-screen text.")
except Exception as e:
    match = re.search(r"id\s+([a-f0-9]+)", str(e))
    scene_index_id = match.group(1)
results = video.search("person presenting slides",
                       search_type=SearchType.semantic,
                       index_type=IndexType.scene,
                       scene_index_id=scene_index_id,
                       score_threshold=0.3)
```

Timeline editing:

```python
from videodb.timeline import Timeline
from videodb.asset import VideoAsset, TextAsset, TextStyle
timeline = Timeline(conn)
timeline.add_inline(VideoAsset(asset_id=video.id, start=10, end=30))
timeline.add_overlay(0, TextAsset(text="The End", duration=3,
                                  style=TextStyle(fontsize=36)))
stream_url = timeline.generate_stream()
```

Transcode and reframe:

```python
from videodb import TranscodeMode, VideoConfig, AudioConfig, ReframeMode
job_id = conn.transcode(source=url, callback_url=hook,
                        mode=TranscodeMode.economy,
                        video_config=VideoConfig(resolution=720),
                        audio_config=AudioConfig())
reframed = video.reframe(start=0, end=60, target="vertical",
                         mode=ReframeMode.smart)
video.reframe(target="vertical", callback_url=hook)  # async, returns None
```

Generative media:

```python
image = coll.generate_image(prompt="…", aspect_ratio="16:9")
music = coll.generate_music(prompt="…", duration=30)
voice = coll.generate_voice(text="…")
result = coll.generate_text(prompt="Summarize: " + transcript_text,
                            model_name="basic", response_type="text")
answer = result["output"]
```

## Error handling at a glance

| Scenario | Signal | Solution |
|---|---|---|
| Already-indexed video | "Spoken word index … already exists" | `index_spoken_words(force=True)` |
| Scene index exists | "Scene index with id XXXX already exists" | Extract ID via regex, reuse |
| No search matches | `InvalidRequestError: No results found` | Catch; treat as empty |
| Reframe blocks | Long synchronous call | Limit segment or `callback_url` async |
| Broken timeline stream | Negative timestamps | Validate `start >= 0`, `end > start` |
| Plan-gated feature | "Operation not allowed" / "maximum limit" | Inform user of plan limits |
| Missing key | `AuthenticationError` | User sets `VIDEO_DB_API_KEY` |

Common pitfalls: searching before indexing; collection-level
keyword/scene search (`NotImplementedError` — go per-video);
trusting generated `image.url` (use `generate_url()`); mixing
timeline-API and editor-API assets; `disable_other_tracks` muting
programme audio by default; Unix-vs-relative timestamp confusion on
RTStream windows; killing the capture listener before the export
event; resubmitting paid jobs after ambiguous timeouts without
checking state.

## Screen recording quick start and event queries

```bash
python scripts/ws_listener.py --clear &   # events -> state dir JSONL
# run capture code (long-lived process); stop by SIGTERM
kill $(cat ~/.local/state/videodb/videodb_ws_pid)  # after export event
```

Querying recorded events (transcripts, recent visual context):

```python
events_dir = Path(os.environ.get(
    "VIDEODB_EVENTS_DIR", Path.home() / ".local" / "state" / "videodb"))
events = []
events_file = events_dir / "videodb_events.jsonl"
if events_file.exists():
    with events_file.open(encoding="utf-8") as handle:
        events = [json.loads(line) for line in handle if line.strip()]
transcripts = [e["data"]["text"] for e in events
               if e.get("channel") == "transcript"]
cutoff = time.time() - 300
recent_visual = [e for e in events
                 if e.get("channel") == "visual_index"
                 and e.get("unix_ts", 0) > cutoff]
```

Desktop-perception answers cite the window and timestamps, and
state listener uptime limits: no event in the log means not
recorded, not necessarily not happened.

## When to use what

| Problem | Solution |
|---|---|
| Platform rejects aspect/resolution | `reframe()` or `transcode()` with VideoConfig |
| Resize for Twitter/Instagram/TikTok | `reframe(target="vertical"/"square")` |
| 1080p → 720p | `transcode(VideoConfig(resolution=720))` |
| Overlay music | `AudioAsset` on a Timeline |
| Subtitles | `add_subtitle()` or `CaptionAsset` |
| Combine/trim clips | `VideoAsset` on a Timeline |
| Voiceover/music/SFX | `generate_voice/music/sound_effect` |
| Find a moment | Index → search → shots/compile |
| Monitor a feed | RTStream + index + alert |
| Record desktop | Capture session + listener + pipelines |

Reference map: `api-catalog.md` (every method/parameter/enum),
`editor-deep.md` (timeline/captions/limitations),
`search-streaming-generative.md`, `capture.md` +
`capture-reference.md` (desktop lifecycle/events),
`capture-rtstream-deep.md` (live pipelines/alerts), `use-cases.md`,
`workflows-testing-cost.md`. Provenance: SDK behaviour as documented
at docs.videodb.io; verify signatures, plan limits, and pricing
against the installed SDK and console before paid runs.
