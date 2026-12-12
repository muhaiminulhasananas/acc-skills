#!/usr/bin/env python3
"""Deterministic stop-hook delivery gate (standard library only).

Checks machine-verifiable facts before an agent session may finish:
  * free disk space on the home volume (remind / warn / block tiers),
  * rationalisation language in the transcript tail (warn only),
  * learning-library freshness on complex tasks (block, once).

Input: JSON payload on stdin. Recognised fields: ``stop_hook_active``
(bool), ``transcript_path`` (file to read), ``transcript_tail`` (inline
text), ``edit_count`` (int; otherwise counted from the transcript).
Feedback goes to stderr. Exit 2 blocks the stop; exit 0 allows it.
A stop that was already blocked once (``stop_hook_active``) always passes,
so an unfixable condition cannot trap the session in a loop.

Adapt LIBS, thresholds, and patterns to your project. Python 3.8+.
"""
from __future__ import annotations

import datetime
import json
import os
import re
import shutil
import sys
from pathlib import Path

# --------------------------------------------------------------------------
# Configuration
# --------------------------------------------------------------------------
# Learning libraries, relative to the project memory directory. A trailing
# "/" marks a directory: fresh if any file inside was modified today.
LIBS = {
    "growth-log": "growth-log/",
    "decisions-log": "decisions/log.md",
    "output-index": "output-index.md",
    "ratings-tracker": "ratings-tracker.md",
    "tooling-capabilities": "tooling_capabilities.md",
}
# The one library that must be fresh on every complex task, even if the
# overall stale count is tolerable.
REQUIRED_LIB = "growth-log"
MAX_STALE_ON_COMPLEX = 2          # block when stale count exceeds this
COMPLEX_EDIT_THRESHOLD = 3        # Edit/Write calls => "complex task"
MIN_TRANSCRIPT_CHARS = 40         # shorter sessions skip content checks
TAIL_CHARS = 8000                 # rationalisation scan window
DISK_REMIND_GB = 50
DISK_WARN_GB = 30
DISK_BLOCK_GB = 15

# Surface heuristics for shortcut-justifying language. Warn-only by design:
# regexes false-positive, so these never block on their own.
RATIONALISATIONS = [
    r"\bpre[- ]existing (?:bug|issue)\b(?!\s+(?:that|which|and)\b)",
    r"\bskip(?:ping)? (?:the )?(?:tests?|lint|coverage|type[- ]?check)\b[^.]{0,20}\bfor now\b",
    r"\b(?:tests?|coverage) (?:are|is) (?:failing|broken) but\b[^.]{0,40}\b(?:fix|address|handle) (?:it )?(?:later|next)\b",
    r"\b(?:leaving|not fixing|won'?t fix) the (?:failing|broken) (?:tests?|build)\b",
]

EDIT_CALL_RE = re.compile(r'"name"\s*:\s*"(?:Edit|Write)"')


def warn(message: str) -> None:
    print(f"delivery-gate: {message}", file=sys.stderr)


def block(message: str) -> int:
    warn(f"BLOCKED: {message}")
    return 2


# --------------------------------------------------------------------------
# Checks
# --------------------------------------------------------------------------
def free_disk_gb() -> int | None:
    """Whole GiB free on the home volume, or None if it cannot be read."""
    try:
        return shutil.disk_usage(Path.home()).free // (2 ** 30)
    except OSError:
        warn("could not check disk space (home directory inaccessible)")
        return None


def project_memory_dir() -> Path | None:
    """Locate this project's memory directory, or None if not set up.

    The harness names per-project folders by replacing every
    non-alphanumeric character of the project path with '-'. Only the
    current project's directory is considered — never another project's
    (privacy boundary).
    """
    project = os.environ.get("CLAUDE_PROJECT_DIR") or os.getcwd()
    encoded = re.sub(r"[^A-Za-z0-9]", "-", project)
    candidate = Path.home() / ".claude" / "projects" / encoded / "memory"
    return candidate if candidate.is_dir() else None


