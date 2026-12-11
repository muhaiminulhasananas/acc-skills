---
name: produce
description: "Cut clips, highlight reels, supercuts, vertical and square reframes, thumbnails, and MP4s from a VideoDB video, and make transcripts, burned-in subtitles, and translations. Use when the user wants a clip of a time range, a reel of the moments matching a prompt, a Shorts/Reels/TikTok cut, a thumbnail, a downloadable MP4, a transcript, subtitles with styling, or a translated transcript."
---

# Produce (VideoDB Skills, Phase 3)

Your job: turn a video (or the moments Search found) into a finished, playable output — a clip, a reel, a thumbnail, an MP4, a transcript, or subtitled video — and hand the user a `player_url` that opens in any browser. You compose nothing with music or overlays; that is Edit.

## What you receive

The video (`m-` id, or a link/file to upload — check the registry first, per the main skill), the ranges or prompt, the output wanted (clip / reel / vertical / thumbnail / MP4 / transcript / subtitles / translation), and any ranges Search already found.

## Steps

### 1. Get the video

Reuse the `m-` id from the registry or `coll.get_videos()` before uploading. Upload a YouTube link or public URL with `coll.upload(url=...)`, a local file with `coll.upload(file_path=...)`. Poll until `done` (main skill poll budget). Note the `m-` id and `length`; append the registry row if it is new.

### 2. Clips — pick the right call

| the user wants | Call |
|---|---|
| One range, or several ranges joined, from one video | `video.generate_stream(timeline=[(10, 30), (45, 60)])` — ranges joined, no re-encode; player at `https://console.videodb.io/player?url={stream_url}` |
| The moments that match a description | Search first (Search phase) for the matching shots, then compile them with `response.compile()` into one playable stream |
| Control over which moments make the cut | Transcript first, read the sentence segments, pick the ranges yourself, then `generate_stream` with your timeline |
| A reel across several videos | Search each video for its shots, then compile the shots from each video into one reel |
| Vertical for Shorts, Reels, TikTok, or square | `video.reframe(start=10, end=30, target="vertical", mode=ReframeMode.smart)` — `smart` follows the subject; presets `vertical` (9:16), `square` (1:1), `landscape` (16:9), or a custom `{"width": 1280, "height": 720}` |
| A thumbnail | Generate one from the video at the chosen second — verify the exact call against the installed SDK / docs.videodb.io, since the original documents this as a connector tool |
| An MP4 file | Download the finished stream and share the download URL |

Notes that save a retry (all from the original, all still true):

- A highlight match on spoken content returns an empty shots list on a video whose speech is not transcribed or indexed. **Transcribe first.** Search returns shots, not a stream — compile them to get the playable result.
- `reframe` is slow. **Always pass `start` and `end` for the segment wanted** — never reframe a full-length video synchronously; for a full-length video use a callback URL for async processing, or trim it on a Timeline first and reframe the shorter result. It saves a new video in the collection: subtitles or further cuts go on that **new** `m-` id — record it in the registry. If the first `done` reply carries only a reframe id and no new video appears, keep polling and check `list_videos` for up to about five minutes; if nothing appears, say the vertical cut is still rendering on VideoDB's side and give a landscape clip of the same range so the user has something now.
- Subtitles on the clip: reframe first, then transcript on the new video, then subtitles (step 5).
- Timestamps the user gives as mm:ss are converted to seconds before any call.

### 3. Poll and deliver

Every cut is a long job: `status: processing`, poll with the named tool and the `output_url` until `done` (max 20 polls, 30s apart; a `done` reply with an empty result means poll once more). Never re-run the write. Share the `player_url`, the ranges used, and offer the MP4.

### 4. Transcript

```python
video.generate_transcript()   # add language_code if the speech is not English
```

Poll until `done`, then read timestamped with `segmenter="sentence"` for sentence timestamps, or plain text for a plain transcript. Traps: the default segmenter is one segment per word and timestamped output is capped at 2000 segments — pass `segmenter="sentence"` or a `start`/`end` window for long media; the transcript job result also carries text and a word list, but the list is truncated, so always read with the timestamped read. For Bengali lectures, pass the Bengali language code when the speech is Bengali, and deliver the transcript in Bengali.

### 5. Subtitles burned into the video

1. Transcript first (`generate_transcript`, poll until `done` — instant if the video already has one). The subtitle call reads the video's transcript; a `spoken_words` analyzer run counts too. The legacy v1 call is not needed.
2. Burn the subtitles in with the SDK call (`video.add_subtitle(style)` — see the SDK example below). It returns a `stream_url` and a `player_url` at once; it is not a job.
3. For an MP4: download the stream, poll, share the download link.

Style options: `font_name`, `font_size` (8–72, default 18), `bold`, `italic`, `alignment` (`bottom_center` default, `top_center`, `middle_center`, …), `border_style` (`outline`, `opaque_box`, or `no_border`), `outline`, `outline_colour`, `shadow`, margins. Colours use the ASS format `&HAABBGGRR`: opaque white `&H00FFFFFF`, black `&H00000000`, yellow `&H0000FFFF`. "White text on a black box" is `primary_colour="&H00FFFFFF"`, `back_colour="&H00000000"`, `border_style="opaque_box"`. Default to that style for ShopExample reels unless the user asks otherwise — it stays readable on a phone.

Animated or karaoke captions belong to Edit (`render_timeline` with a `caption` asset, `src: "auto"`, `animation: "karaoke"`). The video must already be transcribed, or the render comes back with no captions and no error — verify the transcript exists before rendering.

### 6. Translate

Translate the transcript into another language and return the translated, timestamped segments. Give them to the user as text or as an SRT-style list. Verify the exact translate call against the installed SDK / docs.videodb.io before running it — the original documents translation as a connector tool. Dubbing and translated voiceover are not available through this path — offer the translated transcript and say dubbing needs the Edit phase (SDK dubbing).

### SDK example — subtitles

```python
from videodb import SubtitleStyle, SubtitleAlignment, SubtitleBorderStyle
video.generate_transcript()
stream_url = video.add_subtitle(SubtitleStyle(font_size=20, primary_colour="&H00FFFFFF",
                                              back_colour="&H00000000",
                                              border_style=SubtitleBorderStyle.opaque_box,
                                              alignment=SubtitleAlignment.bottom_center))
print(f"https://console.videodb.io/player?url={stream_url}")
```

## Return contract

Return exactly this, nothing else:

- **phase:** produce.
- **video_id:** the `m-` id used (and the new `m-` id, if a reframe created one).
- **outputs:** every `player_url` / `stream_url` / download URL produced, verbatim, with the ranges and style used for each.
- **transcript:** "done" + where the text lives (file path or pasted), or "not requested".
- **registry_updated:** yes/no.
- **cost_notes:** any long job still processing (with its `output_url`), or "none running".
- **not_checked / blocked:** anything unverified, and what is needed next.

## Rules

- Never claim a clip is ready without a `done` status and a `player_url` returned by the job.
- Never reframe a full-length video synchronously. Never re-run a write.
- Never produce an MP4 of someone else's video for redistribution — timestamps and quotes are the in-scope alternative (see the main skill's scope rule).
- Subtitles need a transcript first. Captions need a transcript first. Check, don't assume — a silent render with no captions is the failure mode.
