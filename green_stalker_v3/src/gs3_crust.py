"""Green Stalker V3 - the bark plating, its damage and the fibres under it.

A piece is a form F (signed distance, negative inside).  Its outer t metres are plating (three
layers, like thick bark); under the plating run fibrous ropes - each one two or three strands
twisted round each other - on a deeper base.  A tear removes plating: the outer layer where its tear
field T > 0, each deeper layer where T > a little more, so every opening steps down in ragged
terraces to the ropes:

    crust = max(F, max_k min(T - tau_k, F + d_k))         d_k = layer depths, tau_k = layer shrink
    core  = min(F + base, ropes)
    D     = min(crust, core)

V3's plating (the concept's): rows of thick plates shingled down the body, each row's lower edge
lobed and serrated like a holly or oak leaf (leaf()), under the edges almond-shaped windows broken
through to the fibres (windows(), window_list()), the plates' faces weathered like old bark
(decay_bark()).  The rest (tears, ropes, combine, pits, bites, erosion, facets) is the toolkit of
the earlier Green Stalker models, unchanged.
"""
import math
import numpy as np
import gs3_sdf as S

# material tags (vertex attribute "mat")
CRUST, TENDON, GUM, DARK, TOOTH, EYE = 0, 1, 2, 3, 4, 5

DOWN = np.array([0.0, 0.0, -1.0])


class Tear:
    """An opening on a near-flat patch: centre c, outward normal n, major axis u; half-sizes a (along u)
    and b (across).  jag = amplitude of the ragged outline (m); shards = strength of the long points
    that hang from the opening's upper edge (they run along the patch's 'down' direction)."""

    def __init__(self, c, n, u, a, b, jag=0.012, shards=0.020, seed=0, reach=0.08, down=DOWN, wobble=0.25, p=2.0):
        self.c = np.asarray(c, float)
        n = np.asarray(n, float)
        self.n = n / np.linalg.norm(n)
        u = np.asarray(u, float)
        u = u - (u @ self.n) * self.n
        self.u = u / np.linalg.norm(u)
        self.v = np.cross(self.n, self.u)
        d = np.asarray(down, float) - (np.asarray(down, float) @ self.n) * self.n
        self.down = d / max(np.linalg.norm(d), 1e-9) if np.linalg.norm(d) > 1e-6 else self.v
        self.side = np.cross(self.n, self.down)
        self.a, self.b, self.jag, self.shards, self.seed, self.reach, self.wobble = a, b, jag, shards, seed, reach, wobble
        self.p = p                      # outline exponent: 2 = ellipse, larger = squarer

    def coords(self, P):
        d = P - self.c
        return d @ self.u, d @ self.v, d @ self.n

    def field(self, P, layer=0):
        d = P - self.c
        du, dv, dn = d @ self.u, d @ self.v, d @ self.n
        out = np.full(len(P), -1.0)
        m = (np.abs(dn) < self.reach) & (np.abs(du) < self.a * 1.6 + 0.06) & (np.abs(dv) < self.b * 1.6 + 0.06)
        if not m.any():
            return out
        du, dv, dn, dm = du[m], dv[m], dn[m], d[m]
        sd = self.seed * 31 + layer * 7
        # the outline itself wanders (a lopsided, irregular ellipse, not a neat one)
        wob = self.wobble * S.fbm(np.stack([du / self.a * 1.3, dv / self.b * 1.3, dn * 3.0 + self.seed], 1), 1.0, 2, seed=sd + 11)
        e = (np.abs(du / self.a) ** self.p + np.abs(dv / self.b) ** self.p) ** (1.0 / self.p) * (1.0 + wob)
        T = (1.0 - e) * min(self.a, self.b)
        # ragged edge
        k = 0.06 / max(min(self.a, self.b), 0.02)
        Q = np.stack([du * 9.0 * k, dv * 30.0 * k, dn * 9.0], 1)
        T += self.jag * S.fbm(Q, 1.0, 3, seed=sd) / 0.3
        # shards: stripes along 'down', only where the edge is an upper edge (the plating above hangs
        # down into the opening: there the field drops in narrow, pointed tongues)
        ds = dm @ self.side
        dd = dm @ self.down
        stripe = S.fbm(np.stack([ds * 38.0, dd * 4.0, np.full(len(ds), self.seed * 1.7 + layer * 0.3)], 1), 1.0, 2, seed=sd + 5)
        upper = S.sstep(0.0, -0.6, dd / max(self.b, self.a))            # 1 near the top of the opening
        T -= self.shards * upper * S.sstep(0.05, 0.45, stripe) * 2.0
        T += self.shards * 0.5 * (1.0 - upper) * (2.0 * S.sstep(-0.2, 0.2, stripe) - 1.0)
        out[m] = T
        return out


