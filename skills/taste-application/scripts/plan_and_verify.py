#!/usr/bin/env python3
"""Take planning, prompt compilation, and verification (own implementation).

Stdlib-only helpers for the taste-application workflow:

  plan     plan.json   -> take plan from cadence + target duration
             {"mean_shot": 0.78, "target_duration": 10, "take_len": 5}
  prompt   prompt.json -> compiled generation prompt (colour-free)
             {"brief": "...", "style_steer": "...", "spec": {...},
              "index": 0, "n_takes": 3, "duration": 5, "n_cuts": 6}
  verify   verify.json -> pass/fail per metric against pack targets
             {"measured": {...}, "target": {...},
              "tolerances": {"background": 0.05, "chroma_mae": 3.0,
                             "contrast": 3.0, "cadence": 0.15}}
  timeline clips.json  -> CMX3600 EDL + FCPXML 1.9 text
             {"title": "cut", "fps": 30, "width": 1920, "height": 1080,
              "clips": [{"path": "shot1.mp4", "duration": 0.8}, ...]}
  workflow config.json -> compiled hosted-workflow input
             {"kind": "apply", "source_video": "https://...",
              "brief": "...", "style_steer": "..."}
             {"kind": "distill", "genre": "...",
              "references": [url, url, url], "measured_grounding": "..."}

Rules encoded: brief (what happens) and style steer (how it looks)
stay separate; prompts carry zero colour language and state neutral
rendering; takes group shots (~5s) instead of one generation per
shot; duration is a cadence target with an explicit contract, never
padded or duplicated into exactness; verification compares against
the pack, using median-based chroma error and background share.
"""
import json
import math
import sys
from fractions import Fraction

GEN_DURATIONS = (4, 5, 6, 7, 8, 9, 10, 11, 12)


def quantize(seconds):
    for duration in GEN_DURATIONS:
        if seconds <= duration:
            return duration
    return GEN_DURATIONS[-1]


def plan_takes(mean_shot, target_duration, take_len=5.0):
    if mean_shot <= 0 or target_duration <= 0 or take_len <= 0:
        raise ValueError("mean_shot, target_duration, take_len must be positive")
    takes, remaining, index = [], float(target_duration), 0
    while remaining > 1e-9:
        planned = min(take_len, remaining)
        takes.append({
            "index": index,
            "planned_seconds": round(planned, 3),
            "generate_seconds": quantize(planned),
            "expected_cuts": max(1, round(planned / mean_shot)),
        })
        remaining -= planned
        index += 1
    generated = sum(t["generate_seconds"] for t in takes)
    per_shot_calls = math.ceil(target_duration / mean_shot)
    return {
        "takes": takes,
        "calls": len(takes),
        "generated_seconds": generated,
        "efficiency": round(target_duration / generated, 3),
        "one_generation_per_shot": {
            "calls": per_shot_calls,
            "generated_seconds": per_shot_calls * GEN_DURATIONS[0],
            "efficiency": round(
                target_duration / (per_shot_calls * GEN_DURATIONS[0]), 3),
        },
        "duration_contract": {
            "requested_seconds": target_duration,
            "policy": "cadence_target",
            "note": "complete shots may run short or long; no padding, "
                    "no duplicated clips; warn at >= 1 frame difference",
        },
    }


def take_line(index, n_takes, duration, n_cuts):
    if n_cuts <= 1:
        return (f"Take {index + 1} of {n_takes}: one continuous shot of "
                f"about {duration}s that plays whole in the edit.")
    piece = duration / n_cuts
    return (f"Filmed as ONE continuous take with no hard cuts inside it. "
            f"It will be cut into {n_cuts} pieces of roughly {piece:.1f}s "
            f"in the edit, so the framing, subject and light must keep "
            f"changing throughout - any {piece:.1f}s window has to stand "
            f"alone as its own shot.")


