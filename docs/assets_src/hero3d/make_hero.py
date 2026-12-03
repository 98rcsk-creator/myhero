"""Build the editable prototype hero and its browser GLB. Run with Blender 4.5 LTS."""
import math
from pathlib import Path

import bpy
from mathutils import Quaternion


ROOT = Path(__file__).resolve().parents[3]
SOURCE = Path(__file__).resolve().parent
OUTPUT = ROOT / 'test' / 'myhero_3d' / 'hero_block_v1.glb'
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.context.preferences.filepaths.save_version = 0


def material(name, color, metallic=0.0):
    mat = bpy.data.materials.new(name)
    mat.diffuse_color = (*color, 1)
    mat.use_nodes = True
    shader = mat.node_tree.nodes.get('Principled BSDF')
    shader.inputs['Base Color'].default_value = (*color, 1)
    shader.inputs['Roughness'].default_value = 0.78
    shader.inputs['Metallic'].default_value = metallic
    return mat


skin = material('Skin', (0.88, 0.58, 0.31))
shirt = material('Tunic', (0.035, 0.35, 0.56))
boots = material('Boots', (0.025, 0.07, 0.12))
hair = material('Hair', (0.07, 0.035, 0.025))
gold = material('Gold', (0.96, 0.57, 0.09), 0.15)
steel = material('SwordSteel', (0.69, 0.85, 0.88), 0.25)
eye = material('Eyes', (0.018, 0.028, 0.035))
white = material('EyeLight', (0.95, 0.97, 0.90))


def pivot(name, xyz, parent=None):
    obj = bpy.data.objects.new(name, None)
    bpy.context.collection.objects.link(obj)
    obj.empty_display_type = 'PLAIN_AXES'
    obj.empty_display_size = 0.12
    obj.parent = parent
    obj.location = xyz
    return obj


def box(name, size, xyz, mat, parent=None, bevel=0.025):
    bpy.ops.mesh.primitive_cube_add(size=1)
    obj = bpy.context.object
    obj.name = name
    obj.dimensions = size
    bpy.ops.object.transform_apply(location=False, rotation=False, scale=True)
    if bevel:
        modifier = obj.modifiers.new('Soft block edges', 'BEVEL')
        modifier.width = bevel
        modifier.segments = 1
        bpy.ops.object.modifier_apply(modifier=modifier.name)
        modifier = obj.modifiers.new('Weighted face normals', 'WEIGHTED_NORMAL')
        bpy.ops.object.modifier_apply(modifier=modifier.name)
    obj.data.materials.append(mat)
    obj.parent = parent
    obj.location = xyz
    return obj


hero = pivot('HeroRoot', (0, 0, 0))
box('Torso', (0.66, 0.39, 0.65), (0, 0, 1.10), shirt, hero, 0.045)
box('Belt', (0.69, 0.41, 0.10), (0, 0, 0.87), boots, hero, 0.015)
box('Buckle', (0.14, 0.05, 0.13), (0, -0.23, 0.87), gold, hero, 0.015)
box('ChestBadge', (0.17, 0.035, 0.19), (-0.16, -0.215, 1.23), gold, hero, 0.025)
head = pivot('Head', (0, 0, 1.69), hero)
box('Face', (0.63, 0.52, 0.60), (0, 0, 0), skin, head, 0.07)
box('HairCap', (0.67, 0.55, 0.19), (0, 0.015, 0.25), hair, head, 0.04)
box('HairFringe', (0.20, 0.10, 0.20), (-0.22, -0.26, 0.20), hair, head, 0.015)
tuft = box('HairTuft', (0.23, 0.27, 0.17), (0.16, 0.01, 0.38), hair, head, 0.02)
tuft.rotation_euler[1] = -0.2
for x in (-0.145, 0.145):
    box('Eye', (0.072, 0.032, 0.10), (x, -0.268, 0.035), eye, head, 0.012)
    box('EyeGlint', (0.023, 0.013, 0.028), (x-0.012, -0.29, 0.061), white, head, 0.004)
box('Smile', (0.13, 0.026, 0.025), (0, -0.273, -0.13), eye, head, 0.009)
for side, x in [('L', 0.46), ('R', -0.46)]:
    arm = pivot('Arm_'+side, (x, 0, 1.39), hero)
    box('Sleeve_'+side, (0.24, 0.34, 0.30), (0, 0, -0.11), shirt, arm, 0.025)
    box('Hand_'+side, (0.22, 0.29, 0.29), (0, -0.005, -0.39), skin, arm, 0.035)
    leg = pivot('Leg_'+side, (x*0.39, 0, 0.82), hero)
    box('Trouser_'+side, (0.26, 0.32, 0.43), (0, 0, -0.22), shirt, leg, 0.025)
    box('Boot_'+side, (0.29, 0.43, 0.30), (0, -0.045, -0.67), boots, leg, 0.035)

sword = pivot('Sword', (0, -0.05, -0.40), bpy.data.objects['Arm_R'])
sword.rotation_euler[2] = math.radians(-22)
box('SwordGrip', (0.085, 0.24, 0.09), (0, -0.08, 0), boots, sword, 0.01)
box('SwordGuard', (0.30, 0.07, 0.095), (0, -0.23, 0), gold, sword, 0.015)
box('SwordBlade', (0.12, 0.72, 0.065), (0, -0.61, 0), steel, sword, 0.018)
box('SwordPoint', (0.085, 0.16, 0.055), (0, -1.02, 0), steel, sword, 0.02)

bpy.ops.object.select_all(action='DESELECT')
for obj in [hero, *hero.children_recursive]:
    obj.select_set(True)
bpy.context.view_layer.objects.active = hero
for screen in bpy.data.screens:
    for area in screen.areas:
        if area.type == 'VIEW_3D':
            area.spaces.active.shading.color_type = 'MATERIAL'
            area.spaces.active.region_3d.view_distance = 5
            area.spaces.active.region_3d.view_location = (0, 0, 1)
            area.spaces.active.region_3d.view_rotation = Quaternion((0.858, 0.350, 0.145, 0.325)).normalized()
OUTPUT.parent.mkdir(parents=True, exist_ok=True)
bpy.ops.wm.save_as_mainfile(filepath=str(SOURCE / 'hero_block_v1.blend'))
bpy.ops.export_scene.gltf(
    filepath=str(OUTPUT), export_format='GLB', use_selection=True,
    export_yup=True, export_apply=True, export_animations=False,
    export_cameras=False, export_lights=False,
)
print('MYHERO_MODEL_READY', OUTPUT, 'bytes', OUTPUT.stat().st_size)
