#!/usr/bin/env bash
set -euo pipefail
ROOT="$(cd "$(dirname "$0")/.." && pwd)"; CFG="${APE08_CONFIG:-$ROOT/config/nodes.json}"; KEY="${APE08_SSH_KEY:-$HOME/.ssh/ape08_ed25519}"
command -v python3 >/dev/null; command -v ssh >/dev/null; command -v scp >/dev/null
python3 - "$CFG" <<'PY'
import json,sys
c=json.load(open(sys.argv[1]));
for n in c['order']:
 h=c['nodes'][n]['host']; print(n,h)
PY
while read -r node host; do
  [[ -n "$node" ]] || continue
  if ! ssh-keygen -F "$host" >/dev/null 2>&1; then
    echo "AVISO: no hay fingerprint conocido para $host ($node). Verifícalo y regístralo por un canal confiable antes de repetir; StrictHostKeyChecking permanece activo." >&2
  fi
  ssh -n -i "$KEY" -o BatchMode=yes -o StrictHostKeyChecking=yes "lab@$host" 'python3 --version && mkdir -p ~/ape08'
  scp -i "$KEY" -o StrictHostKeyChecking=yes -r "$ROOT/ape08" "$ROOT/config" "$ROOT/README.md" "lab@$host:~/ape08/"
done < <(python3 - "$CFG" <<'PY'
import json,sys
c=json.load(open(sys.argv[1])); [print(n,c['nodes'][n]['host']) for n in c['order']]
PY
)
