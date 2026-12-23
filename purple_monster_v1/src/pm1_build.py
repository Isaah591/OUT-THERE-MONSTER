"""Purple Monster V1, step 1: the sculpt.

One continuous organism, computed as a volume and turned into a single mesh:

  inner body   charcoal flesh, creased and fibrous along the limbs (pm1_shape.body); it is what shows in the hollows
  main         the sheets of dead purple tissue. Each is a membrane hung over scattered peaks: raised ridges run from
               peak to peak, the cells between them sink in, and where cells are torn away the edge is left as points with
               concave bites between them. Sheets thin out and lift off the body at their edges.
  over         a second set of torn sheets lying on top of the first
  flaps        curled, pointed shreds: crown, shoulders, back, elbows, forearms, thighs, shins, feet
  mouth, teeth, strips of tissue across the cheeks

Which main cells are present is read from analysis/coverage.json (the patch layout of the concept sheet).

    python pm1_build.py --voxel 0.005 --out model/work/preview.npz
"""
import argparse, json, os, sys, time
for _v in ('OMP_NUM_THREADS', 'OPENBLAS_NUM_THREADS', 'MKL_NUM_THREADS'):
    os.environ.setdefault(_v, '1')                          # the work is split over processes instead
from multiprocessing import Pool
import numpy as np
from scipy import ndimage as ni
from scipy.spatial import cKDTree
from skimage.measure import marching_cubes

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import pm1_shape as S
from pm1_noise import noise, fbm

LO, HI = np.array([-.86, -.60, -.012]), np.array([.86, .46, 2.52])
COV = json.load(open(os.path.join(HERE, '..', 'analysis', 'coverage.json')))
SID = {n: i for i, n in enumerate(S.SEGN)}
KIND = np.array([n.split('_')[0] for n in S.SEGN])

# amplitude of the tissue (1 = trunk and limbs), and cell size in metres, per segment kind
AMP = dict(torso=1.0, pelvis=.85, upperarm=.95, forearm=.90, hand=.11, thigh=1.0, shin=1.0, foot=.50, head=.62, neck=.55)
CELL = dict(torso=.0325, pelvis=.0325, upperarm=.033, forearm=.032, hand=.0205, thigh=.0335, shin=.033, foot=.030, head=.0265,
            neck=.032)
# relief of the creases, apart from the thickness of the sheet
REL = dict(torso=.60, pelvis=.56, upperarm=.60, forearm=.58, hand=.34, thigh=.60, shin=.62, foot=.46, head=.62, neck=.5)
REL_A = np.array([REL[k] for k in KIND])
AMP_A = np.array([AMP[k] for k in KIND]); CELL_A = np.array([CELL[k] for k in KIND])
G = {}                                                       # shared with the worker processes


def blue(d, seed=3):
    """tileable blue-noise points in the unit cube, about d apart"""
    rng = np.random.default_rng(seed)
    P = rng.random((int(9 / d ** 3), 3)); T = cKDTree(P, boxsize=1.0)
    alive = np.ones(len(P), bool); keep = []
    for q in range(len(P)):
        if alive[q]:
            keep.append(q); alive[T.query_ball_point(P[q], d * .86)] = False
    return P[keep]


def smooth(x, a, b):
    t = np.clip((x - a) / (b - a), 0, 1)
    return t * t * (3 - 2 * t)


# ------------------------------------------------------------------------------------------------ level sets and seeds
def coarse(h=.01):
    n = np.ceil((HI - LO) / h).astype(int)
    D = np.full(n, .5, np.float32); B = 16
    for i in range(0, n[0], B):
        for j in range(0, n[1], B):
            for k in range(0, n[2], B):
                I = np.stack(np.meshgrid(np.arange(i, min(i + B, n[0])), np.arange(j, min(j + B, n[1])),
                                         np.arange(k, min(k + B, n[2])), indexing='ij'), -1)
                D[I[..., 0], I[..., 1], I[..., 2]] = S.body(I.reshape(-1, 3) * h + LO).reshape(I.shape[:3])
    return D, h


def surface(D, h, level):
    v, f, _, _ = marching_cubes(D, level)
    v = v * h + LO
    g = np.stack(np.gradient(D, h), -1)
    nrm = np.stack([ni.map_coordinates(g[..., i], ((v - LO) / h).T, order=1) for i in range(3)], -1)
    return v, f, nrm / (np.linalg.norm(nrm, axis=1)[:, None] + 1e-9)


def scatter(v, f, nrm, spacing, seed, tries=14, uneven=False):
    """blue-noise points on a surface; spacing(points) gives the local distance."""
    rng = np.random.default_rng(seed)
    a, b, c = v[f[:, 0]], v[f[:, 1]], v[f[:, 2]]
    ar = np.linalg.norm(np.cross(b - a, c - a), axis=1) / 2
    m = int(ar.sum() / (.02 ** 2) * tries)
    i = rng.choice(len(f), m, p=ar / ar.sum())
    r1, r2 = np.sqrt(rng.random(m)), rng.random(m)
    P = a[i] * (1 - r1)[:, None] + b[i] * (r1 * (1 - r2))[:, None] + c[i] * (r1 * r2)[:, None]
    N = nrm[f[i, 0]]
    sp = spacing(P) * rng.choice([.62, .85, 1.08, 1.4], m, p=[.16, .28, .34, .22]) if uneven else spacing(P)
    T = cKDTree(P)
    alive = np.ones(m, bool); keep = []
    for q in range(m):                                       # greedy, in random order
        if alive[q]:
            keep.append(q)
            alive[T.query_ball_point(P[q], sp[q] * .86)] = False
    return P[keep], N[keep], sp[keep]


def coverage(P, N, seg, t, u):
    """how much of a sheet the concept shows here, 0..1"""
    out = np.full(len(P), np.nan)
    ti = t * (28 - 1); ui = (u + 1) / 2 * (12 - 1)
    for n, i in SID.items():
        m = seg == i
        if not m.any() or n not in COV['front']:
            continue
        g = lambda v: ni.gaussian_filter(np.array(COV[v][n]), (.9, .7), mode='nearest')
        fr = ni.map_coordinates(g('front'), [ti[m], ui[m]], order=1, mode='nearest')
        bk = ni.map_coordinates(g('back'), [ti[m], ui[m]], order=1, mode='nearest')
        w = smooth(-N[m, 1], -.45, .45)
        out[m] = fr * w + bk * (1 - w)
    return out


