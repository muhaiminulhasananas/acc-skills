#!/usr/bin/env python3
"""Own implementation: validate a contribution-review observation packet.

Checks shape and internal consistency only. It never inspects git/CI,
never approves: a structurally valid packet returns require_review,
contradictions return reject, missing/malformed fields are faults.
Exit 0 = packet emitted without faults, 2 = faults/contradictions.
Refuses to overwrite an existing --output path.
"""
import argparse, json, re, sys
from datetime import datetime
from pathlib import Path

AUTHORITY_KEYS = ("mayCommit", "mayPush", "mayOpenPr", "mayModifySource",
                  "mayRunTests", "mayUpdateCatalog", "mayClaimCiPassed")
COVERAGE = ("lines", "functions", "branches", "statements")

def validate(obs: dict) -> tuple[list[str], list[str]]:
    faults, contradictions = [], []
    if not isinstance(obs, dict):
        return ["observation must be a JSON object"], []
    if obs.get("schemaVersion") != "1.0.0":
        faults.append('schemaVersion must be "1.0.0"')
    if obs.get("changeKind") != "skill":
        faults.append('changeKind must be "skill" (only supported kind)')
    observed = obs.get("observedAt", "")
    try:
        dt = datetime.fromisoformat(str(observed).replace("Z", "+00:00"))
        if dt.tzinfo is None:
            faults.append("observedAt must carry a timezone")
    except ValueError:
        faults.append("observedAt must be ISO 8601")
    if not str(obs.get("subjectRef", "")).strip():
        faults.append("subjectRef must be a nonempty string")
    repo = obs.get("repository", {})
    if repo.get("branch") in ("main", "master", "", None):
        faults.append("branch must be a non-default branch")
    for key in ("base", "head", "packageLock", "catalogScript", "placementPolicy", "checkpoint"):
        if not repo.get(key):
            faults.append(f"repository.{key} is required")
    if repo.get("base") and repo.get("base") == repo.get("head"):
        contradictions.append("base and head are identical: nothing to review")
    source = obs.get("source", {})
    path = str(source.get("canonicalPath", ""))
    if not path.startswith("skills/"):
        faults.append("canonicalPath must live under skills/")
    if source.get("generated"):
        contradictions.append("canonical source is marked generated")
    if source.get("breaking"):
        faults.append("breaking skill changes are out of scope for this packet")
    counts = obs.get("counts", {})
    for key in ("curated", "intentionallyUnshipped"):
        v = counts.get(key)
        if not isinstance(v, int) or v < 0:
            faults.append(f"counts.{key} must be a nonnegative integer")
    if counts.get("filesystem") != counts.get("documented"):
        contradictions.append("filesystem and documented skill counts disagree")
    if counts.get("manifestCovered", 0) + counts.get("intentionallyUnshipped", 0) != counts.get("curated", -1):
        contradictions.append("manifest coverage + intentionally unshipped != curated count")
    parity = obs.get("harnessParity", {})
    for harness in ("claude", "codex", "cursor"):
        if parity.get(harness, {}).get("drift", None) not in (0, None):
            contradictions.append(f"{harness} harness drift is nonzero")
    tdd = obs.get("tdd", {})
    for phase in ("red", "green", "refactor"):
        if not tdd.get(phase):
            faults.append(f"tdd.{phase} observation is required")
    cov = obs.get("coverage", {})
    for key in COVERAGE:
        v = cov.get(key)
        if not isinstance(v, (int, float)) or not (80 <= v <= 100):
            faults.append(f"coverage.{key} must be between 80 and 100 inclusive")
    validators = obs.get("validators", [])
    if len(validators) != 8:
        faults.append(f"exactly eight validators required, got {len(validators)}")
    for v in validators:
        if isinstance(v, dict) and v.get("exitCode") not in (0, None):
            contradictions.append(f"validator {v.get('name','?')} did not pass")
        if isinstance(v, dict) and not isinstance(v.get("argv"), list):
            faults.append(f"validator {v.get('name','?')} argv must be a typed array")
    probes = obs.get("hostileProbes", [])
    if len(probes) != 12:
        faults.append(f"exactly twelve hostile probes required, got {len(probes)}")
    runners = obs.get("runners", [])
    if len(runners) != 7:
        faults.append(f"exactly seven typed runners required, got {len(runners)}")
    for r in runners:
        if isinstance(r, dict):
            if not isinstance(r.get("argv"), list) or not all(isinstance(a, str) for a in r.get("argv", [])):
                faults.append("runner argv must be an array of strings")
            if r.get("executed"):
                contradictions.append("runners must remain unexecuted")
    commit = obs.get("commitProposal", {})
    msg = str(commit.get("message", ""))
    if msg and not re.match(r"^(feat|fix|docs|refactor|test|chore)(\([\w/-]+\))?!?: .+", msg):
        faults.append("commit message must follow conventional-commit shape")
    authority = obs.get("authority", {})
    for key in AUTHORITY_KEYS:
        if authority.get(key):
            contradictions.append(f"authority.{key} must remain false")
    for key, val in authority.items():
        if key.startswith("may") and val:
            contradictions.append(f"generated authority {key} must be false")
    return faults, contradictions

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("observation")
    ap.add_argument("--output", help="write packet here; refuses to overwrite")
    args = ap.parse_args()
    try:
        obs = json.loads(Path(args.observation).read_text())
    except (OSError, ValueError) as exc:
        print(f"input error: {exc}", file=sys.stderr); return 2
    faults, contradictions = validate(obs)
    verdict = "reject" if contradictions else "require_review"
    packet = {"schemaVersion": "1.0.0", "verdict": verdict,
              "faults": faults, "contradictions": contradictions,
              "subjectRef": obs.get("subjectRef") if isinstance(obs, dict) else None,
              "note": "Shape/consistency only; evidence was not independently verified and this is not an approval."}
    if args.output:
        out = Path(args.output)
        if out.exists():
            print(f"refusing to overwrite {out}", file=sys.stderr); return 2
        if not out.parent.is_dir():
            print(f"parent directory does not exist: {out.parent}", file=sys.stderr); return 2
        out.write_text(json.dumps(packet, indent=2) + "\n")
    print(json.dumps(packet, indent=2))
    return 0 if not faults and not contradictions else 2

if __name__ == "__main__":
    raise SystemExit(main())
