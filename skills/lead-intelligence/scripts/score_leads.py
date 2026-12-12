#!/usr/bin/env python3
"""Own implementation: transparent lead signal scoring + warm-path ranking.

Input JSON: [{"name":..., "signals":[{"type":"hiring","age_days":3,
"evidence":"url"}], "mutuals":[{"name":..., "strength":0.8,
"last_contact_days":30}], "disqualified": false}]
Scores are recomputed from stored evidence so any ranking is auditable.
No scraping, no sending: scoring and drafting inputs only.
"""
import argparse, json, math, sys
from pathlib import Path

WEIGHTS = {"funding": 30, "hiring": 25, "launch": 20, "leadership_change": 18,
           "expansion": 15, "tech_adoption": 12, "content": 8, "event": 6}

def signal_score(signals: list[dict]) -> tuple[float, list[dict]]:
    total, detail = 0.0, []
    for s in signals:
        base = WEIGHTS.get(s.get("type"), 5)
        age = max(0, float(s.get("age_days", 90)))
        decay = math.exp(-age / 45.0)          # ~half value at 31 days
        points = base * decay
        if not s.get("evidence"):
            points *= 0.4                       # unevidenced signals count less
        total += points
        detail.append({"type": s.get("type"), "age_days": age,
                       "points": round(points, 2), "evidence": s.get("evidence")})
    return round(min(total, 100.0), 2), detail

def warm_path(mutuals: list[dict]) -> dict:
    best = {"type": "cold", "score": 0.0, "via": None}
    for m in mutuals:
        strength = min(1.0, max(0.0, float(m.get("strength", 0))))
        recency = math.exp(-max(0, float(m.get("last_contact_days", 365))) / 180.0)
        score = round(100 * strength * (0.5 + 0.5 * recency), 2)
        if score > best["score"]:
            best = {"type": "warm_intro" if score >= 40 else "weak_tie",
                    "score": score, "via": m.get("name")}
    return best

def rank(leads: list[dict]) -> list[dict]:
    out = []
    for lead in leads:
        if lead.get("disqualified") or lead.get("opted_out"):
            out.append({"name": lead.get("name"), "status": "suppressed",
                        "reason": "disqualified" if lead.get("disqualified") else "opted_out"})
            continue
        score, detail = signal_score(lead.get("signals", []))
        path = warm_path(lead.get("mutuals", []))
        combined = round(0.65 * score + 0.35 * path["score"], 2)
        out.append({"name": lead.get("name"), "company": lead.get("company"),
                    "signal_score": score, "signals": detail,
                    "warm_path": path, "combined": combined,
                    "channel": "warm_intro" if path["type"] == "warm_intro"
                               else "email" if lead.get("email") else "linkedin"})
    return sorted(out, key=lambda x: -x.get("combined", -1))

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("file", help="JSON list of leads, or - for stdin")
    ap.add_argument("--top", type=int, default=20)
    args = ap.parse_args()
    raw = sys.stdin.read() if args.file == "-" else Path(args.file).read_text()
    leads = json.loads(raw)
    if not isinstance(leads, list):
        print("input must be a JSON array", file=sys.stderr); return 2
    print(json.dumps(rank(leads)[:args.top], indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
