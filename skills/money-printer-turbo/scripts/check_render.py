#!/usr/bin/env python3
"""Verify a money-printer-turbo render: ffprobe checks + SRT sanity.

Usage:
    python3 check_render.py --video <run>/video.mp4 --srt <run>/captions.srt \
        --expected-duration 30.8 --width 1080 --height 1920 [--min-cues 4]

Exit code 0 prints `check_render: PASS` and writes nothing else.
Exit code 1 prints each failing check as `FAIL: <check>: <detail>`.

Checks:
  1. video file exists and is non-empty
  2. ffprobe reads one video stream (codec h264) and one audio stream
  3. duration within 0.5 s of the expected narration duration
  4. dimensions match the brief
  5. audio stream duration covers the video duration (within 0.5 s)
  6. SRT file parses: cue count >= --min-cues, timestamps strictly increasing,
     no cue longer than 12 s, no empty cue text
"""
import argparse
import json
import re
import subprocess
import sys
from pathlib import Path

SRT_TIME_RE = re.compile(
    r"^(\d+):(\d+):(\d+),(\d+)\s+-->\s+(\d+):(\d+):(\d+),(\d+)$"
)


def srt_seconds(hours, minutes, seconds, millis):
    return int(hours) * 3600 + int(minutes) * 60 + int(seconds) + int(millis) / 1000


def parse_srt(path):
    text = Path(path).read_text(encoding="utf-8")
    blocks = [b.strip() for b in text.strip().split("\n\n") if b.strip()]
    cues = []
    for block in blocks:
        lines = block.splitlines()
        if len(lines) < 3:
            raise ValueError(f"malformed cue block: {block[:60]!r}")
        match = SRT_TIME_RE.match(lines[1].strip())
        if not match:
            raise ValueError(f"bad timestamp line: {lines[1]!r}")
        start = srt_seconds(*match.groups()[:4])
        end = srt_seconds(*match.groups()[4:])
        cue_text = "\n".join(lines[2:]).strip()
        cues.append((start, end, cue_text))
    return cues


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--video", required=True)
    parser.add_argument("--srt", required=True)
    parser.add_argument("--expected-duration", type=float, required=True)
    parser.add_argument("--width", type=int, default=1080)
    parser.add_argument("--height", type=int, default=1920)
    parser.add_argument("--min-cues", type=int, default=1)
    args = parser.parse_args()

    failures = []
    video = Path(args.video)
    if not video.exists():
        failures.append(f"video file missing: {args.video}")
    elif video.stat().st_size == 0:
        failures.append(f"video file is empty: {args.video}")

    probe = None
    if not failures:
        result = subprocess.run(
            ["ffprobe", "-v", "error", "-show_streams", "-show_format",
             "-of", "json", str(video)],
            capture_output=True, text=True, timeout=60,
        )
        if result.returncode != 0:
            failures.append(f"ffprobe failed: {result.stderr.strip()[:200]}")
        else:
            probe = json.loads(result.stdout)

    if probe is not None:
        streams = probe.get("streams", [])
        video_streams = [s for s in streams if s.get("codec_type") == "video"]
        audio_streams = [s for s in streams if s.get("codec_type") == "audio"]
        if not video_streams:
            failures.append("no video stream found")
        else:
            vs = video_streams[0]
            if vs.get("codec_name") != "h264":
                failures.append(
                    f"video codec is {vs.get('codec_name')}, expected h264")
            if vs.get("width") != args.width or vs.get("height") != args.height:
                failures.append(
                    f"dimensions are {vs.get('width')}x{vs.get('height')}, "
                    f"expected {args.width}x{args.height}")
        if not audio_streams:
            failures.append("no audio stream found")
        duration = float(probe.get("format", {}).get("duration", 0) or 0)
        if duration <= 0:
            failures.append("could not read video duration")
        elif abs(duration - args.expected_duration) > 0.5:
            failures.append(
                f"duration is {duration:.2f}s, expected "
                f"{args.expected_duration:.2f}s (±0.5s)")
        if audio_streams and duration > 0:
            audio_duration = float(audio_streams[0].get("duration", 0) or 0)
            if audio_duration > 0 and audio_duration < duration - 0.5:
                failures.append(
                    f"audio covers {audio_duration:.2f}s of {duration:.2f}s video")

    srt = Path(args.srt)
    if not srt.exists():
        failures.append(f"captions file missing: {args.srt}")
    else:
        try:
            cues = parse_srt(srt)
        except (ValueError, UnicodeDecodeError) as exc:
            failures.append(f"captions do not parse: {exc}")
            cues = []
        if cues:
            if len(cues) < args.min_cues:
                failures.append(
                    f"captions have {len(cues)} cues, expected at least "
                    f"{args.min_cues}")
            previous_end = 0.0
            for index, (start, end, cue_text) in enumerate(cues, 1):
                if start < previous_end - 0.01:
                    failures.append(f"cue {index} starts before cue {index - 1} ends")
                if end <= start:
                    failures.append(f"cue {index} has non-positive duration")
                if end - start > 12:
                    failures.append(f"cue {index} is longer than 12s")
                if not cue_text:
                    failures.append(f"cue {index} has empty text")
                previous_end = max(previous_end, end)

    if failures:
        for failure in failures:
            print(f"FAIL: {failure}")
        return 1
    duration_note = ""
    if probe is not None:
        duration_note = f", duration {float(probe['format']['duration']):.2f}s"
    print(f"check_render: PASS ({args.video}{duration_note}, "
          f"{args.width}x{args.height})")
    return 0


if __name__ == "__main__":
    sys.exit(main())
