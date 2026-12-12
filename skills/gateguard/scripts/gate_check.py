#!/usr/bin/env python3
"""Own implementation of a fact-forcing pre-action gate.

State: JSON file listing cleared canonical targets per session.
Rules: first edit/write per target needs facts; destructive shell
commands are gated every time; routine shell once per session;
exempt globs and a kill switch are honoured; sensitive targets are
never exempt. Exit 0 = allow, 2 = deny with required facts on stdout.
"""
import argparse, fnmatch, json, os, re, sys
from pathlib import Path

DESTRUCTIVE = [
    r"\brm\s+(-[a-z]*[rf][a-z]*\s+)+", r"\bgit\s+push\b.*--force", r"\bgit\s+reset\s+--hard",
    r"\bdrop\s+(table|database)\b", r"\btruncate\s+table\b", r"\bmkfs\b", r"\bdd\s+.*of=/dev/",
    r"\bchmod\s+-R\s+777\b", r"\bkill\s+-9\b", r">\s*/dev/sd", r"\bshred\b",
]
SENSITIVE = ["*auth*", "*billing*", "*migration*", "*secret*", "*.env*", "*credential*", "*payment*"]

def canonical(p: str) -> str:
    return str(Path(p).expanduser().resolve())

def load_state(path: Path) -> dict:
    try:
        return json.loads(path.read_text())
    except (OSError, ValueError):
        return {"cleared": [], "routine_seen": False, "denials": 0}

def save_state(path: Path, state: dict) -> None:
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(json.dumps(state, indent=2) + "\n")

def exempt(target: str, globs: list[str]) -> bool:
    if any(fnmatch.fnmatch(target.lower(), g) for g in SENSITIVE):
        return False
    return any(fnmatch.fnmatch(target, g) or fnmatch.fnmatch(Path(target).name, g) for g in globs)

def required_facts(kind: str, target: str) -> list[str]:
    if kind == "write":
        return ["why this new file must exist", "which existing module it belongs with (or why none fits)",
                "who will call/import it", "the user's exact instruction"]
    if kind == "bash-destructive":
        return ["exactly what will be destroyed", "what depends on it", "the recovery path (backup/undo)"]
    if kind == "bash-routine":
        return ["what this session's shell work is for", "the user's exact instruction"]
    return [f"what imports/uses {target} (from search, named)",
            "the data schema/interface it must keep honouring",
            "the user's exact instruction and how this change serves it"]

def main() -> int:
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("--kind", choices=["edit", "write", "bash"], required=True)
    ap.add_argument("--target", default="")
    ap.add_argument("--command", default="")
    ap.add_argument("--facts", default="", help="presented facts; non-empty clears the gate")
    ap.add_argument("--state", default=os.environ.get("GATEGUARD_STATE_DIR", ".gateguard") + "/state.json")
    args = ap.parse_args()

    if os.environ.get("GATEGUARD_DISABLED") in ("1", "true", "yes"):
        print("allow: gate disabled by GATEGUARD_DISABLED"); return 0

    globs = [g for g in os.environ.get("GATEGUARD_EXEMPT_GLOBS", "").split(":") if g]
    extra = os.environ.get("GATEGUARD_BASH_EXTRA_DESTRUCTIVE", "")
    patterns = DESTRUCTIVE + ([extra] if extra else [])
    state_path = Path(args.state); state = load_state(state_path)

    if args.kind == "bash":
        destructive = any(re.search(p, args.command, re.I) for p in patterns)
        if not destructive and os.environ.get("GATEGUARD_BASH_ROUTINE_DISABLED"):
            print("allow: routine bash gate disabled"); return 0
        kind = "bash-destructive" if destructive else "bash-routine"
        already = state.get("routine_seen") and not destructive
        target = args.command[:80]
    else:
        kind = args.kind
        target = canonical(args.target) if args.target else ""
        if target and exempt(target, globs):
            print(f"allow: {target} matches an exempt glob"); return 0
        already = target in state.get("cleared", [])

    if already:
        print("allow: already cleared this session"); return 0
    if args.facts.strip():
        if args.kind == "bash" and kind == "bash-routine":
            state["routine_seen"] = True
        elif args.kind != "bash":
            state.setdefault("cleared", []).append(target)
        save_state(state_path, state)
        print("allow: facts presented and recorded"); return 0

    state["denials"] = state.get("denials", 0) + 1
    save_state(state_path, state)
    print(f"DENY ({kind}): present concrete facts first:")
    for i, fact in enumerate(required_facts(kind, target), 1):
        print(f"  {i}. {fact}")
    print("Then retry with --facts '<your facts>'. Reads are never gated.")
    return 2

if __name__ == "__main__":
    raise SystemExit(main())
