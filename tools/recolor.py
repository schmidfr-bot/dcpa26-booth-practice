# Recolour Snow's textures for a variant. usage: recolor.py out_dir name skin_r,g,b hair_mode
import sys, os
from PIL import Image, ImageOps, ImageStat
out, name, skin, hair = sys.argv[1:5]
T = '/home/claude/var/snowtex/'
im = Image.open(T + 'skin.jpg').convert('RGB')
mask = im.convert('L').point(lambda v: 255 if v > 12 else 0)
mean = ImageStat.Stat(im, mask).mean
tgt = [float(x) for x in skin.split(',')]
g = [t / m for t, m in zip(tgt, mean)]
chans = [c.point(lambda v, k=k: min(255, int(v * k))) for c, k in zip(im.split(), g)]
Image.merge('RGB', chans).save(f'{out}/{name}_skin.jpg', quality=88)
h = Image.open(T + 'hair.jpg').convert('RGB')
if hair.startswith('grey'):
    lvl = float(hair.split(':')[1]); gr = ImageOps.grayscale(h).point(lambda v: min(255, int(v * 1.4 + 255 * lvl)))
    Image.merge('RGB', (gr, gr, gr.point(lambda v: min(255, v + 6)))).save(f'{out}/{name}_hair.jpg', quality=88)
else:
    tg = [float(x) for x in hair.split(',')]; hm = ImageStat.Stat(h).mean; k = [t / m for t, m in zip(tg, hm)]
    Image.merge('RGB', [c.point(lambda v, kk=kk: min(255, int(v * kk))) for c, kk in zip(h.split(), k)]).save(f'{out}/{name}_hair.jpg', quality=88)
print('mean skin', [round(x) for x in mean], '->', tgt)
