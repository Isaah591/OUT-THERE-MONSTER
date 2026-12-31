"""how each test shows the hide in the unbrightened night scene, beside the colour seen in the approved night picture    python c_fit.py -> analysis/fit.json"""
import colorsys, json, os, sys
import numpy as np
from c_maps import srgb, lin, Y, ROOT
from PIL import Image
g = lambda n: np.load(f'{ROOT}/work/look/{n}.npy').astype(float); out = {}


def say(name, a, k):
    m = a[k].mean(0); s = np.clip(srgb(m), 0, 1); h = colorsys.rgb_to_hsv(*s); q = srgb(a[k] @ Y); out[name] = dict(screen=(s * 255).round().astype(int).tolist(), hue=round(h[0] * 360), saturation=round(h[1], 2), light=round(float(m @ Y), 4), tones=round(float(255 * (np.percentile(q, 90) - np.percentile(q, 10))))); print(f'{name:36}', out[name])


ref = g('C_torch_body'); hide = (ref[..., 2] > 1.12 * ref[..., 1]) & (ref @ Y > .008); hide[:, :40] = hide[:, -40:] = False
p = os.path.join(ROOT, '..', 'purple_monster_v5_r4', 'model', 'work', 'renders', 'r4_torch_bfront.png')
if os.path.exists(p): a = lin(np.asarray(Image.open(p).convert('RGB')).astype(float) / 255) * 2.4; say('approved night picture', a, (a[..., 2] > 1.12 * a[..., 1]) & (a @ Y > .02))
say('R4 x 4.8 (as my pictures did)', g('r4_torch_body') * 4.8, hide)
for l in ('torch', 'dim', 'moon'):
    for t in ('r4', 'B', 'C', 'D', 'E'):
        if os.path.exists(f'{ROOT}/work/look/{t}_{l}_body.npy'): say(f'{t} {l}', g(f'{t}_{l}_body'), hide)
json.dump(out, open(f'{ROOT}/analysis/fit.json', 'w'), indent=1)
