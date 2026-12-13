# Bake Snow's face-rig poses into shape keys AND keep a light upper-body skeleton (spine, neck, head, arms, hands)
# so the page can move his arms. Exports a waist-up model (.glb) with skin + shape keys.
import bpy, bmesh, sys, mathutils
bpy.context.preferences.system.use_gpu_subdivision = False
SRC, OUT, TEX = sys.argv[-3], sys.argv[-2], sys.argv[-1]
bpy.ops.wm.open_mainfile(filepath=SRC, load_ui=False)
rig = bpy.data.objects['RIG-Snow']
PARTS = {  # object -> (subdivision level, export material)
 'GEO-snow-head': (1, 'skin'), 'GEO-snow-body': (1, 'skin'), 'GEO-snow-shirt': (1, 'shirt'),
 'GEO-snow-hair_base': (1, 'hair'), 'GEO-snow-eyebrows': (1, 'hair'), 'GEO-snow-eyes': (1, 'eyes'),
 'GEO-snow-teeth_upper': (0, 'teeth'), 'GEO-snow-teeth_lower': (0, 'teeth'),
 'GEO-snow-gums_upper': (0, 'gums'), 'GEO-snow-gums_lower': (0, 'gums'), 'GEO-snow-tongue': (0, 'tongue'),
}
ZCUT = 0.62
sc = bpy.context.scene; sc.render.use_simplify = False
for c in bpy.data.collections: c.hide_viewport = False
def _unexclude(lc):
    lc.exclude = False; lc.hide_viewport = False
    for ch in lc.children: _unexclude(ch)
_unexclude(bpy.context.view_layer.layer_collection)
for o in bpy.data.objects: o.hide_viewport = False
for o in bpy.data.objects:   # evaluate as the final render does (the file turns some deformers off in the viewport for speed)
    for m in getattr(o, 'modifiers', []):
        if m.show_render and not m.show_viewport: m.show_viewport = True
for n, (lv, _) in PARTS.items():
    try: bpy.data.objects[n].driver_remove('modifiers["Subdivision"].levels')
    except Exception: pass
    for m in bpy.data.objects[n].modifiers:
        if m.type == 'SUBSURF': m.levels = lv; m.show_viewport = True
SNAP = {pb.name: (pb.location.copy(), pb.rotation_quaternion.copy(), pb.rotation_euler.copy(), pb.scale.copy()) for pb in rig.pose.bones}
def reset():   # back to the pose saved in the file (not identity: helper bones carry set-up values)
    for pb in rig.pose.bones:
        l, q, e, sc = SNAP[pb.name]; pb.location = l; pb.rotation_quaternion = q; pb.rotation_euler = e; pb.scale = sc
P = rig.pose.bones['Properties']; P['ik_left_upperarm'] = 0.0; P['ik_right_upperarm'] = 0.0
ARM = float(sys.argv[-4]) if len(sys.argv) > 4 and sys.argv[-4].replace('.', '', 1).replace('-', '', 1).isdigit() else 1.25
def arms_down():
    rig.pose.bones['FK-UpperArm.L'].rotation_euler = (0, 0, -ARM); rig.pose.bones['FK-UpperArm.R'].rotation_euler = (0, 0, ARM)
def pose(action=None, jaw=0.0, keep_jaw=False):
    reset(); arms_down()
    for d in ('Eyemask Default', 'Mouth Default'):
        a = bpy.data.actions[d]; rig.pose.apply_pose_from_action(a, evaluation_time=a.frame_range[0])
    if action:
        a = bpy.data.actions[action]; rig.pose.apply_pose_from_action(a, evaluation_time=a.frame_range[0])
    J = rig.pose.bones['Jaw']
    if not keep_jaw: J.location = SNAP['Jaw'][0]; J.rotation_euler = SNAP['Jaw'][2]
    if jaw: J.rotation_euler.x += jaw
    bpy.context.view_layer.update()
    dg = bpy.context.evaluated_depsgraph_get()
    out = {}
    for n in PARTS:
        o = bpy.data.objects[n]; e = o.evaluated_get(dg)
        out[n] = [o.matrix_world @ v.co for v in e.data.vertices]
    return out
