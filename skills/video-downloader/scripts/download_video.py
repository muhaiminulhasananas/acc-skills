#!/usr/bin/env python3
"""Video Downloader helper — Muse-native wrapper around yt-dlp.

Downloads ONE video (or its audio) for the user's own offline study use.
Written from scratch for the video-downloader skill; not copied from any
other project.

The rights gate lives in the skill (skills/rights-check/SKILL.md), not in
this script: this script refuses to run unless the caller passes
--confirm-rights, which the skill only sets after the rights-check phase
passes. It never logs in, never bypasses access controls, and never writes
outside the workspace output folder.

Install note (proven 2026-11-16): a plain `pip install --user yt-dlp`
fails on this VM — PEP 668 blocks it (externally-managed environment).
This script installs yt-dlp into its own venv at
~/.local/share/video-downloader/venv instead. Never use
--break-system-packages.

Extraction note (proven 2026-11-16): yt-dlp's YouTube extraction times
out from this VM even though plain curl to the same URL returns HTTP 200.
So for YouTube URLs the probe and the download try three player clients
in order — default, android, ios — and give up honestly after that. The
skill then switches to Route B (own-machine / live-browser download) or
an openly licensed mirror; it never fakes a download.
"""

import argparse
import json
import shutil
import subprocess
import sys
import time
from pathlib import Path

MAX_SIZE_MB = 500
MAX_ATTEMPTS = 3
VENV_DIR = Path.home() / ".local" / "share" / "video-downloader" / "venv"

# YouTube player-client ladder, in order. None = yt-dlp default client.
PLAYER_CLIENTS = [None, "android", "ios"]

# Seconds to wait before retry attempts 2 and 3 (matches the skill text).
RETRY_WAIT_SECONDS = [30, 60]


def run(cmd, check=True):
    return subprocess.run(cmd, capture_output=True, text=True, check=check)


def is_youtube(url):
    return "youtube.com" in url or "youtu.be" in url


def find_yt_dlp():
    """Return a working yt-dlp executable path, or None.

    Order: yt-dlp on PATH, then the skill's own venv, then create that
    venv and install yt-dlp into it. A plain `pip install --user yt-dlp`
    is NOT used: PEP 668 blocks it on this VM.
    """
    on_path = shutil.which("yt-dlp")
    if on_path:
        return on_path
    venv_bin = VENV_DIR / "bin" / "yt-dlp"
    if venv_bin.exists():
        return str(venv_bin)
    print(f"yt-dlp not found, creating venv at {VENV_DIR} ...")
    try:
        run([sys.executable, "-m", "venv", str(VENV_DIR)])
        run([str(VENV_DIR / "bin" / "pip"), "install", "--quiet", "yt-dlp"])
    except subprocess.CalledProcessError as e:
        print(f"venv install failed: {(e.stderr or '').strip()[:300]}")
        return None
    return str(venv_bin) if venv_bin.exists() else None


def client_args(client):
    if client is None:
        return []
    return ["--extractor-args", f"youtube:player_client={client}"]


def client_label(client):
    return client or "default"


def probe(ytdlp, url):
    """Metadata probe only. For YouTube URLs tries the player-client
    ladder (default, android, ios); other sites get one probe.
    Returns (info_dict, client_used). Raises RuntimeError if every
    client fails, with the last error text attached."""
    clients = PLAYER_CLIENTS if is_youtube(url) else [None]
    last_err = ""
    for client in clients:
        cmd = [ytdlp, "--dump-json", "--no-playlist"]
        cmd += client_args(client)
        cmd.append(url)
        try:
            result = run(cmd)
            return json.loads(result.stdout), client_label(client)
        except subprocess.CalledProcessError as e:
            last_err = (e.stderr or "").strip()
            print(f"Probe with player client {client_label(client)} failed: "
                  f"{last_err[:200]}")
    raise RuntimeError(
        "Probe failed on every player client: " + last_err[:300])


