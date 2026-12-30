"""Hides that stay closed. The clean body and the tools are those of R3 (purple_monster_v5_study/hide/src, only read); new here is what replaces the open wounds.
    python closed.py KIND OUT.npz       in a work folder with field.npz and keep.npz (purple_monster_v5_study/build.sh hides)      KIND: healed | veined"""
import os, sys, time
HERE = os.path.dirname(os.path.abspath(__file__)); REPO = os.path.abspath(os.path.join(HERE, '..', '..', '..')); sys.path[:0] = [REPO + '/purple_monster_v5_study/hide/src']; sys.dont_write_bytecode = True
import numpy as np
from hide import Skin, KD, step, mix, unit
import pm5_build as B
T, RA, LA, RL, LL = (0,), (1,), (2,), (3,), (4,)


class Closed(Skin):
    def soft(s, x, reach):
        """evened out over the surface; reach in metres"""
        if not hasattr(s, 'A'): s.A = B.laplace(s.f, s.N).tocsr().astype(np.float32)
        x = x.astype(np.float32)
        for _ in range(int((reach / .0021) ** 2 / 1.5)): x = s.A @ x
        return x.astype(float)

    def grown_over(s, sink=.0032, dark=.10):
        """where R3 was torn open the hide has closed again: a shallow dip of thin, puckered skin that runs out softly into the hide round it; bruised, never brown"""
        t = s.soft(step(-s.wound - .10 * s.noise(.045, 4), -.68, -.30), .021) * s.calm; p = s.strands(.0085, 5); pucker = 1 - step(p, .2, .75)
        s.h -= t * (sink + .0024 * pucker); s.dark = 1 - (1 - s.dark) * (1 - t * (dark + .22 * pucker)); s.tint = np.maximum(s.tint, .75 * t); return t

    def cords(s, where, size=.0125, high=.0034, ch=6):
        """sinews and veins that press up under the closed hide, with the pull of the hide"""
        g = s.strands(size, ch, steps=14); r = step(g, .66, .97) * where; s.h += high * r; s.dark = 1 - (1 - s.dark) * (1 - .30 * where * step(g, .40, .58) * (1 - step(g, .60, .72))); s.pale += .22 * r

    def veins(s, cell, where, high, thick, keep=.52):
        """a branching net of swollen vessels just under the hide; only part of the net is there, so the branches begin and end"""
        e, u, _ = cell; on = s.soft(step(u, keep, keep + .10) * (e < thick * 1.6), .004); on = np.clip(on * 2.2, 0, 1) * where; t = thick * (.65 + .5 * u); g = np.exp(-(e / t) ** 2.2) * on; s.h += high * g; s.dark = 1 - (1 - s.dark) * (1 - .45 * on * np.exp(-((e / t - 1.5) / .45) ** 2)); s.pale += .42 * g; s.tint = np.maximum(s.tint, .75 * on * np.exp(-(e / (t * 2.2)) ** 2))

    def knots(s, gap, size, high, where, seed=1, dark=.35):
        """uneven small swellings in the hide, crowded together in some places and absent from most"""
        r = np.random.default_rng(seed); C = s.coarse; C = C[r.random(len(C)) < where[C]]; n = int(s.area / (gap * gap) * where[s.coarse].mean()); c = r.choice(C, min(n, len(C)), replace=False)
        q = r.uniform(.45, 1.25, len(c)) * size; k = np.flatnonzero(where > .01); e, j = KD(s.v[c]).query(s.v[k], k=3, workers=4, distance_upper_bound=size * 3); ok = np.isfinite(e); j = np.where(ok, j, 0); x = np.where(ok, e / q[j], 9.); same = (s.n[k][:, None] * s.n[c][j]).sum(2) > .3; x = np.where(same, x, 9.)
        x = x * (1 + .22 * s.noise(.009, 3, s.v[k]))[:, None]; b = (np.exp(-x ** 2.6) * (q[j] / size)).max(1); m = x.min(1); s.h[k] += high * b; s.dark[k] = 1 - (1 - s.dark[k]) * (1 - dark * np.exp(-((m - 1.35) / .35) ** 2) * np.minimum(where[k] * 2, 1)); s.pale[k] += .30 * b

    def split(s, places, floor, colour):
        """the few places that stay open: long with the pull of the hide, thin at both ends"""
        s.wound[:] = 1.
        for p in places: s.open(*p, much=1.4)
        w = s.wounds(.0012, want=.50); s.bare(w, floor, lip=.0030, c=colour); s.places = s.nw; return w


    def finish(s, out, tone=1., wear=1., limit=.016, hollows=.20):
        """R3's finish (hide.py, Skin.finish), but the broad hollows between the muscles stay hide: they are shaded by the light, not painted black"""
        s.full = np.clip(s.h, -limit, limit * .6); s.h = s.full * s.calm; V = s.v + s.n * s.h[:, None]; A = B.laplace(s.f, s.N).tocsr().astype(float); q = (A @ V - V) * .35; V = V + q; V = V - (A @ q) * .35; n = B.normals(V, s.f); g = V.copy()
        for _ in range(10): g = A @ g
        c1 = ((g - V) * n).sum(1) / .0018; g2 = g.copy()
        for _ in range(60): g2 = A @ g2
        c2 = ((g2 - g) * s.n).sum(1) / .0042; g3 = g2.copy()
        for _ in range(260): g3 = A @ g3
        c3 = ((g3 - g2) * s.n).sum(1) / .0085; up = lambda x: np.clip(np.tanh(x), 0, 1)
        s.pale = s.pale + .25 * up(-c3) * wear; s.dark = 1 - (1 - np.clip(s.dark, 0, 1)) * (1 - .55 * up(1.1 * c2)) * (1 - hollows * up(c3)) * (1 - .35 * up(c1)); s.pale = s.pale + (.50 * up(-c2) + .30 * up(-c1)) * wear
        c = s.col.astype(float); m = c.mean(1, keepdims=True); mott = s.noise(.085, 2) * .5 + s.noise(.030, 3) * .3; c = c * (1 + .22 * mott)[:, None]; c = mix(c, m * np.array((1.0, .40, 1.60)), .35 * step(s.noise(.13, 6), .0, .8)); c = c * (1 + s.pale * 1.15)[:, None]; c = mix(c, m * np.array((.86, .40, 1.74)) * 1.7, np.clip(s.pale, 0, 1) * .45)
        c = c * (1 - .90 * np.clip(s.dark, 0, 1) ** .9)[:, None]; c = mix(c, c.mean(1, keepdims=True) * np.array((1.55, .55, 1.30)), np.clip(s.tint, 0, 1) * .6); c = c * (1 + .10 * s.noise(.006, 1) + .55 * s.tone)[:, None] * tone
        r = s.rough * (1 + .03 * s.noise(.02, 5)); r = mix(r - .10 * np.clip(s.pale, 0, 1), np.full(s.N, .95), np.clip(s.dark, 0, 1) * .8); k = np.ones(s.N); mi = 1 - .75 * np.clip(s.dark, 0, 1); t = np.clip(s.raw, 0, 1); c = mix(c, s.rawc, t); r = mix(r, s.rawr, t); k = 1 - t; mi = mix(mi, np.full(s.N, .04), t)
        np.savez(out, relief=s.full.astype(np.float32), dark=s.dark.astype(np.float32), pale=s.pale.astype(np.float32), v=V.astype(np.float32), f=s.f, n=n.astype(np.float32), c=np.clip(c, 0, 1).astype(np.float32), r=np.clip(r, .35, .97).astype(np.float32), micro=np.clip(mi, 0, 1).astype(np.float32), eye=np.zeros(s.N, np.float32), k=k.astype(np.float32), free=s.free, lock=s.lock)