# ------------------------------------------------------------------------------------------------ layers
def make_layer(name, D, h, level, scale, seed, keep_fn, bite):
    v, f, nrm = surface(D, h, level)
    P, N, s = scatter(v, f, nrm, lambda p: CELL_A[S.segment(p)[0]] * scale, seed, uneven=True)
    seg, t, u, F = S.segment(P)
    F = F - N * (F * N).sum(1)[:, None]                      # flow along the surface
    F /= np.linalg.norm(F, axis=1)[:, None] + 1e-6
    rng = np.random.default_rng(seed + 1)
    keep = keep_fn(P, N, seg, t, u, rng)
    keep, lock = keep if isinstance(keep, tuple) else (keep, np.zeros(len(P), bool))
    first = keep.copy()
    _, nb = cKDTree(P).query(P, k=13)
    for _ in range(4):                                       # large torn sheets and large gaps, not many small holes
        keep = np.where(lock, first, keep[nb].mean(1) + .16 * keep > .58)
    L = dict(P=P, N=N, s=s, F=F, seg=seg, amp=AMP_A[seg], rel=REL_A[seg], keep=keep, r=rng.random((len(P), 4)), tree=cKDTree(P))
    off = ~keep
    L['toff'] = cKDTree(P[off]); L['Roff'] = np.clip(s[off], .75 * CELL_A[seg[off]], None) * rng.uniform(bite[0], bite[1], off.sum())
    print(f'  {name}: {len(P)} cells, {keep.mean():.0%} present')
    return L


def main_keep(P, N, seg, t, u, rng):
    c = coverage(P, N, seg, t, u)
    k = KIND[seg]
    n = .12 * fbm(P, .12, 1) + rng.normal(0, .035, len(P))
    thr = np.select([k == 'torso', k == 'pelvis', k == 'upperarm', k == 'forearm', k == 'thigh', k == 'shin', k == 'foot'],
                    [.52, .50, .56, .56, .56, .57, .46], .4)
    keep = np.where(np.isnan(c), True, c + n > thr)
    sideways = np.abs(N[:, 1]) < .45                         # the flanks are seen in no panel but the side view: mostly covered
    keep |= np.isin(k, ['upperarm', 'thigh', 'shin', 'foot']) & sideways & (c + n > .34) & (np.sign(P[:, 0]) * N[:, 0] > 0)
    # hands are covered, but for the hollow of the palm; the neck is dark below the jaw
    keep &= ~((k == 'neck') & (N[:, 1] < .15))
    # the waist stays dark all round, a few torn strips cross it
    w = (k == 'torso') & (P[:, 2] < 1.52) & (P[:, 2] > 1.40)
    keep &= ~(w & (fbm(P, .07, 3) + rng.normal(0, .2, len(P)) < .12))
    q = S.head_local(P)
    h = k == 'head'
    keep[h] = True
    keep &= ~in_hollow(P, .012) | h
    pt = np.c_[P[:, 0] / .002154 + 350, 1250 - P[:, 2] / .002154]
    tr = np.isin(k, ['torso', 'pelvis']) & (N[:, 1] < -.10)
    keep[tr] = np.any([inside(pt[tr] + rng.normal(0, 3, (tr.sum(), 2)), q_) for q_ in TRUNK], 0)
    bx = np.c_[397 - P[:, 0] / .001912, 1365 - P[:, 2] / .001912]          # the back view, where image left is +X
    bk = np.isin(k, ['torso', 'pelvis', 'thigh']) & (N[:, 1] > .10)
    pel = bk & inside(bx, BACKP)
    keep |= pel; keep &= ~(bk & (k != 'thigh') & ~pel & (P[:, 2] < 1.475))
    # the pelvis wedge also covers the roots of the thighs that it overlaps
    ov = (k == 'thigh') & (N[:, 1] < -.10) & inside(pt, TRUNK[2])
    keep |= ov
    lock = tr | ov | h | pel | (bk & (k != 'thigh') & (P[:, 2] < 1.475))
    keep &= ~((np.abs(q[:, 0]) < .16) & (q[:, 2] < -.165) & (q[:, 2] > -.27) & (q[:, 1] > -.09) & (q[:, 1] < .12) & (h | (k == 'neck')))
    return keep, lock


def inside(px_, poly):
    x, y = px_[:, 0], px_[:, 1]; c = np.zeros(len(px_), bool)
    for (x1, y1), (x2, y2) in zip(poly, poly[1:] + poly[:1]):
        c ^= ((y1 > y) != (y2 > y)) & (x < (x2 - x1) * (y - y1) / (y2 - y1 + 1e-9) + x1)
    return c


# the sheets on the front of the trunk, outlined on the concept's front view (pixels)
TRUNK = [[(236, 444), (300, 404), (385, 386), (466, 402), (474, 468), (466, 512), (474, 540), (442, 548), (414, 516), (356, 490),
          (312, 512), (268, 508), (238, 484)],                                                       # chest
         [(268, 578), (330, 564), (398, 552), (470, 562), (446, 580), (340, 584)],                   # torn strip across the belly
         [(264, 608), (300, 614), (352, 622), (442, 608), (428, 640), (416, 680), (394, 710), (368, 688), (332, 650), (296, 630)]]
BACKP = [(296, 655), (340, 632), (395, 620), (470, 645), (500, 690), (478, 748), (436, 764), (412, 838), (372, 836), (350, 776),
         (292, 780), (232, 812), (246, 722)]


def in_hollow(P, grow=0.0):
    """the black gaps of the concept: beside the neck above the collarbones, under the ribs"""
    return np.min([e(P) for e in S.HOLLOWS], 0) < grow


def over_keep(P, N, seg, t, u, rng):
    c = coverage(P, N, seg, t, u)
    k = KIND[seg]
    n = fbm(P, .085, 4) + rng.normal(0, .10, len(P))
    keep = np.where(np.isnan(c), False, (c > .60) & (n > .10))
    back = (k == 'torso') & (N[:, 1] > .1) & (P[:, 2] > 1.66)
    keep |= back & (n > -.10)
    sh = (k == 'upperarm') & (P[:, 2] > 1.70)
    keep |= sh & (n > -.12)
    q = S.head_local(P)
    keep |= (k == 'head') & (q[:, 2] > .105) & (n > -.10)
    keep |= (k == 'head') & (q[:, 1] > .0) & (n > -.05) & (q[:, 2] > -.08)
    keep &= ~np.isin(k, ['hand', 'neck']) & ~in_hollow(P, .03)
    return keep