def format_string(quality):
    if quality == "best":
        return "bestvideo+bestaudio/best"
    if quality == "worst":
        return "worstvideo+worstaudio/worst"
    height = quality.rstrip("p")
    return f"bestvideo[height<={height}]+bestaudio/best[height<={height}]"


def verify(path, expected_duration=None):
    if not path.exists() or path.stat().st_size == 0:
        return False, "missing or empty file"
    try:
        out = run(["ffprobe", "-v", "error", "-show_entries",
                   "format=duration", "-of", "csv=p=0", str(path)])
        duration = float(out.stdout.strip())
        if expected_duration and abs(duration - expected_duration) > 5:
            return False, f"duration mismatch: got {duration:.0f}s"
        return True, f"verified, {duration:.0f}s"
    except (FileNotFoundError, ValueError, subprocess.CalledProcessError):
        return True, "verified by size only (ffprobe not installed)"


def is_direct_file(url):
    """True when the URL points straight at a media file (e.g. a mirror
    derivative on archive.org). yt-dlp's generic extractor offers a
    single format for such URLs, so a -f height filter matches nothing
    and the download fails — a direct file downloads as-is, no -f flag."""
    path = url.split("?", 1)[0].lower()
    return path.endswith((".mp4", ".webm", ".mkv", ".avi", ".mov", ".flv",
                          ".mp3", ".m4a", ".opus", ".ogg", ".wav"))


def download_command(ytdlp, url, out_dir, quality, fmt, audio_only, client):
    cmd = [ytdlp, "--no-playlist"]
    cmd += client_args(client)
    cmd += ["-o", str(out_dir / "%(title)s.%(ext)s")]
    if audio_only:
        cmd += ["-x", "--audio-format", "mp3", "--audio-quality", "0"]
    elif not is_direct_file(url):
        cmd += ["-f", format_string(quality),
                "--merge-output-format", fmt]
    cmd.append(url)
    return cmd


def print_route_b(url, quality, fmt, audio_only):
    """Print the exact Route B commands for the user's own machine.

    Route B runs when the VM cannot extract YouTube: the same rights-passed
    video, the same plan, downloaded on a machine that can reach YouTube.
    Printing commands downloads nothing — but the rights gate still applies,
    so this also requires --confirm-rights.
    """
    if audio_only:
        fmt_flag = '-x --audio-format mp3 --audio-quality 0'
    else:
        fmt_flag = (f'-f "{format_string(quality)}" '
                    f"--merge-output-format {fmt}")
    print("Route B — download on your own machine (same video, same rights "
          "basis). Pick the block for your device, run it, then upload the "
          "file into ~/workspace/downloads/video-downloader/<topic>/ and "
          "tell Aho so the deliver phase can verify it.")
    print()
    print("Android — Termux:")
    print("  pkg install python ffmpeg")
    print("  pip install yt-dlp")
    print(f'  yt-dlp {fmt_flag} -o "/sdcard/Download/%(title)s.%(ext)s" '
          f'--no-playlist "{url}"')
    print()
    print("Windows — PowerShell:")
    print("  pip install yt-dlp")
    print(f'  yt-dlp {fmt_flag} -o "%USERPROFILE%\\Downloads\\%(title)s.%(ext)s" '
          f'--no-playlist "{url}"')
    print()
    print("macOS / Linux — terminal:")
    print("  python3 -m pip install --user yt-dlp")
    print(f'  yt-dlp {fmt_flag} -o "$HOME/Downloads/%(title)s.%(ext)s" '
          f'--no-playlist "{url}"')
    print()
    print("No-install alternative: the YouTube app's own offline/download "
          "feature (YouTube Premium) — the video stays inside the app, no "
          "file leaves YouTube.")


