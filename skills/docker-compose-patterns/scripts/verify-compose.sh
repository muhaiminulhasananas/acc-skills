#!/usr/bin/env bash
# Verify a Compose project quietly. Run from the project root.
# Usage: bash "<skill-dir>/scripts/verify-compose.sh" [--help]
# <skill-dir> is the directory that contains this skill's SKILL.md.
# Validates compose.yaml with `docker compose config --quiet`, which
# parses and checks the configuration without printing the resolved
# config (plain `docker compose config` would expose interpolated and
# env_file secrets in tool output and logs).
set -euo pipefail

usage() {
    echo "Usage: bash \"<skill-dir>/scripts/verify-compose.sh\" [--help]"
    echo "Run from the project root; <skill-dir> is the directory that contains this skill's SKILL.md."
    echo "Validates compose.yaml with docker compose config --quiet (no rendered configuration)."
}

if [[ "${1:-}" == "--help" && $# == 1 ]]; then
    usage
    exit 0
fi

if (( $# != 0 )); then
    usage >&2
    exit 2
fi

if ! command -v docker >/dev/null 2>&1; then
    echo "verify-compose.sh: docker is not installed or not on PATH." >&2
    exit 2
fi

if [[ ! -f compose.yaml && ! -f compose.yml ]]; then
    echo "verify-compose.sh: no compose.yaml found in the current directory." >&2
    exit 2
fi

docker compose config --quiet
