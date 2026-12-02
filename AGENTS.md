# Room reconstruction workspace

For room-to-3D requests with photo/video references, automatically read and use
`skills/room-3d-router/SKILL.md`. The current Codex agent performs image analysis
and scene-specific construction; the router script only handles intake/checks/cache.

Preserve all originals. Photo route: installed img2-interior. Video/mixed route:
validated AHa-3D static only when prerequisites pass; otherwise approximate video
frames to authored Blender geometry. No human/robotics models, private uploads,
paid services, sudo or heavy downloads without explicit approval.

Keep photo bpy and image tools in separate existing venvs. Never alter upstream
checkouts merely to make validation pass. Test actual renders/exports/viewer and
label installation fixtures separately from reconstructions of user references.
