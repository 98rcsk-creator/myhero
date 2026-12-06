"""All-angle Rubert sculpture from the four supplied reference images. No image planes."""
import math
from pathlib import Path
import bpy
import bmesh
from mathutils import Vector

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[2]
OUTPUT = ROOT/'test/myhero_25d/rubert_sculpt_v3.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0


def material(name, color, rough=.45, coat=.12, metal=0):
    rgb=[int(color[i:i+2],16)/255 for i in (0,2,4)]
    rgb=[v/12.92 if v<=.04045 else ((v+.055)/1.055)**2.4 for v in rgb]
    m=bpy.data.materials.new(name); m.diffuse_color=(*rgb,1); m.use_nodes=True
    p=m.node_tree.nodes.get('Principled BSDF'); p.inputs['Base Color'].default_value=(*rgb,1)
    p.inputs['Roughness'].default_value=rough; p.inputs['Metallic'].default_value=metal
    p.inputs['Coat Weight'].default_value=coat; p.inputs['Coat Roughness'].default_value=.28
    return m


skin=material('WarmSkin','f1be91',.52,.06)
shirt=material('IvoryKnit','f4f1ea',.72,.04)
pants=material('YellowTrousers','ebc64d',.58,.08)
boots=material('PolishedBrownShoes','83532e',.35,.30)
sole=material('BrownSoles','654124',.62,.05)
hair=material('ChestnutHair','79482b',.34,.24)
hair_light=material('CrownHighlights','875332',.36,.20)
white=material('ScleraAndCatchlight','fff8ed',.25,.35)
iris=material('BrownIris','45281b',.18,.5)
pupil=material('Pupils','160d09',.14,.5)
mouth=material('MouthLine','633623',.6,.02)
gold=material('SwordGuard','d5a83c',.35,.2,.3)
steel=material('Blade','b9d5dd',.28,.25,.55)


def pivot(name,xyz,parent=None):
    o=bpy.data.objects.new(name,None); bpy.context.collection.objects.link(o)
    o.location=xyz; o.parent=parent; return o


def mesh(name,verts,faces,mat,parent):
    d=bpy.data.meshes.new(name); d.from_pydata(verts,[],faces); d.update()
    o=bpy.data.objects.new(name,d); bpy.context.collection.objects.link(o); o.parent=parent
    d.materials.append(mat)
    for p in d.polygons: p.use_smooth=True
    return o


def oval(name,xyz,scale,mat,parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=32,ring_count=20)
    o=bpy.context.object; o.name=name; o.location=xyz; o.scale=scale; o.parent=parent
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True)
    o.data.materials.append(mat)
    for p in o.data.polygons:p.use_smooth=True
    return o


def softbox(name,xyz,size,mat,parent,bevel=.025):
    bpy.ops.mesh.primitive_cube_add(size=1); o=bpy.context.object
    o.name=name; o.location=xyz; o.scale=size; o.parent=parent
    bpy.ops.object.transform_apply(location=False,rotation=False,scale=True); o.data.materials.append(mat)
    mod=o.modifiers.new('SoftEdges','BEVEL'); mod.width=bevel; mod.segments=4
    bpy.ops.object.modifier_apply(modifier=mod.name)
    mod=o.modifiers.new('WeightedNormals','WEIGHTED_NORMAL'); bpy.ops.object.modifier_apply(modifier=mod.name)
    return o


def tube(name,points,radius,mat,parent):
    c=bpy.data.curves.new(name,'CURVE'); c.dimensions='3D'; c.bevel_depth=radius; c.bevel_resolution=3
    s=c.splines.new('BEZIER'); s.bezier_points.add(len(points)-1)
    for p,xyz in zip(s.bezier_points,points):p.co=xyz;p.handle_left_type='AUTO';p.handle_right_type='AUTO'
    o=bpy.data.objects.new(name,c); bpy.context.collection.objects.link(o); o.parent=parent;c.materials.append(mat)
    bpy.ops.object.select_all(action='DESELECT');o.select_set(True);bpy.context.view_layer.objects.active=o
    bpy.ops.object.convert(target='MESH');return o


def loft(name,rings,mat,parent):
    vs=[];fs=[];n=32
    for z,rx,ry,cy in rings:
        vs.extend((rx*math.cos(i*math.tau/n),cy+ry*math.sin(i*math.tau/n),z) for i in range(n))
    for j in range(len(rings)-1):
        for i in range(n):a=j*n+i;b=j*n+(i+1)%n;fs.append((a,b,b+n,a+n))
    fs.extend([tuple(reversed(range(n))),tuple(range((len(rings)-1)*n,len(rings)*n))])
    return mesh(name,vs,fs,mat,parent)


def surface_y(x,z):
    sx=(abs(x)/.535)**(1/.88);sz=(abs(z)/.575)**(1/.9)
    return -.405*math.sqrt(max(.01,1-sx*sx-sz*sz))


