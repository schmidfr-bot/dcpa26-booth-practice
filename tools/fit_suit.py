# Fit a MakeHuman suit (.obj) onto a baked Snow-family bust (.glb) and export a new .glb.
import bpy, sys, json, math, bmesh
from mathutils import Vector, Matrix
A = json.loads(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
bpy.ops.import_scene.gltf(filepath=A['base'])
body = [o for o in bpy.data.objects if o.type == 'MESH']
shirt = bpy.data.objects['S_shirt']; torso = bpy.data.objects['S_body']
def pts(o): return [o.matrix_world @ v.co for v in o.data.vertices]
sp = pts(shirt)
top = max(v.z for v in sp)
band = [v for v in sp if top - 0.10 < v.z < top - 0.05]
sh_w = max(v.x for v in band) - min(v.x for v in band)
chest = [v for v in sp if 1.22 < v.z < 1.30 and abs(v.x) < 0.12]
ch_d = max(v.y for v in chest) - min(v.y for v in chest); ch_y = (max(v.y for v in chest) + min(v.y for v in chest)) / 2
print('snow neck top', round(top,3), 'shoulder width', round(sh_w,3), 'chest depth', round(ch_d,3))
bpy.ops.wm.obj_import(filepath=A['suit'])
suit = [o for o in bpy.context.selected_objects][0]; suit.name = 'S_suit'
me = suit.data; me.transform(suit.matrix_world); suit.matrix_world = Matrix()
me.transform(Matrix.Scale(0.1, 4))
vs = [v.co for v in me.vertices]
stop = max(v.z for v in vs)
sband = [v for v in vs if stop - 0.10 < v.z < stop - 0.05]
s_w = max(v.x for v in sband) - min(v.x for v in sband)
schest = [v for v in vs if stop - 0.26 < v.z < stop - 0.18 and abs(v.x) < 0.12]
s_d = max(v.y for v in schest) - min(v.y for v in schest); s_y = (max(v.y for v in schest) + min(v.y for v in schest)) / 2
kx = sh_w / s_w * A.get('loose', 1.04); ky = ch_d / s_d * A.get('loose', 1.04); kz = A.get('kz', kx)
for v in me.vertices:
    v.co = Vector(((v.co.x) * kx, (v.co.y - s_y) * ky + ch_y, (v.co.z - stop) * kz + top + A.get('dz', 0.0)))
# arms: MakeHuman rests at ~48 deg down; Snow's posed arms hang lower. Rotate sleeves about the shoulder.
ang = math.radians(A.get('arm_deg', 22)); px = A.get('shoulder_x', 0.15); pz = top - A.get('shoulder_dz', 0.06)
for v in me.vertices:
    ax = abs(v.co.x)
    t = min(1, max(0, (ax - (px - 0.04)) / 0.08)); w = t * t * (3 - 2 * t)
    if w <= 0: continue
    s = 1 if v.co.x > 0 else -1
    rx, rz = ax - px, v.co.z - pz; a = -ang * w
    nx = rx * math.cos(a) - rz * math.sin(a); nz = rx * math.sin(a) + rz * math.cos(a)
    v.co.x = s * (px + nx); v.co.z = pz + nz
vv=[v.co for v in me.vertices]; print('suit after fit min', [round(min(v[i] for v in vv),3) for i in range(3)], 'max', [round(max(v[i] for v in vv),3) for i in range(3)], 'stop', round(stop,3), 's_w', round(s_w,3), 'k', round(kx,2), round(ky,2))
# crop to the bust
bm = bmesh.new(); bm.from_mesh(me)
bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < A.get('zcut', 1.02)], context='VERTS'); bm.to_mesh(me); bm.free()
# push any part that sinks into the body back outside it
tgt = [] if A.get('nowrap') else [shirt]
for t in tgt:
    m = suit.modifiers.new('sw_' + t.name, 'SHRINKWRAP'); m.target = t; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'OUTSIDE_SURFACE'; m.offset = A.get('gap', 0.006)
sm = suit.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); sm.factor = 0.5; sm.iterations = 4
bpy.context.view_layer.objects.active = suit
for m in list(suit.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
for p in me.polygons: p.use_smooth = True
mat = bpy.data.materials.new('W_suit'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(A['tex']); nt.links.new(im.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = 0.7
me.materials.clear(); me.materials.append(mat)
if 'body_cut' in A:  # remove skin (head/neck and body) hidden under the suit so it cannot poke through the collar
    zc = top - A['body_cut']
    for sk in [o for o in (bpy.data.objects.get('S_head'), torso) if o]:
        bm = bmesh.new(); bm.from_mesh(sk.data)
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (sk.matrix_world @ v.co).z < zc], context='VERTS'); bm.to_mesh(sk.data); bm.free()
if A.get('drop_shirt', True): shirt.hide_render = True; bpy.data.objects.remove(shirt, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=A['out'], export_format='GLB', export_morph=True, export_morph_normal=True, export_yup=True, export_image_format='JPEG')
print('SUIT OK', len(me.vertices))
