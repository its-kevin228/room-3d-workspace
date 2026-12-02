# Source this before native authoring; keep Blender's user caches in this workspace.
ROOM_3D_ROOT="$(cd -- "$(dirname -- "${BASH_SOURCE[0]}")/.." && pwd -P)"
export BLENDER_PYTHON="$ROOM_3D_ROOT/.venv-blender/bin/python"
export IMG2_BLENDER_PYTHON="$BLENDER_PYTHON"
export IMAGE_PYTHON="$ROOM_3D_ROOT/.venv-images/bin/python"
export BLENDER_USER_CONFIG="$ROOM_3D_ROOT/.cache/blender/config"
export BLENDER_USER_SCRIPTS="$ROOM_3D_ROOT/.cache/blender/scripts"
export BLENDER_USER_EXTENSIONS="$ROOM_3D_ROOT/.cache/blender/extensions"
mkdir -p "$BLENDER_USER_CONFIG" "$BLENDER_USER_SCRIPTS" "$BLENDER_USER_EXTENSIONS"
