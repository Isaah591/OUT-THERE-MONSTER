"""Purple Monster V5, final sculpt: the approved body and hooked pincer hands with a cleaned-up surface.

    python pm5_polish.py OUT.npz VOXEL [again]
Same body underneath (pm5_shape.py) and same claws (pm5_hands.py). What differs from pm5_build.py is what lies on it:
no thin sheets along the drawing's outline and no separate strips any more; one torn layer of hide runs from the nape over both shoulders instead;
gaps in the hide come from the same tracing, but are smoothed over the surface, without specks, crumbs or ladder lines; anything thinner than a few millimetres that stands off is taken away.
"""
import os, sys, time
import numpy as np
from scipy import ndimage
from multiprocessing import Pool
import pm5_shape as S
import pm5_build as B
import pm5_hands as T
from pm5_shape import step, smin
from pm5_build import smax, G
from pm5_noise import noise
A, Z = np.array([-.8840, -.7840, -.02]), np.array([.80, .48, 2.50]); BAND = .050
#        the ragged peak of the crown: low, broad, overlapping tufts, grown out of the scalp: place, how far they stand up, thickness at the root, lean (x, y)
CREST = [(-.055, -.205, .027, .036, -.012, .006), (-.028, -.225, .030, .034, -.004, .014), (.012, -.195, .030, .036, .008, .020), (.050, -.215, .023, .034, .016, .010), (.092, -.185, .022, .032, .018, .012), (-.092, -.165, .020, .034, -.014, .016), (.030, -.140, .024, .036, .004, .030), (-.030, -.130, .018, .036, -.006, .028)]
#        dried sinews that tie neck, shoulder and arm together, lying half sunk in the hide: way points (put onto the body), thickness from and to
SINEWS = [([(-.13, .00, 2.12), (-.26, .03, 2.05), (-.39, .02, 1.96), (-.49, .02, 1.80), (-.55, .02, 1.60), (-.60, .02, 1.42)], .021, .009), ([(-.15, -.08, 2.04), (-.27, -.08, 1.98), (-.37, -.12, 1.88), (-.43, -.12, 1.74), (-.47, -.10, 1.58)], .017, .008),
          ([(-.10, .16, 2.04), (-.24, .19, 1.99), (-.38, .17, 1.90), (-.48, .14, 1.76), (-.56, .14, 1.58), (-.62, .16, 1.38)], .020, .008), ([(-.05, .24, 1.96), (-.16, .27, 1.88), (-.24, .28, 1.74), (-.26, .24, 1.58)], .016, .008),
          ([(.13, .00, 2.09), (.24, .02, 2.03), (.35, .00, 1.93), (.42, -.02, 1.78), (.47, -.04, 1.60)], .020, .009), ([(.32, -.12, 1.86), (.36, -.13, 1.78), (.40, -.13, 1.68)], .014, .008),
          ([(.10, .16, 2.02), (.22, .18, 1.96), (.34, .15, 1.86), (.43, .09, 1.72), (.49, .06, 1.52), (.53, .06, 1.34)], .020, .008), ([(.05, .25, 1.94), (.14, .27, 1.85), (.20, .27, 1.70), (.21, .23, 1.56)], .016, .008)]

def _hide(P):
    """the drawn hide, plus three places the drawings cannot tell: what faces upwards is seen in none of the three views and stays closed, and so do the sides of the chest behind the arms; on the upper arms the hide runs on across the gap, whole on the right and in strips on the left"""
    n = S.grad(P); part = S.look(P, 'part', 0); m = B.hide(P, n, part); m = m + .050 * step(n[:, 2], .30, .62) * (P[:, 2] > .30) * (part != 5); m = m + .055 * step(np.abs(n[:, 0]), .62, .84) * (part == 0) * step(P[:, 2], 1.46, 1.54) * (1 - step(P[:, 2], 1.84, 1.90)); arm = ((part == 1) | (part == 2)) * step(P[:, 2], 1.54, 1.62) * (1 - step(P[:, 2], 1.80, 1.88))
    return (m + arm * np.where(part == 1, .075, .034 * step(noise(P * (1, 1, .22), .062, 2, 31), -.30, .05))).astype(np.float32)


