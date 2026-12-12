#!/usr/bin/env python3
"""Style-pack measurement utilities (own implementation, stdlib only).

Operates on already-decoded data so it is testable without video
codecs: Lab pixel samples, shot lists, plate coverage, spec text.

Subcommands:
  grade   pixels.json   -> zone chroma (median/MAD), contrast,
                           background share, black/white anchors
             input: {"pixels": [[L, a, b], ...]}  (float Lab, L 0-100)
  cadence shots.json    -> shot-length distribution + take plan
             input: {"shots": [{"start": s, "end": s}, ...],
                     "target_duration": s, "take_len": s}
  plates  plates.json   -> coverage verdicts (reject > 22%)
             input: {"plates": [{"name": n, "coverage": 0.04}, ...]}
  hedge   spec.json     -> banned hedging words found per field
             input: {field: text-or-list-of-text, ...}

Measurement rules encoded here: chroma by luminance zone with edges
[0,15,35,55,75,100] and a 64-pixel minimum per zone; median + MAD,
never mean + std, for chroma; contrast is std(L*); background share
is the fraction of pixels below L*10; a measured zero is reported
as 0.0, an unmeasured zone as null.
"""
import json
import math
import statistics
import sys

ZONE_EDGES = (0.0, 15.0, 35.0, 55.0, 75.0, 100.0)
MIN_ZONE_PIXELS = 64
BACKGROUND_L = 10.0
MAX_PLATE_COVERAGE = 0.22
GEN_DURATIONS = (4, 5, 6, 7, 8, 9, 10, 11, 12)
BANNED_WORDS = (
    "varied", "mixed", "dynamic", "various", "inconsistent", "some",
    "often", "sometimes", "likely", "neutral", "clinical", "several",
    "a mix of", "ranging from", "generally", "typically", "or ",
)
HUE_WHEEL = (
    (0, "magenta"), (30, "warm pink"), (60, "amber"),
    (90, "yellow-green"), (120, "green"), (150, "teal-green"),
    (180, "cyan"), (210, "steel blue"), (240, "blue"),
    (270, "violet"), (300, "periwinkle violet"), (330, "orchid"),
)


def mad_sigma(values):
    if not values:
        return None
    med = statistics.median(values)
    return 1.4826 * statistics.median([abs(v - med) for v in values])


def hue_name(a, b):
    if math.hypot(a, b) < 1.0:
        return "near-neutral"
    angle = math.degrees(math.atan2(b, a)) % 360.0
    return min(HUE_WHEEL, key=lambda h: min(abs(h[0] - angle),
                                           360 - abs(h[0] - angle)))[1]


def grade_stats(pixels):
    if not pixels:
        raise ValueError("no pixels supplied")
    for pixel in pixels:
        if len(pixel) != 3 or not (0.0 <= pixel[0] <= 100.0):
            raise ValueError(f"pixel not float Lab (L 0-100): {pixel!r}")
    lightness = [p[0] for p in pixels]
    zones = []
    for lo, hi in zip(ZONE_EDGES, ZONE_EDGES[1:]):
        members = [p for p in pixels if lo <= p[0] < hi or (hi == 100.0 and p[0] == 100.0)]
        if len(members) < MIN_ZONE_PIXELS:
            zones.append({"l_range": [lo, hi], "pixels": len(members),
                          "a_median": None, "b_median": None,
                          "note": "unmeasured: below minimum pixel count"})
            continue
        a_med = statistics.median(p[1] for p in members)
        b_med = statistics.median(p[2] for p in members)
        zones.append({
            "l_range": [lo, hi], "pixels": len(members),
            "a_median": round(a_med, 3), "b_median": round(b_med, 3),
            "a_mad_sigma": round(mad_sigma([p[1] for p in members]), 3),
            "b_mad_sigma": round(mad_sigma([p[2] for p in members]), 3),
            "chroma_median": round(math.hypot(a_med, b_med), 3),
            "hue": hue_name(a_med, b_med),
        })
    ordered = sorted(lightness)
    def pct(q):
        return ordered[min(len(ordered) - 1, int(q * len(ordered)))]
    return {
        "pixels": len(pixels),
        "zones": zones,
        "contrast_std_l": round(statistics.pstdev(lightness), 3),
        "background_share_below_l10": round(
            sum(1 for value in lightness if value < BACKGROUND_L) / len(lightness), 4),
        "black_point_p1": round(pct(0.01), 3),
        "white_point_p99": round(pct(0.99), 3),
        "mean_l": round(statistics.fmean(lightness), 3),
        "median_l": round(statistics.median(lightness), 3),
    }