#            base  cell  tilt  ridge peak  lift  thin  taper
PARAM = {
    'main':  (.0215, .0012, .0018, .0130, .0095, .0030, .0070, .024),
    'over':  (.0345, .0020, .0060, .0125, .0100, .0060, .0070, .026),
}


def crumple(P, size=.0145):
    """finer creases, the same everywhere in space: height (about -0.5..0.5) and a thin web of crease lines"""
    w, _ = G['Tfine'].query(np.mod(P / G['tile'], 1.0), k=2, workers=1)
    w = w * G['tile']
    return w[:, 0] / size - .5, np.exp(-(w[:, 1] - w[:, 0]) / .0024)


def sheet(P, d0, L, prm, attr=False):
    """field of one torn, ridged membrane (negative inside)."""
    base, cell, tilt, ridge, peak, lift, thin, taper = prm
    _, i0 = L['tree'].query(P, k=1, workers=1)
    f0 = L['F'][i0]; a0 = L['amp'][i0]
    q = P - f0 * (.35 * np.clip(d0 - base * a0, -.02, .04))[:, None]          # upper parts hang over what lies below
    q = q + np.stack([noise(P, .042, c) * 1.0 + noise(P, .019, c + 3) * .46 for c in range(3)], -1) * (.0062 * (.5 + .5 * a0))[:, None]
    dist, idx = L['tree'].query(q, k=4, workers=1)
    i = idx[:, 0]
    wgt = 1 / (dist ** 2 + 1e-6); wgt /= wgt.sum(1)[:, None]
    amp = (L['amp'][idx] * wgt).sum(1); rel = (L['rel'][idx] * wgt).sum(1)
    s = np.minimum(L['s'][i], .042)
    a1 = (dist[:, 1] - dist[:, 0]) / s; a2 = (dist[:, 2] - dist[:, 0]) / s
    # crumpled membrane: straight slopes from the low middle of a cell up to sharp creases, highest where creases meet
    f1 = np.sqrt(dist[:, 0] ** 2 + (.10 * s) ** 2) / s
    pk = (1 - np.clip((a1 + a2) / 1.0, 0, 1)) ** 2
    along = ((q - L['P'][i]) * L['F'][i]).sum(1) / s
    r = L['r'][i]
    pr = (L['r'][idx[:, :3], 1]).mean(1)
    db, ib = L['toff'].query(q, k=3, workers=1)
    e = (db - L['Roff'][ib]).min(1) + .0048 * noise(P, .021, 5) + .0022 * noise(P, .010, 2)      # torn, not punched
    c2, web2 = crumple(q)
    tilt = tilt * (1 + 3.5 * smooth(L['N'][i][:, 1], -.1, .5))                    # on the back the cells overlap like shingles
    H = cell * (r[:, 0] * 2 - 1) + tilt * np.clip(along, -.6, .7) * (.5 + r[:, 2]) \
        + ridge * (f1 - .38) * 1.7 * (.95 + .40 * noise(P, .05, 4)) + peak * pk * (.10 + 1.8 * pr) + .0088 * c2
    rdg = np.exp(-a1 * s / .0052)
    ee = np.clip(e, 0, None)
    H = H * rel + (base * (1 + .35 * fbm(P, .12, 5, 2)) + lift * np.exp(-ee / .016)) * amp
    T = (thin * (.6 + .4 * amp)) + smooth(ee, .004, taper) * .07
    F = np.maximum.reduce([d0 - H, H - T - d0, -e])
    if not attr:
        return F, e
    return F, e, dict(ridge=np.clip(rdg + .3 * pk, 0, 1.2), fine=web2, edge=np.exp(-ee / .010), rnd=r[:, 3], cell=i,
                   height=H)


# ------------------------------------------------------------------------------------------------ shreds, teeth, strips
def project(P, D, h, level):
    """move points onto a level set of the coarse body field; returns points and normals"""
    for _ in range(12):
        c = ((P - LO) / h).T
        d = ni.map_coordinates(D, c, order=1, mode='nearest')
        g = np.stack([(ni.map_coordinates(D, ((P + e * h - LO) / h).T, order=1, mode='nearest')
                       - ni.map_coordinates(D, ((P - e * h - LO) / h).T, order=1, mode='nearest')) for e in np.eye(3)], -1)
        g /= np.linalg.norm(g, axis=1)[:, None] + 1e-9
        P = P - g * np.clip(d - level, -.03, .03)[:, None]
    return P, g


