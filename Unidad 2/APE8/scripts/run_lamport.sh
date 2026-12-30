#!/usr/bin/env bash
set -euo pipefail
[[ $# -ge 1 ]] || { echo "Uso: $0 RUN_ID [DURATION]" >&2; exit 2; }
root="$(cd "$(dirname "$0")/.." && pwd)"
exec python3 "$root/scripts/run_scenario.py" lamport "$1" "${2:-30}"
