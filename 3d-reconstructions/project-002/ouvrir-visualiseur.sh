#!/usr/bin/env bash
set -euo pipefail
CONCERT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
printf '%s\n' 'Salle de concert : http://127.0.0.1:5180/ — ouvrir dans Chrome indépendant. Ctrl+C pour arrêter.'
exec python3 -m http.server 5180 --bind 127.0.0.1 --directory "$CONCERT_DIR/viewer"