def leaf(base, nrm, direction, length, width, tilt, curl, rng, tips=None, thick=1.0, step=.0019):
    """one torn leaf of dead tissue: several points with concave bites between them, a ridge running out to every point,
    the membrane sagging between the ridges, the points curling up. `direction` is where its longest point goes."""
    D = direction - nrm * (direction @ nrm); D /= np.linalg.norm(D) + 1e-9
    N = nrm * np.cos(tilt) - D * np.sin(tilt); D = D * np.cos(tilt) + nrm * np.sin(tilt)
    B = np.cross(D, N)
    n = tips or rng.integers(7, 10) + (2 if length > .09 else 0)
    ph = np.sort((np.arange(n) + rng.uniform(-.26, .26, n)) / n * 2 * np.pi); ph[0] = rng.normal(0, .10)
    ph = np.sort(ph % (2 * np.pi)); c = np.cos(ph)
    R = length * (.46 + .46 * np.clip(c, 0, 1) ** 1.1) * rng.uniform(.66, 1.06, n)
    R[c.argmax()] = length
    T = np.c_[np.cos(ph) * R, np.sin(ph) * np.maximum(R, width * .42) * (width / length) ** .5]
    up = rng.uniform(-.02, .20, n) * R + curl * R * np.clip(c, 0, 1)
    X, rad, rid, edg = [], [], [], []
    for i in range(n):
        p0, p1 = T[i], T[(i + 1) % n]; z0, z1 = up[i], up[(i + 1) % n]
        m = (p0 + p1) / 2 * rng.uniform(.66, .92)
        ns = max(5, int(np.linalg.norm(p1 - p0) / step)); nr = max(5, int(max(np.linalg.norm(p0), np.linalg.norm(p1)) / step))
        t = np.linspace(0, 1, ns, endpoint=False); q = np.linspace(.02, 1, nr)
        E = ((1 - t) ** 2)[:, None] * p0 + (2 * t * (1 - t))[:, None] * m + (t ** 2)[:, None] * p1
        ze = (1 - t) ** 2 * z0 + t ** 2 * z1
        s = np.minimum(t, 1 - t) * 2                          # 0 on a ridge, 1 midway between two
        xy = E[:, None] * q[None, :, None]
        z = ze[:, None] * q[None] ** 1.8 - .10 * length * (s ** .8)[:, None] * q[None] * (1.15 - q[None])
        X.append(base + D * xy[..., :1].reshape(-1, 1) + B * xy[..., 1:].reshape(-1, 1) + N * z.reshape(-1, 1))
        rg = np.exp(-(s[:, None] * np.ones(nr)) / .16)
        rad.append(((.0040 - .0012 * q[None] + .0011 * rg * (1 - .5 * q[None])) * thick).ravel())
        rid.append(rg.ravel()); edg.append((np.ones(ns)[:, None] * q[None] ** 7).ravel())
    X, rid = np.concatenate(X), np.concatenate(rid)
    X = X + np.stack([noise(X, .030, ch) for ch in range(3)], -1) * .0034
    c1, w1 = crumple(X * .45); c2, w2 = crumple(X)
    X = X + N * (.0065 * c1 + .0032 * c2)[:, None]
    return X, np.concatenate(rad), np.clip(.35 * rid + .9 * w1, 0, 1), np.concatenate(edg)


# the large shreds of the concept: (front-view pixel of the root, pixel of the tip, depth of root and tip, width)
# or in metres where they belong to the side and back views
def px(x, y):
    return (x - 350) * .002154, (1250 - y) * .002154


BIG = [
    # beside the neck
    ((452, 312), (471, 284), -.04, -.02, .060), ((436, 330), (466, 318), -.02, -.05, .044),
    # the creature's right shoulder (image left)
    ((190, 300), (134, 296), .02, .02, .060), ((215, 300), (206, 269), .04, .06, .050), ((165, 330), (116, 338), .02, .00, .060),
    ((140, 370), (92, 414), .03, .01, .066), ((128, 420), (106, 470), .02, .03, .056), ((190, 420), (150, 508), -.05, -.06, .070),
    ((108, 470), (84, 536), .05, .06, .040),
    # the creature's left shoulder (image right)
    ((500, 325), (443, 350), -.05, -.12, .050), ((520, 318), (508, 316), .02, .06, .050), ((560, 370), (598, 402), .02, .01, .064),
    ((585, 420), (616, 488), .03, .02, .036), ((575, 400), (592, 452), .06, .08, .060), ((590, 500), (606, 552), .05, .05, .036),
    # straps between shoulder and neck
    ((235, 318), (318, 300), -.03, -.10, .046), ((240, 392), (322, 428), -.11, -.21, .046),
    # elbows and forearms
    ((62, 600), (48, 566), .03, .06, .044), ((44, 640), (24, 612), .02, .05, .044), ((46, 700), (28, 790), .00, .00, .044),
    ((128, 640), (170, 632), .03, .09, .060), ((120, 700), (156, 742), .02, .08, .070), ((112, 760), (138, 806), -.04, -.03, .042),
    ((622, 640), (640, 690), .03, .05, .050), ((640, 700), (660, 800), -.02, -.02, .046), ((556, 660), (514, 636), .03, .06, .056),
    ((560, 700), (528, 760), .02, .07, .064), ((570, 740), (556, 802), .00, .03, .050),
    # hips and thighs
    ((262, 660), (262, 616), .03, .04, .044), ((235, 690), (218, 640), .06, .08, .046), ((310, 660), (334, 672), -.05, -.07, .046),
    ((325, 760), (343, 826), .02, .02, .070), ((216, 800), (206, 880), .04, .05, .036), ((478, 660), (500, 690), .02, .02, .040),
    ((505, 700), (527, 790), .02, .03, .046), ((512, 800), (518, 880), .02, .02, .038), ((440, 700), (446, 776), -.06, -.07, .064),
    # knees
    ((300, 905), (327, 880), -.13, -.16, .060), ((222, 925), (186, 962), -.10, -.08, .060), ((420, 915), (396, 890), -.06, -.05, .046),
    ((528, 930), (552, 918), -.10, -.10, .050), ((416, 1000), (408, 1076), -.05, -.04, .080), ((498, 1000), (506, 1066), -.11, -.10, .080),
    # shins
    ((140, 1060), (100, 1130), .02, .02, .070), ((545, 1010), (560, 1050), .02, .03, .036), ((525, 1040), (512, 1100), -.05, -.05, .050),
    ((250, 1040), (262, 1000), .00, .04, .034), ((240, 1130), (262, 1100), -.02, -.02, .050), ((540, 1090), (570, 1140), .00, .00, .056),
    ((460, 1130), (440, 1105), -.02, -.01, .050),
]


# head frame: root, tip, width. Crown, the clumps that stand out left and right, the torn lower rim
HEADL = [((-.036, .004, .150), (-.050, .018, .244), .090), ((.020, -.026, .150), (.036, -.036, .216), .070),
         ((.055, -.050, .135), (.088, -.066, .176), .044), ((-.075, -.040, .125), (-.112, -.040, .172), .050),
         ((-.105, -.030, .100), (-.172, -.030, .136), .062), ((-.130, -.030, .045), (-.196, -.018, .066), .058),
         ((-.140, -.040, -.005), (-.192, -.030, -.012), .046), ((.095, -.050, .105), (.158, -.064, .142), .058),
         ((.120, -.040, .075), (.176, -.050, .086), .046), ((.140, -.050, .000), (.192, -.070, -.032), .044),
         ((-.120, -.070, -.075), (-.146, -.070, -.128), .044), ((.118, -.070, -.075), (.138, -.076, -.130), .038),
         ((.000, .110, .110), (-.010, .165, .160), .060), ((-.070, .100, .080), (-.110, .150, .110), .060),
         ((.070, .100, .080), (.112, .150, .100), .060)]