def eye_patch(name,cx,cz,rx,rz,offset,mat,parent):
    vs=[(cx,surface_y(cx,cz)-offset-.008,cz)];fs=[];n=32;rows=5
    for j in range(1,rows+1):
        r=j/rows
        for i in range(n):
            a=i*math.tau/n;x=cx+rx*r*math.cos(a);z=cz+rz*r*math.sin(a)
            vs.append((x,surface_y(x,z)-offset-.008*(1-r*r),z))
    for i in range(n):fs.append((0,1+i,1+(i+1)%n))
    for j in range(rows-1):
        for i in range(n):a=1+j*n+i;b=1+j*n+(i+1)%n;fs.append((a,a+n,b+n,b))
    return mesh(name,vs,fs,mat,parent)


def strand(name,controls,width,depth,mat,parent):
    a,b,c,d=map(Vector,controls);vs=[];fs=[];rows=24;n=14
    for j in range(rows+1):
        t=j/rows;s=1-t;p=a*s**3+b*3*s*s*t+c*3*s*t*t+d*t**3
        tangent=((b-a)*3*s*s+(c-b)*6*s*t+(d-c)*3*t*t).normalized()
        normal=Vector((p.x,p.y,p.z*.55)).normalized()
        cross=tangent.cross(normal).normalized();normal=cross.cross(tangent).normalized()
        profile=max(.004,math.sin(math.pi*t)**.65)
        for i in range(n):
            angle=i*math.tau/n
            q=p+cross*(width*profile*math.cos(angle))+normal*(depth*profile*math.sin(angle))
            vs.append(tuple(q))
    for j in range(rows):
        for i in range(n):a0=j*n+i;b0=j*n+(i+1)%n;fs.append((a0,a0+n,b0+n,b0))
    fs.extend([tuple(reversed(range(n))),tuple(range(rows*n,(rows+1)*n))])
    return mesh(name,vs,fs,mat,parent)


hero=pivot('HeroRoot',(0,0,0));upper=pivot('UpperBody',(0,0,0),hero)
loft('SoftCrewneck',[(.49,.245,.145,0),(.53,.29,.17,0),(.67,.29,.175,0),(.82,.27,.165,0),(.90,.20,.13,0),(.93,.12,.10,0)],shirt,upper)
loft('RibbedHem',[(.48,.245,.148,0),(.49,.265,.16,0),(.53,.265,.16,0),(.54,.25,.145,0)],shirt,upper)
loft('CrewCollar',[(.91,.125,.105,0),(.94,.135,.115,0),(.965,.12,.10,0)],shirt,upper)
head=pivot('Head',(0,0,1.47),hero)
head.scale=(1.10,1,.95)
o=oval('SculptedFace',(0,0,0),(1,1,1),skin,head)
for v in o.data.vertices:
    x,y,z=v.co
    v.co=(math.copysign(abs(x)**.88,x)*.535,y*.405,math.copysign(abs(z)**.9,z)*.575)
for sign in [-1,1]:
    oval('Ear',(sign*.525,.005,-.06),(.095,.10,.145),skin,head)
    oval('EarFold',(sign*.555,-.075,-.055),(.045,.022,.08),skin,head)
oval('SoftNose',(0,surface_y(0,-.19)-.025,-.19),(.078,.075,.068),skin,head)
for sign in [-1,1]:
    x=sign*.18
    eye_patch('EyeWhite',x,-.110,.090,.120,.006,white,head)
    eye_patch('Iris',x,-.117,.056,.098,.020,iris,head)
    eye_patch('Pupil',x,-.118,.037,.077,.027,pupil,head)
    gx=x-.020;gz=-.053
    oval('Catchlight',(gx,surface_y(gx,gz)-.042,gz),(.020,.009,.031),white,head)
    pts=[(sign*.30,surface_y(sign*.30,.18)-.025,.18),(sign*.20,surface_y(sign*.20,.13)-.030,.13),(sign*.085,surface_y(sign*.085,.075)-.025,.075)]
    tube('AngledBrow',pts,.039,hair,head)
tube('DeterminedMouth',[(x,surface_y(x,z)-.012,z) for x,z in [(-.135,-.345),(-.075,-.321),(0,-.313),(.075,-.321),(.135,-.345)]],.017,mouth,head)

# A continuous scalp plus swept tapered locks on front, sides, crown and nape.
vs=[];fs=[];nr=20;nc=48
for j in range(nr+1):
    for i in range(nc):
        phi=i*math.tau/nc;theta=(1.70+.80*math.sin(phi))*j/nr
        sx=math.sin(theta)*math.cos(phi);sz=math.cos(theta)
        vs.append((.570*math.copysign(abs(sx)**.88,sx),.440*math.sin(theta)*math.sin(phi),.620*math.copysign(abs(sz)**.9,sz)+.015))
for j in range(nr):
    for i in range(nc):a=j*nc+i;b=j*nc+(i+1)%nc;fs.append((a,a+nc,b+nc,b))
