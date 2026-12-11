#!/usr/bin/env python3
"""Clean subtitle/caption text into a readable paragraph (or timestamped lines).

Original code written for the video-transcript-downloader Muse skill.
Reads SRT, VTT, a JSON list of {text, offset} segments (as produced by
youtube-transcript-api), or plain pasted transcript text (.txt, one caption
line per line — Route B paste-back) and prints cleaned text. Cleaning only
removes noise; it never adds, rewords, or summarises words.

Usage:
    clean_subs.py --in FILE --out FILE [--timestamps] [--keep-brackets]

Exit code 1 with an error on stderr when the cleaned text is empty.
"""

import argparse
import html
import json
import re
import sys


_BAD_ENTITY = re.compile(r"&#(x[0-9a-fA-F]+|\d+);")


def _protect_bad_entities(text: str):
    """Replace out-of-range numeric entities with placeholders so
    html.unescape does not turn them into U+FFFD. Returns (text, saved)."""
    saved = {}

    def repl(match):
        raw = match.group(1)
        try:
            value = int(raw[1:], 16) if raw.lower().startswith("x") else int(raw)
        except ValueError:
            return match.group(0)
        if 0 <= value <= 0x10FFFF:
            return match.group(0)
        key = f"\x00BAD{len(saved)}\x00"
        saved[key] = match.group(0)
        return key

    return _BAD_ENTITY.sub(repl, text), saved


def decode_entities(text: str) -> str:
    """Decode HTML entities, up to 2 passes (handles double-encoding).

    Out-of-range numeric entities (e.g. &#9999999;) are left untouched —
    never guess a character for them.
    """
    prev = text
    for _ in range(2):
        protected, saved = _protect_bad_entities(prev)
        decoded = html.unescape(protected)
        for key, original in saved.items():
            decoded = decoded.replace(key, original)
        if decoded == prev:
            break
        prev = decoded
    return prev


def strip_noise(text: str, keep_brackets: bool) -> str:
    text = re.sub(r"<[^>]+>", "", text)          # HTML-ish tags / inline timestamps
    if not keep_brackets:
        text = re.sub(r"\[[^\]]*\]", "", text)   # [Music], [Applause]
    text = re.sub(r"\{[^}]*\}", "", text)        # {cue} markers
    text = text.replace("\u266a", "")             # music note
    return re.sub(r"\s+", " ", text).strip()


def parse_srt(raw: str) -> list:
    segments = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line.isdigit() or "-->" in line:
            continue
        segments.append(line)
    return segments


def parse_vtt(raw: str) -> list:
    segments = []
    for line in raw.splitlines():
        line = line.strip()
        if not line or line == "WEBVTT":
            continue
        if line.startswith(("Kind:", "Language:")):
            continue
        if "-->" in line:
            continue
        if re.match(r"^(align|position|size|line):", line, re.I):
            continue
        line = re.sub(r"<\d{2}:\d{2}:\d{2}\.\d{3}>", "", line).strip()
        if line:
            segments.append(line)
    return segments


def parse_segments(raw: str, suffix: str) -> list:
    """Return a list of (offset_seconds_or_None, text) pairs."""
    if suffix == ".json":
        data = json.loads(raw)
        items = data if isinstance(data, list) else data.get("segments", [])
        out = []
        for item in items:
            if isinstance(item, str):
                out.append((None, item))
            else:
                # Two conventions, kept distinct on purpose:
                #  - "start": seconds (youtube-transcript-api, Python)
                #  - "offset": milliseconds (youtube-transcript-plus, Node)
                if "start" in item:
                    offset = float(item["start"])
                elif "offset" in item:
                    offset = float(item["offset"]) / 1000.0
                else:
                    offset = None
                out.append((offset, str(item.get("text", ""))))
        return out
    if suffix == ".srt":
        return [(None, s) for s in parse_srt(raw)]
    if suffix == ".txt":
        # Pasted transcript text (Route B paste-back): one caption line per
        # line, saved verbatim by the agent. No timing info — offsets None.
        return [(None, line.strip()) for line in raw.splitlines()
                if line.strip()]
    # Default: treat as VTT (also covers .ass/.ttml plain-text cue lines).
    return [(None, s) for s in parse_vtt(raw)]


def dedupe(pairs: list) -> list:
    """Drop exact repeats and strip repeated prefixes (auto-captions repeat).

    Works on (offset, text) pairs so timestamps stay attached to the text
    they belong to. A suffix-extension keeps the current segment's offset.
    """
    out = []
    prev = ""
    for offset, text in pairs:
        if not text or text == prev:
            continue
        if prev and text.startswith(prev):
            new_part = text[len(prev):].strip()
            if new_part:
                out.append((offset, new_part))
        elif prev and prev in text:
            idx = text.index(prev)
            new_part = (text[:idx] + text[idx + len(prev):]).strip()
            if new_part:
                out.append((offset, new_part))
        else:
            out.append((offset, text))
        prev = text
    return out


def format_timestamp(seconds: float) -> str:
    total = max(0, int(seconds))
    hours, rem = divmod(total, 3600)
    minutes, secs = divmod(rem, 60)
    if hours:
        return f"{hours}:{minutes:02d}:{secs:02d}"
    return f"{minutes}:{secs:02d}"


def main() -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--in", dest="in_path", required=True)
    parser.add_argument("--out", dest="out_path", required=True)
    parser.add_argument("--timestamps", action="store_true")
    parser.add_argument("--keep-brackets", action="store_true")
    args = parser.parse_args()

    with open(args.in_path, encoding="utf-8") as fh:
        raw = fh.read()

    suffix = "." + args.in_path.rsplit(".", 1)[-1].lower() if "." in args.in_path else ""
    segments = parse_segments(raw, suffix)

    cleaned = []
    for offset, text in segments:
        text = strip_noise(decode_entities(text), args.keep_brackets)
        if text:
            cleaned.append((offset, text))

    deduped = dedupe(cleaned)
    if not deduped:
        print("empty transcript from subtitles", file=sys.stderr)
        return 1

    if args.timestamps:
        lines = []
        for offset, text in deduped:
            stamp = f"[{format_timestamp(offset)}] " if offset is not None else ""
            lines.append(f"{stamp}{text}")
        output = "\n".join(lines) + "\n"
    else:
        output = " ".join(text for _, text in deduped) + "\n"

    with open(args.out_path, "w", encoding="utf-8") as fh:
        fh.write(output)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
