#!/usr/bin/env python3
"""Print each slide of a .pptx/.potx deck as markdown, one block per slide.

Title, text, tables, chart data, picture alt text and speaker notes, shapes
in reading order (top to bottom, then left to right). A shape that cannot be
read is reported inline instead of crashing the run.

Usage: python3 deck_text.py deck.pptx

Part of the pptx-pdf skill. Written for this skill; uses python-pptx only.
"""

import re
import sys
import zipfile
from pathlib import Path


def _one_line(text: str) -> str:
    return " ".join(str(text).split())


def _table(rows) -> list:
    lines = [
        "| " + " | ".join(_one_line(c).replace("|", "\\|") for c in r) + " |"
        for r in rows
    ]
    if lines and rows:
        lines.insert(1, "|" + " --- |" * len(rows[0]))
    return lines


def _chart(chart) -> list:
    heading = "### Chart"
    try:
        if chart.has_title and chart.chart_title.has_text_frame:
            heading += ": " + _one_line(chart.chart_title.text_frame.text)
        categories = [c.label for c in chart.plots[0].categories]
        series = [(s.name, list(s.values)) for s in chart.series]
    except Exception as exc:  # chart data unreadable — say so, don't guess
        return [heading, f"[chart data not readable ({type(exc).__name__}): "
                         "render the slide to see it]"]
    rows = [["Category", *(name for name, _ in series)]]
    for i, category in enumerate(categories):
        rows.append([category, *(v[i] if i < len(v) else "" for _, v in series)])
    return [heading, "", *_table(rows)]


def _shape(shape) -> list:
    tag = shape._element.tag
    if tag.endswith("}grpSp"):
        return _shapes(shape.shapes)
    if tag.endswith("}pic"):
        alt = _one_line(shape._element._nvXxPr.cNvPr.get("descr", ""))
        return [f"![{alt}]({shape.name})"]
    if getattr(shape, "has_table", False):
        return ["", *_table([[c.text for c in r.cells]
                             for r in shape.table.rows]), ""]
    if getattr(shape, "has_chart", False):
        return ["", *_chart(shape.chart), ""]
    if shape.has_text_frame and shape.text_frame.text.strip():
        text = shape.text_frame.text.replace("\v", "\n")
        is_title = shape.is_placeholder and shape.placeholder_format.idx == 0
        return ["# " + text.lstrip() if is_title else text]
    return []


def _position(shape):
    try:
        return (shape.top or 0, shape.left or 0)
    except Exception:
        return (0, 0)


def _shapes(shapes) -> list:
    lines = []
    try:
        members = sorted(list(shapes), key=_position)
    except Exception:
        members = []
        for i in range(len(shapes)):
            try:
                members.append(shapes[i])
            except Exception as exc:
                members.append(exc)
    for shape in members:
        try:
            if isinstance(shape, Exception):
                raise shape
            lines += _shape(shape)
        except Exception as exc:
            lines.append(f"[shape not readable ({type(exc).__name__}): "
                         "render the slide to see it]")
    return lines


def slide_text(slide, number: int) -> str:
    lines = [f"<!-- Slide number: {number} -->", *_shapes(slide.shapes)]
    try:
        notes = slide.notes_slide.notes_text_frame if slide.has_notes_slide else None
        if notes is not None and notes.text.strip():
            lines += ["", "### Notes:", notes.text.replace("\v", "\n")]
    except Exception as exc:
        lines += ["", f"[notes not readable ({type(exc).__name__})]"]
    return re.sub(r"\n{3,}", "\n\n", "\n".join(lines).strip())


def main(argv) -> int:
    if len(argv) != 2:
        print("Usage: python3 deck_text.py deck.pptx", file=sys.stderr)
        return 2
    path = Path(argv[1])
    if not path.is_file():
        print(f"Error: {path} does not exist", file=sys.stderr)
        return 2
    if not zipfile.is_zipfile(path):
        print(f"Error: {path} is corrupt, password-protected, or an old .ppt "
              "(not a zip archive)", file=sys.stderr)
        return 2
    try:
        from pptx import Presentation
        deck = Presentation(str(path))
    except Exception as exc:
        print(f"Error: cannot read {path}: {exc}", file=sys.stderr)
        return 2
    sys.stdout.reconfigure(errors="replace")
    blocks = [slide_text(s, n) for n, s in enumerate(deck.slides, 1)]
    print("\n\n".join(blocks) or "[no slides]", flush=True)
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
