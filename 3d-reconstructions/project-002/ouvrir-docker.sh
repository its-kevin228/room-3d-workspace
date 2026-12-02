#!/usr/bin/env bash
set -euo pipefail
CONCERT_DIR="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")" && pwd -P)"
cd "$CONCERT_DIR"
docker compose up -d --build --wait
CONCERT_URL="http://127.0.0.1:${CONCERT_PORT:-5180}/"
printf '\nSalle de concert prête : %s\n' "$CONCERT_URL"
if command -v google-chrome >/dev/null 2>&1; then
  # Avoid the editor's inherited Snap GTK settings in external Chrome.
  env -u GTK_PATH -u GIO_MODULE_DIR -u GSETTINGS_SCHEMA_DIR \
    XDG_DATA_DIRS=/usr/local/share:/usr/share:/var/lib/snapd/desktop \
    google-chrome --new-window "$CONCERT_URL" >/dev/null 2>&1 &
elif command -v xdg-open >/dev/null 2>&1; then
  xdg-open "$CONCERT_URL" >/dev/null 2>&1 &
fi