def settle(pool):
    """the edge of the hide, worked out once on the body's grid near the surface, then calmed: ladder lines and specks go, the drawn gaps stay"""
    D = S._G['D']; on = np.abs(D) < BAND; i = np.argwhere(on); P = S.LO + S.STEP * i; m = np.concatenate(pool.map(_hide, np.array_split(P, 48), chunksize=1)); M = np.zeros(D.shape, np.float32); M[on] = np.clip(m, -.045, .045)
    w = on.astype(np.float32)

    def calm(M, s): return np.where(on, ndimage.gaussian_filter(M * w, s, truncate=3) / np.maximum(ndimage.gaussian_filter(w, s, truncate=3), 1e-3), 0).astype(np.float32)
    M = calm(M, 1.9); skin = on & (np.abs(D) < .010)
    for sign, small, to in ((-1, 150, .012), (1, 520, -.012)):                                    # gaps smaller than about 3 x 4 cm close; islands of hide smaller than about 6 x 8 cm in a gap go
        l, k = ndimage.label(skin & (M * sign > 0)); size = np.bincount(l.ravel(), minlength=k + 1); size[0] = 10 ** 9; bad = ndimage.binary_dilation(size[l] < small, iterations=3) & on & ((M * sign) > -.004); M[bad] = to; print('   ', k, 'gaps,' if sign < 0 else 'islands,', int((size < small).sum()), 'removed', flush=True)
    G['M'] = calm(M, 1.1)


def tufts():
    out = []
    for x, y, h, r, a, b in CREST:
        z = np.linspace(2.2, 2.5, 200); q = np.c_[np.full(200, x), np.full(200, y), z]; i = np.flatnonzero(S.look(q) < 0); t = z[i[-1]] if len(i) else 2.36; out.append(S.Tube([(x, y, t - .030, r * 1.1), (x + .3 * a, y + .3 * b, t + .25 * h, r * .80), (x + .7 * a, y + .7 * b, t + .68 * h, r * .48), (x + a, y + b, t + h, r * .16)]))
    return out


def sinews():
    out = []
    for w, r0, r1 in SINEWS:
        p = np.array(w, float); t = np.linspace(0, 1, len(p)); u = np.linspace(0, 1, 4 * len(p) - 3); p = np.stack([np.interp(u, t, p[:, k]) for k in range(3)], 1); p = ndimage.gaussian_filter1d(p, 1.2, axis=0, mode='nearest')
        for _ in range(6): p = p - (S.look(p) + B.INSET - .001)[:, None] * S.grad(p) * .9
        r = r0 + (r1 - r0) * u; r = r * (1 + .22 * np.sin(u * 17 + r0 * 900)); r[0] *= .5; r[-1] *= .4; out.append(S.Tube([(*a, b) for a, b in zip(p - S.grad(p) * (r * .15)[:, None], r)]))
    return out


def mantle(P, part):
    """the layer of hide over hunch and shoulders: distance to its torn lower edge along the body, positive above it. Long tongues of different lengths hang from it"""
    x = np.abs(P[:, 0]); f = np.interp(x, (.0, .15, .20, .30, .42, .56), (2.20, 2.12, 2.02, 1.90, 1.82, 1.74)); b = np.interp(x, (.0, .12, .25, .38, .56), (1.760, 1.830, 1.800, 1.800, 1.72)); w = step(P[:, 1], -.02, .13); line = f + (b - f) * w + .035 * np.sign(P[:, 0]) * step(x, .2, .4)
    jag = .100 * noise(P * (1, 1, .22), .075, 1, 17) + .045 * noise(P * (1, 1, .30), .032, 3, 18) + .012 * noise(P * (1, 1, .6), .015, 2, 19); return np.where((part <= 2), P[:, 2] - line + jag, -.2)


