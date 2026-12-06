"""Build the separate 2.5D cast from main-game references; never overwrite old assets."""
import math
from pathlib import Path
import bpy

SOURCE = Path(__file__).resolve().parent
ROOT = SOURCE.parents[2]
OUTPUT = ROOT / 'test' / 'myhero_25d' / 'cast_rubert_normal_v1.glb'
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
    bpy.ops.mesh.primitive_uv_sphere_add(segments=12, ring_count=8, radius=1)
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
        mod.segments = 2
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


hero = pivot('HeroRoot', (0, 0, 0))
box('Shirt', (0, 0, 0.64), (0.49, 0.32, 0.44), shirt, hero, 0.055)
box('Collar', (0, -0.17, 0.79), (0.17, 0.035, 0.10), shirt, hero, 0.01)
box('Waist', (0, 0, 0.41), (0.43, 0.30, 0.07), boots, hero, 0.01)
box('Buckle', (0, -0.16, 0.41), (0.09, 0.035, 0.06), gold, hero, 0.008)
head = pivot('Head', (0, 0, 1.47), hero)
oval('Face', (0, -0.005, 0), (0.53, 0.425, 0.62), skin, head)
for x in [-0.52, 0.52]:
    oval('Ear', (x, 0, -0.02), (0.105, 0.11, 0.17), skin, head)
oval('Nose', (0, -0.427, -0.13), (0.075, 0.09, 0.075), skin, head)
oval('HairBack', (0, 0.13, 0.20), (0.55, 0.37, 0.46), hair, head)
for x, z, tilt in [(-0.37, 0.19, -0.38), (-0.19, 0.37, -0.55), (0.08, 0.36, 0.45), (0.31, 0.24, 0.34)]:
    o = oval('SweptFringe', (x, -0.285, z), (0.18, 0.17, 0.29), hair, head)
    o.rotation_euler[1] = tilt
oval('HairPart', (-0.15, 0.02, 0.51), (0.35, 0.31, 0.16), hair_light, head)
for sign in [-1, 1]:
    x = sign * 0.19
    oval('EyeWhite', (x, -0.398, -0.025), (0.105, 0.047, 0.155), white, head)
    oval('Iris', (x, -0.438, -0.03), (0.064, 0.025, 0.126), iris, head)
    oval('Pupil', (x, -0.456, -0.03), (0.035, 0.013, 0.085), dark, head)
    oval('EyeGlint', (x - 0.022, -0.467, 0.03), (0.022, 0.009, 0.033), white, head)
    brow = box('DeterminedBrow', (x, -0.397, 0.175), (0.23, 0.055, 0.065), hair, head, 0.025)
    brow.rotation_euler[1] = -sign * 0.25
line('Frown', [(-0.13, -0.376, -0.34), (-0.07, -0.404, -0.31), (0, -0.415, -0.30), (0.07, -0.404, -0.31), (0.13, -0.376, -0.34)], 0.018, iris, head)
for side, x in [('L', 0.32), ('R', -0.32)]:
    arm = pivot('Arm_' + side, (x, 0, 0.78), hero)
    box('Sleeve', (0, 0, -0.08), (0.19, 0.25, 0.22), shirt, arm, 0.045)
    oval('Hand', (0, -0.01, -0.255), (0.098, 0.115, 0.13), skin, arm)
    leg = pivot('Leg_' + side, (x * 0.42, 0, 0.43), hero)
    box('Trouser', (0, 0, -0.11), (0.21, 0.25, 0.24), pants, leg, 0.035)
    box('Boot', (0, -0.045, -0.31), (0.235, 0.35, 0.24), boots, leg, 0.045)
sword = pivot('Sword', (0, -0.05, -0.255), bpy.data.objects['Arm_R'])
box('SwordGrip', (0, -0.08, 0), (0.075, 0.24, 0.085), boots, sword, 0.01)
box('SwordGuard', (0, -0.23, 0), (0.27, 0.07, 0.09), gold, sword, 0.015)
box('SwordBlade', (0, -0.61, 0), (0.105, 0.72, 0.06), steel, sword, 0.015)
box('SwordPoint', (0, -1.02, 0), (0.075, 0.16, 0.05), steel, sword, 0.015)

enemy = pivot('EnemyRoot', (0, 0, 0))
oval('RedBody', (0, 0, 0.49), (0.5, 0.355, 0.44), red, enemy)
for sign in [-1, 1]:
    bpy.ops.mesh.primitive_cone_add(vertices=10, radius1=0.095, radius2=0, depth=0.28)
    o = finish(bpy.context.object, 'Horn', (sign * 0.30, 0, 0.94), (1, 1, 1), horn, enemy)
    o.rotation_euler[1] = sign * 0.18
    oval('EnemyEye', (sign * 0.19, -0.315, 0.65), (0.14, 0.075, 0.155), white, enemy)
    oval('EnemyPupil', (sign * 0.19, -0.385, 0.65), (0.075, 0.035, 0.095), dark, enemy)
    oval('EnemyGlint', (sign * 0.19 - 0.02, -0.414, 0.69), (0.023, 0.009, 0.03), white, enemy)
    oval('Foot', (sign * 0.25, -0.04, 0.055), (0.13, 0.18, 0.055), red, enemy)
oval('OpenMouth', (0, -0.31, 0.31), (0.25, 0.065, 0.12), dark, enemy)
for sign in [-1, 1]:
    bpy.ops.mesh.primitive_cone_add(vertices=3, radius1=0.045, radius2=0, depth=0.095)
    o = finish(bpy.context.object, 'Fang', (sign * 0.13, -0.374, 0.34), (1, 0.55, 1), white, enemy)
    o.rotation_euler[0] = math.pi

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
for root in [hero, enemy]:
    for o in [root, *root.children_recursive]:
        o.select_set(True)
bpy.context.view_layer.objects.active = hero
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'cast_rubert_normal_v1.blend'))
bpy.ops.export_scene.gltf(filepath=str(OUTPUT), export_format='GLB', use_selection=True,
                         export_yup=True, export_apply=True, export_animations=False,
                         export_cameras=False, export_lights=False)
print('CAST_READY', OUTPUT, OUTPUT.stat().st_size)