def tear_union(tears, P, layer):
    if not tears:
        return np.full(len(P), -1.0)
    T = tears[0].field(P, layer)
    for t in tears[1:]:
        T = np.maximum(T, t.field(P, layer))
    return T


SMOOTH_CORDS = False     # game meshes: a smooth bed at the ropes' height instead of the ropes


def ropes(depth, w, along, r=0.013, spacing=0.034, axis_depth=0.032, seed=0, layer2=True, strands=3, pitch=0.20):
    """Fibrous ropes running along a surface: each rope is `strands` strands twisted round each other,
    finely striated, wandering a little.  depth = metres below the form surface, w = metres across
    the ropes along the surface, along = metres along them."""
    if SMOOTH_CORDS:
        return (axis_depth - 0.35 * r) - depth

    def one(w, ax, r, sd, phase):
        wob = 0.011 * S.vnoise(np.stack([along * 4.0, w * 0.0 + sd, w * 1.5], 1), seed=sd)
        ww = w + wob + phase
        k = np.round(ww / spacing)
        ki = k.astype(np.int64)
        jit = S.hash01(ki, sd)
        R = r * (0.68 + 0.62 * jit) * (1.0 + 0.12 * S.vnoise(np.stack([along * 9.0, k * 1.7, k * 0.0 + sd], 1), seed=sd + 9))
        cw = ww - k * spacing - (S.hash01(ki, sd + 4) - 0.5) * spacing * 0.34
        cd = depth - (ax + (S.hash01(ki, sd + 1) - 0.5) * r * 0.8)
        hand = np.where(S.hash01(ki, sd + 2) < 0.5, 1.0, -1.0)
        ph0 = hand * along * (2 * np.pi / (pitch * (0.8 + 0.45 * jit))) + jit * 6.283
        rs, rr = 0.26 * R, 0.76 * R
        best = np.full(len(depth), 1e9)
        for j in range(strands):
            ph = ph0 + j * 2 * np.pi / strands
            dx, dy = cw - rs * np.cos(ph), cd - rs * np.sin(ph)
            dist = np.hypot(dx, dy)
            ang = np.arctan2(dy, dx)
            stri = 0.07 * np.sin(11.0 * ang + hand * along * (2 * np.pi / 0.08))
            best = np.minimum(best, dist - rr * (1.0 + stri))
        # here and there a rope is missing: a dark gap down to the core
        return np.where(S.hash01(ki, sd + 6) < 0.10, 1.0, best)
    D = one(w, axis_depth, r, seed, 0.0)
    if layer2:
        D = np.minimum(D, one(w, axis_depth + r * 1.05, r * 1.08, seed + 5, spacing * 0.5))
    return D


def combine(F, tears_k, depths, core):
    """F: form; tears_k: tear fields per layer (outermost first); depths: layer depths; core: core
    field.  Returns (D, crust)."""
    rem = None
    for T, d in zip(tears_k, depths):
        m = np.minimum(T, F + d)
        rem = m if rem is None else np.maximum(rem, m)
    crust = np.maximum(F, rem) if rem is not None else F
    return np.minimum(crust, core), crust


def erosion(P, F, layers=3, step=0.003, scale=7.0, taus=(-0.04, 0.12, 0.27), seed=0, fine=0.40):
    """Flaking: thin surface layers worn away in irregular, nested patches with crisp terrace edges
    (step metres per layer)."""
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


