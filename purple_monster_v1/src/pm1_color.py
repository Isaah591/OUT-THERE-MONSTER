"""Purple Monster V1: colour. One colour per vertex, worked out from what the vertex is (sheet, under-skin, flesh, tooth,
hollow), from the ridges and torn edges of the sheets, and from how raised or sunken the spot is."""
import numpy as np
from scipy.sparse import coo_matrix
from pm1_noise import noise, fbm


def lin(r, g, b):
    c = np.array([r, g, b]) / 255.
    return np.where(c <= .04045, c / 12.92, ((c + .055) / 1.055) ** 2.4)


PURPLE, VIOLET = lin(64, 44, 74), lin(50, 38, 76)
GREY, WINE, CHAR = lin(80, 66, 80), lin(76, 38, 48), lin(30, 24, 30)
WORN, EDGE = lin(158, 130, 164), lin(176, 146, 158)
FLESH, FLESH2 = lin(9, 6, 8), lin(26, 15, 19)
TOOTH, TOOTHR = lin(124, 101, 106), lin(60, 38, 46)


def relief(v, f, steps=(6, 40)):
    """how far a vertex stands out from its smoothed surroundings, for each number of smoothing steps (metres)"""
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    A = coo_matrix((np.ones(len(e), np.float32), (e[:, 0], e[:, 1])), (len(v), len(v))).tocsr()
    A = A + A.T
    dg = 1 / np.asarray(A.sum(1)).ravel().astype(np.float32)
    n = np.zeros_like(v)
    fn = np.cross(v[f[:, 1]] - v[f[:, 0]], v[f[:, 2]] - v[f[:, 0]])
    for k in range(3):
        for c in range(3):
            n[:, c] += np.bincount(f[:, k], fn[:, c], len(v))
    n /= np.linalg.norm(n, axis=1)[:, None] + 1e-12
    x = v.astype(np.float32).copy(); out = []; done = 0
    for s in steps:
        for _ in range(s - done):
            x = (A @ x) * dg[:, None]
        done = s
        out.append(((v - x) * n).sum(1))
    return n, out


def mix(a, b, t):
    t = np.clip(t, 0, 1)[:, None]
    return a * (1 - t) + b * t


def step(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


def colours(v, f, at, voxel):
    n, (fine, broad) = relief(v, f, (5, max(12, int(round(30 * (.004 / voxel) ** 2)))))
    part = at['part'].astype(int)
    P = v.astype(np.float64)
    big, mid, small = fbm(P, .16, 0, 2), fbm(P, .045, 1, 2), noise(P, .009, 2)
    up = np.clip(fine / (voxel * .55), -1, 1); wide = np.clip(broad / .010, -1, 1)
    # dead tissue
    c = mix(np.tile(PURPLE, (len(v), 1)), VIOLET, .5 + 1.5 * mid)
    c = mix(c, GREY, step(big + .5 * (at['rnd'] - .5), .20, .75) * .75)
    c = mix(c, WINE, step(-big + 1.0 * (at['rnd'] - .5) + .3 * mid, .18, .70) * .78)
    c = mix(c, CHAR, step(fbm(P, .10, 4, 2) + .35 * small, .18, .75) * .80)
    from pm1_shape import head_local
    hq = head_local(P)                                       # the tissue round the mouth is browner and dirtier
    mo = step(-hq[:, 2], .035, .20) * step(-np.abs(hq[:, 0]), -.17, -.11) * step(-hq[:, 1], -.10, .02)
    c = mix(c, WINE * .85, .55 * mo * (.7 + .5 * mid))
    # patches: some sheets paler, some nearly dead black, hands and feet dirtier
    from pm1_shape import SEGN
    kind = np.array([x.split('_')[0] for x in SEGN])[at['seg'].astype(int)]
    c = c * (1 + .42 * fbm(P, .22, 3, 2) + .34 * (at['rnd'] - .5) * 2)[:, None]
    dirt = np.where(kind == 'hand', .46, np.where(kind == 'foot', .22, 0)) + .25 * step(-P[:, 2], -.16, -.0)
    c = mix(c, CHAR, dirt * (.8 + .5 * mid))
    ridge = at['ridge']
    line = np.clip(.60 * step(ridge, .25, 1.0) + .50 * at['fine'], 0, 1)
    c = c * (1 - .30 * (1 - line))[:, None]
    worn = np.clip(.55 + 1.5 * fbm(P, .038, 5, 2), .12, 1.15)    # creases are rubbed pale in places and lost in others
    c = mix(c, WORN, (.52 * step(ridge, .20, .95) * worn + .16 * step(up, .15, .9) * worn + .40 * at['fine'] * (1.25 - .6 * worn)) * (.80 + .35 * small))
    c = mix(c, EDGE, .46 * at['edge'] + .26 * step(up, .55, 1.0))
    c = c * (1 - .38 * step(-up, .15, .95) - .30 * step(-wide, .1, .9) + .10 * step(wide, .1, 1.0))[:, None]
    # flesh in the hollows
    fl = mix(np.tile(FLESH, (len(v), 1)), FLESH2, step(at['fib'] + .4 * up + .5 * at['fine'], .45, 1.4) * .9)
    c = np.where((part == 0)[:, None], fl, c)
    # sheets seen from below, deep inside
    c = c * (1 - .45 * step(-(at['depth'] - .004), 0, .02) * (part < 4))[:, None]
    st = mix(np.tile(VIOLET * .5 + WINE * .4, (len(v), 1)), WORN, .20 * step(up, 0, .9) + .60 * step(ridge, .3, 1) + .22 * at['fine'])
    c = np.where((part == 5)[:, None], st, c)
    t = mix(np.tile(TOOTHR, (len(v), 1)), TOOTH, .25 + .5 * step(up, -.6, .8) + .35 * small)
    c = np.where((part == 4)[:, None], t, c)
    # the sockets and the mouth: black, fading in over the rim only
    dark = (part == 6) * step(.015 - at['depth'], 0, .012)   # the walls of the hollows, from just inside the rim
    inside = (np.abs(hq[:, 0]) < .115) & (hq[:, 2] < -.115) & (hq[:, 2] > -.352) & (hq[:, 1] < .11) & ~np.isin(part, (4, 5))
    dark = np.maximum(dark, inside * step(hq[:, 1], -.105, -.065) * step(-np.abs(hq[:, 0]), -.112, -.088))
    c = c * (1 - dark * np.where(np.isin(part, (4, 5)), 0, 1))[:, None] + .0006 * dark[:, None]
    # level: dark enough to stand next to the Green Stalker in one scene, the hue of the concept's lit tissue
    Y = (c @ np.array([.2126, .7152, .0722]))[:, None]
    c = np.clip(Y + (c - Y) * 1.32, 0, None) * np.where(part == 4, .56, .39)[:, None]
    rough = np.where(part == 4, .60, np.where(part == 0, .70, .88)) - .06 * step(up, .3, 1)
    rough = np.where(dark > .5, 1.0, rough)
    return np.clip(c, 0, 1).astype(np.float32), rough.astype(np.float32), n, dark
