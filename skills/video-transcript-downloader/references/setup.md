# Setup & Commands — Video Transcript Downloader

How to get the tools, and the exact commands the skill runs. Keep this honest: it records what was verified in this VM on 2026-11-16.

## What is already here (verified 2026-11-16)

| Tool | Status in this VM |
|---|---|
| `ffmpeg` | Present — `/usr/bin/ffmpeg` |
| `yt-dlp` | NOT preinstalled; installs cleanly via pip (version 2026.10.26 verified) |
| `youtube-transcript-api` | NOT preinstalled; installs cleanly via pip (import verified) |
| `node` | Present — v24.22.1 (the GitHub original's Node CLI is not used here) |

## Install (run once, in a venv under /tmp)

```bash
python3 -m venv /tmp/vtd-venv
/tmp/vtd-venv/bin/pip install --quiet yt-dlp youtube-transcript-api
/tmp/vtd-venv/bin/yt-dlp --version
ffmpeg -version | head -n 1
```

On the user's own machine (macOS / Windows / Linux) the same tools install with:

```bash
pip install yt-dlp youtube-transcript-api
# or: brew install yt-dlp ffmpeg        (macOS)
# or: sudo apt install ffmpeg yt-dlp    (Debian/Ubuntu — yt-dlp in apt is often old; pip is preferred)
```

## Transcript — preferred order

```bash
# 1. Transcript API (YouTube, current 1.x API — the old
#    YouTubeTranscriptApi.get_transcript() classmethod no longer exists)
/tmp/vtd-venv/bin/python -c "
from youtube_transcript_api import YouTubeTranscriptApi
api = YouTubeTranscriptApi()
t = api.fetch('<VIDEO_ID>', languages=['en'])
print('\n'.join(s.text for s in t.snippets))
"

# 2. yt-dlp subtitles, human first, then auto
/tmp/vtd-venv/bin/yt-dlp --skip-download --write-sub --sub-lang en \
  -o '/tmp/vtd-<id>/%(id)s.%(ext)s' '<URL>'
/tmp/vtd-venv/bin/yt-dlp --skip-download --write-sub --write-auto-sub --sub-lang en \
  -o '/tmp/vtd-<id>/%(id)s.%(ext)s' '<URL>'

# 3. Clean the subtitle file into a paragraph
python3 <skill-dir>/scripts/clean_subs.py --in /tmp/vtd-<id>/<file>.vtt --out /tmp/vtd-<id>/clean.txt
python3 <skill-dir>/scripts/clean_subs.py --in /tmp/vtd-<id>/<file>.vtt --out /tmp/vtd-<id>/clean.txt --timestamps
```

## Media — only when the user asked

```bash
# Subtitle file only
/tmp/vtd-venv/bin/yt-dlp --skip-download --write-sub --sub-lang en \
  -P ~/workspace/transcripts -o '%(title).200B (%(id)s).%(ext)s' '<URL>'

# Audio (MP3, needs ffmpeg)
/tmp/vtd-venv/bin/yt-dlp -x --audio-format mp3 \
  -P ~/workspace/transcripts -o '%(title).200B (%(id)s).%(ext)s' '<URL>'

# Video (MP4, remux, no re-encoding)
/tmp/vtd-venv/bin/yt-dlp -S 'res,ext:mp4:m4a,tbr' --remux-video mp4 \
  -P ~/workspace/transcripts -o '%(title).200B (%(id)s).%(ext)s' '<URL>'

# List formats first, then download one
/tmp/vtd-venv/bin/yt-dlp -F '<URL>'
/tmp/vtd-venv/bin/yt-dlp --format <id> \
  -P ~/workspace/transcripts -o '%(title).200B (%(id)s).%(ext)s' '<URL>'
```

## Known VM limit — read before claiming a failure is the video's fault

**Verified 2026-11-16 (twice — 175-test videos uyO0mkeoJo4, nsf9OCB_zlY, and re-test video S2OWFiJ3Ybc):** live YouTube traffic from this VM is blocked. yt-dlp fails with
`SSL: CERTIFICATE_VERIFY_FAILED — self-signed certificate in certificate chain`, and the
transcript API fails with a proxy disconnect (`ProxyError ... Remote end closed connection
without response`). The tools install and run; the network to YouTube does not.

If a fetch fails with either error here: stop after 2 attempts, report `blocked_by_vm_proxy`,
and give the user the install + fetch commands above to run on their own machine, where they
normally work. Never present a transcript that was not actually fetched.

**Do not re-prove the block per video.** Once the block signature has been seen in this
session (or is already recorded in the skill), run the one-line probe below for each new
video instead of the full ladder: a probe failure with the same signature means Route B
immediately — no second rung, no repeated failing calls.

```bash
# Pre-flight probe (Route A alive or not?) — fast, one call, yt-dlp only
/tmp/vtd-venv/bin/yt-dlp --skip-download --write-sub --sub-lang en \
  -o '/tmp/vtd-<id>/%(id)s.%(ext)s' '<URL>'
# Probe outcome: success → run the full ladder (Route A).
# SSL CERTIFICATE_VERIFY_FAILED / proxy disconnect → Route B, stop the ladder.
```

## Route B — live browser / own machine (first-class, not a fallback note)

Route B is the route that works when Route A is blocked. It has three parts; use them
in this order. **A text fetch (`browser.open`) of a YouTube watch page is NOT Route B:**
verified 2026-11-16 on S2OWFiJ3Ybc, it returns only the video's title and description —
no transcript text. Only a live browser showing the transcript panel, or the user's own
machine, yields captions.

### B1. Live browser — view the captions in YouTube's own transcript panel

For an agent with live-browser access (a subagent in this VM cannot do this — delegate
it, see `browser-brief.md` in the fix folder for the handoff template):

1. Open the video URL in the browser.
2. Below the video, click the `...more` (three dots) menu under the description, then
   click **Show transcript**. (On some layouts the transcript button sits in the
   description panel directly.)
3. If a language picker appears, pick the language from the scope plan's chain
   (`bn` first for the user's Bangla lectures, then `en`).
4. Read the visible transcript lines. Record as evidence: the language shown, whether
   YouTube labels the captions auto-generated, the first visible line, and the last
   visible line. Scrolling the panel loads more lines; the panel shows the whole
   transcript for most lectures.
5. **What this proves and what it does not:** it proves captions exist, in which
   language, and whether they are human or auto — and it lets the user read them. It
   does NOT produce a transcript file. Never claim a delivered transcript file from a
   browser view alone. If a file is needed, go to B2 or B3.

### B2. Own machine — run the fetch there, where it normally works

Give the user the install + fetch commands from the "Transcript — preferred order"
section above (they are the same commands; on their own machine they work). The user
runs them and either reads the transcript themselves or pastes the output back (B3).
No sign-in, no cookies, no login flags — the same bans apply on their machine.

### B3. Paste-back — turn viewed/pasted text into a delivered transcript

If the user copies the transcript text from the browser panel (or from their own
machine's fetch output) and pastes it into chat, or drops it in a file:

1. Save the pasted text **verbatim, unedited**, to `/tmp/vtd-<id>/pasted.txt`
   (one caption line per line; do not reword, summarise, or "fix" anything while saving).
2. Run the cleaner on it — the cleaner accepts `.txt` pasted input:
   ```bash
   python3 <skill-dir>/scripts/clean_subs.py --in /tmp/vtd-<id>/pasted.txt --out /tmp/vtd-<id>/clean.txt
   ```
3. The clean phase's verification gate runs as normal, except the spot-check is
   against the pasted file (not a fetched caption file) and the delivery header records
   the source as `pasted_by_user` with the method `browser_panel_paste` or
   `own_machine_paste` — never `transcript_api` or `ytdlp_subs`, which would imply a
   fetch that never ran.
4. If the pasted text is empty, or cleans to empty, the run fails exactly as a fetched
   empty transcript fails — never invent text to fill it.

## /tmp full? — venv fallback (verified 2026-11-16)

`/tmp` here is a 512 MB tmpfs. On 2026-11-16 it was 98% full (another worker's
451 MB render-test directory), and the venv install failed with
`OSError: [Errno 28] No space left on device`. Do not delete another worker's files
to make room. Instead, create the venv under the workspace and delete it after the run:

```bash
mkdir -p ~/workspace/skills-fix-175/video-transcript-downloader   # or any scratch dir
python3 -m venv <scratch>/vtd-venv
<scratch>/vtd-venv/bin/pip install --quiet yt-dlp youtube-transcript-api
# use <scratch>/vtd-venv/bin/yt-dlp and <scratch>/vtd-venv/bin/python in every command above
rm -rf <scratch>/vtd-venv   # after the run, when the venv is no longer needed
```

Temp caption files are small; keep them under `/tmp/vtd-<id>/` as usual. Only the venv
moves when `/tmp` is full.

## Never run

- Any command with `--cookies`, `--username`, `--password`, or any login flag.
- Any command against a URL the scope phase has not cleared.
- Downloads outside `/tmp` (intermediates) or the scoped destination (finals).