BIG_W = []
_rb = np.random.default_rng(4)
for _a, _b, _w in [((.300, .130, 1.985), (.395, .205, 2.045), .085), ((.400, .110, 1.945), (.520, .165, 1.965), .090),
                   ((.450, .060, 1.900), (.560, .070, 1.880), .080), ((.220, .200, 1.985), (.300, .300, 1.985), .090),
                   ((.090, .240, 1.985), (.130, .345, 1.955), .095), ((.340, .160, 1.880), (.440, .260, 1.830), .090),
                   ((.170, .230, 1.840), (.215, .325, 1.770), .090), ((.480, .100, 1.770), (.560, .165, 1.690), .070),
                   ((.200, .110, 2.030), (.235, .160, 2.105), .070)]:
    for _s in (1, -1):
        _j = _rb.normal(0, .014, (2, 3))
        BIG_W.append((np.array(_a) * (_s, 1, 1) + _j[0], np.array(_b) * (_s, 1, 1) + _j[1], _w * _rb.uniform(.85, 1.2)))


def make_shreds(D, h, seed=77):
    rng = np.random.default_rng(seed)
    out = []
    for a, b, w in HEADL:                                    # clumps of the head, in the head's own frame
        BIG_W.append((S.head_world(a), S.head_world(b), w))

    def add(res):
        X, rad, rid, edg = res
        out.append((X, rad, rid, edg, np.full(len(X), rng.random())))

    for a, b, w in BIG_W + [(np.array([px(*p)[0], da, px(*p)[1]]), np.array([px(*q)[0], db, px(*q)[1]]), w) for p, q, da, db, w in BIG]:
        p, n = project(a[None], D, h, .016)
        d = b - p[0]; L = min(np.linalg.norm(d), 1.5 * np.linalg.norm(b - a) + .02)   # from the body to the drawn tip
        d /= np.linalg.norm(d)
        up = np.arcsin(np.clip(d @ n[0], -.2, .97))
        add(leaf(p[0], n[0], d + .02 * rng.normal(0, 1, 3), L, max(w * 1.5, 1.05 * L), up, .04, rng, thick=1.25))
        # a smaller companion beside it, so that a clump grows there and not a horn
        q = np.cross(d, n[0]) * rng.choice([-1, 1]) * w * .55 + rng.normal(0, .006, 3)
        p2, n2 = project((p[0] + q)[None], D, h, .018)
        add(leaf(p2[0], n2[0], d + .35 * rng.normal(0, 1, 3), L * rng.uniform(.55, .8), max(w, .6 * L), up * .7, .06, rng))
    v, f, nrm = surface(D, h, .021)
    P, N, s = scatter(v, f, nrm, lambda p: np.array([.027 if x == 'hand' else .052 if x == 'head' else .062 for x in KIND[S.segment(p)[0]]]), seed)
    seg, t, u, F = S.segment(P)
    k = KIND[seg]; q = S.head_local(P)
    c = np.nan_to_num(coverage(P, N, seg, t, u), nan=1.0)
    out_ = np.sign(P[:, 0]) * N[:, 0]
    back = N[:, 1] > .1
    pr = np.select([k == 'torso', k == 'pelvis', k == 'upperarm', k == 'forearm', k == 'thigh', k == 'shin', k == 'foot',
                    k == 'head', k == 'neck'],
                   [np.where(back, np.where(P[:, 2] > 1.58, .85, .25), .14), np.where(N[:, 1] > 0, .60, .12),
                    np.where(P[:, 2] > 1.72, .80, .55), .50, np.where(back | (out_ > .5), .55, .20), .55, .45,
                    np.where((q[:, 2] > .13) | (q[:, 1] > .03), .62, np.where(np.abs(q[:, 0]) > .125, .60, 0)), .45], np.where(k == 'hand', .62, 0))
    face = (k == 'head') & (q[:, 1] < -.05) & (q[:, 2] < .125)
    pr = np.where((N[:, 1] < -.2) & np.isin(k, ['upperarm', 'forearm', 'shin', 'thigh', 'torso', 'pelvis']), pr * .22, pr)
    pr = .8 * np.where(face, .40 * (q[:, 2] > -.13), pr) * np.where((k == 'pelvis') & (P[:, 2] < 1.12), 0, 1) * np.where(c < .30, .15, 1) * np.where(in_hollow(P, .03) & (k != 'head'), 0, 1)
    pr = np.where((k == 'hand') & (cKDTree(np.array([S.digit(m, s_)[-1] for m in S.DIGITS for s_ in S.S])).query(P)[0] < .03), 0, pr)
    use = rng.random(len(P)) < pr
    for i in np.flatnonzero(use):
        a = {'torso': 1.12, 'head': .70, 'neck': .8, 'foot': .8, 'hand': .46}.get(k[i], .95)
        flat = N[i, 1] > .1 and k[i] not in ('head', 'hand')
        L = (rng.uniform(.062, .105) if flat else rng.uniform(.045, .085)) * a
        d = F[i] + rng.normal(0, .30, 3)
        up = rng.uniform(.05, .42) if k[i] != 'head' else rng.uniform(.10, .62)
        if flat:
            up = rng.uniform(.05, .26)
        if k[i] == 'hand':                                   # flakes along the fingers, pointing to their tips
            L, up = rng.uniform(.026, .040), rng.uniform(.02, .16); d = F[i] + rng.normal(0, .14, 3)
        if face[i]:                                          # scraps lying on the face, across its cells
            L, up = rng.uniform(.030, .052), rng.uniform(.04, .16); d = F[i] + rng.normal(0, .55, 3)
        add(leaf(P[i] - N[i] * (.0195 if k[i] == 'hand' else 0), N[i], d, L, L * (rng.uniform(.55, .8) if k[i] == 'hand' else rng.uniform(.8, 1.2)), up, rng.uniform(0, .16), rng, thick=.72 if k[i] == 'hand' else 1.0))
    print(f'  torn leaves: {2 * (len(BIG) + len(HEADL))} placed from the concept, {int(use.sum())} scattered')
    return [np.concatenate(x) for x in zip(*out)]


def tube(p, r, step=.0022):
    """points and radii along a smooth crooked tube"""
    p, r = np.asarray(p, float), np.asarray(r, float)
    t = np.linspace(0, 1, len(p)); L = np.linalg.norm(np.diff(p, axis=0), axis=1).sum()
    n = max(4, int(L / step)); tt = np.linspace(0, 1, n)
    from scipy.interpolate import PchipInterpolator
    return PchipInterpolator(t, p)(tt), PchipInterpolator(t, r)(tt)


