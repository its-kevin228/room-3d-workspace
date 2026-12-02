"""Scoped repair of inverted leaf wedges; preserve other geometry, materials and UVs."""
from pathlib import Path
import hashlib
import json
import uuid
import bpy
import bmesh

ROOT = Path(__file__).resolve().parent
MASTER = ROOT / 'public/assets/interior/room-master.blend'
EVIDENCE = ROOT / '.img2/artifacts/interior/production/foliage-repair-r01'
before_hash = hashlib.sha256(MASTER.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(MASTER))
scene = bpy.context.scene

def surface_coordinates(mesh):
    uv = mesh.uv_layers['UV0']
    return sorted(tuple(mesh.vertices[loop.vertex_index].co) + tuple(uv.data[loop.index].uv)
                  for loop in mesh.loops)

rows = []
for obj in scene.objects:
    if obj.type != 'MESH' or '.leaves' not in obj.name:
        continue
    old_uv = surface_coordinates(obj.data)
    mesh = bmesh.new()
    mesh.from_mesh(obj.data)
    old_volume = mesh.calc_volume(signed=True)
    if old_volume >= 0:
        raise RuntimeError(f'Unexpected already-outward leaf geometry: {obj.name}')
    bmesh.ops.reverse_faces(mesh, faces=list(mesh.faces))
    new_volume = mesh.calc_volume(signed=True)
    if new_volume <= 0:
        raise RuntimeError(f'Leaf repair did not produce outward volume: {obj.name}')
    mesh.to_mesh(obj.data)
    mesh.free()
    obj.data.update()
    if surface_coordinates(obj.data) != old_uv:
        raise RuntimeError(f'Repair changed vertex/UV0 correspondence: {obj.name}')
    previous_group = obj.get('lightmap')
    if obj['component'] == 'plants':
        obj['component'] = 'garden-plants'
        collection = bpy.data.collections.get('garden-plants')
        if collection is None:
            collection = bpy.data.collections.new('garden-plants')
            scene.collection.children.link(collection)
        for parent in list(obj.users_collection):
            parent.objects.unlink(obj)
        collection.objects.link(obj)
    rows.append({'object': obj.name, 'beforeSignedVolume': old_volume,
                 'afterSignedVolume': new_volume, 'vertexUv0CorrespondencePreserved': True,
                 'previousAtlas': previous_group, 'nextAtlas': 'garden'})

summary = json.loads(scene['authoring_summary_json'])
components = {}
for obj in scene.objects:
    if obj.type == 'MESH':
        components.setdefault(obj['component'], []).append(obj.name)
summary['components'] = components
scene['authoring_summary_json'] = scene['interior_metadata'] = json.dumps(summary)
scene['dirty_atlases_json'] = json.dumps(['garden'])
scene['authoring_revision'] = uuid.uuid4().hex
bpy.ops.file.pack_all()
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=str(MASTER), compress=True)
receipt = {'repair': 'Outward leaf winding and dedicated shared foliage atlas', 'objects': rows,
           'beforeSha256': before_hash, 'afterSha256': hashlib.sha256(MASTER.read_bytes()).hexdigest(),
           'retainedGI': 'Architecture, furniture and details retain previous bounces. Vertex positions, material reflectance and all non-leaf surfaces are unchanged; distant foliage bounce is not recomputed.',
           'nextStages': ['bake garden', 'probe', 'export', 'independent consumer and browser review']}
(EVIDENCE / 'repair.json').write_text(json.dumps(receipt, indent=2) + '\n')
print(json.dumps({'repairedLeaves': len(rows), 'allOutward': True, 'uv0Preserved': True}))