def combine(P):
    D = S.look(P) + B.INSET; part = S.look(P, 'part', 0); n = S.grad(P); head = part == 5
    rip = np.exp(-np.abs(noise(P * (1, 1, .38), .042, 4, 6)) / .10); m = S.look(P, 'M') + .0045 * noise(P, .034, 1) + .0018 * noise(P, .013, 2) - .013 * rip * step(noise(P, .11, 2, 9), -.25, .25);          # rips run up and down from the edges
    c, sink, ring = B.cavities(P); rim = step(-ring, -1.75, -1.35); m = np.where(head & (rim > 0), np.maximum(m, -.030 + .060 * rim), m)
    mouth = step(-np.abs(P[:, 0] - .022), -.105, -.085) * step(-np.abs(P[:, 2] - 1.985), -.062, -.050) * step(-P[:, 1], .10, .14); m = m - .10 * mouth
    rec = np.where(head, .018, np.where(part >= 3, .022, .024)) * (1 + .25 * noise(P, .10, 3)); core = D + rec + .022 * step(-P[:, 2], -.05, -.005)
    cu = np.clip(.65 + .9 * noise(P, .13, 4), .15, 1.4); lift = (.0055 * cu) * np.exp(-(np.clip(m, 0, None) / .024) ** 2); f1, f2 = noise(P * (1, 1, .42), .080, 0, 4), noise(P * (1, 1, .55), .036, 3, 8); fold = np.exp(-np.abs(f1) / .13) * .0115 - .0035 + (np.exp(-np.abs(f2) / .15) * .0050 - .0018) * step(noise(P, .14, 1, 2), -.35, .2); bend = .008 * noise(P, .16, 5) + fold * np.where(head, .30 - .18 * step(-P[:, 1], .24, .30), 1)          # shrivelled: sharp folds with sunken hide between them
    lu = B.lumps(P, n, part) * step(m, .0, .015) * np.where(head, .55, .85) * np.where(head, 1, .35 + .65 * step(np.maximum(np.abs(n[:, 1]), .8 * np.abs(n[:, 0])), .62, .85)); bend = bend + (.0080 + .004 * np.clip(n[:, 1], 0, 1)) * lu
    a = D - lift - bend; h = smax(smax(a, -m, .004), -(a + .0095 + 1.1 * np.clip(m - .006, 0, None)), .003)          # the hide, thicker at its edge than before and lying closer
    face = np.where(head, step(ring, 1.15, 1.55), 1); thin = np.where(head, 1 - .75 * step(n[:, 1], -.25, .30), 1)
    s2 = B.shards(P, .125, .44, 23); s2[head] = B.shards(P[head], .054, .56, 5); e2 = np.minimum(s2, m - .010) - .05 * (1 - face); up2 = np.where(head, .0110, .0085) * thin
    h2 = smax(smax(D - bend - up2 - np.where(head, .0060, .0045) * thin * cu * np.exp(-(np.clip(e2, 0, None) / .02) ** 2), -e2, .004), -(D - bend + .004), .004)
    s3 = np.full(len(P), -.2); s3[head] = B.shards(P[head], .066, .48, 9); e3 = np.minimum(np.minimum(s3, m - .014), e2 - .012); h3 = smax(smax(D - bend - .0185 * thin - .006 * thin * cu * np.exp(-(np.clip(e3, 0, None) / .025) ** 2), -e3, .004), -(D - bend - .004), .004)
    e4 = np.minimum(mantle(P, part), m - .004); h4 = smax(smax(D - bend - .0030 - .0125 * np.exp(-np.clip(e4, 0, None) / .055) - .0035 * cu * np.exp(-(np.clip(e4, 0, None) / .018) ** 2), -e4, .004), -(D - bend + .002), .004)
    F = smin(core, h, .006); F = smin(F, h2, .005); F = smin(F, h3, .005); F = smin(F, h4, .006); sw = B.near(G['sinews'], P, .06) + .0020 * noise(P * (1, 1, .5), .020, 1); sw = smax(sw, -(m - .004), .008); F = smin(F, sw, .012);          # sinews lie in hide and never bridge a gap
    F = smax(F, D - B.INSET - np.where(head, .016, .0115) - .0035 * noise(P, .050, 2), .008)          # nothing may stand further off the body than this
    cr = B.near(G['crest'], P, .06) + .0100 * np.abs(noise(P * (1, 1, .5), .026, 1)) - .003 + .0030 * noise(P, .011, 3); F = smin(F, cr, .016); m = np.where((cr < .006) | (sw < .004), np.maximum(m, .025), m)
    j = B.jaw(P); t = B.near(G['teeth'], P) + .0022 * noise(P, .016, 1) + .0016 * noise(P, .008, 3); F = smax(F, -c, .005); F = smin(smin(F, j, .010), t, .008)
    return F, m, np.maximum(np.where(e4 > -.03, e4, -9), np.where(e4 > .02, np.minimum(e2, .02), e2)), sink