def lumps(P, seed=0, amp=1.0, grain=None, grain_amp=0.0):
    """Organic surface relief (positive = into the surface): broad swellings, smaller lumps, a little
    wrinkling; with grain = a unit direction, a fibrous grain stretched along it (bark, sinew)."""
    out = amp * 0.0090 * S.fbm(P, 2.2, 2, seed=seed + 11)
    out += amp * 0.0050 * S.fbm(P, 5.5, 3, seed=seed)
    out += amp * 0.0018 * S.fbm(P, 22.0, 2, seed=seed + 7)
    r = S.ridged(P, 8.0, 2, seed=seed + 2)
    out += amp * 0.0022 * S.sstep(0.93, 0.99, r)                     # a few shallow wrinkles
    if grain is not None and grain_amp > 0:
        G = S.frame_from_z(grain)                     # columns: two across the grain, one along it
        L = P @ G
        Q = np.stack([L[:, 0] * 26.0, L[:, 1] * 26.0, L[:, 2] * 2.2], 1)
        out += grain_amp * S.fbm(Q, 1.0, 3, seed=seed + 19)
    return out


def pits(P, F, scale=18.0, seed=0, share=0.40, r0=0.005, r1=0.011, cap=0.008):
    """Scattered pits eaten into the plating: round the feature point of some cells, a small
    irregular pocket down to at most `cap` below the surface.  Returns a field to subtract."""
    F1, F2, cid = S.cells(P, scale, seed=seed)
    r = r0 + (r1 - r0) * S.hash01((cid * 1e6).astype(np.int64), seed + 1)
    r = r * (1.0 + 0.30 * S.fbm(P, 60.0, 2, seed=seed + 2))
    pit = np.maximum(F1 - r, -(F + cap * (0.5 + 0.5 * cid)))
    return np.where(cid < share, pit, 1.0)


def bites(P, F, scale=4.0, seed=0, share=0.35, r0=0.045, r1=0.075, cap=0.016):
    """Chips flaked out of the plating (flat-bottomed, at most `cap` deep).  Returns a field to subtract."""
    F1, F2, cid = S.cells(P, scale, seed=seed)
    r = r0 + (r1 - r0) * S.hash01((cid * 1e6).astype(np.int64), seed + 1)
    r = r * (1.0 + 0.35 * S.fbm(P, 28.0, 2, seed=seed + 2))
    chip = np.maximum(F1 - r, -(F + cap * (0.6 + 0.4 * cid)))
    return np.where(cid < share, chip, 1.0)


def hem(u, z0, amp=0.05, seed=0, freq=9.0, shard=0.55):
    """A ragged lower edge for a hanging flap: its height at each point - a base height z0 with
    long, irregular pointed shards hanging below it (amp = the longest shard).  u = the horizontal
    coordinate along the edge (metres), so the shards are spaced along it."""
    u = np.asarray(u, float)
    n1 = S.fbm(np.stack([u * freq, np.full(len(u), seed * 0.37), np.zeros(len(u))], 1), 1.0, 3, seed=seed)
    n2 = S.fbm(np.stack([u * freq * 2.7, np.full(len(u), seed * 0.53), np.ones(len(u))], 1), 1.0, 2, seed=seed + 3)
    points = S.sstep(shard - 0.5, 1.0, 0.5 + 0.5 * n1) ** 1.5
    return z0 - amp * points - 0.18 * amp * (0.5 + 0.5 * n2)


def flap(P, F_ext, t, edge):
    """A free-hanging flap of plating: the shell of thickness t just inside F_ext's surface, below
    the body (the caller restricts where), ending at a ragged lower edge (edge = its height at P).
    Returns the flap's field."""
    shell = np.maximum(F_ext, -(F_ext + t))
    return np.maximum(shell, edge - P[:, 2])


def scallops(P, scale=30.0, depth=0.004, seed=0, sharp=1.0):
    """Hammered, pumice-like relief: every cell a shallow dish, sharp ridges along the cell borders
    (positive = into the surface).  scale = 1 / cell size (per metre), depth = deepest dish."""
    F1, F2, cid = S.cells(P, scale, seed=seed)
    e = 0.5 * (F2 - F1)
    R = 0.5 / scale
    return depth * S.sstep(0.0, R * sharp, e) * (0.55 + 0.45 * cid)


