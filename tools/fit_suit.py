# Fit a MakeHuman suit (.obj) onto a baked Snow-family bust (.glb) and export a new .glb.
import bpy, sys, json, math, bmesh
from mathutils import Vector, Matrix
A = json.loads(sys.argv[-1])
def sleeve_sides(me):
    """Sleeves are their own UV islands that sit off to one side. Returns {vertex index: 'L'|'R'}."""
    import bmesh as _bm
    from collections import defaultdict
    b2 = _bm.new(); b2.from_mesh(me); uvl = b2.loops.layers.uv.active; F = list(b2.faces)
    key = lambda l: (l.vert.index, round(l[uvl].uv.x, 5), round(l[uvl].uv.y, 5))
    adj = defaultdict(list)
    for f in F:
        for l in f.loops: adj[key(l)].append(f.index)
    seen = set(); side_of = {}
    for f in F:
        if f.index in seen: continue
        st = [f.index]; seen.add(f.index); comp = []
        while st:
            i = st.pop(); comp.append(i)
            for l in F[i].loops:
                for j in adj[key(l)]:
                    if j not in seen: seen.add(j); st.append(j)
        vs = {v.index for i in comp for v in F[i].verts}
        xs = [me.vertices[i].co.x for i in vs]
        if (min(xs) > 0.1 or max(xs) < -0.1) and max(abs(x) for x in xs) > 0.3:
            for i in vs: side_of[i] = 'L' if xs[0] > 0 else 'R'
    b2.free()
    return side_of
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
if A.get('sleeve_wrap'):   # tighten sleeves onto the arms so bent arms don't show wide open tubes
    sd = sleeve_sides(me); g = suit.vertex_groups.new(name='sleeve')
    for i in sd:
        z = me.vertices[i].co.z; w = min(1, max(0, (top - 0.10 - z) / 0.10))   # fade out toward the shoulder seam
        if w > 0: g.add([i], w, 'REPLACE')
    m = suit.modifiers.new('sleeve', 'SHRINKWRAP'); m.target = torso; m.wrap_method = 'NEAREST_SURFACEPOINT'; m.wrap_mode = 'OUTSIDE_SURFACE'; m.offset = A['sleeve_wrap']; m.vertex_group = 'sleeve'
sm = suit.modifiers.new('smooth', 'CORRECTIVE_SMOOTH'); sm.factor = 0.5; sm.iterations = 4
bpy.context.view_layer.objects.active = suit
for m in list(suit.modifiers): bpy.ops.object.modifier_apply(modifier=m.name)
for p in me.polygons: p.use_smooth = True
mat = bpy.data.materials.new('W_suit'); mat.use_nodes = True; nt = mat.node_tree; bs = nt.nodes['Principled BSDF']
im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(A['tex']); nt.links.new(im.outputs['Color'], bs.inputs['Base Color'])
bs.inputs['Roughness'].default_value = 0.7
me.materials.clear(); me.materials.append(mat)
arm = next((o for o in bpy.data.objects if o.type == 'ARMATURE'), None)
if arm:   # skinned base: give the suit the body's bone weights (nearest skin) so it bends with the arms
    from mathutils import kdtree
    # weight sources: skin (arms, hands, neck) and Snow's shirt (the torso; the body is masked out under it)
    pts, bvw = [], []
    for src in [bpy.data.objects['S_body'], bpy.data.objects['S_shirt']]:
        nm = [g.name for g in src.vertex_groups]
        for v in src.data.vertices:
            pts.append(src.matrix_world @ v.co); bvw.append({nm[g.group]: g.weight for g in v.groups})
    kd = kdtree.KDTree(len(pts))
    for i, p in enumerate(pts): kd.insert(p, i)
    kd.balance()
    names = sorted({n for d in bvw for n in d})
    vg = {n: suit.vertex_groups.new(name=n) for n in names}
    side_of = sleeve_sides(me)
    ARMB = ('Shoulder', 'UpperArm', 'Forearm', 'Wrist')
    def allowed(n, vi):
        sd = side_of.get(vi)
        if sd: return any(k in n for k in ARMB) and n.endswith('.' + sd)
        return not any(k in n for k in ('UpperArm', 'Forearm', 'Wrist'))
    print('sleeve verts', len(side_of))
    for v in me.vertices:
        acc = {}; tot = 0
        for co, i, d in kd.find_n(v.co, 6):
            k = 1 / (d + 1e-4); tot += k
            for n, w in bvw[i].items():
                if allowed(n, v.index): acc[n] = acc.get(n, 0) + w * k
        t2 = sum(acc.values())
        if t2 <= 0: acc = {'DEF-Chest': 1.0}; t2 = 1.0
        for n, w in acc.items():
            if w / t2 > 1e-3: vg[n].add([v.index], w / t2, 'REPLACE')
    suit.parent = arm; m = suit.modifiers.new('Armature', 'ARMATURE'); m.object = arm
if 'body_cut' in A:  # remove skin (head/neck and body) hidden under the suit so it cannot poke through the collar
    zc = top - A['body_cut']
    for sk in [o for o in (bpy.data.objects.get('S_head'), torso) if o]:
        bm = bmesh.new(); bm.from_mesh(sk.data)
        dl = bm.verts.layers.deform.active
        hand = set()
        if dl is not None:
            wi = [g.index for g in sk.vertex_groups if 'Wrist' in g.name]
            hand = {v.index for v in bm.verts if sum(v[dl].get(i, 0) for i in wi) > 0.3}
        bmesh.ops.delete(bm, geom=[v for v in bm.verts if (sk.matrix_world @ v.co).z < zc and v.index not in hand], context='VERTS'); bm.to_mesh(sk.data); bm.free()
if A.get('drop_shirt', True): shirt.hide_render = True; bpy.data.objects.remove(shirt, do_unlink=True)
bpy.ops.export_scene.gltf(filepath=A['out'], export_format='GLB', export_morph=True, export_morph_normal=True, export_yup=True, export_image_format='JPEG')
print('SUIT OK', len(me.vertices))
