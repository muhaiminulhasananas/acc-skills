#!/usr/bin/env bash
# Legacy v1 session evaluator (deprecated; prefer continuous-learning-v2).
#
# Registered as a Stop hook, this script only counts user messages in the
# session transcript and logs a verdict to stderr. It never delivers a
# nudge to the model and ignores stop_nudge_opt_in; delivery needs the
# JavaScript evaluator registered through plugin hooks (see
# references/legacy-v1-and-migration.md).
#
# Quick self-test:
#   printf '{"type":"user"}\n%.0s' {1..12} > /tmp/fake-transcript.jsonl
#   echo '{"transcript_path":"/tmp/fake-transcript.jsonl"}' | ./evaluate-session.sh
# Expect a stderr line reporting 12 messages. Exit status stays 0 even when
# no transcript is available: an observer hook must not break the session.

set -u

here="$(cd "$(dirname "${BASH_SOURCE[0]}")" && pwd)"
config="$here/config.json"
min_length=10
learned_dir="$HOME/.claude/skills/learned"

# Read the two settings this script needs. Prefer python3 for real JSON
# parsing; fall back to defaults rather than failing the hook.
if [[ -f "$config" ]] && command -v python3 >/dev/null 2>&1; then
  read -r min_length learned_dir < <(
    python3 - "$config" "$HOME" <<'PY'
import json, sys
cfg_path, home = sys.argv[1], sys.argv[2]
try:
    with open(cfg_path, encoding="utf-8") as fh:
        cfg = json.load(fh)
except Exception:
    cfg = {}
minimum = cfg.get("min_session_length", 10)
path = str(cfg.get("learned_skills_path", "~/.claude/skills/learned/"))
print(minimum, path.replace("~", home, 1))
PY
  ) || true
elif [[ -f "$config" ]]; then
  echo "[continuous-learning] python3 not found; using default settings" >&2
fi

# Guard against a malformed config value reaching the arithmetic below.
[[ "$min_length" =~ ^[0-9]+$ ]] || min_length=10
[[ -n "${learned_dir:-}" ]] || learned_dir="$HOME/.claude/skills/learned"
mkdir -p "$learned_dir" 2>/dev/null || true

# Hook input arrives as JSON on stdin; the env var is a legacy fallback.
payload="$(cat)"
transcript=""
if [[ -n "$payload" ]] && command -v python3 >/dev/null 2>&1; then
  transcript="$(printf '%s' "$payload" | python3 -c \
    'import json,sys
try:
    print(json.load(sys.stdin).get("transcript_path", ""))
except Exception:
    print("")' 2>/dev/null)"
fi
[[ -n "$transcript" ]] || transcript="${CLAUDE_TRANSCRIPT_PATH:-}"

# Nothing readable to evaluate: stay silent and successful.
[[ -n "$transcript" && -f "$transcript" ]] || exit 0

count="$(grep -c '"type"[[:space:]]*:[[:space:]]*"user"' "$transcript" 2>/dev/null || true)"
[[ "$count" =~ ^[0-9]+$ ]] || count=0

if (( count < min_length )); then
  echo "[continuous-learning] $count user messages (< $min_length); skipping extraction" >&2
  exit 0
fi

echo "[continuous-learning] $count user messages; session qualifies for pattern extraction" >&2
echo "[continuous-learning] learned skills belong in: $learned_dir" >&2
exit 0