def cells_fp(P, scale, seed=0, jitter=0.85):
    """Cellular noise like S.cells, plus each point's offset from its nearest feature point (metres)."""
    Q = np.asarray(P, np.float64) * scale
    i = np.floor(Q).astype(np.int64)
    f = Q - i
    n = len(Q)
    F1 = np.full(n, 1e9)
    F2 = np.full(n, 1e9)
    cid = np.zeros(n)
    D = np.zeros((n, 3))
    for dx in (-1, 0, 1):
        for dy in (-1, 0, 1):
            for dz in (-1, 0, 1):
                cx, cy, cz = i[:, 0] + dx, i[:, 1] + dy, i[:, 2] + dz
                ox = dx + 0.5 + jitter * (S._u01(S._hash(cx, cy, cz, seed)) - 0.5) - f[:, 0]
                oy = dy + 0.5 + jitter * (S._u01(S._hash(cx, cy, cz, seed + 101)) - 0.5) - f[:, 1]
                oz = dz + 0.5 + jitter * (S._u01(S._hash(cx, cy, cz, seed + 202)) - 0.5) - f[:, 2]
                d2 = ox * ox + oy * oy + oz * oz
                closer = d2 < F1
                F2 = np.where(closer, F1, np.minimum(F2, d2))
                F1 = np.where(closer, d2, F1)
                cid = np.where(closer, S._u01(S._hash(cx, cy, cz, seed + 303)), cid)
                D[closer] = -np.stack([ox[closer], oy[closer], oz[closer]], 1)
    return np.sqrt(F1) / scale, np.sqrt(F2) / scale, cid, D / scale


def facets(P, scale=12.0, depth=0.006, seed=0, tilt=0.25):
    """Chipped plating: the surface broken into irregular flat facets (cells of size about 1/scale),
    each set at its own depth and tilted its own way, so neighbours meet in crisp steps and ridges -
    flaked bark or flint rather than hammered metal.  Positive = into the surface."""
    F1, F2, cid, D = cells_fp(P, scale, seed=seed)
    k = (cid * 1e6).astype(np.int64)
    dv = np.stack([S.hash01(k, seed + 11), S.hash01(k, seed + 12), S.hash01(k, seed + 13)], 1) - 0.5
    dv /= np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-6)
    return depth * (0.20 + 0.80 * cid) + tilt * (D * dv).sum(1)


def decay(P, F, seed, amp=1.0, size=1.0, grain=None):
    """Decayed organic plating applied to a form F (amp scales the relief, size the feature sizes):
    broad lumps (with a vertical fibrous grain if `grain` is given), a hammered field of shallow
    dishes with sharp rims, pits large and small, chips flaked out, thin layers worn away."""
    k = 1.0 / size
    F = F + amp * lumps(P, seed=seed, amp=0.9, grain=grain, grain_amp=0.0014 if grain is not None else 0.0)
    F = F + amp * scallops(P, scale=22.0 * k, depth=0.0068 * size, seed=seed + 1, sharp=0.8)
    F = F + amp * scallops(P, scale=52.0 * k, depth=0.0024 * size, seed=seed + 2, sharp=0.8)
    F = S.smax(F, -pits(P, F, scale=26.0 * k, seed=seed + 3, share=0.55, r0=0.0040 * size, r1=0.0100 * size, cap=0.0090 * size), 0.0012)
    F = S.smax(F, -pits(P, F, scale=58.0 * k, seed=seed + 6, share=0.35, r0=0.0020 * size, r1=0.0036 * size, cap=0.0045 * size), 0.0006)
    F = S.smax(F, -bites(P, F, scale=5.5 * k, seed=seed + 4, share=0.42, r0=0.028 * size, r1=0.056 * size, cap=0.014 * size), 0.003)
    return erosion(P, F, layers=3, step=0.0040 * amp * size, scale=5.5 * k, seed=seed + 5)


