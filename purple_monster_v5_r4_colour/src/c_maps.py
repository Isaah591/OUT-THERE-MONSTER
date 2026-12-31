"""Purple Monster V5 R4, colour tests: the maps of every test.    python c_maps.py [TEST ...]    -> maps/TEST/*.png, analysis/maps.json

Only colour and metalness differ from R4. Normal and roughness maps are R4's own files, and no texture coordinate moves.
The colours start from the approved sculpt at full precision (c_bake.py). Each test differs from its neighbour in ONE thing:

A   R4 as it is (no maps here: it is the imported file)
B   R4's colour map unchanged, metalness off                                            -> is the metalness to blame?
C   hide lifted half as much as in D (it then shows with about a third less light), metalness only where it is black                                             -> how dark may it stay?
D   hide lifted until it shows, in a normal night light, the colour seen in the approved night pictures: same lightness, same mutedness; metalness as C
E   D with the violet held against blue night light: red x 1.20, green x 1.03, blue x .97    -> does it still read as purple by moonlight?

HIDE and MUTE are not chosen by eye: c_fit.py compares the result with the approved picture. Teeth, eye sockets and the inside of the mouth get less lift than the hide (as in those pictures: their own light x 4.8), so sockets and
mouth stay black and the teeth do not glow.
Metalness: Roblox gives every non-metal a faint grey shine. On a lifted hide it does no harm, on black it shows as grey. So the eye sockets, the open wounds and the deepest cracks keep a high metalness, which takes that shine away; hide and teeth have none. Values above .30 are held back softly, so that nothing burns out.
"""
import json, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); ROOT = os.path.join(HERE, '..'); R4 = os.path.join(ROOT, '..', 'purple_monster_v5_r4'); PARTS = ('Head', 'Jaw', 'Torso', 'LeftArm', 'RightArm', 'LeftLeg', 'RightLeg'); NAME = 'PurpleMonsterV5'; Y = np.array([.2126, .7152, .0722])
HIDE = dict(C=5.2, D=10.8, E=10.8); MUTE = dict(C=.72, D=.60, E=.60); REST = dict(C=3.6, D=4.8, E=4.8); HOLD = .30; WARM = np.array([1.20, 1.03, .97])
lin = lambda s: np.where(s <= .04045, s / 12.92, ((s + .055) / 1.055) ** 2.4)
srgb = lambda l: np.where(l <= .0031308, l * 12.92, 1.055 * np.clip(l, 1e-9, None) ** (1 / 2.4) - .055)


def soft(q):
    """the brightest channel above HOLD bends over towards .62 and takes the others with it, so the hue stays"""
    t = q.max(-1, keepdims=True); room = .32; b = np.where(t > HOLD, HOLD + room * (1 - np.exp(-(np.clip(t, HOLD, None) - HOLD) / room)), t); return q * b / np.maximum(t, 1e-9)


def paint(own, tooth, where, t):
    """own colour (linear) -> colour of test t. tooth, where (eye socket, mouth): what is not hide"""
    h = own * HIDE[t]; l = (h @ Y)[..., None]; h = l + MUTE[t] * (h - l)
    if t == 'E': h = h * WARM
    rest = np.maximum(tooth.astype(np.float32), np.clip(where[..., 0].astype(np.float32) + where[..., 1], 0, 255) / 255)[..., None]; c = soft(h * (1 - rest) + own * REST[t] * rest)
    dark = np.clip((.016 * HIDE[t] / HIDE['D'] - c @ Y) / (.012 * HIDE[t] / HIDE['D']), 0, 1); m = .60 * dark * dark * (3 - 2 * dark); sock = np.clip(where[..., 0].astype(np.float32) / 255, 0, 1); return c, np.maximum(m * (1 - tooth), .92 * sock)


def corners():
    """where R4 keeps the small square with the colour of its hidden closing pieces"""
    p = os.path.join(ROOT, 'work', 'corners.json')
    if not os.path.exists(p):
        sys.path.insert(0, os.path.join(R4, 'src')); import r4_game as G, bpy
        bpy.ops.wm.open_mainfile(filepath=os.path.abspath(os.path.join(R4, 'model', 'work', 'game_mesh.blend'))); r = {}
        for n in PARTS: G.load_uv(n); r[n] = [int(x) for x in G.corner(bpy.data.objects[f'{NAME}_{n}'])]
        json.dump(r, open(p, 'w'))
    return json.load(open(p))


def main(tests):
    from PIL import Image
    K = corners(); p = os.path.join(ROOT, 'analysis', 'maps.json'); os.makedirs(os.path.dirname(p), exist_ok=True); rep = json.load(open(p)) if os.path.exists(p) else {}
    for t in tests:
        out = os.path.join(ROOT, 'maps', t); os.makedirs(out, exist_ok=True); rep[t] = {}
        for n in PARTS:
            x, y, s = K[n]
            if t == 'B': im = Image.open(f'{R4}/textures/{NAME}_{n}_Color.png'); im.load(); met = Image.new('L', (1024, 1024), 0)
            else:
                d = np.load(f'{ROOT}/work/own_{n}.npz'); c, m = paint(d['own'].astype(np.float32), d['tooth'], d['where'], t); c = c.reshape(1024, 2, 1024, 2, 3).mean((1, 3)); met = Image.fromarray((m.reshape(1024, 2, 1024, 2).mean((1, 3)) * 255 + .5).astype(np.uint8), 'L'); met.paste(180, (x, y, x + s, y + s)); im = Image.fromarray((np.clip(srgb(c), 0, 1) * 255 + .5).astype(np.uint8), 'RGB'); cap = lin(np.array([30, 13, 24]) / 255) * REST[t] / 2; im.paste(tuple(int(v) for v in (srgb(cap) * 255).round()), (x, y, x + s, y + s))
            im.save(f'{out}/{NAME}_{n}_Color.png', optimize=True); met.save(f'{out}/{NAME}_{n}_Metalness.png', optimize=True); a = lin(np.asarray(im).astype(float) / 255).reshape(-1, 3); m = a.mean(0); rep[t][n] = dict(mean_srgb=(srgb(m) * 255).round().astype(int).tolist(), reflects_percent=round(float(m @ Y) * 100, 2), metalness_mean=round(float(np.asarray(met).mean()) / 255, 3))
        print(t, rep[t], flush=True)
    json.dump(rep, open(p, 'w'), indent=1)


if __name__ == '__main__': main(sys.argv[1:] or ['B', 'C', 'D', 'E'])
