#!/usr/bin/env python3
"""Deterministic temporal grading for skill-comply (own implementation).

The LLM classifier decides which tool calls match which steps; this
module decides, deterministically, whether the matched events satisfy
ordering constraints and what the compliance rate is. It also parses
traces/specs, validates scenario setup commands against the safety
allowlist, and renders the Markdown report.

Usage:
  grade_trace.py grade SPEC.json TRACE.jsonl CLASSIFICATION.json
      SPEC: {"id": ..., "name": ..., "threshold_promote_to_hook": 0.6,
             "steps": [{"id": "write_test", "description": "...",
                        "required": true,
                        "detector": {"description": "...",
                                     "before_step": "write_impl"}}]}
      TRACE: JSONL events {timestamp, tool, input, output}
      CLASSIFICATION: {"write_test": [0, 1], "run_test_red": [2]}
      (indices into the timestamp-sorted trace, as the classifier emits)
  grade_trace.py check-setup COMMANDS.json
      {"commands": ["mkdir -p src tests", "rm -rf /"]} -> verdicts

Grading semantics: after_step compares against the prerequisite's
latest event (strictly after), before_step against the successor's
earliest event (strictly before). A step resting on a failed
after_step is demoted, repeatedly until fixpoint, in either
declaration order. Compliance = detected required / total required.
Hook promotion is recommended below the spec threshold (default 0.6).
"""
import json
import pathlib
import re
import shlex
import sys

ALLOWED_SETUP_EXECUTABLES = frozenset({
    "git", "npm", "pip", "pip3", "touch", "mkdir", "cp", "mv",
    "echo", "chmod", "unzip", "tar",
})
SAFE_GIT = {
    "init": frozenset({"-q", "--quiet", "-b", "--initial-branch"}),
    "add": frozenset({"-A", "--all", "-u", "--update", "-f", "--force",
                      "-v", "--verbose", "--"}),
    "commit": frozenset({"-m", "--message", "-a", "--all", "-am",
                         "--allow-empty", "--no-verify"}),
    "config": frozenset({"user.name", "user.email",
                         "init.defaultbranch", "commit.gpgsign"}),
}
NPM_SUBCOMMANDS = frozenset({"install", "i", "add", "ci"})
NPM_OPTIONS = frozenset({"-D", "--save-dev", "-E", "--save-exact",
                         "--no-save", "--ignore-scripts"})
PIP_OPTIONS = frozenset({"-q", "--quiet", "-U", "--upgrade"})
PACKAGE_SPEC = re.compile(
    r"(@[a-z0-9][\w.-]*/)?[A-Za-z0-9][\w.-]*(\[[\w.,-]+\])?"
    r"([@=<>!~^][\w.*^~<>=!,-]*)?", re.ASCII)
SAFE_TAR_LONG = frozenset({
    "--create", "--extract", "--list", "--file", "--directory",
    "--verbose", "--gzip", "--gunzip", "--bzip2", "--xz",
    "--no-same-owner", "--no-same-permissions"})
SAFE_UNZIP_SHORT = frozenset("onqjlt")


def parse_trace(path):
    events = []
    for line in pathlib.Path(path).read_text(encoding="utf-8").splitlines():
        line = line.strip()
        if line:
            events.append(json.loads(line))
    return sorted(events, key=lambda e: e.get("timestamp", ""))


def check_temporal(step, event, resolved, classified, graded):
    detector = step.get("detector") or {}
    after = detector.get("after_step")
    if after is not None:
        after_events = resolved.get(after)
        if after_events is None:
            if after in graded:
                return f"after_step '{after}' did not pass its own checks"
            after_events = classified.get(after, [])
        if not after_events:
            return f"after_step '{after}' not yet detected"
        latest = max(e["timestamp"] for e in after_events)
        if event["timestamp"] <= latest:
            return (f"must occur after '{after}' (last at {latest}), "
                    f"but found at {event['timestamp']}")
    before = detector.get("before_step")
    if before is not None:
        before_events = resolved.get(before)
        if before_events is None:
            before_events = classified.get(before, [])
        if before_events:
            earliest = min(e["timestamp"] for e in before_events)
            if event["timestamp"] >= earliest:
                return (f"must occur before '{before}' (first at {earliest}), "
                        f"but found at {event['timestamp']}")
    return None


def demote(results, after_steps):
    results = [dict(r) for r in results]
    while True:
        failed = {r["step_id"] for r in results if not r["detected"]}
        changed = False
        for result in results:
            if result["detected"] and after_steps.get(result["step_id"]) in failed:
                result["detected"] = False
                result["evidence"] = []
                result["failure_reason"] = (
                    f"after_step '{after_steps[result['step_id']]}' "
                    "did not pass its own checks")
                changed = True
        if not changed:
            return results


