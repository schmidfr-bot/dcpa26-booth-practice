# Fit a MakeHuman hair (.obj, alpha cards) onto a Snow-family bust (.glb); replaces S_hair_base.
import bpy, sys, json, os
from mathutils import Vector, Matrix
A = json.loads(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=A['base'])
import math
base = bpy.data.objects['S_hair_base']
bp = [base.matrix_world @ v.co for v in base.data.vertices]
best = None
for i in range(40):  # widest band of the scalp below the sculpted top = skull equator
    z = 1.60 + i * 0.004
    b = [v for v in bp if abs(v.z - z) < 0.004]
    if len(b) > 20:
        w = max(v.x for v in b) - min(v.x for v in b)
        if not best or w > best[0]: best = (w, z, b)
w, zw, b = best
hp2 = [head.matrix_world @ v.co for v in head.data.vertices] if (head := bpy.data.objects.get('S_head')) else []
yb = [v for v in bp + hp2 if abs(v.z - (zw + 0.035)) < 0.006]
y0 = min(v.y for v in yb); y1 = max(v.y for v in yb)
C = Vector((0, (y0 + y1) / 2, zw)); R = Vector((w / 2, (y1 - y0) / 2 * 1.05, w / 2 * A.get('rz_k', 1.43)))
if 'c' in A: C = Vector(A['c'])
if 'r' in A: R = Vector(A['r'])
print('skull C', [round(x, 3) for x in C], 'R', [round(x, 3) for x in R])
# flatten Snow's sculpted hair into a smooth scalp: pull anything outside the skull ellipsoid onto it
MW = base.matrix_world; MI = MW.inverted()
def proj(co):
    w = MW @ co
    if w.z < C.z + A.get('scalp_dz', 0.03): return co
    d = w - C; e = math.sqrt((d.x / R.x) ** 2 + (d.y / R.y) ** 2 + (d.z / R.z) ** 2)
    return MI @ (C + d / e) if e > 1 else co
for v in base.data.vertices: v.co = proj(v.co.copy())
if base.data.shape_keys:
    for kb in base.data.shape_keys.key_blocks:
        for p in kb.data: p.co = proj(p.co.copy())
top = C.z + R.z; D = A.get('band', 0.06)
f = math.sqrt(1 - ((R.z - D) / R.z) ** 2)
hw = 2 * R.x * f; hd = 2 * R.y * f; hy = C.y
print('scalp top', round(top, 3), 'band w', round(hw, 3), 'd', round(hd, 3))
bpy.ops.wm.obj_import(filepath=A['hair'])
hair = bpy.context.selected_objects[0]; hair.name = 'S_hair2'
me = hair.data; me.transform(hair.matrix_world); hair.matrix_world = Matrix(); me.transform(Matrix.Scale(0.1, 4))
vs = [v.co for v in me.vertices]
htop = max(v.z for v in vs)
# hair inner shell at the same height below its top as the head band
hb = [v for v in vs if abs(v.z - (htop - D)) < 0.012] or vs
sw = max(v.x for v in hb) - min(v.x for v in hb); sd = max(v.y for v in hb) - min(v.y for v in hb); sy = (max(v.y for v in hb) + min(v.y for v in hb)) / 2
kx = hw / sw * A.get('sx', 1.08); ky = hd / sd * A.get('sy', 1.08); kz = A.get('sz', (kx + ky) / 2)
print('hair band w', round(sw, 3), 'd', round(sd, 3), 'k', round(kx, 2), round(ky, 2), round(kz, 2))
for v in me.vertices:
    v.co = Vector((v.co.x * kx, (v.co.y - sy) * ky + hy + A.get('dy', 0.0), (v.co.z - htop) * kz + top + A.get('dz', 0.01)))
for p in me.polygons: p.use_smooth = True
tex = A['tex']
mat = bpy.data.materials.new('W_hair2'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(tex)
nt.links.new(im.outputs['Color'], bs.inputs['Base Color']); nt.links.new(im.outputs['Alpha'], bs.inputs['Alpha'])
bs.inputs['Roughness'].default_value = 0.6
mat.blend_method = 'CLIP' if hasattr(mat, 'blend_method') else None
try: mat.surface_render_method = 'DITHERED'
except Exception: pass
mat.use_backface_culling = False
me.materials.clear(); me.materials.append(mat)
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
if arm:   # skinned base: hair follows the head bone
    g = hair.vertex_groups.new(name='DEF-Head'); g.add(list(range(len(me.vertices))), 1.0, 'REPLACE')
    hair.parent = arm; m = hair.modifiers.new('Armature', 'ARMATURE'); m.object = arm
bpy.ops.export_scene.gltf(filepath=A['out'], export_format='GLB', export_morph=True, export_morph_normal=True, export_yup=True, export_image_format='AUTO')
print('HAIR OK', len(me.vertices))
