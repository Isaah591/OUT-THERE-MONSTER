"""Green Stalker v2 - the crust-and-tendon construction shared by every piece.

A piece is a form F (signed distance, negative inside).  Its outer t metres are crust (green plating,
three layers); under the crust run tendon cords (round, rope-like, two layers) on a deeper base.  A
tear removes crust: the outer layer where its tear field T > 0, each deeper layer where T > a little
more, so every opening steps down in terraces to the cords.  As one closed solid:

    crust = max(F, max_k min(T - tau_k, F + d_k))         d_k = layer depths, tau_k = layer shrink
    core  = min(F + base, cords)
    D     = min(crust, core)

Tear fields are in metres (about the distance inside the tear's outline).  Cord fields take the
depth below the form (-F) and a coordinate w across the cords along the surface.
"""
import numpy as np
import gsv2_sdf as S

# material tags (vertex attribute "mat")
CRUST, TENDON, GUM, DARK, TOOTH, EYE = 0, 1, 2, 3, 4, 5


class Tear:
    """An opening on a near-flat patch: centre c, outward normal n, major axis u; half-sizes a (along u)
    and b (across).  jag = amplitude of the ragged outline (m); points = strength of the hanging points."""

    def __init__(self, c, n, u, a, b, jag=0.010, points=0.012, seed=0, reach=0.08):
        self.c = np.asarray(c, float)
        n = np.asarray(n, float)
        self.n = n / np.linalg.norm(n)
        u = np.asarray(u, float)
        u = u - (u @ self.n) * self.n
        self.u = u / np.linalg.norm(u)
        self.v = np.cross(self.n, self.u)
        self.a, self.b, self.jag, self.points, self.seed, self.reach = a, b, jag, points, seed, reach

    def coords(self, P):
        d = P - self.c
        return d @ self.u, d @ self.v, d @ self.n

    def field(self, P, layer=0):
        du, dv, dn = self.coords(P)
        e = np.sqrt((du / self.a) ** 2 + (dv / self.b) ** 2)
        T = (1.0 - e) * min(self.a, self.b)
        sd = self.seed * 31 + layer * 7
        # ragged outline: noise varying fast across u (so the edges grow points along u)
        k = 0.06 / max(min(self.a, self.b), 0.02)
        Q = np.stack([du * 9.0 * k, dv * 34.0 * k, dn * 9.0], 1)
        T += self.jag * S.fbm(Q, 1.0, 3, seed=sd) / 0.3
        Q2 = np.stack([du * 3.0 * k, dv * 32.0 * k, dn * 4.0], 1)
        T += self.points * (2.0 * S.sstep(-0.22, 0.22, S.fbm(Q2, 1.0, 2, seed=sd + 3)) - 1.0)
        # only on this side of the piece
        T = np.where(np.abs(dn) < self.reach, T, -1.0)
        return T


def tear_union(tears, P, layer):
    if not tears:
        return np.full(len(P), -1.0)
    T = tears[0].field(P, layer)
    for t in tears[1:]:
        T = np.maximum(T, t.field(P, layer))
    return T


SMOOTH_CORDS = False     # game meshes: a smooth bed at the cords' height instead of the cords (they come back in the normal map)


def cords(depth, w, along, r=0.010, spacing=0.026, axis_depth=0.032, seed=0, layer2=True, stri=0.10):
    """Rope-like cords running along a surface.  depth = metres below the form surface, w = metres
    across the cords along the surface, along = metres along them (for striations and waviness)."""
    if SMOOTH_CORDS:
        return (axis_depth - 0.35 * r) - depth
    def one(w, ax, r, sd, phase):
        wob = 0.006 * S.vnoise(np.stack([along * 6.0, w * 0.0 + sd, w * 2.0], 1), seed=sd)
        ww = w + wob + phase
        k = np.round(ww / spacing)
        jit = S.hash01(k.astype(np.int64), sd)
        rr = r * (0.80 + 0.35 * jit)
        cw = ww - k * spacing - (jit - 0.5) * spacing * 0.25
        cd = depth - (ax + (S.hash01(k.astype(np.int64), sd + 1) - 0.5) * r * 0.9)
        dist = np.hypot(cw, cd)
        ang = np.arctan2(cd, cw)
        st = np.sin(5.0 * ang + along * (2 * np.pi / 0.045) * (1 if (int(sd) % 2) else -1))
        return dist - rr * (1.0 + stri * st)
    D = one(w, axis_depth, r, seed, 0.0)
    if layer2:
        D = np.minimum(D, one(w, axis_depth + r * 0.95, r * 1.05, seed + 5, spacing * 0.5))
    return D


