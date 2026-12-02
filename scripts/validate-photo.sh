#!/usr/bin/env bash
set -euo pipefail
root="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
source "$root/scripts/env.sh"
photo_skill="$HOME/.codex/skills/img2-interior"
photo_workspace="$root/validation/photo-smoke"
photo_python="$root/.venv-blender/bin/python"
run_label="${1:?Provide a fresh run label, e.g. install-r01}"
export OMP_NUM_THREADS=4
python3 "$photo_skill/tools/interior_project.py" preflight --workspace "$photo_workspace" --blender-python "$photo_python" > "$root/reports/photo-preflight.json"
for stage in draft bake probe export; do
  "$photo_python" "$photo_skill/tools/author_scene.py" "$stage" --workspace "$photo_workspace" --run-id "$run_label" --width 320 --samples 4 --resolution 512 > "$root/reports/photo-$run_label-$stage.log" 2>&1
done
"$photo_python" "$photo_skill/tools/author_scene.py" render --workspace "$photo_workspace" --run-id "$run_label" --view reverse --width 320 --samples 4 > "$root/reports/photo-$run_label-reverse.log" 2>&1
for asset in master portable; do
  "$photo_python" "$photo_skill/tools/inspect_scene.py" "$asset" --workspace "$photo_workspace" --run-id "$run_label-check" --width 320 --samples 4 > "$root/reports/photo-$run_label-$asset.log" 2>&1
done
for asset in runtime portable; do
  node "$photo_skill/tools/validate_scene.mjs" --workspace "$photo_workspace" --asset "public/assets/interior/room-$asset.glb" --run-id "$run_label-check" > "$root/reports/glb-$asset.json"
done
npm run build --prefix "$photo_workspace" > "$root/reports/viewer-build.log" 2>&1
