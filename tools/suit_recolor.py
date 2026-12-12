# Make a professional suit texture: solid tie with subtle stripe, orange fill -> shirt white, optional jacket tint.
import sys, json
from PIL import Image
import numpy as np
A = json.loads(sys.argv[1])
im = np.asarray(Image.open(A['src']).convert('RGB')).astype(np.float32)
H, W, _ = im.shape
yy, xx = np.mgrid[0:H, 0:W]
r, g, b = im[..., 0], im[..., 1], im[..., 2]
orange = (r > 200) & (g > 120) & (g < 220) & (b < 80)
region = (xx > 0.75 * W) & (yy > 0.21 * H) & (yy < 0.57 * H)
region = (xx > 0.76 * W) & (xx < 0.995 * W) & (yy > 0.225 * H) & (yy < 0.555 * H)
tie = np.zeros_like(region)
for y in range(H):
    xs = np.where(region[y] & ~orange[y])[0]
    if len(xs): tie[y, xs.min():xs.max() + 1] = True
orange = orange | ((xx > 0.75 * W) & (yy > 0.21 * H) & (yy < 0.57 * H) & ~tie & (r > 150))
shirt = np.array([236, 236, 238], np.float32)
im[orange] = shirt
tc = np.array(A.get('tie', [30, 45, 90]), np.float32)
lum = (r * 0.3 + g * 0.59 + b * 0.11) / 255.0
stripe = ((xx + yy) // A.get('stripe_px', 14)) % 2
shade = 0.9 + 0.1 * stripe + 0.0 * lum
sc = np.array(A.get('stripe', None) or tc, np.float32)
col = np.where(stripe[..., None] == 1, tc, sc) if A.get('stripe') else np.broadcast_to(tc, im.shape) * shade[..., None]
im[tie] = col[tie]
if 'jacket' in A:  # tint the dark cloth, keeping the pinstripe detail
    dark = ~region & ~orange & (lum < 0.45) & (lum > 0.02) & (yy > 0.0)
    gain = np.array(A['jacket'], np.float32) / 50.0
    im[dark] = np.clip(im[dark] * gain, 0, 255)
Image.fromarray(np.clip(im, 0, 255).astype(np.uint8)).save(A['out'], quality=92)
print('ok', A['out'], int(tie.sum()), int(orange.sum()))
