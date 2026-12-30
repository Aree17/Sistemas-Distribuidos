#!/usr/bin/env bash
set -euo pipefail
[[ $# == 2 ]] || { echo "Uso: $0 ALGORITMO RUN_ID" >&2; exit 2; }
alg=$1; run=$2; root="$(cd "$(dirname "$0")/.." && pwd)"; cfg=${APE08_CONFIG:-$root/config/nodes.json}; dest="$root/logs/$alg/$run"; mkdir -p "$dest"
while read -r node host; do
  target="$dest/$node.jsonl"; [[ ! -e "$target" ]] || { echo "No sobrescribo $target" >&2; exit 1; }
  scp -i "${APE08_SSH_KEY:-$HOME/.ssh/ape08_ed25519}" -o StrictHostKeyChecking=yes "lab@$host:~/ape08/logs/$alg/$run/$node.jsonl" "$target"
done < <(python3 - "$cfg" <<'PY'
import json,sys
c=json.load(open(sys.argv[1])); [print(n,c['nodes'][n]['host']) for n in c['order']]
PY
)