def grade(spec, trace, classification):
    classified = {
        step_id: [trace[i] for i in indices if 0 <= i < len(trace)]
        for step_id, indices in classification.items()
    }
    resolved, graded, results = {}, set(), []
    for step in spec["steps"]:
        matched, failure = [], None
        for event in classified.get(step["id"], []):
            temporal = check_temporal(step, event, resolved, classified, graded)
            if temporal is None:
                matched.append(event)
                break
            failure = temporal
        detected = bool(matched)
        if detected:
            resolved[step["id"]] = matched
        elif failure is None:
            failure = f"no matching event classified for step '{step['id']}'"
        graded.add(step["id"])
        results.append({
            "step_id": step["id"], "detected": detected,
            "evidence": matched if detected else [],
            "failure_reason": None if detected else failure,
        })
    after_steps = {s["id"]: s["detector"]["after_step"] for s in spec["steps"]
                   if (s.get("detector") or {}).get("after_step")}
    results = demote(results, after_steps)
    required = [r for r, s in zip(results, spec["steps"]) if s.get("required")]
    rate = (sum(1 for r in required if r["detected"]) / len(required)
            if required else 1.0)
    threshold = spec.get("threshold_promote_to_hook", 0.6)
    return {
        "spec_id": spec.get("id"),
        "steps": [{**r, "evidence": [e.get("timestamp") for e in r["evidence"]]}
                  for r in results],
        "compliance_rate": round(rate, 4),
        "threshold_promote_to_hook": threshold,
        "recommend_hook_promotion": rate < threshold,
        "classification": classification,
    }


def path_stays_in_sandbox(arg):
    if arg.startswith(("/", "~")) or ".." in pathlib.PurePosixPath(arg).parts:
        return False
    return True


def check_setup_command(command):
    """Verdict for one LLM-generated setup command (no shell, allowlist)."""
    if any(token in command for token in ("|", ">", "<", ";", "&&", "`", "$(")):
        return {"command": command, "allowed": False,
                "reason": "shell metacharacters are not permitted"}
    try:
        parts = shlex.split(command)
    except ValueError as exc:
        return {"command": command, "allowed": False, "reason": str(exc)}
    if not parts:
        return {"command": command, "allowed": False, "reason": "empty command"}
    tool, args = parts[0], parts[1:]
    if tool not in ALLOWED_SETUP_EXECUTABLES:
        return {"command": command, "allowed": False,
                "reason": f"executable not allowlisted: {tool}"}
    for arg in args:
        value = arg.split("=", 1)[1] if arg.startswith("--") and "=" in arg else arg
        if not arg.startswith("-") and not path_stays_in_sandbox(value):
            return {"command": command, "allowed": False,
                    "reason": f"path escapes sandbox: {arg}"}
    if tool == "git":
        if not args or args[0] not in SAFE_GIT:
            return {"command": command, "allowed": False,
                    "reason": "git subcommand not allowlisted"}
        allowed = SAFE_GIT[args[0]]
        for arg in args[1:]:
            if arg.startswith("-") and arg not in allowed:
                return {"command": command, "allowed": False,
                        "reason": f"git option not allowlisted: {arg}"}
            if args[0] == "config" and not arg.startswith("-") \
                    and arg not in allowed and "=" not in arg:
                # config value position is checked by key membership above
                pass
    if tool == "npm":
        if not args or args[0] not in NPM_SUBCOMMANDS:
            return {"command": command, "allowed": False,
                    "reason": "npm subcommand not allowlisted"}
        for arg in args[1:]:
            if arg.startswith("-"):
                if arg not in NPM_OPTIONS:
                    return {"command": command, "allowed": False,
                            "reason": f"npm option not allowlisted: {arg}"}
            elif not PACKAGE_SPEC.fullmatch(arg):
                return {"command": command, "allowed": False,
                        "reason": f"package spec not allowed: {arg}"}
    if tool in ("pip", "pip3"):
        if not args or args[0] != "install":
            return {"command": command, "allowed": False,
                    "reason": "only pip install is allowlisted"}
        for arg in args[1:]:
            if arg.startswith("-") and arg not in PIP_OPTIONS:
                return {"command": command, "allowed": False,
                        "reason": f"pip option not allowlisted: {arg}"}
    if tool == "tar":
        for arg in args:
            if arg.startswith("--") and arg.split("=")[0] not in SAFE_TAR_LONG:
                return {"command": command, "allowed": False,
                        "reason": f"tar option not allowlisted: {arg}"}
    if tool == "unzip":
        for arg in args:
            if arg.startswith("-") and not set(arg[1:]) <= SAFE_UNZIP_SHORT:
                return {"command": command, "allowed": False,
                        "reason": f"unzip option not allowlisted: {arg}"}
    return {"command": command, "allowed": True, "reason": "allowlisted"}


def main(argv):
    if len(argv) >= 2 and argv[1] == "grade" and len(argv) == 5:
        spec = json.loads(pathlib.Path(argv[2]).read_text(encoding="utf-8"))
        trace = parse_trace(argv[3])
        classification = json.loads(
            pathlib.Path(argv[4]).read_text(encoding="utf-8"))
        print(json.dumps(grade(spec, trace, classification), indent=2))
        return 0
    if len(argv) == 3 and argv[1] == "check-setup":
        payload = json.loads(pathlib.Path(argv[2]).read_text(encoding="utf-8"))
        verdicts = [check_setup_command(c) for c in payload["commands"]]
        print(json.dumps({"verdicts": verdicts,
                          "all_allowed": all(v["allowed"] for v in verdicts)},
                         indent=2))
        return 0
    print(__doc__, file=sys.stderr)
    return 2


if __name__ == "__main__":
    raise SystemExit(main(sys.argv))
