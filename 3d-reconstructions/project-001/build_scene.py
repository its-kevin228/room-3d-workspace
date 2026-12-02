"""Image-specific editable kitchen. All dimensions are authored estimates in metres."""
import json
import math
import random
import bpy
from mathutils import Vector


def build_scene(context):
    h=context.helpers
    bpy.ops.wm.read_factory_settings(use_empty=True)
    scene=bpy.context.scene
    scene.unit_settings.system='METRIC'
    scene.unit_settings.scale_length=1
    scene.render.threads_mode='FIXED'
    scene.render.threads=8
    rng=random.Random(219)
    maps=lambda n: str((context.assets/n).relative_to(context.workspace))
    white=h.material('Lacquer.WarmWhite',(.68,.69,.68),.31)
    grey=h.material('Lacquer.SoftGrey',(.21,.23,.24),.34)
    carcass=h.material('Cabinet.Interior',(.48,.46,.41),.65)
    plaster=h.material('Plaster.WarmWhite',(.72,.72,.69),.88)
    backsplash=h.material('Backsplash.WarmStone',(.30,.265,.22),.58)
    black=h.material('Metal.MatteBlack',(.012,.016,.018),.27,.65)
    hoodmat=h.material('Metal.Charcoal',(.035,.043,.046),.33,.75)
    steel=h.material('Metal.BrushedSteel',(.35,.37,.38),.27,.85)
    darkglass=h.material('Glass.OvenDark',(.012,.02,.023),.12,.3)
    marble=h.material('Stone.Calacatta',(.8,.8,.8),.28,maps={'color':maps('marble-color.png'),'roughness':maps('marble-rough.png')})
    floor=h.material('Stone.GreyTile',(.45,.43,.4),.75,maps={'color':maps('floor-color.png'),'roughness':maps('floor-rough.png')})
    grout=h.material('Stone.Grout',(.19,.185,.17),.95)
    wood=h.material('Wood.DarkWalnut',(.18,.07,.025),.42,maps={'color':maps('wood-color.png')})
    leather=h.material('Leather.Cognac',(.12,.032,.012),.42)
    ceramic=h.material('Ceramic.Ivory',(.8,.77,.69),.23)
    teal=h.material('Ceramic.Sage',(.25,.48,.42),.25)
    leafmats=[h.material('Leaf.Green'+str(i),c,.73) for i,c in enumerate([(.07,.16,.035),(.14,.24,.06),(.22,.30,.12)])]
    branchmat=h.material('Wood.Branch',(.09,.075,.04),.88)
    brass=h.material('Metal.Brass',(.55,.34,.11),.28,.75)
    glass=h.material('Glass.Clear',(.9,.97,.97),.025)
    ps=next(n for n in glass.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    ps.inputs['Transmission Weight'].default_value=.98
    ps.inputs['IOR'].default_value=1.45
    glass.diffuse_color=(.8,.9,.9,.12)
    glow=h.material('Light.Warm',(.9,.63,.26),.35)
    ps=next(n for n in glow.node_tree.nodes if n.type=='BSDF_PRINCIPLED')
    ps.inputs['Emission Color'].default_value=(1,.66,.3,1)
    ps.inputs['Emission Strength'].default_value=3

    def box(name,loc,size,mat,component,bevel=0,rot=0,tile=1):
        o=h.box(name,loc,size,mat,component,bevel,tile=tile)
        o.rotation_euler.z=rot
        return o

    def tube(name,points,radius,mat,component):
        return h.tube(name,points,radius,mat,component)

    def sphere(name,loc,scale,mat,component,sub=2):
        bpy.ops.mesh.primitive_ico_sphere_add(subdivisions=sub,radius=1,location=loc)
        o=bpy.context.object
        o.name=name; o.scale=scale
        bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
        o['component']=component;o['physical_id']=name
        o.data.materials.append(mat);h.project_uv(o,.35)
        for p in o.data.polygons:p.use_smooth=True
        return o

    def cabinet(name,x,y,width,depth,z,height,rot=0,mat=white,count=1,upper=False):
        def at(a,b,c):return(x+a*math.cos(rot)-b*math.sin(rot),y+a*math.sin(rot)+b*math.cos(rot),c)
        comp='upper-cabinets' if upper else 'base-cabinets'
        box(name+'.carcass',at(0,0,z+height/2),(width-.008,depth-.025,height),carcass,comp,rot=rot)
        for i in range(count):
            a=-width/2+(i+.5)*width/count
            box(name+f'.door-{i+1}',at(a,-depth/2,z+height/2),(width/count-.006,.022,height-.008),mat,comp,.002,rot)
            hz=z+.035 if upper else z+height-.035
            box(name+f'.handle-{i+1}',at(a,-depth/2-.023,hz),(min(.28,width/count-.08),.026,.012),black,comp,.002,rot)
        if not upper:
            box(name+'.toe',at(0,.035,.055),(width-.012,depth-.09,.11),grey,comp,rot=rot)

    def ring_top(name,outer,inner,z,thickness,mat,comp,tile=1):
        x0,x1,y0,y1=outer; a,b,c,d=inner
        coords=[(x0,y0),(x1,y0),(x1,y1),(x0,y1),(a,c),(b,c),(b,d),(a,d)]
        verts=[(x,y,zz) for zz in [z-thickness,z] for x,y in coords]
        faces=[]
        for i in range(4):
            j=(i+1)%4
            faces.extend([(8+i,8+j,12+j,12+i),(i,4+i,4+j,j),(i,j,8+j,8+i),(4+i,12+i,12+j,4+j)])
        return h.mesh(name,verts,faces,mat,comp,tile=tile)

    def sink(name,cx,cy,w,d,z):
        box(name+'.bottom',(cx,cy,z-.16),(w-.025,d-.025,.018),steel,'sinks',.006)
        for sign in [-1,1]:
            box(name+'.side-x'+str(sign),(cx+sign*(w/2-.009),cy,z-.08),(.018,d,.16),steel,'sinks',.003)
            box(name+'.side-y'+str(sign),(cx,cy+sign*(d/2-.009),z-.08),(w,.018,.16),steel,'sinks',.003)
        for sign in [-1,1]:
            box(name+'.lip-x'+str(sign),(cx+sign*(w/2+.006),cy,z+.004),(.018,d+.04,.008),black,'sinks')
            box(name+'.lip-y'+str(sign),(cx,cy+sign*(d/2+.006),z+.004),(w+.04,.018,.008),black,'sinks')
        sphere(name+'.drain',(cx,cy,z-.148),(.022,.022,.004),darkglass,'sinks',1)

    def faucet(name,x,y,z,rot=0):
        # An actual continuous gooseneck tube, rather than a flat silhouette.
        points=[(0,0,0),(0,0,.25)]
        for i in range(17):
            a=math.pi-i*math.pi/16
            points.append((.14+.14*math.cos(a),0,.25+.14*math.sin(a)))
        points.append((.28,0,.18))
        coords=[(x+px*math.cos(rot)-py*math.sin(rot),y+px*math.sin(rot)+py*math.cos(rot),z+pz) for px,py,pz in points]
        tube(name+'.spout',coords,.013,black,'faucets')
        box(name+'.base',(x,y,z+.018),(.05,.05,.036),black,'faucets',.006)
        tube(name+'.lever',[(x+.04,y,z+.03),(x+.04,y,z+.12)],.008,black,'faucets')

    # Structural shell: true apertures, not pictures of windows on walls.
    box('Room.Foundation',(0,-.7,-.075),(4.95,7.15,.15),grout,'room-shell')
    for row in range(9):
        y=-4.2+row*.8
        for col in range(6):
            x=-2.4+col*.8
            if y<2.8:
                length=min(.8,2.8-y)
                box(f'Floor.Tile-{row:02}-{col:02}',(x+.4,y+length/2,.005),(.797,length-.003,.014),floor,'floor',tile=1.2)
    box('Room.Ceiling',(0,-.7,2.77),(4.95,7.15,.1),plaster,'ceiling')
    box('Room.RightWall',(2.46,-.7,1.36),(.12,7.15,2.72),plaster,'room-shell')
    box('Room.RearSill',(0,2.86,.46),(4.95,.12,.92),plaster,'room-shell')
    box('Room.RearHeader',(0,2.86,2.68),(4.95,.12,.08),plaster,'room-shell')
    box('Room.RearLeftPier',(-2.17,2.86,1.78),(.46,.12,1.72),plaster,'room-shell')
    box('Room.RearRightPier',(1.52,2.86,1.78),(1.9,.12,1.72),plaster,'room-shell')
    box('Room.LeftSill',(-2.46,-.7,.46),(.12,7.15,.92),plaster,'room-shell')
    box('Room.LeftHeader',(-2.46,-.7,2.68),(.12,7.15,.08),plaster,'room-shell')
    box('Room.LeftRearPier',(-2.46,2.15,1.79),(.12,1.3,1.74),plaster,'room-shell')
    # Inferred unseen entry wall with open doorway.
    for x,w in [(-1.65,1.5),(1.65,1.5)]:box('Room.EntryPier'+str(x),(x,-4.26,1.36),(w,.12,2.72),plaster,'room-shell')
    box('Room.EntryLintel',(0,-4.26,2.54),(1.8,.12,.36),plaster,'room-shell')
    # Glazing; explicitly thin, real rectangular meshes.
    for z in [.95,2.62]:box('RearWindow.Rail'+str(z),(-.69,2.79,z),(2.5,.07,.055),black,'windows')
    for x in [-1.94,-1.12,-.29,.56]:box('RearWindow.Mullion'+str(x),(x,2.79,1.785),(.045,.07,1.67),black,'windows')
    box('RearWindow.glass',(-.69,2.81,1.785),(2.45,.008,1.62),glass,'windows')
    for z in [.95,2.62]:box('LeftWindow.Rail'+str(z),(-2.4,-1.35,z),(.07,5.6,.055),black,'windows')
    for y in [-4.15,-2.75,-1.35,.05,1.45]:box('LeftWindow.Mullion'+str(y),(-2.4,y,1.785),(.07,.045,1.67),black,'windows')
    box('LeftWindow.glass',(-2.42,-1.35,1.785),(.008,5.55,1.62),glass,'windows')
    # Perimeter cabinetry.
    for i in range(8):cabinet(f'LeftBase.{i+1}',-2.10,-3.8+i*.8,.8,.6,.10,.79,math.pi/2,count=1)
    for i in range(6):cabinet(f'RightBase.{i+1}',2.10,-3.8+i*.8,.8,.6,.10,.79,-math.pi/2,count=1)
    cabinet('RearBase.Left',-1.85,2.48,1.10,.60,.1,.79,count=2)
    cabinet('RearBase.Right',1.02,2.48,2.76,.60,.1,.79,count=4)
    # Left slab and actual sink aperture.
    ring_top('LeftCounter.Marble',[-2.4,-1.77,-4.2,2.8],[-2.30,-1.88,-.48,.16],.93,.04,marble,'base-cabinets',tile=1.45)
    sink('LeftSink',-2.09,-.16,.42,.64,.93)
    faucet('LeftTap',-2.31,.12,.94,0)
    box('RightCounter.Marble',(2.09,-1.7,.91),(.66,5.0,.04),marble,'base-cabinets',tile=1.45)
    box('RearCounter.Left',(-1.85,2.47,.91),(1.10,.66,.04),marble,'base-cabinets',tile=1.45)
    box('RearCounter.Right',(1.02,2.47,.91),(2.76,.66,.04),marble,'base-cabinets',tile=1.45)
    # Rear right two-tone wall units and stone splash.
    box('Rear.Backsplash',(1.48,2.785,1.23),(1.84,.025,.60),backsplash,'upper-cabinets')
    cabinet('RearUpper.Grey',1.48,2.59,1.84,.38,1.55,.72,mat=grey,count=4,upper=True)
    cabinet('RearUpper.White',1.48,2.59,1.84,.38,2.27,.45,count=4,upper=True)
    for i in range(6):
        yy=-3.8+i*.8
        cabinet(f'RightUpper.Grey.{i}',2.20,yy,.8,.4,1.55,.72,-math.pi/2,grey,upper=True)
        cabinet(f'RightUpper.White.{i}',2.20,yy,.8,.4,2.27,.45,-math.pi/2,white,upper=True)
    box('Right.Backsplash',(2.385,-1.7,1.23),(.025,5.0,.60),backsplash,'upper-cabinets')
    # Upper cabinet at the left rear, two glazed doors and top cupboard.
    cabinet('LeftUpper.Top',-2.2,2.12,1.36,.40,2.25,.47,math.pi/2,count=2,upper=True)
    box('LeftUpper.Carcass',(-2.2,2.12,1.90),(.38,1.36,.70),white,'upper-cabinets')
    for yy in [1.80,2.44]:
        for z in [1.57,2.23]:box('LeftUpper.FrameH'+str((yy,z)),(-1.985,yy,z),(.03,.62,.035),white,'upper-cabinets')
        for y in [yy-.29,yy+.29]:box('LeftUpper.FrameV'+str(y),(-1.985,y,1.9),(.03,.035,.66),white,'upper-cabinets')
        box('LeftUpper.glass'+str(yy),(-1.97,yy,1.9),(.01,.55,.61),glass,'upper-cabinets')
    # Tall glass pantry, with individual shelves and dark jambs.
    box('Pantry.Back',(2.37,1.85,1.40),(.06,1.88,2.62),carcass,'pantry')
    for yy in [.91,1.85,2.79]:box('Pantry.Jamb'+str(yy),(2.1,yy,1.40),(.60,.045,2.62),white,'pantry')
    for z in [.12,.55,.99,1.43,1.87,2.31,2.68]:box('Pantry.Shelf'+str(z),(2.08,1.85,z),(.53,1.82,.028),carcass,'pantry')
    for yy in [1.38,2.32]:
        for y in [yy-.44,yy+.44]:box('Pantry.DoorFrame'+str(y),(1.78,y,1.40),(.035,.035,2.54),white,'pantry')
        for z in [.13,2.67]:box('Pantry.DoorRail'+str((yy,z)),(1.78,yy,z),(.035,.91,.035),white,'pantry')
        box('Pantry.glass'+str(yy),(1.782,yy,1.40),(.008,.85,2.49),glass,'pantry')
        box('Pantry.Handle'+str(yy),(1.745,yy-.36,1.38),(.03,.018,.40),black,'pantry',.003)
    # Range oven and large black chimney hood.
    box('Range.Body',(-.85,2.47,.46),(.91,.65,.90),steel,'range',.008)
    box('Range.OvenDoor',(-.85,2.125,.40),(.78,.035,.47),steel,'range',.007)
    box('Range.OvenGlass',(-.85,2.101,.40),(.62,.012,.31),darkglass,'range',.01)
    tube('Range.OvenHandle',[(-1.15,2.06,.65),(-.55,2.06,.65)],.016,steel,'range')
    box('Range.Controls',(-.85,2.12,.80),(.88,.04,.12),steel,'range')
    for i in range(5):
        o=h.lathe('Range.Knob'+str(i),[(0,0),(.024,0),(.024,.02),(0,.02)],black,'range',(-1.19+i*.17,2.082,.80),16)
        o.rotation_euler.x=math.pi/2
    box('Range.Hob',(-.85,2.46,.925),(.91,.65,.035),black,'range')
    for x in [-1.1,-.62]:
        for y in [2.29,2.61]:
            h.lathe('Range.Burner'+str((x,y)),[(0,0),(.075,0),(.075,.012),(0,.012)],steel,'range',(x,y,.944),20)
            for dx in [-.08,.08]:box('Range.Grate'+str((x,y,dx)),(x+dx,y,.972),(.012,.20,.018),black,'range')
    # Hood canopy is a tapered solid shell with distinct lower lip and flue.
    verts=[(x,y,z) for z,xs,ys in [(1.72,(-1.39,-.31),(2.12,2.77)),(2.04,(-1.06,-.64),(2.37,2.77))] for x,y in [(xs[0],ys[0]),(xs[1],ys[0]),(xs[1],ys[1]),(xs[0],ys[1])]]
    h.mesh('Hood.TaperedCanopy',verts,[(0,3,2,1),(4,5,6,7),(0,1,5,4),(1,2,6,5),(2,3,7,6),(3,0,4,7)],hoodmat,'hood')
    box('Hood.Lip',(-.85,2.44,1.70),(1.10,.68,.055),steel,'hood',.005)
    box('Hood.Chimney',(-.85,2.56,2.38),(.42,.40,.68),hoodmat,'hood',.002)
    # Waterfall island with no false slab filling the inset sink aperture.
    box('Island.Carcass',(0,.70,.36),(.87,1.99,.64),carcass,'island')
    box('Island.WaterfallFront',(0,-.335,.465),(.96,.055,.93),marble,'island',.003,tile=1.5)
    box('Island.WaterfallBack',(0,1.725,.465),(.96,.055,.93),marble,'island',.003,tile=1.5)
    ring_top('Island.Countertop',[-.48,.48,-.36,1.75],[-.31,.18,-.05,.36],.95,.04,marble,'island',tile=1.5)
    for side in [-1,1]:
        for i in range(3):
            box(f'Island.SideDoor.{side}.{i}',(side*.444,.01+i*.66,.48),(.025,.65,.78),white,'island',.002)
    sink('IslandSink',-.065,.155,.49,.41,.95)
    faucet('IslandTap',.25,.43,.95,math.pi)
    # Four-legged counter stools, curved thick backrest and visible footrest.
    def stool(name,x,y,rot):
        def p(a,b,z):return(x+a*math.cos(rot)-b*math.sin(rot),y+a*math.sin(rot)+b*math.cos(rot),z)
        for a in [-1,1]:
            for b in [-1,1]:
                tube(name+f'.leg{a}{b}',[p(a*.23,b*.22,.015),p(a*.17,b*.17,.64)],.018,wood,'stools')
        for b in [-1,1]:tube(name+'.footrest'+str(b),[p(-.20,b*.2,.24),p(.20,b*.2,.24)],.012,wood,'stools')
        o=box(name+'.seat',p(0,0,.66),(.40,.40,.065),leather,'stools',.025,rot)
        # curved upholstered back oriented toward the island
        verts=[]
        for z in [.66,1.04]:
            for depth in [-.019,.019]:
                for i in range(9):
                    a=-1+i/4
                    verts.append(p(a*.20,.17+.055*(1-a*a)+(z-.66)*.16+depth,z))
        faces=[]
        for i in range(8):
            faces.extend([(i,i+1,19+i,18+i),(9+i,27+i,28+i,10+i),(i,9+i,10+i,i+1),(18+i,19+i,28+i,27+i)])
        faces.extend([(0,18,27,9),(8,17,35,26)])
        h.mesh(name+'.back',verts,faces,leather,'stools',tile=.8)
    for i,y in enumerate([-.02,.65,1.32]):stool(f'Stool.Right.{i+1}',.74,y,-math.pi/2)
    for i,y in enumerate([.65,1.32]):stool(f'Stool.Left.{i+1}',-.74,y,math.pi/2)
    # Pendant of concentric shaded rings and actual suspension.
    box('Pendant.Canopy',(0,.70,2.69),(.07,.18,.055),black,'pendant',.008)
    tube('Pendant.Cable',[(0,.70,2.67),(0,.70,2.05)],.003,black,'pendant')
    for i,(z,r) in enumerate([(1.92,.135),(1.86,.125),(1.81,.115)]):
        h.lathe('Pendant.Shade'+str(i),[(r-.012,0),(r,0),(r,.045),(r-.012,.045)],black,'pendant',(0,.70,z),32)
        h.lathe('Pendant.bulb'+str(i),[(r-.018,0),(r-.01,0),(r-.01,.014),(r-.018,.014)],glow,'lighting',(0,.70,z-.004),32)
    h.lathe('Pendant.Cap',[(0,0),(.135,0),(.135,.075),(.10,.085),(0,.085)],black,'pendant',(0,.70,1.97),32)
    # Linear warm underside strips and ceiling recessed spots.
    box('RearLED.bulb',(1.48,2.40,1.545),(1.82,.012,.01),glow,'lighting')
    box('RightLED.bulb',(2.0,-1.7,1.545),(.012,5.0,.01),glow,'lighting')
    box('LeftLED.bulb',(-2.0,2.12,1.545),(.012,1.35,.01),glow,'lighting')
    for i,(x,y) in enumerate([(-1.65,-1.9),(1.65,-1.9),(-1.65,1.9),(0,1.9),(1.65,1.9)]):
        h.lathe('Downlight.Trim'+str(i),[(.025,0),(.04,0),(.04,.012),(.025,.012)],steel,'lighting',(x,y,2.705),20)
        h.lathe('Downlight.bulb'+str(i),[(0,0),(.026,0),(.026,.004),(0,.004)],glow,'lighting',(x,y,2.704),20)
    # Props: lathed ceramic containers, bowls, fruits, utensils and plants.
    def vase(name,x,y,z,height,mat=ceramic):
        return h.lathe(name,[(0,0),(.055,0),(.075,height*.16),(.065,height*.6),(.035,height*.72),(.03,height),(.023,height),(.026,height*.7),(.045,height*.14),(0,.02)],mat,'accessories',(x,y,z),24)
    vase('Vase.Sage',-2.0,1.1,.94,.23,teal)
    for i in range(3):vase('Rear.Cup'+str(i),1.65+i*.15,2.44,.94,.13)
    vase('Utensil.Pot',2.06,-.55,.94,.20)
    for i in range(5):
        xx=2.04+rng.uniform(-.04,.04); yy=-.55+rng.uniform(-.04,.04)
        tube('Utensil.Handle'+str(i),[(xx,yy,1.1),(xx+rng.uniform(-.06,.06),yy,1.39)],.006,wood,'accessories')
        sphere('Utensil.Spoon'+str(i),(xx,yy,1.40),(.028,.012,.055),ceramic,'accessories',1)
    h.lathe('Fruit.Bowl',[(0,0),(.13,0),(.18,.09),(.17,.095),(.12,.025),(0,.025)],ceramic,'accessories',(-.1,1.3,.95),32)
    fruitmat=h.material('Fruit.Gold',(.52,.21,.025),.36)
    for i in range(6):sphere('Fruit.Pear'+str(i),(-.1+rng.uniform(-.1,.1),1.3+rng.uniform(-.08,.08),1.055+rng.random()*.03),(.045,.042,.06),fruitmat,'accessories',2)
    def plant(name,x,y,z,height,spread,potted=True):
        if potted:vase(name+'.pot',x,y,z,height*.19,teal)
        base=z+(height*.13 if potted else 0)
        leaves=[([],[]) for _ in range(3)]
        for branch in range(7):
            bx=x+rng.uniform(-spread*.5,spread*.5);by=y+rng.uniform(-spread*.5,spread*.5);bz=base+height*rng.uniform(.6,.96)
            tube(name+'.branch'+str(branch),[(x,y,base),(x+(bx-x)*.35,y+(by-y)*.35,base+height*.45),(bx,by,bz)],.003 if potted else .015,branchmat,'plants' if potted else 'exterior')
            for i in range(13 if potted else 25):
                a=rng.random()*math.tau;cx=bx+rng.uniform(-spread*.35,spread*.35);cy=by+rng.uniform(-spread*.35,spread*.35);cz=bz+rng.uniform(-height*.24,height*.08)
                length=.045 if potted else .12
                width=length*.38
                v,f=leaves[i%3];idx=len(v)
                v.extend([(cx-length*math.cos(a),cy-length*math.sin(a),cz),(cx-width*math.sin(a),cy+width*math.cos(a),cz+.012),(cx+length*math.cos(a),cy+length*math.sin(a),cz+.025),(cx+width*math.sin(a),cy-width*math.cos(a),cz+.012),(cx,cy,cz-.006)])
                f.extend([(idx,idx+1,idx+2),(idx,idx+2,idx+3),(idx,idx+4,idx+1),(idx+1,idx+4,idx+2),(idx+2,idx+4,idx+3),(idx+3,idx+4,idx)])
        # Closed leaf wedges need outward winding for both native shading and diffuse baking.
        # Keep foliage in the garden atlas so it can be rebaked independently of cabinetry.
        for i,(v,f) in enumerate(leaves):h.mesh(name+'.leaves'+str(i),v,[tuple(reversed(face)) for face in f],leafmats[i],'garden-plants' if potted else 'exterior',tile=.3)
    plant('Island.Branches',.28,1.25,.95,.78,.4)
    plant('Rear.Herb',.85,2.5,.94,.26,.17)
    plant('Right.Plant',2.13,-1.35,.94,.65,.32)
    # Background geometry is deliberately schematic and remains editable.
    exterior=h.material('Exterior.Facade',(.64,.66,.64),.85)
    exteriorglass=h.material('Exterior.Windows',(.23,.29,.30),.38,.15)
    box('Exterior.Building',(-.4,8.8,2.0),(8,.2,6),exterior,'exterior')
    for z in [.7,2.3,3.9]:
        box('Exterior.FloorBand'+str(z),(-.4,8.63,z-.3),(8,.12,.09),plaster,'exterior')
        for x in [-3,-1.5,0,1.5,3]:
            box('Exterior.Window'+str((x,z)),(x,8.67,z),(.9,.025,1.1),exteriorglass,'exterior')
            box('Exterior.Sill'+str((x,z)),(x,8.58,z-.56),(1,.14,.08),plaster,'exterior')
    for i,(x,y) in enumerate([(-3.4,-1.5),(-3.1,1.2),(-2.5,5.5),(.3,5.8),(1.4,6.5)]):
        plant('Exterior.Tree'+str(i),x,y,0,3.2,1.3,False)
    # Outlets and backsplash details.
    for x in [.94,1.12]:box('Rear.Socket'+str(x),(x,2.754,1.20),(.14,.016,.075),white,'accessories',.004)
    # Daylight, warm task fill and soft interior bounce.
    world=bpy.data.worlds.new('Kitchen.Daylight');world.use_nodes=True
    world.node_tree.nodes['Background'].inputs['Color'].default_value=(.76,.82,.9,1)
    world.node_tree.nodes['Background'].inputs['Strength'].default_value=.38
    scene.world=world
    area=h.light('Daylight.Left','AREA',(-2.31,-.5,2.1),(0,.5,.9),220,(.9,.95,1))
    area.data.shape='RECTANGLE';area.data.size=5;area.data.size_y=2
    area=h.light('Daylight.Rear','AREA',(-.7,2.69,2.1),(0,0,1),140,(1,.97,.9))
    area.data.shape='RECTANGLE';area.data.size=2.5;area.data.size_y=1.6
    area=h.light('Fill.Front','AREA',(0,-3.9,2.1),(0,1,1),55,(1,.94,.84));area.data.size=3
    for name,pos,target,power,size in [('Rear',(1.48,2.4,1.53),(1.48,2.78,1.15),7,1.8),('Right',(2.0,-1.7,1.53),(2.4,-1.7,1.15),14,4.8),('Left',(-2.0,2.1,1.53),(-2.4,2.1,1.15),5,1.3)]:
        a=h.light('Task.'+name,'AREA',pos,target,power,(1,.68,.32));a.data.shape='RECTANGLE';a.data.size=size;a.data.size_y=.04
    a=h.light('Pendant.Warm','AREA',(0,.7,1.78),(0,.7,.9),7,(1,.72,.4));a.data.size=.23
    sun=h.light('Sun.Soft','SUN',(-6,-2,8),(0,1,0),.65,(1,.96,.88));sun.data.angle=math.radians(12)
    # Softboxes illuminate the room but are not visible through the real glazing.
    for obj in scene.objects:
        if obj.type == 'LIGHT' and obj.data.type == 'AREA':
            obj.visible_camera=False
            obj.visible_transmission=False
            obj.visible_glossy=False
    pose=context.spec['authoring']['cameraEstimate']
    data=bpy.data.cameras.new('Camera.Source');camera=bpy.data.objects.new('Camera.Source',data);scene.collection.objects.link(camera)
    camera.location=pose['position'];camera.rotation_euler=(Vector(pose['target'])-camera.location).to_track_quat('-Z','Y').to_euler()
    data.lens=pose['lensMm'];data.sensor_width=pose['sensorWidthMm'];data.sensor_fit='HORIZONTAL';scene.camera=camera
    # Each marble slab uses one continuous region of its authored texture.
    # Avoid repeat-boundary seams through the waterfall's centre.
    for obj in scene.objects:
        if obj.type != 'MESH' or not obj.data.uv_layers: continue
        if marble in list(obj.data.materials):
            uv=obj.data.uv_layers['UV0'].data
            lo=[min(c.uv[i] for c in uv) for i in range(2)]
            hi=[max(c.uv[i] for c in uv) for i in range(2)]
            extent=max(hi[0]-lo[0],hi[1]-lo[1],.01)
            for c in uv: c.uv=(.1+.8*(c.uv.x-lo[0])/extent,.1+.8*(c.uv.y-lo[1])/extent)
        elif floor in list(obj.data.materials):
            for c in obj.data.uv_layers['UV0'].data: c.uv=(c.uv.x+.5,c.uv.y+.5)
    bpy.context.view_layer.update()
    components={}
    for o in list(scene.objects):
        if o.type=='MESH':
            comp=o['component'];components.setdefault(comp,[]).append(o.name)
            collection=bpy.data.collections.get(comp)
            if collection is None:collection=bpy.data.collections.new(comp);scene.collection.children.link(collection)
            for parent in list(o.users_collection):parent.objects.unlink(o)
            collection.objects.link(o)
    summary={'schemaVersion':1,'roomBounds':{'min':[-2.4,-4.2,0],'max':[2.4,2.8,2.72]},'camera':pose,'views':context.spec['authoring']['inspectionViews'],'components':components,'assumptions':context.spec['assumptions']}
    scene['interior_metadata']=json.dumps(summary)
    return summary
