# Tint a MakeHuman hair texture (keeps alpha). usage: hair_tint.py src out mode  (mode: r,g,b mean target | grey:lvl | keep)
import sys
from PIL import Image, ImageStat, ImageOps
src, out, mode = sys.argv[1:4]
im = Image.open(src).convert('RGBA'); r, g, b, a = im.split(); rgb = Image.merge('RGB', (r, g, b))
if mode.startswith('grey'):
    lvl = float(mode.split(':')[1]); gr = ImageOps.grayscale(rgb).point(lambda v: min(255, int(v * 1.3 + 255 * lvl)))
    rgb = Image.merge('RGB', (gr, gr, gr.point(lambda v: min(255, v + 5))))
elif mode != 'keep':
    tg = [float(x) for x in mode.split(',')]; m = ImageStat.Stat(rgb, a.point(lambda v: 255 if v > 128 else 0)).mean
    rgb = Image.merge('RGB', [c.point(lambda v, k=t / max(mm, 1): min(255, int(v * k))) for c, t, mm in zip(rgb.split(), tg, m)])
r, g, b = rgb.split(); o = Image.merge('RGBA', (r, g, b, a))
if o.width > 1024: o = o.resize((1024, 1024), Image.LANCZOS)
o.save(out, optimize=True)