def decay_chipped(P, F, seed, amp=1.0, size=1.0, grain=None):
    """Decayed plating, chipped: broad gentle swellings (a vertical fibrous grain if `grain` is
    given), the surface broken into tilted flat facets large and small with crisp steps between,
    pits large and small, chips flaked out, thin layers worn away."""
    k = 1.0 / size
    F = F + amp * lumps(P, seed=seed, amp=0.45, grain=grain, grain_amp=0.0012 if grain is not None else 0.0)
    F = F + amp * facets(P, scale=11.0 * k, depth=0.0070 * size, seed=seed + 1, tilt=0.16)
    F = F + amp * facets(P, scale=27.0 * k, depth=0.0032 * size, seed=seed + 2, tilt=0.10)
    F = F + amp * scallops(P, scale=52.0 * k, depth=0.0016 * size, seed=seed + 7, sharp=0.8)
    F = S.smax(F, -pits(P, F, scale=26.0 * k, seed=seed + 3, share=0.55, r0=0.0040 * size, r1=0.0100 * size, cap=0.0090 * size), 0.0012)
    F = S.smax(F, -pits(P, F, scale=58.0 * k, seed=seed + 6, share=0.45, r0=0.0020 * size, r1=0.0036 * size, cap=0.0045 * size), 0.0006)
    F = S.smax(F, -bites(P, F, scale=5.5 * k, seed=seed + 4, share=0.42, r0=0.028 * size, r1=0.056 * size, cap=0.014 * size), 0.003)
    return erosion(P, F, layers=3, step=0.0040 * amp * size, scale=5.5 * k, seed=seed + 5)


def decay_bone(P, F, seed, amp=1.0, size=0.72):
    """Decayed plating over bone (the skull and jaw): flat facets with crisp steps, dense pores, a few
    pits and chips, little wear - so the planes of the skull read clearly."""
    k = 1.0 / size
    F = F + amp * 0.0030 * S.fbm(P, 2.6 * k, 2, seed=seed + 11)
    F = F + amp * facets(P, scale=8.0 * k, depth=0.0055 * size, seed=seed + 1, tilt=0.13)
    F = F + amp * facets(P, scale=20.0 * k, depth=0.0020 * size, seed=seed + 2, tilt=0.07)
    F = S.smax(F, -pits(P, F, scale=26.0 * k, seed=seed + 3, share=0.30, r0=0.0035 * size, r1=0.0080 * size, cap=0.0070 * size), 0.0010)
    F = S.smax(F, -pits(P, F, scale=64.0 * k, seed=seed + 6, share=0.55, r0=0.0016 * size, r1=0.0030 * size, cap=0.0040 * size), 0.0005)
    F = S.smax(F, -bites(P, F, scale=5.0 * k, seed=seed + 4, share=0.22, r0=0.020 * size, r1=0.045 * size, cap=0.010 * size), 0.002)
    return erosion(P, F, layers=2, step=0.0025 * amp * size, scale=4.5 * k, seed=seed + 5, fine=0.2)


def ragged_edge(P, base, amp, seed, freq=22.0, down=DOWN):
    """The height of a hanging sheet's torn lower edge at P: `base` (a height, per point) minus long,
    irregular pointed shards (up to `amp`) - vertical stripes of noise, so the shards hang straight
    down whichever way the surface faces."""
    G = S.frame_from_z(-np.asarray(down, float))
    L = P @ G
    Q = np.stack([L[:, 0] * freq, L[:, 1] * freq, L[:, 2] * 1.4], 1)
    n1 = S.fbm(Q, 1.0, 3, seed=seed)
    n2 = S.fbm(Q * np.array([2.6, 2.6, 2.0]), 1.0, 2, seed=seed + 3)
    points = S.sstep(0.02, 0.55, n1) ** 1.3
    return base - amp * points - 0.16 * amp * (0.5 + 0.5 * n2)


def torn_edge(P, base, amp, scale=9.0, seed=0, jag=0.20, short=0.18):
    """The torn lower edge of a sheet of plating, hanging from a height `base` (per point): pointed,
    straight-sided shards of random length (up to `amp`), about `scale` of them per metre across, a
    share `short` of them broken off short; the line itself finely jagged."""
    Q = np.array(P, float)
    Q[:, 2] = 0.0                                   # horizontal cells: the shards hang straight down
    F1, F2, cid = S.cells(Q, scale, seed=seed)
    u = np.clip((F2 - F1) * scale, 0.0, 1.0)        # 0 at the notches between shards, about 1 mid-shard
    L = amp * np.where(cid < short, 0.10 + 0.25 * cid / short,
                       0.30 + 0.70 * np.clip((cid - short) / (1 - short), 0.0, 1.0) ** 1.4)
    edge = base - L * u
    return edge + jag * amp * 0.20 * S.fbm(P * np.array([1.0, 1.0, 0.4]), 45.0, 2, seed=seed + 7)