def join(P):
    F, m, e2, c = combine(P); d, t, cov, cut = T.hand(P); return smin(F, d, .016), F, d, t, cov, cut, m, e2, c


def _slab(j):
    lo, n, h = j; q = np.stack(np.meshgrid(*[np.arange(k) for k in n], indexing='ij'), -1).reshape(-1, 3) * h + lo; F = np.full(len(q), .03, np.float32); D = S.look(q); d = T.hand(q)[0]; F[D < 0] = -.03
    i = np.flatnonzero((np.abs(D) < .045) | (np.abs(d) < .05) | (d < 0) | ((np.abs(q - (.01, -.27, 2.05)) < (.24, .20, .28)).all(1)) | ((q[:, 2] > 2.30) & (D < .09)))
    for a in range(0, len(i), 250000): F[i[a:a + 250000]] = np.clip(join(q[i[a:a + 250000]])[0], -.03, .03)
    return F.reshape(n)


def _open(j):
    """one slab: cracks narrower than twice rc are filled, then what is thinner than twice ro goes. Returned: the new field, and how far inside the solid each point lies"""
    a, b, h, rc, ro = j; F = G['F']; lo, hi = max(0, a - 14), min(F.shape[2], b + 14); f = F[:, :, lo:hi]; edt = lambda q: ndimage.distance_transform_edt(q).astype(np.float32) * h
    wide = edt(f >= 0) > rc; g = np.minimum(f, np.clip(rc + 1.35 * h - edt(~wide), -.03, .03)); inside = edt(g < 0); q = np.maximum(g, np.clip(edt(inside <= ro) - (ro + 1.35 * h), -.03, .03))
    new = ndimage.binary_dilation(np.abs(q - f) > 1e-6, iterations=1); q = np.where(new, ndimage.gaussian_filter(q, .8), q); k = slice(a - lo, b - lo); return q[:, :, k].astype(np.float32), inside[:, :, k]


def sturdy(F, h, rc=.0034, ro=.0040, neck=.0060):
    """what could look stuck on or unfinished goes: hairline cracks, flakes, and lumps that hang on by a narrow neck. Jaw, strands, teeth and claws stay as they are"""
    G['F'] = F; c = np.linspace(0, F.shape[2], 17).astype(int)
    with Pool(4) as p: R = p.map(_open, [(a, b, h, rc, ro) for a, b in zip(c[:-1], c[1:])], chunksize=1)
    Q, inside = np.concatenate([r[0] for r in R], 2), np.concatenate([r[1] for r in R], 2); del R
    x, y, z = [np.arange(k) * h + A[i] for i, k in enumerate(F.shape)]; keep = (np.abs(x - .015) < .17)[:, None, None] & (y < -.12)[None, :, None] & ((z > 1.82) & (z < 2.13))[None, None, :] | (np.abs(x) > .40)[:, None, None] & ((z > .4) & (z < 1.12))[None, None, :]
    l, n = ndimage.label(inside > neck); size = np.bincount(l.ravel(), minlength=n + 1); size[0] = 0; main = size.argmax(); gone = 0
    for i, s in enumerate(ndimage.find_objects(l), 1):
        if i == main or s is None or size[i] < 3: continue
        s = tuple(slice(max(0, k.start - 9), k.stop + 9) for k in s); me = l[s] == i
        if (keep[s] & me).any(): continue
        near = ndimage.distance_transform_edt(~me) * h; rest = ndimage.distance_transform_edt(~((l[s] > 0) & ~me)) * h; R = np.clip(neck + 1.6 * h - near, -.03, .03); R = np.where(near < rest, R, -.03); q = np.maximum(Q[s], R); gone += 1; print('    lump taken away at', (np.argwhere(me).mean(0) * h + [k.start * h for k in s] + A).round(2), round(size[i] * h ** 3 * 1e6, 1), 'cubic cm core'); Q[s] = q
    a, b = [((F * k > 0) & (Q * k <= 0) & ~keep).sum() * h ** 3 * 1e6 for k in (1, -1)]; print(f'cracks filled {a:.0f} cubic cm, flakes and lumps taken away {b:.0f} cubic cm, {gone} lumps', flush=True); return np.where(keep, F, Q)