# head frame. x position, root height, length, half width, lean (x), lean (y)
UPPER = [(-.069, -.128, .040, .0078, .007, .010), (-.044, -.138, .027, .0070, -.004, .004), (-.020, -.142, .046, .0088, .003, -.004),
         (.006, -.144, .024, .0068, .004, .002), (.028, -.142, .050, .0092, -.003, -.004), (.048, -.136, .026, .0066, .005, .004),
         (.066, -.130, .041, .0076, -.008, .010)]
LOWER = [(-.056, -.262, .040, .0074, .008, .006), (-.036, -.283, .026, .0066, -.004, -.002), (-.016, -.294, .050, .0084, .005, -.003),
         (.010, -.296, .030, .0070, -.006, 0), (.030, -.286, .052, .0082, .004, 0), (.054, -.262, .032, .0070, -.008, .006)]


def make_teeth(seed=5):
    rng = np.random.default_rng(seed)
    pts, rad = [], []
    for rows, up in ((UPPER, False), (LOWER, True)):
        for x, z, L, w, lx, ly in rows:
            y = -.142 + 6.5 * x * x if not up else -.140 + 12.0 * x * x
            sg = 1 if up else -1
            root = np.array([x, y, z - sg * .014]); tip = np.array([x + lx, y + ly, z + sg * L])
            mid = (root * .45 + tip * .55) + rng.normal(0, .0022, 3)
            p, r = tube([root, mid, tip], [w, w * .72, .0011], .0014)
            # slightly flattened front to back: two offset tubes
            o = np.array([w * .28, 0, 0]) * np.linspace(1, .1, len(p))[:, None]
            pts += [p - o, p + o]; rad += [r, r]
    P = np.concatenate(pts)
    return S.head_world(P), np.concatenate(rad)


# ragged strips from the cheeks to the jaw (head frame): path, half width
STRIPS = [
    ([(-.100, -.082, -.095), (-.106, -.088, -.165), (-.090, -.080, -.225), (-.066, -.076, -.268)], (.021, .012, .015, .016)),
    ([(-.114, -.040, -.090), (-.118, -.038, -.165), (-.098, -.024, -.225)], (.019, .012, .013)),
    ([(-.068, -.120, -.120), (-.078, -.119, -.190), (-.055, -.106, -.262)], (.011, .0045, .009)),
    ([(.096, -.088, -.095), (.095, -.096, -.170), (.060, -.092, -.264)], (.018, .009, .013)),
    ([(.110, -.045, -.090), (.109, -.043, -.170), (.090, -.024, -.225)], (.019, .010, .013)),
    ([(.080, -.110, -.110), (.080, -.112, -.180), (.052, -.104, -.262)], (.010, .004, .008)),
]
# torn points between the teeth (head frame): root, tip, width. The rim of the upper face, then the rim of the jaw
FRINGE = [((-.092, -.088, -.105), (-.090, -.098, -.156), .036), ((-.062, -.112, -.112), (-.058, -.124, -.158), .034),
          ((-.032, -.128, -.120), (-.034, -.139, -.170), .034), ((-.006, -.136, -.124), (-.004, -.147, -.176), .036),
          ((.018, -.132, -.120), (.016, -.144, -.166), .030), ((.040, -.126, -.118), (.041, -.136, -.170), .034),
          ((.062, -.112, -.112), (.058, -.120, -.154), .030), ((.088, -.088, -.105), (.086, -.098, -.160), .036),
          ((-.066, -.076, -.262), (-.076, -.090, -.200), .046), ((-.036, -.114, -.294), (-.040, -.130, -.226), .050),
          ((-.004, -.134, -.308), (-.010, -.146, -.262), .040), ((.034, -.114, -.290), (.036, -.130, -.212), .050),
          ((.064, -.074, -.256), (.074, -.086, -.206), .042),
          ((-.104, -.086, -.130), (-.124, -.094, -.176), .034), ((-.100, -.086, -.180), (-.116, -.096, -.226), .036),
          ((-.082, -.080, -.220), (-.104, -.094, -.262), .040), ((-.116, -.040, -.130), (-.138, -.044, -.176), .036),
          ((.096, -.092, -.130), (.114, -.102, -.176), .032), ((.088, -.094, -.190), (.102, -.106, -.232), .034),
          ((.068, -.092, -.240), (.088, -.106, -.274), .036), ((.108, -.044, -.140), (.128, -.050, -.186), .034),
          ((-.040, -.116, -.300), (-.052, -.126, -.346), .044), ((.000, -.132, -.312), (.004, -.140, -.356), .046),
          ((.036, -.116, -.298), (.050, -.124, -.342), .042), ((-.070, -.066, -.262), (-.090, -.068, -.306), .042),
          ((.070, -.062, -.258), (.088, -.064, -.300), .040)]


# the jaw hangs open: its teeth, strips and torn points go with it. What hangs below the chin stays short
LOWER = [(S.gape((p[0], -.14, p[1]))[0], S.gape((p[0], -.14, p[1]))[2]) + tuple(p[2:]) for p in LOWER]
STRIPS = [([tuple(S.gape(p)) for p in path], tuple(.80 * w for w in hw)) for path, hw in STRIPS]
FRINGE = [(tuple(S.gape(a)), tuple(S.gape(np.add(a, np.subtract(b, a) * (.55 if a[2] < -.255 and b[2] < a[2] else 1)))),
           w * (.8 if abs(a[0]) > .065 and a[2] > -.25 else 1)) for a, b, w in FRINGE]