def quantize_gen_duration(seconds):
    for duration in GEN_DURATIONS:
        if seconds <= duration:
            return duration
    return GEN_DURATIONS[-1]


def cadence_stats(shots, target_duration=None, take_len=5.0):
    durations = []
    for shot in shots:
        duration = float(shot["end"]) - float(shot["start"])
        if duration <= 0:
            raise ValueError(f"shot with non-positive duration: {shot!r}")
        durations.append(duration)
    if not durations:
        raise ValueError("no shots supplied")
    ordered = sorted(durations)
    result = {
        "shots": len(durations),
        "total_seconds": round(sum(durations), 4),
        "mean_shot": round(statistics.fmean(durations), 4),
        "median_shot": round(statistics.median(durations), 4),
        "std_shot": round(statistics.pstdev(durations), 4),
        "min_shot": round(ordered[0], 4),
        "max_shot": round(ordered[-1], 4),
        "cuts_per_minute": round(len(durations) / (sum(durations) / 60.0), 2),
    }
    if result["cuts_per_minute"] > 100:
        result["warning"] = ("cut rate above 100/min: detector threshold "
                             "likely too sensitive for this material")
    if target_duration:
        takes = []
        remaining = float(target_duration)
        index = 0
        while remaining > 0:
            planned = min(take_len, remaining)
            takes.append({
                "index": index,
                "planned_seconds": round(planned, 3),
                "generate_seconds": quantize_gen_duration(planned),
                "expected_cuts": max(1, round(planned / result["mean_shot"])),
            })
            remaining -= planned
            index += 1
        generated = sum(t["generate_seconds"] for t in takes)
        result["take_plan"] = {
            "target_duration": target_duration,
            "takes": takes,
            "generated_seconds": generated,
            "efficiency": round(float(target_duration) / generated, 3)
            if generated else None,
        }
    return result


def plate_verdicts(plates):
    verdicts = []
    for plate in plates:
        coverage = float(plate["coverage"])
        if coverage > MAX_PLATE_COVERAGE:
            verdict = "reject: coverage above 22% (plate is the picture)"
        elif coverage < 0.10:
            verdict = "wash: diffuse, stretch full-frame at low opacity"
        else:
            verdict = "element: scale to 35-70% of frame width and place"
        verdicts.append({"name": plate.get("name"), "coverage": coverage,
                         "verdict": verdict})
    return {"plates": verdicts}


def hedge_hits(spec):
    hits = {}
    for field_name, value in spec.items():
        texts = value if isinstance(value, list) else [value]
        found = []
        for text in texts:
            lowered = f" {str(text).lower()} "
            for word in BANNED_WORDS:
                if word in lowered:
                    found.append(word.strip())
        if found:
            hits[field_name] = sorted(set(found))
    return {"hedging": hits, "clean": not hits}


def main(argv):
    if len(argv) != 3 or argv[1] not in ("grade", "cadence", "plates", "hedge"):
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[2], encoding="utf-8") as handle:
        payload = json.load(handle)
    command = argv[1]
    if command == "grade":
        result = grade_stats(payload["pixels"])
    elif command == "cadence":
        result = cadence_stats(payload["shots"],
                               payload.get("target_duration"),
                               payload.get("take_len", 5.0))
    elif command == "plates":
        result = plate_verdicts(payload["plates"])
    else:
        result = hedge_hits(payload)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