POSES = {
 'jawOpen':   dict(jaw=0.30),
 'mouthWide': dict(action='Mouth Teethsmile'),
 'mouthRound':dict(action='Mouth Oo'),
 'mouthPress':dict(action='Mouth Compressed'),
 'mouthFV':   dict(action='Mouth Ff'),
 'blink':     dict(action='Eyemask Closed'),
 'smile':     dict(action='Mouth Opensmile'),
 'frown':     dict(action='Mouth Teethfrown'),
 'browAngry': dict(action='Eyemask Angry'),
 'browSad':   dict(action='Eyemask Sad'),
 'browSkeptic': dict(action='Eyemask Cocky'),
 'squint':    dict(action='Eyemask Compressed'),
 'browUp':    dict(action='Eyemask Scared'),
 'relax':     dict(action='Eyemask Relaxed'),
}
rest = pose()
KEEP = ['DEF-Spine','DEF-RibCage','DEF-Chest','DEF-Neck','DEF-Head'] + [f'DEF-{b}.{s}' for s in 'LR' for b in ('Shoulder','UpperArm_1','UpperArm_2','Forearm_1','Forearm_2','Wrist')]
PARENT = {'DEF-RibCage':'DEF-Spine','DEF-Chest':'DEF-RibCage','DEF-Neck':'DEF-Chest','DEF-Head':'DEF-Neck'}
for s_ in 'LR':
    ch = ['DEF-Chest'] + [f'DEF-{b}.{s_}' for b in ('Shoulder','UpperArm_1','UpperArm_2','Forearm_1','Forearm_2','Wrist')]
    for a, b in zip(ch, ch[1:]): PARENT[b] = a
BONEM = {n: (rig.matrix_world @ rig.pose.bones[n].matrix.copy(), rig.pose.bones[n].length) for n in KEEP}
baked = {k: pose(**v) for k, v in POSES.items()}
# build clean export objects from the evaluated rest meshes
dg = bpy.context.evaluated_depsgraph_get()
pose(); dg = bpy.context.evaluated_depsgraph_get()
col = bpy.data.collections.new('EXPORT'); bpy.context.scene.collection.children.link(col)
def mat(name):
    m = bpy.data.materials.get('W_' + name)
    if m: return m
    m = bpy.data.materials.new('W_' + name); m.use_nodes = True
    nt = m.node_tree; bs = nt.nodes['Principled BSDF']
    tex = {'skin': 'skin.jpg', 'hair': 'hair.jpg', 'shirt': 'shirt.jpg', 'eyes': 'eyes.jpg'}.get(name)
    if tex:
        im = nt.nodes.new('ShaderNodeTexImage'); im.image = bpy.data.images.load(TEX + '/' + tex)
        nt.links.new(im.outputs['Color'], bs.inputs['Base Color'])
    else:
        bs.inputs['Base Color'].default_value = {'teeth': (0.85, 0.82, 0.76, 1), 'gums': (0.55, 0.22, 0.24, 1), 'tongue': (0.6, 0.25, 0.27, 1)}[name]
    if name == 'shirt':
        nm = nt.nodes.new('ShaderNodeTexImage'); nm.image = bpy.data.images.load(TEX + '/shirt_n.jpg'); nm.image.colorspace_settings.name = 'Non-Color'
        nmap = nt.nodes.new('ShaderNodeNormalMap'); nt.links.new(nm.outputs['Color'], nmap.inputs['Color']); nt.links.new(nmap.outputs['Normal'], bs.inputs['Normal'])
    bs.inputs['Roughness'].default_value = {'eyes': 0.25, 'teeth': 0.35}.get(name, 0.6)
    return m
def remap(name):
    if name in KEEP: return name
    if not name.startswith('DEF-'): return None
    side = '.L' if name.endswith('.L') else '.R' if name.endswith('.R') else ''
    if 'Finger' in name: return 'DEF-Wrist' + side
    if any(k in name for k in ('Thigh', 'Knee', 'Foot', 'Toes', 'Hip')): return 'DEF-Spine'
    return 'DEF-Head'   # face bones