def make_strips(seed=9):
    rng = np.random.default_rng(seed)
    pts, rad, rid = [], [], []
    for path, hw in STRIPS:
        p, w = tube(path, hw, .0022)
        n = len(p); s = np.linspace(0, 1, n)
        rag = .65 + .7 * np.abs(((s * rng.uniform(3, 4.5) + rng.random()) % 1) * 2 - 1)
        T = np.gradient(p, axis=0); T /= np.linalg.norm(T, axis=1)[:, None]
        out = np.c_[np.sign(p[:, 0]), -1.2 * np.ones(n), np.zeros(n)]
        B = np.cross(T, out); B /= np.linalg.norm(B, axis=1)[:, None]
        for q in np.linspace(-1, 1, 9):
            pts.append(p + B * (q * w * rag)[:, None] + rng.normal(0, .0004, (n, 3)))
            rad.append(np.full(n, .0036 - .0012 * abs(q))); rid.append(np.full(n, .35 + .4 * abs(q) ** 4))
    P = S.head_world(np.concatenate(pts))
    P = P + np.stack([noise(P, .024, c) for c in range(3)], -1) * .0045
    P, rad, rid = [P], [np.concatenate(rad)], [np.concatenate(rid)]
    for a, b, w in FRINGE:
        a, b = S.head_world(a), S.head_world(b); d = b - a; L = np.linalg.norm(d)
        n0 = S.head_world((a - a) + [a_ for a_ in (np.sign(S.head_local(a)[0]) * .25, -1, 0)]) - S.HEAD_O
        X, R, g, e = leaf(a, n0 / np.linalg.norm(n0), d / L, L, w, .05, .0, rng, tips=5, thick=1.05, step=.0018)
        P.append(X); rad.append(R); rid.append(np.maximum(g, .8 * e))
    return np.concatenate(P), np.concatenate(rad), np.concatenate(rid)


def cloud(P, tree, rad, reach):
    d, i = tree.query(P, k=3, distance_upper_bound=reach, workers=1)
    ok = np.isfinite(d)
    r = np.where(ok, rad[np.where(ok, i, 0)], 0)
    v = np.where(ok, d - r, reach)
    j = v.argmin(1)
    return v[np.arange(len(P)), j], np.where(ok[:, 0], i[np.arange(len(P)), j], -1)


# ------------------------------------------------------------------------------------------------ everything together
NAMES = ['body', 'main', 'over', 'leaf', 'tooth', 'strip', 'hollow']


def field(P, attr=False):
    d0, gid = S.body(P, want_group=True)
    seg, t, u, F = S.segment(P)
    d0 = d0 + .0030 * (1 - smooth(G['Ttip'].query(P, k=1, workers=1)[0], .008, .060))       # digits run out to points
    # fibres along the limbs in the inner body
    q = P - F * ((P * F).sum(1) * (1 - 1 / 9.))[:, None]
    fib = 1 - np.abs(noise(q, .019, 0)) * 1.6
    fib2 = 1 - np.abs(noise(q, .009, 3)) * 1.6
    amp = AMP_A[seg]
    hq = S.head_local(P)
    jw = smooth(-hq[:, 2], .185, .245) * smooth(hq[:, 2], -.395, -.355) * smooth(-np.abs(hq[:, 0]), -.150, -.105) \
        * smooth(-hq[:, 1], -.02, .05)
    d0 = d0 + .0125 * jw                                     # the jaw carries thinner tissue than the skull
    core = d0 + .012 * amp - (.0095 * fib + .0030 * fib2) * amp - .010 * amp * fbm(P, .08, 2, 2)
    near = (d0 < .085) & (d0 > -.055)
    res = {}
    rec = np.zeros(len(P))
    for nm in ('main', 'over'):
        v = np.where(d0 < 0, d0, .1)
        a = None
        if near.any():
            r = sheet(P[near], d0[near], G['L'][nm], PARAM[nm], attr)
            v[near] = r[0]
            if nm == 'main':                                 # where the sheets are torn away the flesh has sunk in
                rec[near] = (.62 * np.clip(-r[1] - .003, 0, .034)) * amp[near]
            if attr:
                a = {k: np.zeros(len(P)) for k in r[2]}
                for k in a: a[k][near] = r[2][k]
        res[nm] = (v, a)
    c1, w1 = crumple(P)
    core = core + rec - (.0050 * c1 + .0020) * amp
    vals = [core, res['main'][0], res['over'][0]]
    at = [None, res['main'][1], res['over'][1]]
    sh, si = cloud(P, G['Tsh'], G['Rsh'], .014)
    vals.append(sh)
    d = vals[0]
    for i, v in enumerate(vals[1:], 1):
        d = S.smin(d, v, .0035 if i < 3 else .005)
    n1, n2 = noise(P, .045, 1), noise(P, .045, 4)
    sock, mouth = S.cavities(P, n1, n2, noise(P, .013, 2))
    carve = np.maximum(-sock, -mouth)
    body = d
    d = np.maximum(d, carve)
    te, _ = cloud(P, G['Tte'], G['Rte'], .014)
    te = te + .0011 * noise(P, .0085, 5) + .0008 * noise(P, .004, 1)
    st, sj = cloud(P, G['Tst'], G['Rst'], .014)
    d = S.smin(d, te, .003); d = S.smin(d, st, .004)
    ap_ = S.apart(P, .012 * noise(P, .021, 1) + .006 * noise(P, .010, 4))
    if ap_ is not None: d = np.maximum(d, ap_)               # no tissue joins an arm to a hip
    d = np.maximum(d, -(P[:, 2] - .0005))                    # it stands on the floor
    if not attr:
        return d
    m = np.stack(vals, 1)
    pick = m.argmin(1)
    pick = np.where(te < np.minimum(np.maximum(body, carve), st), 4, pick)
    pick = np.where((st < np.maximum(body, carve)) & (st < te), 5, pick)
    pick = np.where((carve > body - .0015) & (pick < 4), 6, pick)
    out = dict(part=pick.astype(np.int8), seg=seg.astype(np.int8), gid=gid, depth=d0, fib=fib)
    for k in ('ridge', 'edge', 'rnd', 'height', 'fine'):
        z = np.zeros(len(P))
        for i in (1, 2):
            z = np.where(pick == i, at[i][k], z)
        if k in ('ridge', 'edge', 'rnd'):
            z = np.where((pick == 3) & (si >= 0), G['Ash_' + k][np.maximum(si, 0)], z)
        out[k] = z
    out['ridge'] = np.where((pick == 5) & (sj >= 0), G['Ast_ridge'][np.maximum(sj, 0)], out['ridge'])
    out['fine'] = np.where((pick == 3) | (pick == 0) | (pick == 5), w1, out['fine'])
    out['hollow'] = np.clip(-np.minimum(sock, mouth) / .03, 0, 1)
    out['cav'] = np.minimum(sock, mouth)
    out['tooth'] = np.clip(1 - te / .004, 0, 1)
    return d, out