def shards(w, amp, scale=8.0, seed=0, short=0.20, fine=0.30):
    """How far a torn edge hangs below its line at w (metres along the edge): a row of pointed,
    straight-sided shards of random widths (about 1/scale), random lengths (up to amp; a share
    `short` broken off short) and off-centre tips, with a row of smaller teeth along their sides."""
    def row(w, amp, scale, seed, short):
        q = w * scale
        i = np.floor(q).astype(np.int64)
        off = lambda k: (S.hash01(k, seed) - 0.5) * 0.70
        a, b = i + off(i), i + 1 + off(i + 1)
        lo = q < a
        hi = q >= b
        ia = np.where(lo, i - 1, np.where(hi, i + 1, i))
        a = np.where(lo, i - 1 + off(i - 1), np.where(hi, b, a))
        b = np.where(lo, i + off(i), np.where(hi, i + 2 + off(i + 2), b))
        t = np.clip((q - a) / np.maximum(b - a, 1e-6), 0.0, 1.0)
        c = 0.28 + 0.44 * S.hash01(ia, seed + 1)
        u = np.where(t < c, t / c, (1.0 - t) / (1.0 - c))
        h = S.hash01(ia, seed + 2)
        L = amp * np.where(h < short, 0.08 + 0.22 * h / short, 0.32 + 0.68 * np.clip((h - short) / (1 - short), 0, 1) ** 1.3)
        return L * u ** (0.8 + 0.5 * S.hash01(ia, seed + 3))
    out = row(w, amp, scale, seed, short)
    if fine > 0:
        out = out + row(w + 0.37, amp * fine, scale * 3.1, seed + 11, 0.3)
    return out


def lip_tear(below, w, P, depth0=0.035, depth1=0.11, seed=0, cover=0.55, scale=3.0):
    """An opening in the plating just under a sheet's torn lip, so that its shards hang in front of
    dark fibres: below = metres under the lip (per point), w = metres along it.  A band from the lip
    down to a ragged lower edge (whose own teeth point up), between depth0 and depth1 tall, in
    patches along about `cover` of the lip.  Positive inside (metres)."""
    band = depth0 + (depth1 - depth0) * S.sstep(-0.15, 0.15, S.fbm(P, 7.0, 2, seed=seed + 1))
    up = shards(w + 0.11, 0.50 * depth1, scale=16.0, seed=seed + 2, short=0.35, fine=0.0)
    T = np.minimum(below + 0.004, band - up - below)
    patch = (S.fbm(P, scale, 3, seed=seed + 3) - S.lerp(0.25, -0.25, cover)) * 0.30
    return np.minimum(T, patch)


def decay_plates(P, F, seed, amp=1.0, size=1.0, grain=None):
    """Decayed plating, as the concept shows it: broad, fairly flat plates (big tilted facets meeting
    in low crisp steps), a fine fibrous grain, dense small pores, a few larger pits, chips flaked out
    and thin layers worn away in patches.  Little mid-scale lumpiness - it read as clay."""
    k = 1.0 / size
    F = F + amp * 0.0045 * S.fbm(P, 2.2 * k, 2, seed=seed + 11)
    if grain is not None:
        G = S.frame_from_z(grain)
        L = P @ G
        F = F + amp * 0.0010 * S.fbm(np.stack([L[:, 0] * 30.0, L[:, 1] * 30.0, L[:, 2] * 2.5], 1), 1.0, 3, seed=seed + 19)
    F = F + amp * facets(P, scale=7.0 * k, depth=0.0060 * size, seed=seed + 1, tilt=0.09)
    F = F + amp * facets(P, scale=17.0 * k, depth=0.0022 * size, seed=seed + 2, tilt=0.05)
    F = S.smax(F, -pits(P, F, scale=24.0 * k, seed=seed + 3, share=0.30, r0=0.0040 * size, r1=0.0085 * size, cap=0.0080 * size), 0.0010)
    F = S.smax(F, -pits(P, F, scale=62.0 * k, seed=seed + 6, share=0.55, r0=0.0018 * size, r1=0.0032 * size, cap=0.0045 * size), 0.0005)
    F = S.smax(F, -bites(P, F, scale=4.5 * k, seed=seed + 4, share=0.30, r0=0.030 * size, r1=0.060 * size, cap=0.012 * size), 0.002)
    return erosion(P, F, layers=3, step=0.0035 * amp * size, scale=4.0 * k, seed=seed + 5, fine=0.25)


