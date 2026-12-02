# AHa-3D static activation

Checkout: `${ROOM_3D_ROOT}/tools/aha-3d`. Keep it intact; its project skills depend on relative links. Do not copy individual AHa skills into a global directory. The master router registers the route and loads these project skills on demand:

- `.agents/skills/indoor-scene-workflow/SKILL.md`
- `.agents/skills/pi3x-scene-reference/SKILL.md`
- `.agents/skills/blender-roomkit/SKILL.md`
- `.agents/skills/blender-browser-demo/SKILL.md`

Read current `README.md`, `AGENTS.md`, `MACHINE.md`, `docs/INDEX.md`, `docs/SETUP.md`, `docs/INSTALLATION.md`, `docs/PI3X_GEOMETRY_REFERENCE.md` and the current operation's skill. Read coordination/claim and acceptance instructions before writing or running scene jobs in this checkout. Never broaden room-only scope to human or robotics reconstruction.

The recorded plan is `ROOT/reports/aha-static-plan.txt`. The upstream target is 24 GB VRAM; prior validation used 96 GB. This host was observed with 8188 MiB. That is below target, not proof that every reduced experiment is impossible. Default to video-light. A separately authorized reduced experiment must be reported as experimental and cannot be relabelled validated static automatically.

## Future activation on compatible hardware, after approval

First refresh GPU, driver/CUDA, Python, free RAM/disk and the current docs. Budget tens of GB for isolated CUDA/Torch environments, weights and caches. The upstream Pi3X guide records approximately 5.44 GB for its checkpoint alone. SAM3 size/access and current package totals must be checked before requesting download authorization. Blender 5.2-compatible libraries are separate from photo bpy 4.3.0; never substitute it silently.

```bash
cd ${ROOM_3D_ROOT}/tools/aha-3d
bash tools/setup.sh --level static --plan
# Only after explicit approval for the GPU installation:
bash tools/setup.sh --level static --python ${ROOM_3D_ROOT}/.venv-blender/bin/python
```

This creates its own environments; do not install into the photo venv. Then follow `docs/install/pi3x.md` for the pinned, authorized Pi3X checkpoint and `docs/PI3X_GEOMETRY_REFERENCE.md` for SAM3 access and `prepare_runtime.py`. Use compatible Blender as documented in `docs/install/blender.md`. Do not execute human/robotics installers. Run real imports, CUDA allocation, short Pi3X inference and full static reference creation (including SAM3/Open3D), followed by a reviewed Blender scene/render. A static plan or config file is not successful inference.

For automatic readiness create `ROOT/config/aha-static.json` with absolute paths:

```json
{
  "pi3x_python": "/absolute/pi3x/venv/bin/python",
  "sam3_python": "/absolute/sam3/venv/bin/python",
  "mesh_python": "/absolute/open3d/venv/bin/python",
  "blender": "/absolute/blender-5.2/blender",
  "pi3x_source": "/absolute/Pi3",
  "pi3x_checkpoint": "/absolute/model.safetensors",
  "sam3_checkpoint": "/absolute/sam3.pt"
}
```

Run router `doctor` on the compatible host. It returns a `runtime_identity` only once prerequisites exist. After an actual successful smoke and visual review, add `smoke_receipt` containing that identity, `checked_at` (UTC epoch), and `report`/`render` each with absolute `path` and `sha256` of observed evidence. Never synthesize evidence to enable routing. Readiness rechecks CUDA/imports/version, hardware, artifact hashes and the 24-hour receipt; configuration alone cannot turn AHa on. New runtime dependencies require a new smoke.

For a video job, select a continuous shot (default 32 frames with endpoints) and use the documented `tools.layout_inspection.build_reference` entry point. Supplementary photos remain visual references unless the actual upstream interface supports them. Keep AHa internal scene/run paths and mirror accepted final artifacts into the standard project folder. Complete the scene acceptance and interactive browser-demo checks before claiming delivery.