mesh('ContinuousHairCap',vs,fs,hair,head)
front_locks=[
 ([(-.19,.02,.60),(-.10,-.30,.64),(.07,-.45,.31),(.22,-.435,.095)],.215,.080),
 ([(.055,.08,.59),(.25,-.18,.59),(.38,-.38,.30),(.43,-.34,.12)],.155,.070),
 ([(-.20,.02,.58),(-.38,-.24,.52),(-.47,-.40,.26),(-.45,-.35,.10)],.165,.075),
 ([(.35,.07,.45),(.53,-.04,.38),(.56,-.19,.12),(.50,-.23,-.21)],.100,.050),
 ([(-.40,.04,.40),(-.57,-.06,.28),(-.55,-.19,.04),(-.50,-.22,-.22)],.095,.050),
 ([(-.23,.07,.60),(-.04,.20,.63),(.30,.25,.57),(.50,.19,.32)],.11,.045),
]
for i,(points,w,d) in enumerate(front_locks):strand('SweptFringe',points,w,d,hair_light if i==5 else hair,head)
for row in range(3):
    for i in range(7):
        phi=-.13+i*(math.pi+.26)/6
        points=[]
        for t in [0,.28,.70,1]:
            theta=.28+row*.39+t*(1.40 if row==2 else .70); angle=phi+.16*t
            sx=math.sin(theta)*math.cos(angle);sz=math.cos(theta)
            points.append((.582*math.copysign(abs(sx)**.88,sx),.455*math.sin(theta)*math.sin(angle),.638*math.copysign(abs(sz)**.9,sz)+.015))
        strand('LayeredBackHair',points,.16 if row==0 else .18,.025,hair_light if row==0 and i in [1,2] else hair,head)

for side,x in [('L',.35),('R',-.35)]:
    arm=pivot('Arm_'+side,(x,0,.86),upper)
    arm.rotation_euler[1]=-math.copysign(.22,x)
    loft('LongSleeve',[(.025,.105,.12,0),(-.04,.115,.125,0),(-.15,.095,.105,0),(-.20,.09,.10,0)],shirt,arm)
    elbow=pivot('Elbow_'+side,(0,0,-.18),arm)
    loft('SleeveCuff',[(-.005,.095,.104,0),(-.045,.10,.11,0),(-.075,.087,.098,0)],shirt,elbow)
    oval('Fist',(0,-.008,-.155),(.09,.10,.105),skin,elbow)
    oval('Thumb',(-math.copysign(.065,x),-.07,-.13),(.04,.047,.061),skin,elbow)
    leg=pivot('Leg_'+side,(math.copysign(.135,x),0,.52),hero)
    loft('TrouserThigh',[(.015,.115,.125,0),(-.07,.12,.13,0),(-.22,.10,.11,0)],pants,leg)
    knee=pivot('Knee_'+side,(0,0,-.22),leg)
    loft('TrouserCalf',[(0,.102,.112,0),(-.12,.105,.115,0),(-.22,.09,.10,0)],pants,knee)
    loft('RolledTrouserHem',[(-.17,.107,.117,0),(-.215,.11,.12,0),(-.23,.095,.105,0)],pants,knee)
    foot=pivot('Foot_'+side,(0,0,-.22),knee)
    loft('ShoeSole',[(-.10,.125,.20,-.05),(-.085,.14,.205,-.055),(-.055,.14,.20,-.055)],sole,foot)
    oval('RoundShoe',(0,-.06,-.012),(.137,.195,.085),boots,foot)
sword=pivot('Sword',(0,-.05,-.155),bpy.data.objects['Elbow_R'])
softbox('SwordGrip',(0,-.08,0),(.075,.24,.085),boots,sword,.012)
softbox('SwordGuard',(0,-.23,0),(.27,.07,.09),gold,sword,.018)
softbox('SwordBlade',(0,-.61,0),(.105,.72,.06),steel,sword,.016)
softbox('SwordPoint',(0,-1.02,0),(.075,.16,.05),steel,sword,.016)

groups={}
for o in list(bpy.context.scene.objects):
    if o.type=='MESH' and o.name not in ['SwordBlade','SwordPoint']:
        groups.setdefault((o.parent,o.data.materials[0]),[]).append(o)
for objects in groups.values():
    if len(objects)<2:continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:o.select_set(True)
    bpy.context.view_layer.objects.active=objects[0];bpy.ops.object.join()
for o in bpy.context.scene.objects:
    if o.type=='MESH':
        bm=bmesh.new();bm.from_mesh(o.data);bmesh.ops.recalc_face_normals(bm,faces=bm.faces);bm.to_mesh(o.data);bm.free()
bpy.ops.object.select_all(action='DESELECT')
for o in [hero,*hero.children_recursive]:o.select_set(True)
bpy.context.view_layer.objects.active=hero
OUTPUT.parent.mkdir(parents=True,exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE/'rubert_sculpt_v3.blend'))
bpy.ops.export_scene.gltf(filepath=str(OUTPUT),export_format='GLB',use_selection=True,export_yup=True,export_apply=True,export_animations=False,export_cameras=False,export_lights=False)
print('RUBERT_SCULPT_READY',OUTPUT.stat().st_size)
