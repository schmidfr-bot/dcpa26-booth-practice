# Make a variant of a pilot character: warp face regions (all shape keys too), swap parts, export glb.
import bpy, sys, json, math, re
from mathutils import Vector
args = json.loads(sys.argv[-1])
bpy.ops.wm.read_factory_settings(use_empty=True)
def imp(path):
    before = set(bpy.data.objects)
    bpy.ops.import_scene.gltf(filepath=path)
    return [o for o in bpy.data.objects if o not in before]
base = imp(args['base'])
import fnmatch
def match(n, pats): return any(fnmatch.fnmatch(n, p) for p in pats)
for o in list(bpy.data.objects):
    if match(o.name, args.get('remove', [])): bpy.data.objects.remove(o, do_unlink=True)
# borrow parts from other pilot models (same head topology, so they fit)
for src, names in args.get('borrow', {}).items():
    new = imp(src)
    for o in new:
        if not match(o.name.split('.')[0], names): bpy.data.objects.remove(o, do_unlink=True)
        else: o.name = o.name.split('.')[0]
def smooth(e0, e1, x):
    t = min(1, max(0, (x - e0) / (e1 - e0))); return t * t * (3 - 2 * t)
def warp(p):
    p = Vector(p); q = p.copy()
    for w in args.get('warps', []):
        c = Vector(w['c']); r = w['r']; d = (p - c).length
        f = 1 - smooth(r * 0.45, r, d)
        if 'xmin' in w: f *= smooth(w['xmin'] - 0.006, w['xmin'], abs(p.x))
        if f <= 0: continue
        s = Vector(w.get('s', (1, 1, 1))); cc = Vector((math.copysign(c.x, p.x) if w.get('mirror') else c.x, c.y, c.z))
        if w.get('mirror'):
            d = (p - cc).length; f = 1 - smooth(r * 0.45, r, d)
            if 'xmin' in w: f *= smooth(w['xmin'] - 0.006, w['xmin'], abs(p.x))
            if f <= 0: continue
        rel = p - cc
        tgt = cc + Vector((rel.x * s.x, rel.y * s.y, rel.z * s.z)) + Vector(w.get('t', (0, 0, 0)))
        q += (tgt - p) * f
    return q
skip = set(args.get('nowarp', []))
for o in bpy.data.objects:
    if o.type != 'MESH' or o.name in skip: continue
    me = o.data
    if me.shape_keys:
        for kb in me.shape_keys.key_blocks:
            for i, pt in enumerate(kb.data): pt.co = warp(pt.co)
        for v, pt in zip(me.vertices, me.shape_keys.key_blocks[0].data): v.co = pt.co
    else:
        for v in me.vertices: v.co = warp(v.co)
for mname, path in args.get('images', {}).items():   # swap a material's texture (recoloured skin, hair...)
    m = bpy.data.materials.get(mname)
    if m:
        for nd in m.node_tree.nodes:
            if nd.type == 'TEX_IMAGE' and nd.image: nd.image = bpy.data.images.load(path)
# glTF import makes duplicate materials (Name.001); point back to the base names the page knows
for o in bpy.data.objects:
    if o.type != 'MESH': continue
    for i, m in enumerate(o.data.materials):
        if m and re.search(r'\.\d{3}$', m.name):
            b = bpy.data.materials.get(m.name[:-4])
            if b: o.data.materials[i] = b
            else: m.name = m.name[:-4]
bpy.ops.export_scene.gltf(filepath=args['out'], export_format='GLB', export_extras=True, export_morph=True, export_morph_normal=True, export_materials='EXPORT', export_vertex_color='ACTIVE', export_all_vertex_colors=True, export_yup=True, export_image_format='JPEG')
print('VARIANT OK', args['out'])