def sheet(Fe, t, lower, upper=None, z=None):
    """A sheet of plating of thickness t lying just inside the envelope Fe's surface, between a torn
    lower edge and (optionally) an upper edge (heights per point; z = the points' heights)."""
    shell = np.maximum(Fe, -(Fe + t))
    out = np.maximum(shell, lower - z)
    if upper is not None:
        out = np.maximum(out, z - upper)
    return out


# ----------------------------------------------------------------------------- V3: leaf plating

def _ring(j, n):
    return j if n is None else np.mod(j, n)


def leaf(w, amp, width=0.060, seed=0, sharp=(1.6, 2.7), minor=0.42, short=0.18, loop=None):
    """How far a leaf-like plate edge hangs below its line at w (metres along the edge): a row of
    lobes about `width` wide, each hanging to a sharp spine (up to `amp`; random lengths, a share
    `short` of them small) with concave, scalloped sides (holly or oak leaf: the higher `sharp`, the
    narrower the spines and the rounder the scallops), and a smaller spine on many scallops
    (`minor` of amp).  loop = the edge's length if it closes on itself (round a limb or the body):
    the lobes then fit it exactly, with no seam."""
    def row(w, amp, width, seed, short, loop):
        n = None
        if loop:
            n = max(3, int(round(loop / width)))
            width = loop / n
            w = np.mod(w, loop)
        q = w / width
        k = np.floor(q).astype(np.int64)

        def spine(j):
            jj = _ring(j, n)
            return (j + 0.5 + (S.hash01(jj, seed) - 0.5) * 0.55) * width

        best = np.zeros(len(w))
        for j in (k - 1, k, k + 1):
            jj = _ring(j, n)
            pj, pl, pr = spine(j), spine(j - 1), spine(j + 1)
            h = S.hash01(jj, seed + 2)
            L = amp * np.where(h < short, 0.15 + 0.30 * h / short, 0.50 + 0.50 * np.clip((h - short) / (1 - short), 0, 1))
            e = S.lerp(sharp[0], sharp[1], S.hash01(jj, seed + 3))
            reach = np.where(w < pj, 0.5 * (pj - pl), 0.5 * (pr - pj))
            u = np.clip(1.0 - np.abs(w - pj) / np.maximum(reach, 1e-6), 0.0, 1.0)
            best = np.maximum(best, L * u ** e)
        return best
    out = row(w, amp, width, seed, short, loop)
    if minor > 0:
        out = np.maximum(out, row(w + 0.37 * width, amp * minor, width, seed + 7, 0.45, loop))
    return out


def windows(below, w, P, seed=0, period=0.16, density=0.40, h=(0.05, 0.15), hw=(0.020, 0.045), up=0.004, loop=None):
    """Almond-shaped windows broken through the plating under a lobed edge, so its lobes hang over
    dark fibres: below = metres under the edge (per point), w = metres along it.  The edge is cut
    into cells about `period` long; a share `density` of them hold a window - its top on the edge
    (`up` above it), `hw` half-wide there, its sides curving in to a rounded point `h` below.
    Positive inside (metres)."""
    n = None
    if loop:
        n = max(2, int(round(loop / period)))
        period = loop / n
        w = np.mod(w, loop)
    q = w / period
    k = np.floor(q).astype(np.int64)
    best = np.full(len(w), -1.0)
    for j in (k - 1, k, k + 1):
        jj = _ring(j, n)
        has = S.hash01(jj, seed) < density
        wc = (j + 0.5 + (S.hash01(jj, seed + 1) - 0.5) * 0.45) * period
        hh = S.lerp(h[0], h[1], S.hash01(jj, seed + 2))
        hwj = S.lerp(hw[0], hw[1], S.hash01(jj, seed + 3))
        T = _almond(below, w - wc, hh, hwj, up)
        best = np.maximum(best, np.where(has, T, -1.0))
    return best + 0.0035 * S.fbm(P, 38.0, 2, seed=seed + 5)


