#!/usr/bin/env bash
set -euo pipefail
KITCHEN_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
printf '%s\n' 'Cuisine 3D : http://127.0.0.1:5179 — Ctrl+C pour arrêter.'
exec python3 -m http.server 5179 --bind 127.0.0.1 --directory "$KITCHEN_DIR/viewer"
