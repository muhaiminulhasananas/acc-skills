#!/usr/bin/env python3
"""Merge or replace skill-stocktake results (own implementation).

Usage:
  save_results.py RESULTS_JSON [--replace] < eval.json

Input JSON: {"skills": {...}, "mode"?: "full"|"quick",
             "batch_progress"?: {"total": n, "evaluated": n, "status": s}}

Default merge mode keeps previously evaluated skills (quick scans and
full-run chunks); new entries override old ones per path. --replace
writes one complete snapshot (new full run or reconciled resume) and
requires exactly one JSON object with a skills object. evaluated_at
is always stamped here from the real UTC clock, never trusted from
input. Writes are temp-file-plus-rename in the same directory.
"""
import datetime
import json
import os
import pathlib
import sys
import tempfile


def fail(message):
    print(f"error: {message}", file=sys.stderr)
    return 1


def main(argv):
    if len(argv) < 1 or len(argv) > 2 or (len(argv) == 2 and argv[1] != "--replace"):
        print("usage: save_results.py RESULTS_JSON [--replace] < eval.json",
              file=sys.stderr)
        return 2
    results_path = pathlib.Path(argv[0]).expanduser()
    replace = len(argv) == 2

    raw = sys.stdin.read()
    try:
        incoming = json.loads(raw)
    except json.JSONDecodeError as exc:
        return fail(f"stdin is not valid JSON: {exc}")
    if not isinstance(incoming, dict) or not isinstance(incoming.get("skills"), dict):
        return fail("input must be one JSON object with a skills object")
    if "mode" in incoming and incoming["mode"] not in ("full", "quick"):
        return fail('mode must be "full" or "quick"')
    if "batch_progress" in incoming:
        progress = incoming["batch_progress"]
        if not isinstance(progress, dict) or progress.get("status") not in (
                "in_progress", "completed"):
            return fail("batch_progress.status must be in_progress or completed")
        for key in ("total", "evaluated"):
            if not isinstance(progress.get(key), int) or progress[key] < 0:
                return fail(f"batch_progress.{key} must be a non-negative integer")
        if progress["status"] == "completed" and \
                progress["evaluated"] != progress["total"]:
            return fail("cannot mark completed: evaluated != total")

    evaluated_at = datetime.datetime.now(datetime.timezone.utc).strftime(
        "%Y-%m-%dT%H:%M:%SZ")

    if replace or not results_path.exists():
        merged = dict(incoming)
    else:
        try:
            existing = json.loads(results_path.read_text(encoding="utf-8"))
        except (OSError, json.JSONDecodeError) as exc:
            return fail(f"existing results unreadable, refusing to merge: {exc}")
        if not isinstance(existing, dict):
            return fail("existing results is not a JSON object")
        merged = dict(existing)
        skills = dict(existing.get("skills") or {})
        skills.update(incoming["skills"])
        merged["skills"] = skills
        for key in ("mode", "batch_progress"):
            if key in incoming:
                merged[key] = incoming[key]
    merged["evaluated_at"] = evaluated_at

    results_path.parent.mkdir(parents=True, exist_ok=True)
    fd, tmp_name = tempfile.mkstemp(
        dir=str(results_path.parent), prefix=results_path.name + ".")
    try:
        with os.fdopen(fd, "w", encoding="utf-8") as handle:
            json.dump(merged, handle, indent=2, ensure_ascii=False)
            handle.write("\n")
        os.replace(tmp_name, results_path)
    except BaseException:
        try:
            os.unlink(tmp_name)
        except OSError:
            pass
        raise
    print(json.dumps({"saved": str(results_path), "evaluated_at": evaluated_at,
                      "skills": len(merged["skills"])}))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv[1:]))