def grain(s, coarse=1.):
    """R3's leather, with a little more life in it: the net tightens at the joints and opens on the flat of the muscles; the skin between is never quite even"""
    j = s.near_joint(); quiet = step(s.noise(.14, 2), -.4, .6); s.h += .32 * s.a * step(s.v[:, 2], .1, .3)
    s.crease(s.cells(.085, .024, 42, keep=.12, wob=.45, k=18), .0058 * coarse, .0031, where=.45 + .55 * quiet, dark=.65, plate=.0016)
    s.crease(s.cells(.030, .0125, 40, keep=.10, wob=.5), .0034 * coarse, .0019, where=.50 + .50 * np.maximum(j, quiet), dark=.55, plate=.0009); s.crease(s.cells(.014, .0072, 41, keep=.15, wob=.4), .0014, .0013, where=.55 + .45 * j, dark=.40)
    s.folds(5, .0080 * coarse, .0034); s.pale += .45 * s.bone; s.h += .0010 * s.noise(.016, 1) + .0007 * s.noise(.0075, 3); return j


DARK = (.0030, .00078, .0019)          # the tissue below: darker than R3's and less brown
SPLITS = dict(ribs=('F', (-.095, 1.475), .105, .044, T), loins=('B', (.045, 1.47), .130, .052, T), forearm=('F', (.50, 1.40), .100, .033, LA), thigh=('B', (.24, .95), .125, .040, LL), shin=('F', (-.33, .46), .115, .036, RL))


