"""Rubert revision 2: original art on a sculpted front, volume behind, articulated legs."""
import math
from pathlib import Path
import bpy

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[2]
OUTPUT = ROOT / 'test' / 'myhero_25d' / 'rubert_quality_v2.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0


def material(name, hex_color, roughness=0.55, metallic=0):
    rgb = [int(hex_color[i:i+2], 16) / 255 for i in (0, 2, 4)]
    rgb = [v / 12.92 if v <= 0.04045 else ((v + 0.055) / 1.055) ** 2.4 for v in rgb]
    m = bpy.data.materials.new(name)
    m.diffuse_color = (*rgb, 1)
    m.use_nodes = True
    shader = m.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*rgb, 1)
    shader.inputs['Roughness'].default_value = roughness
    shader.inputs['Metallic'].default_value = metallic
    return m


skin = material('Skin', 'e8b88a')
shirt = material('WhiteShirt', 'f4f1ea')
pants = material('YellowTrousers', 'f5ce55')
boots = material('BrownBoots', '8a5a30')
hair = material('SweptBrownHair', '6a4528')
hair_light = material('HairHighlights', '845232')
white = material('EyeWhiteAndFangs', 'fff9eb', 0.35)
iris = material('BrownEyes', '4a2b1b', 0.28)
dark = material('MouthAndPupils', '24160f')
gold = material('SwordGold', 'd8ac33', 0.4, 0.25)
steel = material('SwordSteel', 'b9d5dd', 0.3, 0.4)
red = material('NormalRed', 'b83b24', 0.36)
horn = material('HornTips', '763222')


def pivot(name, xyz, parent=None):
    o = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    o.location = xyz
    return o


def finish(o, name, xyz, scale, mat, parent):
    o.name = name
    o.location = xyz
    o.scale = scale
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    o.data.materials.append(mat)
    o.parent = parent
    return o


def oval(name, xyz, scale, mat, parent):
    bpy.ops.mesh.primitive_uv_sphere_add(segments=24, ring_count=16, radius=1)
    o = finish(bpy.context.object, name, xyz, scale, mat, parent)
    for face in o.data.polygons:
        face.use_smooth = True
    return o


def box(name, xyz, size, mat, parent, bevel=0.035):
    bpy.ops.mesh.primitive_cube_add(size=1)
    o = finish(bpy.context.object, name, xyz, size, mat, parent)
    if bevel:
        mod = o.modifiers.new('RoundedEdges', 'BEVEL')
        mod.width = bevel
        mod.segments = 4
        bpy.ops.object.modifier_apply(modifier=mod.name)
        mod = o.modifiers.new('FaceNormals', 'WEIGHTED_NORMAL')
        bpy.ops.object.modifier_apply(modifier=mod.name)
    return o


def line(name, points, radius, mat, parent):
    curve = bpy.data.curves.new(name, 'CURVE')
    curve.dimensions = '3D'
    curve.bevel_depth = radius
    curve.bevel_resolution = 1
    spline = curve.splines.new('POLY')
    spline.points.add(len(points) - 1)
    for p, xyz in zip(spline.points, points):
        p.co = (*xyz, 1)
    o = bpy.data.objects.new(name, curve)
    bpy.context.collection.objects.link(o)
    o.parent = parent
    curve.materials.append(mat)
    bpy.context.view_layer.objects.active = o
    o.select_set(True)
    bpy.ops.object.convert(target='MESH')
    o.select_set(False)
    return o


def loft(name, rings, mat, parent, sides=24):
    verts, faces = [], []
    for z, rx, ry in rings:
        for i in range(sides):
            angle = i * math.tau / sides
            verts.append((rx * math.cos(angle), ry * math.sin(angle), z))
    for row in range(len(rings)-1):
        for i in range(sides):
            a = row*sides+i; b = row*sides+(i+1)%sides
            faces.append((a, b, b+sides, a+sides))
    faces += [tuple(reversed(range(sides))), tuple(range((len(rings)-1)*sides, len(rings)*sides))]
    mesh = bpy.data.meshes.new(name); mesh.from_pydata(verts, [], faces); mesh.update()
    o = bpy.data.objects.new(name, mesh); bpy.context.collection.objects.link(o)
    o.parent = parent; mesh.materials.append(mat)
    for p in mesh.polygons: p.use_smooth = True
    return o


hero = pivot('HeroRoot', (0, 0, 0))
upper = pivot('UpperBody', (0, 0, 0), hero)
loft('TailoredShirt', [(0.49,.20,.14),(.54,.23,.16),(.77,.245,.17),(.91,.20,.14),(.95,.12,.10)], shirt, upper)
for sign in [-1, 1]:
    collar = box('FoldedCollar', (sign*.065, -.15, .89), (.12,.06,.14), shirt, upper, .025)
    collar.rotation_euler[1] = sign * .3
