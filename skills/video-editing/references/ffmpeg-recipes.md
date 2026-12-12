# FFmpeg Recipes for Editing

## Inspect first

```bash
ffprobe -v error -show_entries format=duration:stream=codec_name,width,height,r_frame_rate,channels -of default=noprint_wrappers=1 raw.mp4
```

Know duration, resolution, fps, audio layout before cutting. Variable frame rate (phone/screen recordings) causes sync drift — normalize to constant fps early: `-vf fps=30 -vsync cfr`.

## Trim

```bash
# fast, keyframe-bound (may include extra frames at head)
ffmpeg -ss 83 -to 125 -i raw.mp4 -c copy clip.mp4
# frame-accurate re-encode
ffmpeg -ss 83 -to 125 -i raw.mp4 -c:v libx264 -crf 18 -preset medium -c:a aac clip.mp4
```

`-ss` before `-i` = fast seek; after `-i` = accurate decode seek. For batch EDL cuts, script rows `start,end,label` and re-encode for accuracy; stream-copy only for rough selects.

## Concatenate

Same codec/params: concat demuxer with file list, `-c copy`. Different params: concat filter with re-encode and normalization (scale/pad to common size, fps, sample rate):

```bash
ffmpeg -f concat -safe 0 -i list.txt -c copy joined.mp4
```

## Proxies

```bash
ffmpeg -i raw4k.mp4 -vf scale=1280:-2 -c:v libx264 -crf 23 -preset fast -c:a aac proxy.mp4
```

Edit with proxies, relink originals for export (editor-dependent) or apply EDL to originals via script.

## Audio

Extract for transcription: `ffmpeg -i in.mp4 -vn -ac 1 -ar 16000 audio.wav`. Loudness normalize: two-pass loudnorm for accuracy, single-pass `loudnorm=I=-14:TP=-1.5:LRA=11` for social. Denoise cautiously (`afftdn`, `arnndn`) — artifacts worse than mild noise. Music ducking: sidechain compress or manual volume automation in editor; check on phone speaker.

## Reframe / scale / pad

```bash
# 16:9 -> 9:16 center crop
ffmpeg -i in.mp4 -vf "crop=ih*9/16:ih,scale=1080:1920" out.mp4
# blurred pillarbox (no subject loss)
ffmpeg -i in.mp4 -filter_complex "[0:v]scale=1080:1920:force_original_aspect_ratio=increase,crop=1080:1920,boxblur=20[bg];[0:v]scale=1080:-2[fg];[bg][fg]overlay=(W-w)/2:(H-h)/2" out.mp4
# square 1:1
ffmpeg -i in.mp4 -vf "crop=ih:ih,scale=1080:1080" out.mp4
```

Check subject position across timestamps before committing to center crop.

## Detection

Scene changes: `ffmpeg -i in.mp4 -vf "select='gt(scene,0.3)',showinfo" -f null -`. Silence: `ffmpeg -i in.mp4 -af silencedetect=noise=-35dB:d=0.8 -f null -`. Black frames: `blackdetect`. Freeze: `freezedetect`. Parse timestamps into EDL candidates; human reviews choices.

## Captions

Burn-in: `-vf subtitles=captions.srt` (style via force_style). Sidecar: mux mov_text for MP4 or deliver SRT/VTT separately. Extract embedded: `-map 0:s:0 subs.srt`.

## Export presets

Web/social H.264: `-c:v libx264 -profile:v high -pix_fmt yuv420p -crf 18-20 -preset slow -c:a aac -b:a 160k -movflags +faststart`. Archival/master: ProRes/DNxHR or crf 12. GIF: palettegen/paletteuse, fps 10-15, width ≤800. Thumbnails: `-ss T -frames:v 1 thumb.jpg`, pick expressive frame manually.

## Pitfalls

VFR sync drift · stream-copy trims off keyframes · loudness single-pass pumping · crop decapitating subjects · crf too high for text-heavy screen recordings (use lower crf / higher bitrate) · forgetting faststart for web MP4.

## Filters in depth

Drawtext titles (fontfile, box, fade via alpha expressions), overlay logos with enable-between timing, subtitles styling force_style (font, size, outline, alignment, margins for safe zones), cropdetect for black-bar removal, deshake/vidstab for handheld footage (two-pass), deflicker for timelapse, minterpolate for slow-motion (artifact-prone, review), tblend/framestep for creative effects. Filter graphs get complex: build incrementally, test on 5-second segment, then apply full length.

## Batch processing

Shell loop over EDL CSV with frame-accurate re-encode; parallelize with xargs -P bounded by CPU; log per-clip success; verify outputs with ffprobe (duration/resolution) before assembly. Consistent encode parameters across clips so concat/copy works downstream.

## Color and HDR

HDR (HLG/PQ) phone footage tone-mapped for SDR delivery (`zscale`/`tonemap` chains) or delivered HDR where platform supports; mixed HDR/SDR timelines normalized early. LUT application `lut3d=file.cube` at partial strength via blend. Scopes (histogram/waveform) over eyeballing exposure.

## Repair

Corrupt timestamps: re-mux with `-fflags +genpts`. Audio/video sync offset: `-itsoffset`. Missing moov atom (interrupted recording): recovery tools, partial salvage expectations set. Interlaced sources: deinterlace `yadif`/`bwdif` before scaling.