def _almond(below, dw, hh, hw, up):
    t = np.clip(below / hh, 0.0, 1.0)
    half = hw * np.clip(1.0 - t ** 1.7, 0.0, 1.0) ** 0.75
    return np.minimum(np.minimum(half - np.abs(dw), below + up), hh - below)


def window_list(below, w, P, specs, seed=0, up=0.004, loop=None):
    """Windows at given places under an edge: specs = [(w centre, half-width, height), ...]."""
    out = np.full(len(w), -1.0)
    for i, (wc, hw, hh) in enumerate(specs):
        dw = w - wc
        if loop:
            dw = np.mod(dw + 0.5 * loop, loop) - 0.5 * loop
        out = np.maximum(out, _almond(below, dw, hh, hw, up))
    return out + 0.0045 * S.fbm(P, 30.0, 2, seed=seed + 9)


def decay_bark(P, F, seed, amp=1.0, size=1.0):
    """Weathered, bark-like plating (V3): soft swellings, a fine network of shallow cracks and veins,
    small facets, dense pores, pits, chips flaked out and thin layers worn away."""
    k = 1.0 / size
    F = F + amp * 0.0042 * S.fbm(P, 2.6 * k, 2, seed=seed + 11)
    F = F + amp * 0.0016 * S.fbm(P, 9.0 * k, 2, seed=seed + 12)
    F = F + amp * 0.0017 * S.ridged(P, 13.0 * k, 2, seed=seed + 13) ** 3
    F = F + amp * facets(P, scale=15.0 * k, depth=0.0024 * size, seed=seed + 2, tilt=0.05)
    F = S.smax(F, -pits(P, F, scale=30.0 * k, seed=seed + 3, share=0.35, r0=0.0030 * size, r1=0.0068 * size, cap=0.0060 * size), 0.0008)
    F = S.smax(F, -pits(P, F, scale=72.0 * k, seed=seed + 6, share=0.55, r0=0.0014 * size, r1=0.0026 * size, cap=0.0035 * size), 0.0004)
    F = S.smax(F, -bites(P, F, scale=6.0 * k, seed=seed + 4, share=0.20, r0=0.016 * size, r1=0.036 * size, cap=0.008 * size), 0.0015)
    return erosion(P, F, layers=2, step=0.0024 * amp * size, scale=5.0 * k, seed=seed + 5, fine=0.30)


def plates(P, scale=8.0, depth=0.010, seed=0, warp=0.024, tilt=0.05, rim=0.0022):
    """Overlapping bark plates: the surface broken into irregular plates about 1/scale across whose
    borders wander and lobe (the cells are found in a warped space), each plate set at its own depth
    and tilted its own way, so neighbours meet in crisp, uneven steps; a thin raised rim runs along
    each plate's edge.  Positive = into the surface (add to a form)."""
    W = np.stack([S.fbm(P, 7.0, 2, seed=seed + 31), S.fbm(P, 7.0, 2, seed=seed + 32), S.fbm(P, 7.0, 2, seed=seed + 33)], 1)
    W = W + 0.40 * np.stack([S.fbm(P, 21.0, 2, seed=seed + 34), S.fbm(P, 21.0, 2, seed=seed + 35), S.fbm(P, 21.0, 2, seed=seed + 36)], 1)
    F1, F2, cid, D = cells_fp(P + warp * W, scale, seed=seed)
    k = (cid * 1e6).astype(np.int64)
    dv = np.stack([S.hash01(k, seed + 11), S.hash01(k, seed + 12), S.hash01(k, seed + 13)], 1) - 0.5
    dv /= np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-6)
    e = 0.5 * (F2 - F1)
    return depth * (0.12 + 0.88 * cid) + tilt * (D * dv).sum(1) - rim * np.exp(-(e / 0.0045) ** 2)
