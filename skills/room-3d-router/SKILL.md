---
name: room-3d-router
description: Reconstruct an editable 3D room from supplied interior photos or videos, selecting img2-interior for photos, validated AHa-3D static for video, or a lightweight video fallback. Use automatically for room-to-3D requests, including mixed references and reconstruction revisions; not for unrelated image editing.
---

# Room reconstruction router

The current image-capable Codex agent performs visual reasoning and scene-specific coding. Do not install another conversational model or make external AI calls. This skill does not change the model selected in the Codex UI. A script prepares inputs; it does not perform visual analysis or silently turn an intake into a finished room.

Installation root: the repository containing this skill at `skills/room-3d-router/` (`ROOT` below). Resolve this skill's symlink before locating `scripts/room_router.py`. Use `ROOT/.venv-images/bin/python` for intake; author with `ROOT/.venv-blender/bin/python`. Keep these environments separate.
Before native authoring, source `ROOT/scripts/env.sh` to keep Blender's user configuration/cache inside this workspace too.

## Automatic intake

When supplied room references and a reconstruction request, source `ROOT/scripts/env.sh`, then execute:

```bash
"$IMAGE_PYTHON" "$ROOM_3D_ROOT/skills/room-3d-router/scripts/room_router.py" prepare /absolute/reference.jpg /absolute/optional-video.mp4
```

Use `route` for read-only selection and `doctor` for current capability checks. Inputs are identified by decoded content, MIME, extension and SHA-256. Corrupt/unsupported media get an explanation and conversion suggestion. Do not treat extension or executable presence as readiness. If GPU checks fail within a sandbox, recheck through the host's permitted execution mechanism before diagnosing drivers; do not alter drivers automatically.

`prepare` allocates `3d-reconstructions/project-NNN/{input,analysis,blender,exports/runtime,renders,viewer}`, preserving every original in an immutable shared content cache. It creates previews and up to 12 distributed video frames for the light route. Check `analysis/intake.json`; then actually open the selected images. TIFF previews use page 1; inspect other pages when relevant. Previews correct EXIF orientation. Convert a separate TIFF working copy to PNG for img2's supported intake.

## Routing

| Input | Main workflow |
| --- | --- |
| Photos only | Read installed `~/.codex/skills/img2-interior/SKILL.md` and its mandatory runbook, reference-analysis and intake-camera guides. Use img2's full authoring/review/export workflow. |
| Video or video + photos, current AHa prerequisites and smoke evidence valid | Read [AHa static](references/aha-static.md), then the repository's current README, AGENTS, task routing and static skills. Never install human/robotics modules. |
| Video or mixed inputs, AHa unavailable | Read [lightweight video](references/video-light.md), announce approximate reconstruction and execute it through delivery. |
| Unsupported inputs | Preserve them; explain conversion, and process supported inputs when useful. Explicitly list unused inputs. |

For multiple photos, determine visually whether they depict the same room, select a main image and record complementary evidence. Separate different rooms into separate projects. Do not assert multi-view photogrammetry. For mixed inputs keep all photos and videos, identify continuous shots and incompatible references, and document what was not used.

## Cache and resource policy

The shared `.cache/room-3d` stores originals by SHA-256, orientation-corrected previews and parameter-keyed video frames. Read existing `analysis_cache` observations before analyzing the same image again; save reusable observations there with source hash, selected frame hashes, analyst/model, coordinate system, scale assumptions and revision. Changed task decisions require a new analysis revision, not blind cache reuse.

Reuse geometry and assets via `.cache/room-3d/geometry/` and `assets/`, keyed by builder/spec/material/asset hashes and Blender version. Run `room_router.py cache-artifact /absolute/asset.glb --namespace geometry --dependencies /absolute/dependencies.json` to store bytes once and create a dependency manifest. Include every texture/sidecar, builder/spec hash, version and rights source in the dependencies. Reuse only when all dependencies match. Link shared assets instead of making repeated copies. Pack textures into final Blender/portable exports. Do not delete old user evidence. Input links depend on the local cache: materialize them for a standalone external handoff.

Start small: bounded frames, reduced previews, one draft source view plus meaningful side/reverse views; increase detail only to resolve observed uncertainty. The frame selector is a simple visual redundancy heuristic, not camera-motion recovery or shot segmentation. Inspect its selections; add specific timestamps when coverage is missing. No repeated full-video uploads, duplicate analysis, unnecessary agents, repeated web searches, speculative model downloads or paid APIs. Tokens and local RAM/GPU/disk are separate budgets.

## Authoring and completion

Agent-authored observations must precede the room-specific builder. Record visible shell, real openings, furniture, materials, lighting, camera and occlusion evidence. Use labelled estimated dimensions unless a measurement was supplied. Native Blender uses Z-up; glTF uses Y-up. Author distinct 3D objects for shell/openings/furniture, not image cards or an unmodified bundled sample.

For img2 preserve its internal workspace/contracts; standard deliverables may be copied or linked from them after validation: `blender/scene.blend`, `exports/scene.glb` (portable), `exports/runtime/` (runtime GLB + every sidecar), `renders/`, `viewer/`, scene-specific generation sources and `README.md`. A sample under `validation/` is installation evidence only, never a reconstruction of user inputs.

Follow [delivery checks](references/delivery.md). Reopen native and portable files in separate processes, inspect renders, validate GLB and test the actual viewer in a browser. Complete official img2 review gates for an img2 reconstruction. If dependencies or evidence are missing, give the exact blocker and preserve partial work; do not claim success from file existence.

## Authorization

Local reference processing and ordinary reconstruction steps are authorized by the task. No public uploads, deployment, paid APIs, sudo, unrelated configuration changes, model checkpoints or heavy installs without specific approval. On this host the user authorized isolated bpy 4.3.0 installation; this does not authorize AHa GPU dependencies or weights. Keep AHa deferred on the 8 GiB GPU under the default 24 GB policy. Read current capability results rather than treating this historical hardware note as a live probe.
