# yt-dlp Quick Reference (Video Downloader)

Use only inside a video-downloader run, after rights-check has passed and fetch-plan has built the exact command. Never run these on a video that failed the rights gate.

## Check the tool

```bash
yt-dlp --version
# If missing, install into the skill's own venv — never plain
# `pip install --user yt-dlp` (PEP 668 blocks it on this VM) and never
# `--break-system-packages`:
python3 -m venv ~/.local/share/video-downloader/venv
~/.local/share/video-downloader/venv/bin/pip install yt-dlp
~/.local/share/video-downloader/venv/bin/yt-dlp --version
```

## Probe metadata only (never downloads)

```bash
yt-dlp --dump-json --no-playlist "<URL>"
# YouTube player-client ladder — try in order when the default probe fails:
yt-dlp --dump-json --no-playlist --extractor-args "youtube:player_client=android" "<URL>"
yt-dlp --dump-json --no-playlist --extractor-args "youtube:player_client=ios" "<URL>"
```

## Probe an openly licensed mirror (archive.org / Wikimedia Commons)

```bash
yt-dlp --dump-json --no-playlist "https://archive.org/details/<identifier>"
# or a direct file URL on the mirror:
yt-dlp --dump-json --no-playlist "https://archive.org/download/<identifier>/<file>.mp4"
# Direct file URL: download it as-is, with NO -f format string —
# a -f bestvideo[height<=...] filter matches nothing on a direct file.
yt-dlp -o "~/workspace/downloads/video-downloader/<topic>/%(title)s.%(ext)s" --no-playlist "https://archive.org/download/<identifier>/<file>.mp4"
```

## Download one video

```bash
yt-dlp -f "bestvideo[height<=720]+bestaudio/best[height<=720]" \
  --merge-output-format mp4 \
  -o "~/workspace/downloads/video-downloader/<topic>/%(title)s.%(ext)s" \
  --no-playlist "<URL>"
```

## Audio only (MP3)

```bash
yt-dlp -x --audio-format mp3 --audio-quality 0 \
  -o "~/workspace/downloads/video-downloader/<topic>/%(title)s.%(ext)s" \
  --no-playlist "<URL>"
```

## Quality format strings

| Quality | Format string |
|---|---|
| best | `bestvideo+bestaudio/best` |
| 1080p | `bestvideo[height<=1080]+bestaudio/best[height<=1080]` |
| 720p | `bestvideo[height<=720]+bestaudio/best[height<=720]` |
| 480p | `bestvideo[height<=480]+bestaudio/best[height<=480]` |
| 360p | `bestvideo[height<=360]+bestaudio/best[height<=360]` |
| worst | `worstvideo+worstaudio/worst` |

## Verify a download

```bash
ls -lh "<file>"
ffprobe -v error -show_entries format=duration,size -of default=noprint_wrappers=1 "<file>"
```

## Route B — own-machine commands (when the VM cannot extract YouTube)

Print them with `python3 scripts/download_video.py --route-b "<URL>" --confirm-rights`, or copy the matching block:

```bash
# Android — Termux (the user's phone):
pkg install python ffmpeg
pip install yt-dlp
yt-dlp -f "bestvideo[height<=720]+bestaudio/best[height<=720]" --merge-output-format mp4 -o "/sdcard/Download/%(title)s.%(ext)s" --no-playlist "<URL>"

# Windows — PowerShell:
pip install yt-dlp
yt-dlp -f "bestvideo[height<=720]+bestaudio/best[height<=720]" --merge-output-format mp4 -o "%USERPROFILE%\Downloads\%(title)s.%(ext)s" --no-playlist "<URL>"

# macOS / Linux — terminal:
python3 -m pip install --user yt-dlp
yt-dlp -f "bestvideo[height<=720]+bestaudio/best[height<=720]" --merge-output-format mp4 -o "$HOME/Downloads/%(title)s.%(ext)s" --no-playlist "<URL>"

# Audio-only (any machine): replace the -f ... --merge-output-format mp4 part with:
-x --audio-format mp3 --audio-quality 0
```

No-install alternative: the YouTube app's own offline/download feature (YouTube Premium). After a Route B download, the user uploads the file into `~/workspace/downloads/video-downloader/<topic>/` and the deliver phase verifies it with `ls` + `ffprobe`.

## Never use

- `--cookies` / `--username` / `--password` — never log in as the user.
- Any flag that bypasses a paywall, login, DRM or geo/access control.
- `--yes-playlist` without the rights-check playlist pass (max 10, owned/shared study material only).
- Output paths outside `~/workspace/downloads/video-downloader/`.
