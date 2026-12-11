---
name: video-downloader
description: "Use when the user asks to download, save, or grab a video (or its audio) for offline watching — their own content or material they have the right to study, with quality/format choice and a verified file at the end. Do NOT use for content the user does not own or have rights to, for redistribution, or for bypassing a site's access controls."
---

# Video Downloader (Muse)

Download one video (or its audio) for offline study — safely, with the rights checked first and the file verified at the end.

## Scope guardrail — read this before anything else

This skill is scoped to **the user's OWN content and study material only**:

- **Allowed:** videos the user made or uploaded themselves; lectures, classes or recordings their teacher / institution shared with them for study; openly licensed material (e.g. Creative Commons) used under its licence; any video the user owns or has an explicit right to keep offline for study.
- **Not allowed:** downloading someone else's copyrighted video to keep, share or re-upload; downloading to redistribute, repost, sell or publish; downloading from a site whose terms forbid it; bypassing paywalls, logins, DRM or other access controls to get a video.
- **Copyright / ToS warning:** downloading a video does not transfer any rights in it. The user keeps the file for their own study only and must not share, re-upload or republish it unless the licence or owner allows that. If the source's terms forbid downloading, say so and stop — do not find a workaround.
- **Never download content the user does not own or have rights to study.** When in doubt, ask the user one question ("Is this your own video, or material shared with you for study?") and stop if the answer is no or unclear.
- **No redistribution, ever, from this skill.** If the user asks to share or post the downloaded file, that is a different task and this skill does not cover it.

Phase 1 (rights-check) enforces this gate. No download runs before it passes.

## When to use

- The user asks to download, save, or grab a video for offline watching — typically their own recording, a teacher-shared lecture, or study material for HSC Chemistry (Bengali) or another subject.
- They want audio only (e.g. a lecture as MP3 to listen to while revising).
- They want a specific quality or format (720p MP4 for a phone, audio-only MP3, best quality for archiving).

## When NOT to use

- The content is not the user's own and they have no right to keep it offline — refuse the download, explain why in one line, and offer the lawful alternative (watch it on the site, ask the owner, or find an openly licensed equivalent).
- The user wants to re-upload, share or publish the video — out of scope.
- A live stream, a DRM-protected title, or a paywalled video — do not attempt to bypass the protection; say so and stop.
- A bulk / playlist grab — refused by default; see the playlist rule below.

## Defaults (change only when the user asks)

| Setting | Default | Why |
|---|---|---|
| Output folder | `~/workspace/downloads/video-downloader/<topic-slug>/` | Inside the workspace, findable later, never a system path |
| Quality | `720p` | Good on a phone, modest file size; `best` only if asked |
| Format | `mp4` | Plays everywhere, including the user's phone |
| Audio-only | `mp3` | When the user wants audio only |
| Single video | one video only | Playlists are skipped unless the user explicitly asks for a playlist they own — then max 10 items |
| Size cap | 500 MB per file | Study videos rarely need more; ask before exceeding it |
| Attempts | max 3 | Then stop and report the failure, never retry endlessly |

## Phases — one subagent per phase

Dispatch with `subagent.spawn`, brief = the sub-skill file path + full task context (subagents don't inherit context). Phases run in order; each phase's return is verified on disk before the next starts. A phase's "success" report is never evidence on its own — check the files.

| Phase | Sub-skill | Does |
|---|---|---|
| 1. Rights check | `skills/rights-check/SKILL.md` | Scope gate: own content / right to study, ToS check, playlist rule — PASS or STOP with a reason |
| 2. Fetch plan | `skills/fetch-plan/SKILL.md` | Probe metadata only (no download): title, duration, uploader, available formats, size estimate, disk-space check, final plan. For YouTube, tries the player-client ladder (default → android → ios). If every client fails the plan is `blocked` with `block_reason: youtube-extraction-blocked` and `next_step: route-b` — or a mirror plan, when an openly licensed mirror exists |
| 3. Download | `skills/download/SKILL.md` | Run yt-dlp into the workspace folder, max 3 attempts (YouTube: attempt 1 default client, attempt 2 android, attempt 3 ios), verify the file exists, is the expected size and plays |
| 4. Deliver | `skills/deliver/SKILL.md` | Name and organise the file, report title / quality / size / path in the user's language (Bengali for study work), note what was not downloaded. Also verifies a file that arrived through Route B (uploaded from the user's own machine) |

## Tool map (Muse)

- `muse.exec` — run `yt-dlp`. Check availability with `yt-dlp --version` first. If it is missing, install it into the skill's own venv — never with a plain `pip install --user` (PEP 668 blocks it on this VM) and never with `--break-system-packages`:
  ```bash
  python3 -m venv ~/.local/share/video-downloader/venv
  ~/.local/share/video-downloader/venv/bin/pip install yt-dlp
  ~/.local/share/video-downloader/venv/bin/yt-dlp --version
  ```
  `scripts/download_video.py` does this itself when yt-dlp is missing — prefer the script.
- `scripts/download_video.py` — the skill's own helper wrapper around yt-dlp (probe → size cap → max 3 attempts → verify). It refuses to run without `--confirm-rights`, which only the rights-check phase sets. The download phase may run it instead of the raw CLI; the command it runs is the same one fetch-plan built. It also runs the YouTube player-client ladder (default → android → ios) and, with `--route-b`, prints the exact own-machine commands for Route B.
- `muse.exec` — verify with `ls -lh`, `ffprobe` (if installed) or `yt-dlp --dump-json` metadata; never claim a download succeeded without a file on disk.
- `muse.read` / `muse.write` — the plan, the metadata JSON and the delivery note live under `~/workspace/downloads/video-downloader/<topic-slug>/`.
- `browser.open` — only to read the video's public page (title, licence note) when the user gives a link; never to log in as the user or bypass access controls.
- `subagent.spawn` — one agent per phase, as above.

