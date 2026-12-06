"""GLB を Blender で4方向（正面・斜め・横・後ろ）から同じ光で描き出す。元の絵や三面図と並べて比べるため。

使い方（どちらでも）:
  blender --background --factory-startup --python .agents/skills/myhero-3d/scripts/render_turn.py -- モデル.glb 出力フォルダ [解像度=700] [samples=48]
  python render_turn.py モデル.glb 出力フォルダ [解像度]   … pip の bpy（Blender の Python 版）で動かすとき

出力: front.png / q34.png / side.png / back.png
- カメラは遠近なし（三面図と同じ見え方）。足元が下・高さで画面に収める
- 色の画像が無いモデルは、形が見やすい明るい灰色で描く
- 光はやわらかい主光＋補助光＋ふちの光（強すぎると凹凸が白く飛ぶので、この強さにした）。
  これは「形を比べるための撮り方」で、ゲーム用の仕上げの光ではない
- 正面の向きはモデルによって違う。描き出して正面が横を向いていたら、モデル側を回すか、views の角度をずらす
"""
import math
import sys

import bpy
from mathutils import Vector

argv = sys.argv[sys.argv.index('--') + 1:] if '--' in sys.argv else sys.argv[1:]
glb, outdir = argv[0], argv[1]
res = int(argv[2]) if len(argv) > 2 else 700
samples = int(argv[3]) if len(argv) > 3 else 48

bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=glb)
objs = [o for o in bpy.context.scene.objects if o.type == 'MESH']
mn = Vector((1e9,) * 3)
mx = Vector((-1e9,) * 3)
for o in objs:
    for c in o.bound_box:
        w = o.matrix_world @ Vector(c)
        mn = Vector(map(min, mn, w))
        mx = Vector(map(max, mx, w))
ctr = (mn + mx) / 2
H = mx.z - mn.z
for o in objs:
    o.location -= Vector((ctr.x, ctr.y, mn.z))
print('大きさ', [round(v, 3) for v in (mx - mn)])

has_tex = any(n.type == 'TEX_IMAGE' for o in objs for s in o.material_slots
              if s.material and s.material.use_nodes for n in s.material.node_tree.nodes)
if not has_tex:
    m = bpy.data.materials.new('clay')
    m.use_nodes = True
    bsdf = m.node_tree.nodes['Principled BSDF']
    bsdf.inputs['Base Color'].default_value = (0.82, 0.80, 0.77, 1)
    bsdf.inputs['Roughness'].default_value = 0.45
    for o in objs:
        o.data.materials.clear()
        o.data.materials.append(m)
    print('色の画像なし → 灰色で描く')
for o in objs:
    for p in o.data.polygons:
        p.use_smooth = True

sc = bpy.context.scene
sc.render.engine = 'CYCLES'
sc.cycles.samples = samples
sc.cycles.device = 'CPU'
try:
    sc.cycles.use_denoising = True
except Exception:
    pass
sc.render.resolution_x = sc.render.resolution_y = res
sc.view_settings.view_transform = 'AgX'
wd = bpy.data.worlds.new('w')
sc.world = wd
wd.use_nodes = True
wd.node_tree.nodes['Background'].inputs['Color'].default_value = (0.20, 0.20, 0.21, 1)
wd.node_tree.nodes['Background'].inputs['Strength'].default_value = 0.25


def area(name, loc, energy, size):
    L = bpy.data.lights.new(name, 'AREA')
    L.energy = energy
    L.size = size
    ob = bpy.data.objects.new(name, L)
    sc.collection.objects.link(ob)
    ob.location = loc
    d = Vector((0, 0, H * 0.55)) - ob.location
    ob.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()


area('key', (-1.6 * H, -2.0 * H, 1.8 * H), 260 * H * H, 1.2 * H)
area('fill', (2.0 * H, -1.5 * H, 0.9 * H), 70 * H * H, 2.0 * H)
area('rim', (0.5 * H, 2.2 * H, 1.6 * H), 260 * H * H, 1.0 * H)
cam_d = bpy.data.cameras.new('cam')
cam_d.type = 'ORTHO'
cam_d.ortho_scale = H * 1.15
cam = bpy.data.objects.new('cam', cam_d)
sc.collection.objects.link(cam)
sc.camera = cam
views = {'front': 0, 'q34': 40, 'side': 90, 'back': 180}
for name, deg in views.items():
    a = math.radians(deg)
    r = 6 * H
    cam.location = (r * math.sin(a), -r * math.cos(a), H * 0.5)
    d = Vector((0, 0, H * 0.5)) - cam.location
    cam.rotation_euler = d.to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = f'{outdir}/{name}.png'
    bpy.ops.render.render(write_still=True)
print('描き出し完了', outdir)