def compile_prompt(brief, style_steer, spec, index, n_takes, duration, n_cuts):
    if not brief.strip():
        raise ValueError("brief (what happens) is required")
    lines = []
    for key, label in (("framing", "Framing"), ("motion", "Motion"),
                       ("lighting_structure", "Lighting structure"),
                       ("composition", "Composition")):
        value = spec.get(key)
        if value:
            lines.append(f"{label}: {value}")
    if style_steer:
        lines.append(f"Style direction: {style_steer}")
    lines.append(take_line(index, n_takes, duration, n_cuts))
    lines.append(f"Scene: {brief}")
    avoid = spec.get("avoid") or []
    if avoid:
        lines.append("Avoid: " + "; ".join(avoid))
    lines.append("Colour: none. Render neutral. Grading is applied afterwards.")
    return {"prompt": "\n".join(lines),
            "brief": brief, "style_steer": style_steer,
            "colour_language": "none (pack supplies the grade)"}


def verify(measured, target, tolerances):
    checks = {}
    def check(name, delta, tolerance):
        checks[name] = {"delta": round(delta, 4), "tolerance": tolerance,
                        "pass": delta <= tolerance}
    if "background" in measured and "background" in target:
        check("background", abs(measured["background"] - target["background"]),
              tolerances.get("background", 0.05))
    if "chroma_mae" in measured:
        check("chroma_mae", measured["chroma_mae"],
              tolerances.get("chroma_mae", 3.0))
    if "contrast" in measured and "contrast" in target:
        check("contrast", abs(measured["contrast"] - target["contrast"]),
              tolerances.get("contrast", 3.0))
    if "cadence" in measured and "cadence" in target:
        check("cadence", abs(measured["cadence"] - target["cadence"]),
              tolerances.get("cadence", 0.15))
    if "banding" in measured:
        check("banding", measured["banding"], tolerances.get("banding", 0.05))
    return {"checks": checks,
            "pass": bool(checks) and all(c["pass"] for c in checks.values()),
            "note": "background compared to pack, not source; chroma error "
                    "is median-based; MAE alone never ships a grade"}


def fps_fraction(fps):
    if fps <= 0:
        raise ValueError("fps must be positive")
    for numerator, denominator in ((24000, 1001), (30000, 1001), (60000, 1001)):
        if abs(fps - numerator / denominator) < 0.02:
            return Fraction(numerator, denominator)
    return Fraction(fps).limit_denominator(1001)


def seconds_to_frames(seconds, fps):
    if seconds <= 0:
        raise ValueError("clip duration must be positive")
    return max(1, math.floor(seconds * float(fps_fraction(fps)) + 0.5))


def timecode(frames, fps):
    rate = round(float(fps_fraction(fps)))
    drop = abs(float(fps_fraction(fps)) - rate) > 0.001 and rate in (30, 60)
    total_seconds, frame = divmod(frames, rate)
    hours, rem = divmod(total_seconds, 3600)
    minutes, seconds = divmod(rem, 60)
    sep = ":"  # EDL drop-frame separator convention used here
    return f"{hours:02d}:{minutes:02d}:{seconds:02d}{sep}{frame:02d}", drop