def healed(s):
    """A: R3's leather, its wounds grown over; five openings left"""
    j = grain(s); body = step(s.noise(.17, 5), -.25, .45); s.grown_over()
    s.cords(np.clip(.25 + .75 * body, 0, 1) * (1 - .6 * j)); patch = step(s.noise(.12, 4), .22, .62) * (1 - .5 * s.bone); s.knots(.017, .0062, .0026, patch, 3)
    s.split(list(SPLITS.values()), .0125, DARK)
    s.rake('F', [(-.27, 1.98), (-.17, 1.86), (-.09, 1.72)], T, n=3, gap=.036, deep=.0065, wide=.0046); s.rake('B', [(.26, 1.98), (.10, 1.80), (-.03, 1.62)], T, n=4, gap=.038, deep=.0065, wide=.0048)
    s.scar('F', [(.13, 1.50), (.05, 1.42), (-.06, 1.40), (-.10, 1.31)], T, wide=.0080, high=.0046); s.scar('R', [(.12, 2.02), (.0, 1.95), (-.12, 1.97)], RA, wide=.0075, high=.0042); s.scar('F', [(-.30, .86), (-.36, .74), (-.32, .62)], RL); s.scar('B', [(-.24, 1.88), (-.15, 1.78), (-.17, 1.62)], T, wide=.0075, high=.0042); s.scar('F', [(.33, 1.05), (.24, .92), (.27, .80)], LL, wide=.0070)


def veined(s):
    """B: tight hide with swollen vessels and swellings pressing up from below; three openings left"""
    j = grain(s, .72); body = step(s.noise(.21, 5), -.55, .10) * (1 - .55 * s.bone) * (1 - .5 * j); s.grown_over(.0026, .10)
    s.veins(s.cells(.120, .052, 61, keep=0., wob=.85, k=14), body, .0088, .0062, .46); s.veins(s.cells(.060, .030, 62, keep=0., wob=.9), body * step(s.noise(.11, 3), -.2, .5), .0050, .0040, .55)
    s.knots(.024, .0090, .0040, step(s.noise(.13, 4), .30, .62), 3, .30); s.split([SPLITS[q] for q in ('ribs', 'loins', 'shin')], .0125, DARK)
    s.scar('F', [(.13, 1.50), (.05, 1.42), (-.06, 1.40), (-.10, 1.31)], T, wide=.0080, high=.0046); s.scar('R', [(.12, 2.02), (.0, 1.95), (-.12, 1.97)], RA, wide=.0075, high=.0042)


if __name__ == '__main__':
    t0 = time.time(); s = Closed(); globals()[sys.argv[1]](s); s.finish(sys.argv[2]); print(sys.argv[1], 'openings', s.places, 'relief mm', np.quantile(s.h * 1000, [.01, .25, .5, .75, .99]).round(1), round(time.time() - t0), 's')