## Route B — own-machine / live-browser download

When fetch-plan returns `blocked` with `block_reason: youtube-extraction-blocked`, the VM cannot extract YouTube (proven 2026-11-16: yt-dlp's YouTube extraction times out from this VM while a plain `curl` to the same URL returns HTTP 200). The download is NOT faked and NOT retried a fourth time. The run switches to Route B — the same plan, the same rights basis, executed where YouTube is reachable:

1. **Rights-check PASS still stands.** Route B downloads the same video under the same rights basis. A rights STOP is never routed around, on any machine.
2. **Mirror first (openly licensed only).** Before Route B, fetch-plan checks whether the same work exists on an openly licensed mirror — archive.org or Wikimedia Commons. If a mirror exists, the plan is rebuilt from the mirror URL and phases 2–4 run normally in the VM. A mirror is used only for openly licensed work, and the mirror URL and licence are recorded in the plan.
3. **Exact commands for the user's own machine.** Give the user the commands for their device (the user is on Android, so Termux first). `scripts/download_video.py --route-b "<URL>" --confirm-rights` prints all three blocks; copy the matching one verbatim:
   - Android — Termux: `pkg install python ffmpeg` then `pip install yt-dlp`, then `yt-dlp -f "bestvideo[height<=720]+bestaudio/best[height<=720]" --merge-output-format mp4 -o "/sdcard/Download/%(title)s.%(ext)s" --no-playlist "<URL>"`
   - Windows — PowerShell: `pip install yt-dlp`, then the same yt-dlp line with `-o "%USERPROFILE%\Downloads\%(title)s.%(ext)s"`
   - macOS / Linux — terminal: `python3 -m pip install --user yt-dlp`, then the same yt-dlp line with `-o "$HOME/Downloads/%(title)s.%(ext)s"`
   - Audio-only: replace the `-f ... --merge-output-format mp4` part with `-x --audio-format mp3 --audio-quality 0`.
4. **No-install alternative.** The YouTube app's own offline/download feature (YouTube Premium) — the video stays inside the app, no file leaves YouTube.
5. **Live-browser alternative.** A browser task opens the video's watch page and uses the site's own download/offline control — never a third-party ripper, never a login as the user, never a bypass.
6. **When the file is back.** The user uploads it into `~/workspace/downloads/video-downloader/<topic-slug>/` and tells Aho. The deliver phase verifies it with `ls` + `ffprobe` exactly as if the VM had downloaded it, and writes DELIVERY.md with `route: own-machine`.
7. **Report the block honestly, in Bengali.** The VM could not extract YouTube, the exact commands were given, nothing was downloaded in the VM. Never claim a Route B file exists until it is on disk in the workspace and verified.

## Worked examples

**Example 1 — own lecture for HSC Chemistry.** the user: "এই ভিডিওটা ডাউনলোড করে দাও, আমার স্যারের ক্লাস" with a YouTube link. Rights-check: teacher-shared class material for study — PASS. Fetch-plan probes metadata: 42 min, 720p available, ~180 MB. Download runs once, verifies the MP4 plays. Deliver reports in Bengali: title, 720p, 180 MB, path under `~/workspace/downloads/video-downloader/chemistry/`.

**Example 2 — refused.** the user pastes a link to a popular creator's video he wants to keep and re-upload. Rights-check: not his content, no right to keep offline, redistribution asked — STOP. One-line explanation in Bengali plus the lawful alternative: watch it on YouTube, or ask the creator.

**Example 3 — audio only.** the user wants a lecture as MP3 for revision listening. Same phases; fetch-plan picks the audio stream, download extracts MP3, deliver reports the audio file and duration.

**Example 4 — YouTube blocked in the VM, mirror then Route B.** the user asks for Big Buck Bunny (CC BY 3.0, Blender Foundation) as openly licensed test footage for the ShopExample app demo. Rights-check: openly licensed — PASS. Fetch-plan probes YouTube: default, android and ios clients all time out → `blocked`, `block_reason: youtube-extraction-blocked`. Mirror check finds the same film on archive.org (`BigBuckBunny_124`, `big_buck_bunny_720p_surround.mp4`, ~59 MB) → the plan is rebuilt from the mirror, the download runs in the VM, ffprobe verifies ~596 s, deliver reports in Bengali. If no mirror existed, Route B commands for the user's own phone would be given instead, and nothing would be claimed as downloaded.

## Rules that never bend

- No download runs before rights-check passes. A refused download is never retried through another route, another tool, or a reworded request.
- Never claim a file was downloaded without a file on disk: check `ls -lh` and the duration/size from the probe.
- A blocked extraction is reported as blocked — never invent a file, never soften the block into a success, never retry beyond the 3-attempt budget. The honest next step is the mirror check, then Route B.
- Never download with the user's credentials, never log in as the user, never bypass a paywall, login or DRM.
- Never share, post, email or re-upload a downloaded file — this skill only saves it for the user's own offline study.
- No passwords or tokens in chat or in skill files, ever. No GitHub writes, no outward messages from this skill.
- Budgets are hard: max 3 download attempts, 500 MB default cap, playlist max 10 items only when explicitly asked for and owned. When a budget is hit, stop and report — do not keep trying.
- Study work is delivered in Bengali, including file names in the delivery note where the user reads them.
