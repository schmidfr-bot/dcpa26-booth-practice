# Build one cast member end to end. usage: python3 build_char.py chars/<name>.json
import json, sys, subprocess, os
C = json.load(open(sys.argv[1])); n = C['name']; V = '/home/claude/var'; BL = '/home/claude/bl/bin/python'
HAIR = '/home/claude/assets/hair01/hair/'
def run(*a):
    r = subprocess.run(a, capture_output=True, text=True, cwd=V)
    keep = [l for l in (r.stdout + r.stderr).splitlines() if any(k in l for k in ('OK', 'rror', 'Trace', 'skull', 'ok '))]
    print('\n'.join(keep)); 
    if r.returncode: print(r.stderr[-2000:]); sys.exit(1)
os.makedirs(f'{V}/cast', exist_ok=True)
base = 'out/snow.glb'
if C.get('skin') or C.get('warps'):
    imgs = {}
    if C.get('skin'):
        run('python3', 'recolor.py', 'cast', n, ','.join(map(str, C['skin'])), C.get('hair_color', 'grey:0') if C.get('hair_color') else '30,24,20')
        imgs = {'W_skin': f'cast/{n}_skin.jpg', 'W_hair': f'cast/{n}_hair.jpg'}
    run(BL, 'variant.py', json.dumps({'base': base, 'out': f'cast/{n}_v.glb', 'images': imgs, 'warps': C.get('warps', [])}))
    base = f'cast/{n}_v.glb'
s = C.get('suit', {})
run('python3', 'suit_recolor.py', json.dumps(dict(src='snowtex/suit_tie.jpg', out=f'cast/{n}_suit.jpg', **s)))
fit = {'base': base, 'suit': '/home/claude/assets/suits01/clothes/toigo_male_suit_tie_and_jacket/jacket_tie_pants.obj', 'tex': f'{V}/cast/{n}_suit.jpg', 'out': f'cast/{n}_s.glb',
       'kz': 0.97, 'dz': 0.05, 'arm_deg': 40, 'shoulder_x': 0.19, 'loose': 1.06, 'nowrap': True, 'drop_shirt': True, 'body_cut': 0.046}
fit.update(C.get('fit', {}))
run(BL, 'fit_suit.py', json.dumps(fit))
h = C.get('hair')
out = f'cast/{n}.glb'
if h:
    run('python3', 'hair_tint.py', HAIR + h['tex'], f'{V}/cast/{n}_hairtex.png', C.get('hair_color') or 'keep')
    hp = {'base': f'cast/{n}_s.glb', 'hair': HAIR + h['obj'], 'tex': f'{V}/cast/{n}_hairtex.png', 'out': out}; hp.update(h.get('params', {}))
    run(BL, 'fit_hair.py', json.dumps(hp))
else:
    os.replace(f'{V}/cast/{n}_s.glb', f'{V}/{out}')
r = subprocess.run(['npx', 'gltf-transform', 'meshopt', f'{V}/{out}', f'/home/claude/vt/chars/{n}.glb', '--level', 'medium'], cwd='/home/claude/tools', capture_output=True, text=True)
print('BUILT', n, os.path.getsize(f'/home/claude/vt/chars/{n}.glb') // 1024, 'KB', r.stderr[-300:] if r.returncode else '')
