"""1000 m² concert concept: 40 x 25 m approved, 480 individually recoverable chairs.
Rows are batched only for efficient baking; unpack_seats.py restores named editable chairs.
"""
import bpy, math, json
from mathutils import Vector

def build_scene(context):
 h=context.helpers;scene=bpy.context.scene
 scene.unit_settings.system='METRIC';scene.unit_settings.scale_length=1
 scene.render.threads_mode='FIXED';scene.render.threads=8
 path=lambda n:str((context.assets/n).relative_to(context.workspace))
 white=h.material('Plaster.White',(.72,.72,.69),.86)
 wood=h.material('Parquet.Blond',(.7,.5,.3),.6,maps={'color':path('oak-color.png'),'roughness':path('oak-rough.png'),'normal':path('oak-normal.png')},normal_strength=.22)
 black=h.material('Metal.Graphite',(.018,.022,.028),.38,.6)
 chrome=h.material('Metal.Satin',(.36,.39,.43),.3,.8)
 upholstery=h.material('Fabric.Burgundy',(.19,.016,.035),.82)
 curtain=h.material('Curtain.Charcoal',(.013,.016,.023),.96)
 stage=h.material('Stage.BlackWood',(.035,.041,.05),.72)
 speaker=h.material('Speaker.Grille',(.018,.02,.024),.91)
 drum=h.material('Drum.Wine',(.21,.025,.03),.28,.25)
 skin=h.material('Drum.Skin',(.65,.64,.59),.6)
 cymbal=h.material('Cymbal.Brass',(.45,.28,.075),.32,.8)
 blue=h.material('Light.Indigo',(.15,.09,.5),.4)
 amber=h.material('Light.Amber',(.8,.3,.05),.4)
 for mat,c in [(blue,(.2,.08,1,1)),(amber,(1,.42,.08,1))]:
  ps=next(n for n in mat.node_tree.nodes if n.type=='BSDF_PRINCIPLED');ps.inputs['Emission Color'].default_value=c;ps.inputs['Emission Strength'].default_value=4
 glass=h.material('Glass.Clear',(.95,.98,1),.025)
 ps=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED');ps.inputs['Transmission Weight'].default_value=.98;ps.inputs['IOR'].default_value=1.45
 def box(n,p,s,m,c='stage',b=0):return h.box(n,p,s,m,c,bevel=b,tile=2.4 if m==wood else 1)
 def cylinder(n,p,r,depth,m,c='instruments',rot=(0,0,0),vertices=16):
  bpy.ops.mesh.primitive_cylinder_add(vertices=vertices,radius=r,depth=depth,location=p,rotation=rot)
  o=bpy.context.object;o.name=n;o['component']=c;o['physical_id']=n;o.data.materials.append(m)
  bpy.ops.object.transform_apply(location=False,rotation=False,scale=True);h.project_uv(o,.5)
  return o
 def join(objs,name,component):
  bpy.ops.object.select_all(action='DESELECT')
  for o in objs:o.select_set(True)
  bpy.context.view_layer.objects.active=objs[0];bpy.ops.object.join();o=objs[0];o.name=name;o['component']=component;o['physical_id']=name;return o
 def bar(n,a,b,width,mat,c='truss'):
  mid=(Vector(a)+Vector(b))/2;o=box(n,mid,(width,width,(Vector(b)-Vector(a)).length),mat,c)
  o.rotation_euler=(Vector(b)-Vector(a)).to_track_quat('Z','Y').to_euler();return o
 # Exact approved footprint, continuous white shell; actual apertures for inferred entrances.
 box('Floor.25x40',(0,0,-.12),(25,40,.24),wood,'floor')
 box('Ceiling.White',(0,0,6.62),(25.5,40.5,.24),white,'ceiling')
 box('Wall.Rear',(0,20.12,3.25),(25.5,.24,6.5),white,'room-shell')
 # Right wall opening 2 m wide near rear-of-audience circulation; entrance in front wall.
 for name,y,depth in [('Back',2.75,34.5),('Front',-18.75,2.5)]:box('Wall.Right.'+name,(12.62,y,3.25),(.24,depth,6.5),white,'room-shell')
 box('Wall.Right.Header',(12.62,-16,4.65),(.24,3,3.7),white,'room-shell')
 for x,w in [(-7.1,10.8),(7.1,10.8)]:box('Wall.Entry.Side'+str(x),(x,-20.12,3.25),(w,.24,6.5),white,'room-shell')
 box('Wall.Entry.Header',(0,-20.12,4.65),(3.4,.24,3.7),white,'room-shell')
 # Closed proposed doors are separate objects in real shell openings.
 for x in [-.83,.83]:box('Entry.Door'+str(x),(x,-20.03,1.39),(1.64,.07,2.78),stage,'doors')
 for y in [-16.73,-15.27]:box('Side.Door'+str(y),(12.53,y,1.39),(.07,1.43,2.78),stage,'doors')
 # Glazed left wall echoes the reference; framing physically separate.
 box('Wall.Left.Sill',(-12.62,0,.18),(.24,40.5,.36),white,'room-shell')
 box('Wall.Left.Header',(-12.62,0,6.15),(.24,40.5,.7),white,'room-shell')
 for y in [-19.9,-14.2,-8.5,-2.8,2.9,8.6,14.3,19.9]:box('Window.Mullion'+str(y),(-12.51,y,3.05),(.18,.13,5.5),black,'windows')
 for i,y in enumerate([-17.05,-11.35,-5.65,.05,5.75,11.45,17.1]):box('Window.Pane'+str(i),(-12.55,y,3.05),(.016,5.55,5.35),glass,'windows')
 box('Window.Rail',(-12.50,0,4.45),(.18,40,.10),black,'windows')
 # Broad platform, wing stairs and a visually modelled side ramp (dimensions are concept values).
 box('Stage.Platform',(0,14.5,.425),(14,6,.85),stage,'stage',.025)
 box('Stage.Edge',(0,11.48,.84),(14,.055,.035),chrome,'stage')
 for side in [-1,1]:
  for i in range(5):box(f'Stage.Stairs.{side}.{i}',(side*7.75,11.15+i*.32,(i+1)*.17/2),(1.5,.32,(i+1)*.17),stage,'stage')
 # Ramp stays entirely beside the podium, clear of audience rows.
 # Concept geometry, not presented as a certified accessible construction.
 vertices=[(8.8,12,0),(10.3,12,0),(10.3,19.8,0),(8.8,19.8,0),(8.8,12,.85),(10.3,12,.85)]
 h.mesh('Stage.SideRamp',vertices,[(0,3,2,1),(4,5,2,3),(0,1,5,4),(0,4,3),(1,2,5)],stage,'stage')
 box('Stage.RampLanding',(8.65,12.3,.425),(3.3,.6,.85),stage,'stage')
 # Pleated static rear stage curtain, outward-facing closed folds.
 verts=[];faces=[];count=160
 for i in range(count+1):
  x=-8+i*16/count;y=18.0+.14*math.sin(i*math.tau/8)
  verts.extend([(x,y,.85),(x,y,5.5),(x,y+.06,.85),(x,y+.06,5.5)])
 for i in range(count):
  a=i*4;b=(i+1)*4;faces.extend([(a,b,b+1,a+1),(a+2,a+3,b+3,b+2),(a+1,b+1,b+3,a+3),(a,a+2,b+2,b)])
 faces.extend([(0,1,3,2),(count*4,count*4+2,count*4+3,count*4+1)])
 h.mesh('Backdrop.Pleated',verts,faces,curtain,'backdrop')
 # One reusable chair mesh, seats face +Y; supports and cushions are real volumes.
 parts=[box('Chair.Seat',(0,0,.48),(.50,.46,.08),upholstery,'seating',.025),box('Chair.Back',(0,-.23,.78),(.50,.075,.48),upholstery,'seating',.028)]
 for x in [-.205,.205]:
  for y in [-.18,.18]:parts.append(box('Chair.Leg',(x,y,.23),(.032,.032,.46),black,'seating'))
  parts.append(box('Chair.BackPost',(x,-.23,.64),(.028,.028,.63),black,'seating'))
 parts.append(box('Chair.Brace',(0,.13,.24),(.43,.025,.025),black,'seating'))
 chair=join(parts,'Chair.Prototype','seating');bpy.ops.object.transform_apply(location=True,rotation=True,scale=True)
 coords=[tuple(v.co) for v in chair.data.vertices];poly=[list(f.vertices) for f in chair.data.polygons];mats=list(chair.data.materials);indices=[f.material_index for f in chair.data.polygons]
 bpy.data.objects.remove(chair,do_unlink=True)
 seats=[]
 for block,sign in [('L',-1),('R',1)]:
  for row in range(20):
   y=9-row*1.05 if row<10 else -3.6-(row-10)*1.05
   vv=[];ff=[];mm=[];ranges=[]
   for col in range(12):
    x=sign*(1.8+col*.65);start=len(vv);seatid=f'{block}-{row+1:02d}-{col+1:02d}'
    vv.extend([(a+x,b+y,c) for a,b,c in coords]);ff.extend([[j+start for j in f] for f in poly]);mm.extend(indices)
    ranges.append({'id':seatid,'start':start,'end':len(vv),'x':x,'y':y});seats.append({'id':seatid,'x':x,'y':y,'row':row+1,'block':block})
   o=h.mesh(f'Seats.Batch.{block}.{row+1:02d}',vv,ff,mats[0],'seating',tile=.5)
   o.data.materials.clear()
   for m in mats:o.data.materials.append(m)
   for f,idx in zip(o.data.polygons,mm):f.material_index=idx
   o['seat_ranges']=json.dumps(ranges);o['bake_detail']=True
 # Truss gantry, joined by beam for efficient baking.
 def truss_beam(name,a,b):
  axis=(Vector(b)-Vector(a)).normalized();u=Vector((0,0,1)) if abs(axis.z)<.5 else Vector((1,0,0));v=axis.cross(u)
  objs=[]
  for s in [-1,1]:
   for t in [-1,1]:objs.append(bar(name,Vector(a)+u*s*.16+v*t*.16,Vector(b)+u*s*.16+v*t*.16,.045,chrome))
  n=max(1,int((Vector(b)-Vector(a)).length/.6))
  for j in range(n):
   p=Vector(a).lerp(Vector(b),j/n);q=Vector(a).lerp(Vector(b),(j+1)/n)
   objs.append(bar(name,p-u*.16-v*.16,q+u*.16-v*.16,.025,chrome))
  return join(objs,name,'truss')
 truss_beam('Truss.Left',(-8.5,12,.1),(-8.5,12,5.5));truss_beam('Truss.Right',(8.5,12,.1),(8.5,12,5.5));truss_beam('Truss.Cross',(-8.5,12,5.5),(8.5,12,5.5))
 for i,x in enumerate([-6,-3,0,3,6]):
  cylinder(f'Spot.{i}',(x,12,5.1),.18,.38,black,'lighting',(math.pi/2,0,0))
  cylinder(f'Spot.bulb.{i}',(x,11.8,5.1),.14,.018,amber if i%2 else blue,'lighting',(math.pi/2,0,0))
 # Speakers, floor wedges and stage performance props.
 for side in [-1,1]:
  box(f'Speaker.Sub.{side}',(side*6.3,12.25,1.35),(1,.8,1),speaker,'sound',.035)
  box(f'Speaker.Top.{side}',(side*6.3,12.25,2.35),(.65,.6,1),speaker,'sound',.025)
  for z in [1.22,1.52,2.13,2.53]:cylinder(f'Speaker.Driver.{side}.{z}',(side*6.3,11.84,z),.19,.018,black,'sound',(math.pi/2,0,0),24)
  o=box(f'Monitor.{side}',(side*2.7,12,1.05),(.7,.48,.36),speaker,'sound',.025);o.rotation_euler.x=math.radians(15)
 # Microphone front-center, keyboard left, drum kit behind, amplifiers right.
 cylinder('Mic.Base',(0,12.8,.9),.22,.08,black)
 cylinder('Mic.Stand',(0,12.8,1.62),.018,1.4,chrome)
 bar('Mic.Boom',(0,12.8,2.3),(0,12.35,2.38),.025,black,'instruments')
 cylinder('Mic.Head',(0,12.31,2.38),.045,.18,black,'instruments',(math.pi/2,0,0))
 box('Keyboard.Body',(-3.9,14,1.72),(1.4,.48,.12),black,'instruments',.02)
 keys=[]
 for k in range(24):keys.append(box('Key',(-4.55+k*.055,13.88,1.79),(.052,.25,.018),skin,'instruments'))
 join(keys,'Keyboard.Keys','instruments')
 for side in [-1,1]:bar('Keyboard.Stand',(-3.9+side*.5,14,.87),(-3.9-side*.5,14,1.65),.045,chrome,'instruments')
 cylinder('Drums.Bass',(0,15.8,1.25),.40,.58,drum,'instruments',(math.pi/2,0,0),32)
 cylinder('Drums.Head',(0,15.495,1.25),.38,.02,skin,'instruments',(math.pi/2,0,0),32)
 for x,y,z,r in [(-.4,15.7,1.9,.21),(.25,15.7,1.95,.22),(.75,16,1.35,.28),(-.7,15.2,1.35,.23)]:
  cylinder('Drums.Tom',(x,y,z),r,.28,drum);cylinder('Drums.TomSkin',(x,y,z+.15),r*.95,.02,skin)
  support=[cylinder('Drums.Support',(x,y,(.85+z-.14)/2),.017,z-.14-.85,chrome)]
  for angle in [0,math.tau/3,2*math.tau/3]:support.append(bar('Drums.Tripod',(x,y,1.02),(x+.23*math.cos(angle),y+.23*math.sin(angle),.87),.025,chrome,'instruments'))
  join(support,'Drums.TripodStand','instruments')
 for x,y,z in [(-1.1,15.8,2.25),(1.2,15.5,2.3),(.4,16.5,2.45)]:
  cylinder('Cymbal.Stand',(x,y,(.85+z)/2),.015,z-.85,chrome);cylinder('Cymbal.Disc',(x,y,z),.32,.012,cymbal,vertices=32)
 cylinder('Drummer.Seat',(0,16.8,1.35),.22,.08,black)
 cylinder('Drummer.StoolBase',(0,16.8,1.08),.035,.46,chrome)
 cylinder('Drummer.StoolFoot',(0,16.8,.88),.24,.06,black)
 box('Amplifier',(3.8,15,.85+.45),(.8,.6,.9),speaker,'sound',.025)
 # Rear mixing desk sits clear of main passage.
 box('Control.Desk',(-4,-17,1.05),(2.5,1.2,.12),stage,'control-desk')
 for x in [-5,-3]:box('Control.Leg',(x,-17,.5),(.08,1,.95),black,'control-desk')
 box('Control.Console',(-4,-17,1.18),(1.8,.8,.18),black,'control-desk')
 for x in [-4.65,-3.35]:box('Control.Screen',(x,-16.8,1.5),(.5,.08,.35),blue,'control-desk')
 # Daylight keeps the reference identity; stage has warm/cool washes without fake beam cones.
 world=bpy.data.worlds.new('Daylight.World');world.use_nodes=True;world.node_tree.nodes['Background'].inputs['Color'].default_value=(.68,.76,.86,1);world.node_tree.nodes['Background'].inputs['Strength'].default_value=.38;scene.world=world
 for name,pos,target,power,color,size in [('Window',(-12,0,4),(0,0,1),3800,(.87,.94,1),24),('Audience',(0,-5,6.25),(0,-5,0),1600,(1,.89,.75),16),('Rear',(0,-17,6.2),(0,2,1),900,(1,.93,.85),12),('StageKey',(0,10,5.7),(0,15,1.1),1700,(1,.78,.5),8),('StageBlue',(-5,16,4.9),(-2,17,1.4),400,(.3,.2,1),3),('StageRose',(5,16,4.9),(2,17,1.4),300,(1,.16,.3),3)]:
  o=h.light('Light.'+name,'AREA',pos,target,power,color);o.data.shape='DISK';o.data.size=size;o.visible_camera=False;o.visible_glossy=False;o.visible_transmission=False
 sun=h.light('Sun','SUN',(-20,-10,25),(0,0,0),.3,(1,.94,.85));sun.data.angle=.15
 pose=context.spec['authoring']['cameraEstimate'];data=bpy.data.cameras.new('Camera.Ensemble');camera=bpy.data.objects.new('Camera.Ensemble',data);scene.collection.objects.link(camera)
 camera.location=pose['position'];camera.rotation_euler=(Vector(pose['target'])-camera.location).to_track_quat('-Z','Y').to_euler();data.lens=pose['lensMm'];data.sensor_width=36;data.sensor_fit='HORIZONTAL';scene.camera=camera
 components={}
 for obj in list(scene.objects):
  if obj.type=='MESH':
   comp=obj['component'];components.setdefault(comp,[]).append(obj.name)
   collection=bpy.data.collections.get(comp)
   if collection is None:collection=bpy.data.collections.new(comp);scene.collection.children.link(collection)
   for parent in list(obj.users_collection):parent.objects.unlink(obj)
   collection.objects.link(obj)
 (context.workspace/'analysis/seating-plan.json').write_text(json.dumps({'count':len(seats),'positions':seats,'centralAisle':3.10,'sideAislesApprox':3.3,'crossAisleClear':2.6525,'basis':'Concept spacing, not occupancy certification'},indent=2)+'\n')
 summary={'schemaVersion':1,'roomBounds':{'min':[-12.5,-20,0],'max':[12.5,20,6.5]},'camera':pose,'views':context.spec['authoring']['inspectionViews'],'components':components,'assumptions':context.spec['assumptions']}
 scene['interior_metadata']=json.dumps(summary);return summary
