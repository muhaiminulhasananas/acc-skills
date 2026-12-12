#!/usr/bin/env python3
"""Own implementation: generate an iOS AppIcon set from one master PNG.

Renders every required point size at its scales from a >=1024px master,
writes Contents.json, and refuses alpha in the 1024 marketing icon.
Requires Pillow; without it, prints the exact size table and exits 2.
"""
import argparse, json, sys
from pathlib import Path

# (points, scales, idiom)
SIZES = [
    (20, [2, 3], "iphone"), (29, [2, 3], "iphone"), (40, [2, 3], "iphone"),
    (60, [2, 3], "iphone"), (20, [1, 2], "ipad"), (29, [1, 2], "ipad"),
    (40, [1, 2], "ipad"), (76, [1, 2], "ipad"), (83.5, [2], "ipad"),
    (1024, [1], "ios-marketing"),
]

def plan() -> list[dict]:
    out = []
    for points, scales, idiom in SIZES:
        for scale in scales:
            px = int(points * scale)
            out.append({"size": f"{points}x{points}", "idiom": idiom,
                        "scale": f"{scale}x", "pixels": px,
                        "filename": f"icon-{px}.png"})
    return out

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("master", nargs="?", help="master PNG, at least 1024x1024")
    ap.add_argument("--out", default="AppIcon.appiconset")
    ap.add_argument("--background", default="#FFFFFF", help="flatten colour for alpha")
    ap.add_argument("--plan", action="store_true", help="print size table only")
    args = ap.parse_args()
    entries = plan()
    if args.plan or not args.master:
        for e in entries:
            print(f"{e['idiom']:14} {e['size']:10} @{e['scale']}  {e['pixels']}px  {e['filename']}")
        return 0
    try:
        from PIL import Image
    except ImportError:
        print("Pillow required: pip install Pillow", file=sys.stderr); return 2
    master = Image.open(args.master)
    if master.width < 1024 or master.height < 1024:
        print(f"master is {master.width}x{master.height}; need >=1024x1024", file=sys.stderr); return 2
    if master.width != master.height:
        print("master must be square", file=sys.stderr); return 2
    bg = tuple(int(args.background.lstrip("#")[i:i+2], 16) for i in (0, 2, 4))
    flat = Image.new("RGB", master.size, bg)
    if master.mode in ("RGBA", "LA", "P"):
        master = master.convert("RGBA")
        flat.paste(master, mask=master.split()[-1])
    else:
        flat = master.convert("RGB")
    out = Path(args.out); out.mkdir(parents=True, exist_ok=True)
    seen = set()
    for e in entries:
        if e["filename"] in seen:
            continue
        seen.add(e["filename"])
        img = flat.resize((e["pixels"], e["pixels"]), Image.LANCZOS)
        img.save(out / e["filename"], "PNG")
    contents = {"images": [{k: e[k] for k in ("size", "idiom", "scale", "filename")} for e in entries],
                "info": {"version": 1, "author": "icon-gen"}}
    (out / "Contents.json").write_text(json.dumps(contents, indent=2) + "\n")
    print(f"wrote {len(seen)} icons + Contents.json to {out}")
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