new_objs = []
for n, (lv, mname) in PARTS.items():
    o = bpy.data.objects[n]; e = o.evaluated_get(dg)
    me = bpy.data.meshes.new_from_object(e, preserve_all_data_layers=True, depsgraph=dg)
    me.transform(o.matrix_world)
    assert len(me.vertices) == len(rest[n]), n
    me.materials.clear(); me.materials.append(mat(mname))
    for p in me.polygons: p.material_index = 0
    if mname == 'skin':   # UDIM tiles 1001-1003 -> one 3x1 atlas
        uv = me.uv_layers['UVMap']
        for d in uv.data: d.uv = (d.uv.x / 3.0, d.uv.y - int(d.uv.y) if d.uv.y >= 1 else d.uv.y)
    for l in list(me.uv_layers):
        if l.name != 'UVMap': me.uv_layers.remove(l)
    # crop to the bust first, remembering each kept vertex's original index (bmesh + shape keys don't mix)
    bm = bmesh.new(); bm.from_mesh(me)
    lay = bm.verts.layers.int.new('orig')
    for v in bm.verts: v[lay] = v.index
    bmesh.ops.delete(bm, geom=[v for v in bm.verts if v.co.z < ZCUT], context='VERTS')
    bm.verts.index_update(); keep = [v[lay] for v in bm.verts]
    bm.verts.layers.int.remove(lay); bm.to_mesh(me); bm.free()
    if len(me.vertices) == 0: continue
    ob = bpy.data.objects.new(n.replace('GEO-snow-', 'S_').replace('-', '_'), me); col.objects.link(ob)
    ob.shape_key_add(name='Basis')
    for k in POSES:
        co = [baked[k][n][i] for i in keep]; base = [rest[n][i] for i in keep]
        if max((a - b).length for a, b in zip(co, base)) < 1e-5: continue
        kb = ob.shape_key_add(name=k, from_mix=False); kb.value = 0.0
        for i, c in enumerate(co): kb.data[i].co = c
    for p in me.polygons: p.use_smooth = True
    # weights: original deform groups -> the kept skeleton (parts with no groups follow the head)
    src = o.vertex_groups; names = {g.index: g.name for g in src}
    W = [dict() for _ in keep]
    dvs = [v.groups for v in me.vertices]
    for i, gs in enumerate(dvs):
        for g in gs:
            nm = remap(names.get(g.group, ''))
            if nm and g.weight > 0: W[i][nm] = W[i].get(nm, 0) + g.weight
    for gname in list(ob.vertex_groups): ob.vertex_groups.remove(gname)
    vg = {n: ob.vertex_groups.new(name=n) for n in KEEP}
    for i, w in enumerate(W):
        t = sum(w.values())
        if t <= 0: vg['DEF-Head'].add([i], 1.0, 'REPLACE'); continue
        for n, x in w.items(): vg[n].add([i], x / t, 'REPLACE')
    new_objs.append(ob)
for o in list(bpy.data.objects):
    if o not in new_objs: bpy.data.objects.remove(o, do_unlink=True)
for o in new_objs: print(o.name, len(o.data.vertices), [k.name for k in o.data.shape_keys.key_blocks][1:] if o.data.shape_keys else [])
arm = bpy.data.armatures.new('SnowRig'); ao = bpy.data.objects.new('Rig', arm); col.objects.link(ao)
bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
for n in KEEP:
    eb = arm.edit_bones.new(n); M, L = BONEM[n]; eb.head = (0, 0, 0); eb.tail = (0, L, 0); eb.matrix = M
for n, p in PARENT.items(): arm.edit_bones[n].parent = arm.edit_bones[p]
bpy.ops.object.mode_set(mode='OBJECT')
for ob in new_objs:
    ob.parent = ao; md = ob.modifiers.new('Armature', 'ARMATURE'); md.object = ao
bpy.ops.export_scene.gltf(filepath=OUT, export_format='GLB', export_morph=True, export_morph_normal=True, export_yup=True, export_image_format='JPEG', export_extras=True, export_skins=True, export_animations=False)
print('BAKE OK')