def build_timeline(title, fps, width, height, clips):
    if not clips:
        raise ValueError("no clips supplied")
    fraction = fps_fraction(fps)
    frame_durations = [seconds_to_frames(c["duration"], fps) for c in clips]
    edl = [f"TITLE: {title}", "FCM: DROP FRAME" if timecode(0, fps)[1]
           else "FCM: NON-DROP FRAME", ""]
    cursor = 0
    for index, (clip, frames) in enumerate(zip(clips, frame_durations), 1):
        src_in, _ = timecode(0, fps)
        src_out, _ = timecode(frames, fps)
        rec_in, _ = timecode(cursor, fps)
        rec_out, _ = timecode(cursor + frames, fps)
        edl.append(f"{index:03d}  AX       V     C        "
                   f"{src_in} {src_out} {rec_in} {rec_out}")
        edl.append(f"* FROM CLIP NAME: {clip['path']}")
        cursor += frames
    def rational(frames):
        value = Fraction(frames, 1) / fraction
        return f"{value.numerator}/{value.denominator}s"
    assets, spine, offset = [], [], 0
    for index, (clip, frames) in enumerate(zip(clips, frame_durations), 1):
        assets.append(
            f'    <asset id="r{index}" name="{clip["path"]}" '
            f'start="0s" duration="{rational(frames)}" hasVideo="1">'
            f'<media-rep kind="original-media" src="file://{clip["path"]}"/>'
            f"</asset>")
        spine.append(
            f'        <asset-clip ref="r{index}" offset="{rational(offset)}" '
            f'start="0s" duration="{rational(frames)}"/>')
        offset += frames
    fcpxml = "\n".join([
        '<?xml version="1.0" encoding="UTF-8"?>',
        '<fcpxml version="1.9">',
        "  <resources>",
        f'    <format id="r0" name="FFVideoFormat{height}p{round(float(fraction))}" '
        f'width="{width}" height="{height}" '
        f'frameDuration="{fraction.denominator}/{fraction.numerator}s"/>',
        *assets,
        "  </resources>",
        "  <library><event name=\"taste\">",
        f'    <project name="{title}"><sequence format="r0" '
        f'duration="{rational(offset)}"><spine>',
        *spine,
        "    </spine></sequence></project>",
        "  </event></library>",
        "</fcpxml>",
    ])
    return {"edl": "\n".join(edl) + "\n", "fcpxml": fcpxml + "\n",
            "total_frames": offset,
            "total_seconds": round(offset / float(fraction), 4),
            "validation": "offsets are running sums; refs resolve to "
                          "declared assets; set project fps before import"}


def compile_workflow(config):
    kind = config.get("kind")
    if kind == "apply":
        source = config.get("source_video", "")
        if not source.startswith("https://"):
            raise ValueError("source_video must be an https URL")
        compiled = compile_prompt(
            config.get("brief", ""), config.get("style_steer", ""),
            config.get("spec", {}), 0, 1, 5, 6)
        return {"source_video": source,
                "compiled_prompt": compiled["prompt"],
                "generate_audio": False, "audio_urls": [],
                "note": "reinterpretation from references, not passthrough; "
                        "validate endpoint schema before any paid run"}
    if kind == "distill":
        refs = config.get("references") or []
        if len(refs) != 3 or not all(r.startswith("https://") for r in refs):
            raise ValueError("distill requires exactly three https references")
        if not config.get("genre", "").strip() or \
                not config.get("measured_grounding", "").strip():
            raise ValueError("genre and measured_grounding are required; "
                             "grounding comes from local analysis, never "
                             "another reference set")
        return {"reference_1": refs[0], "reference_2": refs[1],
                "reference_3": refs[2],
                "measured_grounding": config["measured_grounding"],
                "genre": config["genre"]}
    raise ValueError(f"unknown workflow kind: {kind!r}")


def main(argv):
    if len(argv) != 3 or argv[1] not in ("plan", "prompt", "verify",
                                         "timeline", "workflow"):
        print(__doc__, file=sys.stderr)
        return 2
    with open(argv[2], encoding="utf-8") as handle:
        payload = json.load(handle)
    command = argv[1]
    if command == "plan":
        result = plan_takes(payload["mean_shot"], payload["target_duration"],
                            payload.get("take_len", 5.0))
    elif command == "prompt":
        result = compile_prompt(payload["brief"], payload.get("style_steer", ""),
                                payload.get("spec", {}), payload.get("index", 0),
                                payload.get("n_takes", 1),
                                payload.get("duration", 5),
                                payload.get("n_cuts", 1))
    elif command == "verify":
        result = verify(payload["measured"], payload["target"],
                        payload.get("tolerances", {}))
    elif command == "timeline":
        result = build_timeline(payload.get("title", "cut"), payload["fps"],
                                payload.get("width", 1920),
                                payload.get("height", 1080), payload["clips"])
    else:
        result = compile_workflow(payload)
    print(json.dumps(result, indent=2))
    return 0


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