for z in [.60,.70,.80]: oval('Button', (0,-.173,z), (.012,.008,.012), gold, upper)
box('Waist', (0, 0, 0.50), (0.43, 0.30, 0.07), boots, hero, 0.025)
box('Buckle', (0, -0.16, 0.50), (0.09, 0.035, 0.06), gold, hero, 0.012)
head = pivot('Head', (0, 0, 1.47), hero)
# Keep the original painted features; this is a curved relief, not a camera billboard.
image = bpy.data.images.load(str(ROOT/'docs/assets_src/heads_v316/men_0.png'))
image.pack()
face_mat = bpy.data.materials.new('OriginalHeadArtwork'); face_mat.use_nodes = True
shader = face_mat.node_tree.nodes.get('Principled BSDF')
tex = face_mat.node_tree.nodes.new('ShaderNodeTexImage'); tex.image = image
face_mat.node_tree.links.new(tex.outputs['Color'], shader.inputs['Base Color'])
face_mat.node_tree.links.new(tex.outputs['Alpha'], shader.inputs['Alpha'])
shader.inputs['Roughness'].default_value = .65
face_mat.surface_render_method = 'DITHERED'
verts, rear, faces, uv = [], [], [], []
nx, nz = 48, 48
pixels = image.pixels[:]
width, height = image.size
rows = []
for row in range(height):
    xs = [x for x in range(width) if pixels[(row*width+x)*4+3] > .5]
    if len(xs) > 4: rows.append((row, min(xs), max(xs)))
first, last = rows[0][0], rows[-1][0]
row_map = {row: (a,b) for row,a,b in rows}
for j in range(nz+1):
    row = round(first + (last-first)*j/nz)
    if row not in row_map: row = min(row_map, key=lambda v: abs(v-row))
    left, right = row_map[row]
    for i in range(nx+1):
        s=i/nx; u=(left+(right-left)*s+.5)/width; v=(row+.5)/height
        x,z=(u-.5)*1.36,(v-.5)*1.40
        dome=math.sqrt(max(0,1-(s*2-1)**2))*math.sqrt(max(0,math.sin(math.pi*j/nz)))
        nose=.075*math.exp(-(x/.075)**2-((z+.28)/.10)**2)*dome
        verts.append((x,-.40*dome-nose,z)); rear.append((x,.33*dome,z)); uv.append((u,v))
for j in range(nz):
    for i in range(nx):
        a=j*(nx+1)+i; faces.append((a,a+1,a+nx+2,a+nx+1))
mesh=bpy.data.meshes.new('PaintedRelief'); mesh.from_pydata(verts,[],faces); mesh.update()
layer=mesh.uv_layers.new()
for p in mesh.polygons:
    p.use_smooth=True
    for li in p.loop_indices: layer.data[li].uv=uv[mesh.loops[li].vertex_index]
front=bpy.data.objects.new('OriginalHeadRelief',mesh); bpy.context.collection.objects.link(front)
front.parent=head; mesh.materials.append(face_mat)
back_mesh=bpy.data.meshes.new('ClosedHeadVolume')
back_mesh.from_pydata(rear,[],[tuple(reversed(f)) for f in faces]); back_mesh.update()
back_mesh.materials.append(skin); back_mesh.materials.append(hair)
for p in back_mesh.polygons:
    p.use_smooth=True
    p.material_index=1 if sum(rear[v][2] for v in p.vertices)/len(p.vertices)>-.04 else 0
back=bpy.data.objects.new('ClosedHeadVolume',back_mesh); bpy.context.collection.objects.link(back); back.parent=head
for side, x in [('L', 0.32), ('R', -0.32)]:
    arm = pivot('Arm_' + side, (x, 0, 0.88), upper)
    box('Sleeve', (0, 0, -0.08), (0.19, 0.25, 0.22), shirt, arm, 0.075)
    oval('Hand', (0, -0.01, -0.30), (0.095, 0.105, 0.13), skin, arm)
    leg = pivot('Leg_' + side, (x * 0.42, 0, 0.52), hero)
    loft('TrouserUpper', [(0,.105,.115),(-.08,.11,.12),(-.22,.09,.10)], pants, leg)
    knee = pivot('Knee_' + side, (0,0,-.22),leg)
    loft('TrouserLower', [(0,.09,.10),(-.08,.095,.105),(-.22,.085,.09)],pants,knee)
    ankle = pivot('Foot_' + side, (0,0,-.22),knee)
    box('Boot', (0, -0.045, -.01), (.235, .36, .18), boots, ankle, .065)
sword = pivot('Sword', (0, -0.05, -0.30), bpy.data.objects['Arm_R'])
box('SwordGrip', (0, -0.08, 0), (0.075, 0.24, 0.085), boots, sword, 0.01)
box('SwordGuard', (0, -0.23, 0), (0.27, 0.07, 0.09), gold, sword, 0.015)
box('SwordBlade', (0, -0.61, 0), (0.105, 0.72, 0.06), steel, sword, 0.015)
box('SwordPoint', (0, -1.02, 0), (0.075, 0.16, 0.05), steel, sword, 0.015)

# Merge only matching materials within each rigid joint; keep real blade meshes separate.
groups = {}
for o in list(bpy.context.scene.objects):
    if o.type == 'MESH' and o.name not in ['SwordBlade', 'SwordPoint']:
        groups.setdefault((o.parent, o.data.materials[0]), []).append(o)
for objects in groups.values():
    if len(objects) < 2:
        continue
    bpy.ops.object.select_all(action='DESELECT')
    for o in objects:
        o.select_set(True)
    bpy.context.view_layer.objects.active = objects[0]
    bpy.ops.object.join()
bpy.ops.object.select_all(action='DESELECT')
for root in [hero]:
    for o in [root, *root.children_recursive]:
        o.select_set(True)
bpy.context.view_layer.objects.active = hero
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'rubert_quality_v2.blend'))
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format='GLB', use_selection=True,
                         export_yup=True, export_apply=True, export_animations=False,
                         export_cameras=False, export_lights=False)
print('CAST_READY', OUTPUT, OUTPUT.stat().st_size)