def _job(a):
    lo, P = a
    return lo, field(P).astype(np.float32)


def _ajob(P):
    return field(P, True)[1]


def build(voxel, procs, box=None):
    t0 = time.time()
    D, h = coarse(.01)
    print(f'inner body {time.time() - t0:.1f} s')
    G['L'] = {
        'main': make_layer('main', D, h, .020, 1.0, 21, main_keep, (.60, .84)),
        'over': make_layer('over', D, h, .034, 1.12, 32, over_keep, (.60, .84)),
    }
    G['Ttip'] = cKDTree(np.array([S.digit(k, s_)[-1] for k in S.DIGITS for s_ in S.S] + [S.toe(k, s_)[-1] for k in S.TOES for s_ in S.S]))
    G['tile'] = .30; G['Tfine'] = cKDTree(blue(.0145 / .30), boxsize=1.0)
    P, R, G['Ash_ridge'], G['Ash_edge'], G['Ash_rnd'] = make_shreds(D, h)
    G['Tsh'], G['Rsh'] = cKDTree(P), R
    P2, R2 = make_teeth(); G['Tte'], G['Rte'] = cKDTree(P2), R2
    P3, R3, G['Ast_ridge'] = make_strips(); G['Tst'], G['Rst'] = cKDTree(P3), R3
    print(f'tissue set out {time.time() - t0:.1f} s')
    LO, HI = (np.array(box[:3]), np.array(box[3:])) if box else (globals()['LO'], globals()['HI'])
    LO0 = globals()['LO']
    n = np.ceil((HI - LO) / voxel).astype(int)
    V = np.full(n, .05, np.float32)
    B = 40
    occ = np.zeros(np.ceil(n / B).astype(int), bool)         # blocks touched by a shred, a tooth or a strip
    for q in (P, P2, P3):
        for dx in (-.012, .012):
            b = np.floor((q + dx - LO) / voxel / B).astype(int)
            b = b[((b >= 0) & (b < occ.shape)).all(1)]; occ[b[:, 0], b[:, 1], b[:, 2]] = True
    jobs = []
    for i in range(0, n[0], B):
        for j in range(0, n[1], B):
            for k in range(0, n[2], B):
                hi = np.minimum((i + B, j + B, k + B), n)
                I = [np.arange(a, b) for a, b in zip((i, j, k), hi)]
                c = (np.array([(i + hi[0]) / 2, (j + hi[1]) / 2, (k + hi[2]) / 2])) * voxel + LO
                d = ni.map_coordinates(D, ((c - LO0) / h)[:, None], order=1, mode='nearest')[0]
                hd = B * voxel * .87
                if (d > .085 + hd or d < -.05 - hd) and not occ[i // B, j // B, k // B]:
                    if d < 0:
                        V[i:hi[0], j:hi[1], k:hi[2]] = -.05
                    continue
                jobs.append(((i, j, k), np.stack(np.meshgrid(*I, indexing='ij'), -1).reshape(-1, 3) * voxel + LO))
    print(f'{len(jobs)} blocks, grid {tuple(n)}')
    with Pool(procs) as pool:
        for (i, j, k), v in pool.imap_unordered(_job, jobs, chunksize=2):
            hi = np.minimum((i + B, j + B, k + B), n)
            V[i:hi[0], j:hi[1], k:hi[2]] = v.reshape(hi[0] - i, hi[1] - j, hi[2] - k)
    print(f'volume {time.time() - t0:.1f} s')
    V = np.pad(V, 1, constant_values=.05)
    v, f, _, _ = marching_cubes(V, 0.0, allow_degenerate=False)
    v = (v - 1) * voxel + LO
    del V
    # one organism: keep what is connected to it
    from scipy.sparse import coo_matrix
    from scipy.sparse.csgraph import connected_components
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]]])
    _, lab = connected_components(coo_matrix((np.ones(len(e), np.int8), (e[:, 0], e[:, 1])), (len(v), len(v))), directed=False)
    cnt = np.bincount(lab); big = cnt.argmax()
    keep = lab == big
    print(f'pieces: {len(cnt)}, kept the largest with {keep.mean():.2%} of the vertices')
    new = np.cumsum(keep) - 1
    f = new[f[keep[f[:, 0]]]]; v = v[keep]
    a = v[f].astype(float)                                   # the surface faces outwards: its signed volume is positive
    if np.einsum('ij,ij->i', a[:, 0], np.cross(a[:, 1], a[:, 2])).sum() < 0: f = f[:, ::-1]
    # light smoothing removes the voxel steps (Taubin: no shrinking)
    e = np.concatenate([f[:, [0, 1]], f[:, [1, 2]], f[:, [2, 0]]])
    A = coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), (len(v), len(v))).tocsr()
    A = A + A.T; dg = np.asarray(A.sum(1)).ravel()
    for lam in (.45, -.47, .45, -.47):
        v = v + lam * ((A @ v) / dg[:, None] - v)
    print(f'mesh {len(v)} vertices, {len(f)} triangles, {time.time() - t0:.1f} s')
    o = np.lexsort((np.floor(v[:, 0] / .15), np.floor(v[:, 1] / .15), np.floor(v[:, 2] / .15)))   # compact chunks
    ch = np.array_split(o, max(1, len(o) // 60000))
    with Pool(procs) as pool:
        res = pool.map(_ajob, [v[c] for c in ch], chunksize=1)
    at = {k: np.zeros(len(v), np.float32) for k in res[0]}
    for c, r in zip(ch, res):
        for k in at: at[k][c] = r[k]
    print(f'attributes {time.time() - t0:.1f} s')
    return v.astype(np.float32), f.astype(np.int32), at


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('--voxel', type=float, default=.005)
    ap.add_argument('--out', default=os.path.join(HERE, '..', 'model', 'work', 'preview.npz'))
    ap.add_argument('--procs', type=int, default=4)
    ap.add_argument('--box', type=float, nargs=6, help='build only this part: x0 y0 z0 x1 y1 z1 (for close looks)')
    a = ap.parse_args()
    v, f, at = build(a.voxel, a.procs, a.box)
    np.savez(a.out, v=v, f=f, **{'a_' + k: x for k, x in at.items()})
    print('size', v.min(0).round(3), v.max(0).round(3))
