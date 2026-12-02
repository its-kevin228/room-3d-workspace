"""Split baked chair rows into 480 editable objects without changing transport or UVs."""
from pathlib import Path
import json,hashlib
import bpy
import numpy as np
W=Path(__file__).resolve().parent;A=W/'public/assets/interior';E=W/'.img2/artifacts/interior/production/unpack-r01';E.mkdir(parents=True,exist_ok=True)
master=A/'room-master.blend';before=hashlib.sha256(master.read_bytes()).hexdigest()
bpy.ops.wm.open_mainfile(filepath=str(master));scene=bpy.context.scene
batches=[o for o in scene.objects if o.type=='MESH' and o.get('seat_ranges')]
if len(batches)!=40:raise RuntimeError(f'Expected 40 baked rows, got {len(batches)}')
replacement={};checks=[]
for batch in batches:
 mesh=batch.data;coords=np.array([tuple(v.co) for v in mesh.vertices]);handled=0;replacement[batch.name]=[]
 if len(mesh.uv_layers)!=2:raise RuntimeError('Rows must be baked before splitting')
 for seat in json.loads(batch['seat_ranges']):
  start,end=seat['start'],seat['end'];origin=np.array([seat['x'],seat['y'],0.])
  faces=[p for p in mesh.polygons if start <= p.vertices[0] < end]
  if any(any(v<start or v>=end for v in p.vertices) for p in faces):raise RuntimeError('Face crosses chair boundary')
  handled+=len(faces);name='Chair.'+seat['id'];data=bpy.data.meshes.new(name+'.geometry')
  data.from_pydata((coords[start:end]-origin).tolist(),[],[[v-start for v in p.vertices] for p in faces]);data.update()
  for material in mesh.materials:data.materials.append(material)
  for p,q in zip(faces,data.polygons):q.material_index=p.material_index;q.use_smooth=p.use_smooth
  for source_uv in mesh.uv_layers:
   uv=data.uv_layers.new(name=source_uv.name)
   for p,q in zip(faces,data.polygons):
    for source_loop,target_loop in zip(p.loop_indices,q.loop_indices):uv.data[target_loop].uv=source_uv.data[source_loop].uv
  data.uv_layers.active_index=0;data.uv_layers[0].active_render=True
  obj=bpy.data.objects.new(name,data);batch.users_collection[0].objects.link(obj);obj.location=origin
  for key in batch.keys():
   if key!='seat_ranges':obj[key]=batch[key]
  obj['physical_id']=name;obj['seat_id']=seat['id'];obj['row']=int(seat['id'].split('-')[1]);obj['block']=seat['id'][0]
  restored=np.array([tuple(v.co) for v in data.vertices])+origin
  error=float(np.max(np.abs(restored-coords[start:end])))
  if error>5e-6:raise RuntimeError('World geometry changed')
  for p,q in zip(faces,data.polygons):
   for src,dst in zip(p.loop_indices,q.loop_indices):
    for source_uv in mesh.uv_layers:
     if tuple(source_uv.data[src].uv)!=tuple(data.uv_layers[source_uv.name].data[dst].uv):raise RuntimeError('UV changed')
  checks.append({'chair':name,'worldPositionMaxErrorMetres':error,'uv0AndUv1Exact':True,'polygons':len(faces)})
  replacement[batch.name].append(name)
 if handled!=len(mesh.polygons):raise RuntimeError('Row geometry was not fully preserved')
 bpy.data.objects.remove(batch,do_unlink=True)
receipt=json.loads(scene['bake_receipt_json'])
for group in receipt:group['objects']=[out for name in group['objects'] for out in replacement.get(name,[name])]
scene['bake_receipt_json']=json.dumps(receipt)
summary=json.loads(scene['authoring_summary_json']);summary['components']={}
for obj in scene.objects:
 if obj.type=='MESH':summary['components'].setdefault(obj['component'],[]).append(obj.name)
scene['authoring_summary_json']=scene['interior_metadata']=json.dumps(summary)
bpy.ops.file.pack_all();bpy.context.preferences.filepaths.save_version=0;bpy.ops.wm.save_as_mainfile(filepath=str(master),compress=True)
report={'beforeSha256':before,'afterSha256':hashlib.sha256(master.read_bytes()).hexdigest(),'chairs':len(checks),'rowsUnpacked':len(batches),'checks':checks,'transport':'Only object partition and local origins changed; same world surfaces, material bindings, UV0 and UV1. Atlas receipt identities expanded to individual chairs. Authoring lighting revision unchanged.'}
(E/'unpack.json').write_text(json.dumps(report,indent=2)+'\n');print(json.dumps({'chairs':len(checks),'maxWorldErrorMetres':max(x['worldPositionMaxErrorMetres'] for x in checks)}))