def _vert(P):
    F, F0, d, t, cov, cut, m, e2, c = join(P); on = step(F0 - d, -.004, .004); far = np.full(len(P), .05); return np.stack([S.look(P), m, e2, c, B.near(G['teeth'], P), B.jaw(P), far, S.look(P, 'part', 0), far, far, on, t, cov, cut], 1).astype(np.float32)


def knit():
    """fills the crease between neck, shoulder and arm, so that the shoulder grows out of the trunk; nothing is added where the body bulges"""
    D = S._G['D']; lo, hi = [np.round((np.array(q) - S.LO) / S.STEP).astype(int) for q in ((-.70, -.30, 1.50), (.62, .40, 2.20))]; b = tuple(slice(i, j) for i, j in zip(lo, hi)); q = D[b]; x, y, z = [S.LO[k] + S.STEP * np.arange(lo[k], hi[k]) for k in range(3)]
    wide = ndimage.gaussian_filter(q, 6.5) + .002; ax = np.abs(x); w = (step(ax, .10, .20) * (1 - step(ax, .50, .60)))[:, None, None] * (step(z, 1.72, 1.86) * (1 - step(z, 2.06, 2.16)))[None, None, :]; new = smin(q, wide, .012); print('crease at the shoulders filled by up to', round(float(((q - new) * w)[np.abs(q) < .03].max()) * 1000), 'mm', flush=True)
    D = D.copy(); D[b] = q + (new - q) * w; S._G['D'] = D.astype(np.float32); S._G['soft'] = ndimage.gaussian_filter(D, 3.0)


def prepare(design='twin'):
    T.setup(design); T.bare(); knit(); B.prepare(); G['crest'] = tufts(); G['sinews'] = sinews()


if __name__ == '__main__':
    t0 = time.time(); out, h = sys.argv[1], float(sys.argv[2]); prepare(); print('ready', f'{time.time() - t0:.0f} s', flush=True)
    with Pool(4) as p: settle(p)
    S._G['M'] = G['M']; print('hide settled', f'{time.time() - t0:.0f} s', flush=True); n = np.ceil((Z - A) / h).astype(int); w = max(4, n[2] // 64)
    raw = os.path.join(os.path.dirname(os.path.abspath(out)), 'q_raw.npy')          # 'again' as third argument: only the clean-up is repeated
    if len(sys.argv) > 3: F = np.load(raw)
    else:
        with Pool(4) as p: F = np.concatenate(p.map(_slab, [(A + (0, 0, i * h), (n[0], n[1], min(w, n[2] - i)), h) for i in range(0, n[2], w)], chunksize=1), 2)
        np.save(raw, F)
    print('field', F.shape, f'{time.time() - t0:.0f} s', flush=True); F = sturdy(F, h); v, f, N = T.surface(F, A, h); v = B.smooth(v, f, 7).astype(np.float32); N = B.normals(v, f);          # no stitch-like notches along the edges
    print('surface', f'{time.time() - t0:.0f} s', flush=True)
    with Pool(4) as p: K = np.concatenate(p.map(_vert, np.array_split(v.astype(float), max(4, len(v) // 50000)), chunksize=1))
    np.savez(out, v=v, f=f.astype(np.int32), n=N.astype(np.float32), **{k: K[:, i] for i, k in enumerate(T.NAMES)}); print('vertices', len(v), 'triangles', len(f), f'{time.time() - t0:.0f} s', v.min(0).round(3), v.max(0).round(3))