def touched_today(path: Path) -> bool:
    today = datetime.date.today()
    try:
        if path.is_dir():
            return any(
                datetime.datetime.fromtimestamp(child.stat().st_mtime).date() == today
                for child in path.rglob("*")
                if child.is_file()
            )
        return datetime.datetime.fromtimestamp(path.stat().st_mtime).date() == today
    except OSError:
        return False


def stale_libraries(memory_dir: Path) -> list[str]:
    """Names of libraries not updated today; per-file errors count as stale
    but never abort the scan of the remaining libraries."""
    stale = []
    for name, relative in LIBS.items():
        target = memory_dir / relative.rstrip("/")
        if not target.exists() or not touched_today(target):
            stale.append(name)
    return stale


def rationalisation_hits(transcript: str) -> list[str]:
    tail = transcript[-TAIL_CHARS:]
    hits = []
    for pattern in RATIONALISATIONS:
        match = re.search(pattern, tail, re.IGNORECASE)
        if match:
            hits.append(match.group(0)[:80])
    return hits


# --------------------------------------------------------------------------
# Main
# --------------------------------------------------------------------------
def load_payload() -> tuple[dict, str]:
    raw = sys.stdin.read()
    payload: dict = {}
    transcript = raw
    try:
        parsed = json.loads(raw)
    except (ValueError, TypeError):
        parsed = None
    if isinstance(parsed, dict):
        payload = parsed
        transcript = str(payload.get("transcript_tail", ""))
        path_value = payload.get("transcript_path")
        if path_value:
            path = Path(os.path.expanduser(str(path_value)))
            if path.is_file():
                try:
                    transcript = path.read_text(encoding="utf-8", errors="replace")
                except OSError:
                    warn(f"transcript_path {path} unreadable; using inline text")
            else:
                warn(f"transcript_path {path} not found; using inline text")
    return payload, transcript


def main() -> int:
    payload, transcript = load_payload()

    # Already blocked once for this stop: never block again.
    if payload.get("stop_hook_active") is True:
        return 0

    # 1. Disk space — applies to every session, complex or not.
    free = free_disk_gb()
    if free is not None:
        if free < DISK_BLOCK_GB:
            return block(f"only {free} GB free (< {DISK_BLOCK_GB} GB). "
                         "Free space before finishing.")
        if free < DISK_WARN_GB:
            warn(f"WARNING: disk space at {free} GB (< {DISK_WARN_GB} GB)")
        elif free < DISK_REMIND_GB:
            warn(f"reminder: disk space at {free} GB (< {DISK_REMIND_GB} GB)")

    # 2. Trivial sessions owe nothing further.
    if len(transcript) < MIN_TRANSCRIPT_CHARS:
        return 0

    # 3. Rationalisation language — warn only, never blocks.
    hits = rationalisation_hits(transcript)
    if hits:
        warn(f"rationalisation language detected: {hits}. "
             "Verify the shortcut is deliberate, not drift.")

    # 4. Learning capture on complex tasks.
    edits = payload.get("edit_count")
    edit_count = int(edits) if isinstance(edits, (int, float)) \
        else len(EDIT_CALL_RE.findall(transcript))
    if edit_count < COMPLEX_EDIT_THRESHOLD:
        return 0

    memory_dir = project_memory_dir()
    if memory_dir is None:
        # No infrastructure yet: warn, do not deadlock new setups.
        warn("complex task but no project memory directory found; "
             "cannot verify learning capture. Set one up to enable the gate.")
        return 0

    stale = stale_libraries(memory_dir)
    fresh = [name for name in LIBS if name not in stale]
    warn(f"complex task ({edit_count} edits). Fresh: {fresh or 'none'}. "
         f"Stale ({len(stale)}): {stale or 'none'}.")

    if len(stale) > MAX_STALE_ON_COMPLEX:
        return block(f"{len(stale)} learning libraries stale "
                     f"({', '.join(stale)}). Update them before stopping.")
    if REQUIRED_LIB in stale:
        return block(f"code changed but {REQUIRED_LIB} not updated today. "
                     "Record the learning (even 'no new learnings') first.")
    return 0


if __name__ == "__main__":
    sys.exit(main())