def combine(F, tears_k, depths, core):
    """F: form; tears_k: list of tear fields per layer (outermost first); depths: layer depths;
    core: core field.  Returns (D, crust)."""
    rem = None
    for T, d in zip(tears_k, depths):
        m = np.minimum(T, F + d)
        rem = m if rem is None else np.maximum(rem, m)
    crust = np.maximum(F, rem) if rem is not None else F
    return np.minimum(crust, core), crust


def erosion(P, F, layers=3, step=0.003, scale=7.0, taus=(-0.06, 0.10, 0.24), seed=0, fine=0.35):
    """Flaking: thin surface layers worn away in irregular, nested patches with crisp terrace edges
    (step metres per layer).  The same noise with rising thresholds gives nested terraces."""
    n = S.fbm(P, scale, 4, seed=seed) + fine * S.fbm(P, scale * 3.3, 3, seed=seed + 5)
    D = F
    for k in range(layers):
        m = (n - taus[k]) * (0.22 / scale)
        D = np.maximum(D, np.minimum(m, F + step * (k + 1)))
    return D


def wall_factor(Fn, P, N, eps=0.0015):
    """1 where the mesh normal N is perpendicular to the form's normal (the walls of terraces and
    tears), 0 on faces parallel to the form.  Fn evaluates the smooth form."""
    g = np.zeros_like(P)
    for d in range(3):
        e = np.zeros(3)
        e[d] = eps
        g[:, d] = Fn(P + e) - Fn(P - e)
    g /= np.maximum(np.linalg.norm(g, axis=1, keepdims=True), 1e-12)
    return np.clip(1.0 - np.abs((g * N).sum(1)), 0.0, 1.0)


def plates(P, scale=11.0, seed=0, crack_w=0.0030, crack_d=0.0060, rim=0.0009, missing=0.14, missing_d=0.0050, tilt=0.0012,
           sub=2.3, sub_share=0.5):
    """Cracked plating (positive = into the surface): cells of plating separated by deep, wandering
    cracks; about half the plates split again by finer, shallower cracks; some plates flaked off
    (recessed); each plate at its own small height; edges a little raised."""
    F1, F2, cid = S.cells(P, scale, seed=seed)
    gate = S.sstep(-0.15, 0.25, S.fbm(P, scale * 0.35, 2, seed=seed + 13))
    crack_d = crack_d * (0.25 + 0.75 * gate)
    wob = 0.0016 * S.fbm(P, scale * 6.0, 2, seed=seed + 9)
    e = 0.5 * (F2 - F1) + wob
    w = crack_w * (0.65 + 0.7 * (0.5 + 0.5 * S.vnoise(P * scale * 2.0, seed + 4)))
    out = crack_d * (1.0 - S.sstep(0.0, w, e))
    out -= rim * S.sstep(w, w * 1.7, e) * (1.0 - S.sstep(w * 1.7, w * 4.0, e))
    out += missing_d * (cid < missing) * S.sstep(w * 0.6, w * 2.2, e)
    out += tilt * (cid - 0.5) * 2.0
    # finer cracks splitting some plates
    G1, G2, gid = S.cells(P, scale * sub, seed=seed + 21)
    e2 = 0.5 * (G2 - G1) + 0.6 * wob
    split = (cid > 1.0 - sub_share).astype(float)
    out += split * 0.55 * crack_d * (1.0 - S.sstep(0.0, crack_w * 0.6, e2)) * S.sstep(w, w * 2.5, e)
    out += split * tilt * 0.6 * (gid - 0.5) * 2.0
    return out


def bites(P, F, scale=4.0, seed=0, share=0.35, r0=0.045, r1=0.075, cap=0.016):
    """Chips flaked out of the plating: round the feature point of some cells, an irregular patch of
    the crust is broken away down to at most `cap` below the surface (a flat-bottomed scar on a face,
    a broken corner on an edge - never a round hole).  F is the form; returns a field to subtract
    (negative inside a chip)."""
    F1, F2, cid = S.cells(P, scale, seed=seed)
    r = r0 + (r1 - r0) * S.hash01((cid * 1e6).astype(np.int64), seed + 1)
    r = r * (1.0 + 0.35 * S.fbm(P, 28.0, 2, seed=seed + 2))
    chip = np.maximum(F1 - r, -(F + cap * (0.6 + 0.4 * cid)))
    return np.where(cid < share, chip, 1.0)