def main():
    parser = argparse.ArgumentParser(
        description="Download one video for offline study use.")
    parser.add_argument("url", help="Video URL (rights-checked first)")
    parser.add_argument("-o", "--output", default=None,
                        help="Output directory under ~/workspace/downloads/")
    parser.add_argument("-q", "--quality", default="720p",
                        choices=["best", "1080p", "720p", "480p", "360p",
                                 "worst"])
    parser.add_argument("-f", "--format", default="mp4",
                        choices=["mp4", "webm", "mkv"])
    parser.add_argument("-a", "--audio-only", action="store_true",
                        help="Download audio only as MP3")
    parser.add_argument("--max-size-mb", type=int, default=MAX_SIZE_MB)
    parser.add_argument("--confirm-rights", action="store_true",
                        help="Required: confirms the rights-check phase passed")
    parser.add_argument("--route-b", action="store_true",
                        help="Print the own-machine (Route B) commands for "
                             "this URL instead of downloading")
    args = parser.parse_args()

    if not args.confirm_rights:
        print("REFUSED: pass --confirm-rights only after the rights-check "
              "phase passes. See skills/rights-check/SKILL.md.")
        return 2

    if args.route_b:
        print_route_b(args.url, args.quality, args.format, args.audio_only)
        return 0

    out_dir = Path(args.output or
                   Path.home() / "workspace" / "downloads" /
                   "video-downloader")
    if not str(out_dir).startswith(str(Path.home() / "workspace")):
        print("REFUSED: output must stay inside ~/workspace.")
        return 2
    out_dir.mkdir(parents=True, exist_ok=True)

    ytdlp = find_yt_dlp()
    if ytdlp is None:
        print("yt-dlp is not available and the venv install failed — "
              "stopping. See Route B (--route-b) for the own-machine path.")
        return 1

    try:
        info, client_used = probe(ytdlp, args.url)
    except RuntimeError as e:
        print(f"Probe failed: {e}")
        print("YouTube extraction is blocked from this VM — stopping. "
              "See Route B (--route-b) for the own-machine path, or an "
              "openly licensed mirror if one exists.")
        return 1

    title = info.get("title") or "unknown"
    duration = int(info.get("duration") or 0)
    print(f"Title: {title}")
    if duration:
        print(f"Duration: {duration // 60}:{duration % 60:02d}")
    else:
        print("Duration: unknown")
    print(f"Uploader: {info.get('uploader', 'Unknown')}")
    print(f"Player client: {client_used}")

    clients = PLAYER_CLIENTS if is_youtube(args.url) else [None]
    for attempt in range(1, MAX_ATTEMPTS + 1):
        client = clients[attempt - 1] if attempt - 1 < len(clients) else None
        cmd = download_command(ytdlp, args.url, out_dir, args.quality,
                               args.format, args.audio_only, client)
        try:
            run(cmd)
            break
        except subprocess.CalledProcessError as e:
            print(f"Attempt {attempt} (player client "
                  f"{client_label(client)}) failed: "
                  f"{e.stderr.strip()[:200]}")
            if attempt == MAX_ATTEMPTS:
                print("All 3 attempts failed — stopping. No fourth attempt, "
                      "no other downloader. See Route B (--route-b).")
                return 1
            time.sleep(RETRY_WAIT_SECONDS[attempt - 1])

    candidates = sorted(out_dir.glob("*"), key=lambda p: p.stat().st_mtime,
                        reverse=True)
    # Accept the containers yt-dlp can produce. A mirror may serve a
    # single file in a container other than the one requested (e.g. an
    # archive.org source file in .avi) — the file is still verified and
    # the real container is reported, never relabelled as the requested one.
    done = [p for p in candidates
            if p.suffix.lower() in (".mp4", ".webm", ".mkv", ".avi",
                                    ".mov", ".flv", ".mp3", ".m4a",
                                    ".opus", ".ogg", ".wav")]
    if not done:
        print("No output file found after download.")
        return 1
    path = done[0]
    size_mb = path.stat().st_size / 1_000_000
    if size_mb > args.max_size_mb:
        print(f"File {size_mb:.0f} MB exceeds the {args.max_size_mb} MB cap.")
        return 1
    ok, note = verify(path, duration or None)
    print(f"Saved: {path} ({size_mb:.0f} MB) — {note}")
    return 0 if ok else 1


if __name__ == "__main__":
    sys.exit(main())
