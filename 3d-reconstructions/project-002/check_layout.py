from pathlib import Path
import bpy,bmesh,json,numpy as np
W=Path(__file__).resolve().parent;bpy.ops.wm.open_mainfile(filepath=str(W/'public/assets/interior/room-master.blend'))
scene=bpy.context.scene;seats=[];negative=[];obstacles=[]
for obj in scene.objects:
 if obj.type!='MESH':continue
 bm=bmesh.new();bm.from_mesh(obj.data)
 if all(e.is_manifold for e in bm.edges) and bm.calc_volume(signed=True)<-1e-8:negative.append(obj.name)
 bm.free()
 v=np.array([tuple(obj.matrix_world @ vertex.co) for vertex in obj.data.vertices])
 if obj.get('seat_ranges'):
  for seat in json.loads(obj['seat_ranges']):
   a=v[seat['start']:seat['end']];seats.append((seat['id'],a.min(0),a.max(0)))
 elif obj.get('component') in ['stage','control-desk']:
  obstacles.append((obj.name,v.min(0),v.max(0)))
collisions=[]
for name,lo,hi in seats:
 for other,olo,ohi in obstacles:
  if np.all(np.minimum(hi,ohi)-np.maximum(lo,olo)>1e-5):collisions.append([name,other])
 for other,olo,ohi in seats:
  if name<other and np.all(np.minimum(hi,ohi)-np.maximum(lo,olo)>1e-5):collisions.append([name,other])
 left=[a for a in seats if a[0].startswith('L')];right=[a for a in seats if a[0].startswith('R')]
front=[a for a in seats if int(a[0].split('-')[1])==10];rear=[a for a in seats if int(a[0].split('-')[1])==11]
report={'count':len(seats),'negativeClosedVolumes':negative,'seatObstacleOrSeatIntersections':collisions,'centralAisleMetres':min(a[1][0] for a in right)-max(a[2][0] for a in left),'crossAisleMetres':min(a[1][1] for a in front)-max(a[2][1] for a in rear),'sideAisleMetres':12.5-max(a[2][0] for a in right),'scope':'AABB geometric clearance of modelled seating against stage/ramp/stairs/regie and each other; not an egress or capacity certification.'}
(W/'analysis/layout-check-r04.json').write_text(json.dumps(report,indent=2)+'\n');print(report)
assert len(seats)==480 and not negative and not collisions
