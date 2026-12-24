"""Scariness pass, second half: depth and colour of the surface, then the posture.

    python pm5_dread_finish.py SCULPT.npz SKIN.npz OUT.npz          SCULPT from pm5_dread.py, SKIN from pm5_skin.py ... withered
Colour: how closed in a point lies is measured in the sculpt itself, at three sizes; folds and gaps fall off into burgundy and near-black.
Posture: a small skeleton bends the finished surface: hunch pressed forward, head pushed out low between raised shoulders and tilted, arms brought forward, weight on the front foot.
"""
import os, sys, time
import numpy as np
from scipy import ndimage
import pm5_build as B
import pm5_shape as S
from pm5_shape import step
from pm5_noise import noise
lin = lambda c: np.where(np.asarray(c, float) / 255 <= .04045, np.asarray(c, float) / 255 / 12.92, ((np.asarray(c, float) / 255 + .055) / 1.055) ** 2.4)
mix = lambda a, b, t: a + (b - a) * np.clip(t, 0, 1)[:, None]
BLACK, BLOOD, BRUISE, SOOT = lin((6, 4, 7)), lin((30, 9, 15)), lin((29, 16, 33)), lin((16, 13, 23))
BONE, STAIN, ROT = lin((74, 69, 60)), lin((42, 30, 24)), lin((13, 8, 9))


def closed(d, v, n):
    """how closed in every point lies, 0 open .. 1 deep in a fold or a hole, at 1, 2.5 and 6 cm"""
    F = np.load(d['field']).astype(np.float32); h, A = float(d['voxel']), d['origin']; F = np.pad(F, 1, constant_values=.03); k = 2; m = [q // k * k for q in F.shape]; V = np.clip(.5 - F[:m[0], :m[1], :m[2]] / h / 2, 0, 1).reshape(m[0] // k, k, m[1] // k, k, m[2] // k, k).mean((1, 3, 5)); out = []
    for s in (.010, .025, .060): W = ndimage.gaussian_filter(V, s / (h * k), truncate=3); out.append(ndimage.map_coordinates(W, (((v + n * s * .55 - A) / h + 1 - .5) / k).T, order=1, mode='nearest'))
    return [np.clip((o - b) / w, 0, 1) for o, b, w in zip(out, (.30, .32, .34), (.42, .40, .40))] + [np.clip((.27 - out[0]) / .16, 0, 1)]          # the last: worn ridges


def beside(m, f, h, reach=.011):
    """1 at the edge of an open tear, fading along the surface; tears that were closed up do not count"""
    g = (m < -.002).astype(np.float32); A = B.laplace(f, len(m))
    for _ in range(int(round(1.6 * (reach / h) ** 2))): g = .3 * g + .7 * (A @ g)
    return step(g, .015, .30).astype(float)


def colour(d, s):
    v, n, c, r = d['v'].astype(float), s['n'].astype(float), s['c'].astype(float), s['r'].astype(float); a, b, e, ridge = closed(d, v, n); m, part = d['m'], d['part']; head, on = part == 5, d['claw']; tooth = step(-d['teeth'], -.0025, .0); maw = d['maw'] * (1 - tooth); eye = step(d['hole'], .001, .014)
    c = c * (1 - .16 * step(noise(v, .24, 2, 51), .0, .5))[:, None]
    torn = beside(m, s['f'], float(d['voxel'])) * (1 - on) * ~head * (.35 + .65 * step(noise(v, .055, 4, 7), -.35, .25)); bruise = step(noise(v, .16, 3, 52) + .5 * noise(v, .06, 1, 52), .10, .62) * step(m, .0, .02)
    dk = lambda c, to, t: mix(c, to * np.minimum(1, .80 * c.sum(1) / to.sum())[:, None], t)          # damage changes the hue and only ever darkens
    c = c * (.47, .43, .52) * np.where(head | (on > .5), 1.18, 1)[:, None] * (.72 + 1.25 * ridge)[:, None]; c[:, 2] = np.maximum(c[:, 2], 2.35 * c[:, 1]); c[:, 0] = np.minimum(.80 * c[:, 0], .46 * c[:, 2]); c = mix(c, BRUISE, .45 * bruise * (1 - tooth)); c = dk(c, lin((40, 9, 22)), .44 * step(noise(v, .13, 1, 31) + .55 * noise(v, .045, 4, 31), .12, .62) * (1 - tooth) * (1 - on)); c = dk(c, BLOOD, .75 * torn * (1 - tooth) + .30 * step(b, .30, .75) * (1 - tooth) * (1 - on)); c = mix(c, SOOT, .55 * step(noise(v * (1, 1, .5), .11, 0, 53) + .8 * b, .55, 1.1) * (1 - tooth))
    gap = step(-m, -.003, .004) * (1 - on) * (1 - tooth); fib = noise(v * (1, 1, .10), .012, 3); c = mix(c, (BLOOD * .32 + BLACK * .4) * (1 + .5 * fib)[:, None], .93 * gap); c = mix(c, BLACK, .55 * gap * step(b, .10, .55))          # flesh in the gaps: almost black, burgundy where light still gets in
    # the face: dried seepage under every socket and round the mouth, dark orbits
    x, y, z = v.T; run = np.zeros(len(v)); front = step(-n[:, 1], -.1, .35) * head
    for (ex, ez), w, l in (((.041, 2.200), .026, .085), ((-.050, 2.130), .026, .120), ((.132, 2.130), .028, .130)): u = np.abs(x - ex - .010 * noise(v * (0, 0, 1), .05, 1)) / w; run = np.maximum(run, np.exp(-u ** 2 * 1.6) * step(-(z - ez), -.012, .010) * (1 - step(-(z - ez), .35 * l, l)) * (.55 + .8 * np.exp(-np.abs(noise(v * (1, 1, .12), .010, 4)) / .25)))
    near = np.zeros(len(v))
    for (ex, ez), q in (((.041, 2.236), .070), ((-.043, 2.160), .066), ((.121, 2.162), .066)): near = np.maximum(near, np.exp(-(np.hypot(x - ex, (z - ez) * .85) / q) ** 4))
    lip = step(-d['maw'], -.9, -.0) * 0 + np.exp(-(np.hypot((x - .025) / 1.0, (z - 1.985) / 1.25) / .098) ** 6) * head * step(-y, .12, .20)
    c = mix(c, SOOT, .60 * near * front * (1 - tooth)); c = mix(c, BLOOD * .55, .80 * np.clip(run, 0, 1) * front * (1 - tooth)); c = mix(c, BLOOD * .8, .55 * lip * (1 - tooth) * (.6 + .6 * b))
    t = np.clip(.5 + 1.1 * noise(v * (1, 1, .35), .010, 2) + .5 * noise(v, .028, 1), 0, 1); up = z > 1.985; root = np.where(up, step(z, 2.014, 2.064), step(-z, -1.944, -1.902)); q = mix(np.broadcast_to(BONE, v.shape), STAIN, .30 + .65 * t + .45 * step(noise(np.c_[x, .4 * up, 0 * x], .017, 2, 5), -.1, .5)); q = mix(q, ROT, np.clip(root * .95 + .85 * step(noise(v * (1, 1, .5), .009, 4), .10, .42), 0, .95)); c = mix(c, q, tooth)
    c = c * (1 - .55 * a * (1 - .5 * tooth))[:, None] * (1 - .62 * b * (1 - .5 * tooth))[:, None] * (1 - .35 * e * (1 - .4 * tooth))[:, None]; c = mix(c, BLACK, np.maximum(.97 * maw, eye)); c = c * (1 - .93 * eye)[:, None] * (1 - .55 * maw)[:, None]
    wet = np.clip(.4 * torn + run * front + .8 * lip + .6 * (m < 0) * (1 - on) * ~head, 0, 1); r = np.clip(r + .16, .80, .95) - .20 * ridge * (1 - gap); r = r + (.88 + .05 * fib - r) * gap; r = r - .20 * wet * (1 - tooth) * (1 - gap); r = np.where(tooth > .5, .56 + .25 * t, r)          # so dark a hide shows its sheen before its colour: dull all over, only worn ridges and wet edges catch the torch; r = r + (.96 - r) * np.maximum(eye, .8 * maw)
    skin = (1 - gap) * (1 - tooth) * (1 - maw) * (1 - eye); lit = np.array((.0030, .0014, .0068)) * ((1 - .8 * b) * (1 - .6 * a))[:, None]; c = mix(c, np.maximum(c * (1.05, .66, 1.30), lit), skin)          # the neutral sheen greys the hide, so the pigment itself is a deeper violet
    return np.clip(c, 0, 1), np.clip(r, .30, .97), s['micro'] * (1 - .8 * tooth) * (1 - maw) * (1 - eye) * (1 - .8 * gap), dict(tooth=tooth, maw=maw, eye=eye)


# ------------------------------------------------------------------------------------------------ posture
def rot(ax, ay, az):
    a, b, c = np.radians((ax, ay, az)); X = np.array([[1, 0, 0], [0, np.cos(a), -np.sin(a)], [0, np.sin(a), np.cos(a)]]); Y = np.array([[np.cos(b), 0, np.sin(b)], [0, 1, 0], [-np.sin(b), 0, np.cos(b)]]); Z = np.array([[np.cos(c), -np.sin(c), 0], [np.sin(c), np.cos(c), 0], [0, 0, 1]]); return Z @ Y @ X


#        bone: parent, joint, turn in degrees (x: + tips what lies above the joint forwards, - brings a hanging limb forwards; y: + leans to its left; z: turn), shift in metres
POSE = dict(hips=(None, (0, .06, 1.10), (1, 0, 0), (.0, .025, -.022)), belly=('hips', (0, .08, 1.26), (3, 0, 0), (0, 0, 0)), chest=('belly', (0, .10, 1.52), (5, 0, 0), (0, 0, .0)),
            neck=('chest', (.01, .06, 1.98), (11, 0, 0), (0, -.018, -.010)), head=('neck', (.015, -.08, 2.12), (-13, -9, 3), (0, -.032, -.020)),
            armr=('chest', (-.42, .10, 1.88), (-19, 4, 0), (.010, -.030, .048)), forer=('armr', (-.58, .17, 1.32), (-8, -1, 0), (0, 0, 0)), handr=('forer', (-.62, -.10, 1.04), (5, 0, 0), (0, 0, 0)),
            arml=('chest', (.36, .05, 1.90), (-12, -4, 0), (-.008, -.024, .032)), forel=('arml', (.48, -.12, 1.36), (-3, 1, 0), (0, 0, 0)), handl=('forel', (.55, -.38, 1.04), (4, 0, 0), (0, 0, 0)))
LEGS = dict(r=((-.22, .10, 1.10), (-.28, .02, .66), (-.40, -.02, .18), (0, -.070, 0)), l=((.20, .09, 1.10), (.24, .07, .64), (.30, .08, .20), (0, .050, 0)))          # hip, knee, ankle, where the foot is put
TALL = 1.045          # drawn out a little in height, so that the bend does not cost it its size


def about(p, R, t=(0, 0, 0)): M = np.eye(4); M[:3, :3] = R; M[:3, 3] = np.array(p, float) - R @ np.array(p, float) + np.array(t, float); return M


def bones():
    """one matrix per bone; the knees are solved so that both feet stay flat on the floor"""
    from scipy.optimize import fsolve
    M = {}
    for k, (up, p, r, t) in POSE.items(): L = about(p, rot(*r), t); M[k] = L if up is None else M[up] @ L
    for s, (h, kn, an, t) in LEGS.items():
        at = lambda T, p: (T @ np.r_[p, 1])[:3]; H = at(M['hips'], h); goal = np.array(an) + t

        def leg(q): Rt, Rs = rot(q[0], 0, 0), rot(q[0] + q[1], 0, 0); K = H + Rt @ (np.array(kn) - h); return Rt, Rs, K, K + Rs @ (np.array(an) - kn)
        q = fsolve(lambda q: (leg(q)[3] - goal)[1:], (-14., 24.)); Rt, Rs, K, An = leg(q); print('   leg', s, 'thigh and knee turn', q.round(1), 'ankle off by', np.round(An - goal, 3))
        for n, R, p, to in (('thigh', Rt, h, H), ('shin', Rs, kn, K), ('foot', np.eye(3), an, An)): T = np.eye(4); T[:3, :3] = R; T[:3, 3] = to - R @ np.array(p); M[n + s] = T
    return M


def weights(d, v, f):
    """which bone moves which point; limbs are told apart along the surface, so that a hand close to a thigh does not pull at it"""
    x, y, z = v.T; p, claw = d['part'], d['claw']; hand = (claw > .02) | (p == 6) | ((np.abs(x) > .38) & (z > .45) & (z < 1.12) & (y < -.10) & np.isin(p, (0, 3, 4)) & (y < np.where(x < 0, -.20, -.24))); arm = np.isin(p, (1, 2)) | hand; leg = np.isin(p, (3, 4)) & ~hand; head = (p == 5) | (d['teeth'] < .01)
    L = np.stack([arm & (x < 0), arm & (x > 0), leg & (x < -.0), leg & (x > .0), head], 1).astype(np.float32); A = B.laplace(f, len(v)); keep = z > 1.55
    for i in range(420): L[:, :2] = .15 * L[:, :2] + .85 * (A @ L[:, :2])
    for i in range(160): L[:, 2:] = .15 * L[:, 2:] + .85 * (A @ L[:, 2:])
    solid = (claw > .02).astype(np.float32)                                     # the whole pincer hangs on one bone; the bend happens in the wrist above it
    for i in range(90): solid = np.maximum(claw > .02, .15 * solid + .85 * (A @ solid))
    ar, al, lr, ll, hd = L.T.astype(float); W = {}; own = np.where(solid > .985, 1, np.clip(solid, 0, 1)); ar, al = np.where(x < 0, np.maximum(ar, own), ar), np.where(x > 0, np.maximum(al, own), al); lr, ll, hd = lr * (1 - own), ll * (1 - own), hd * (1 - own); tr = np.clip(1 - ar - al - hd, 0, 1); nk = step(z, 1.90, 2.08) * (1 - step(np.abs(x), .10, .26)); ch, be = step(z, 1.40, 1.68), step(z, 1.14, 1.38); low = 1 - step(z, .96, 1.26)
    lr, ll = lr * low, ll * low; tr = np.clip(tr - lr - ll, 0, 1); W['neck'] = tr * nk; W['chest'] = tr * (1 - nk) * ch; W['belly'] = tr * (1 - nk) * (1 - ch) * be; W['hips'] = tr * (1 - nk) * (1 - ch) * (1 - be); W['head'] = hd
    for a, u, fo, ha, (e0, e1) in ((ar, 'armr', 'forer', 'handr', (1.20, 1.44)), (al, 'arml', 'forel', 'handl', (1.24, 1.48))): up, wr = step(z, e0, e1) * (1 - own), np.maximum(1 - step(z, .98, 1.12), own); W[u] = a * up; W[ha] = a * (1 - up) * wr; W[fo] = a * (1 - up) * (1 - wr)
    for a, s in ((lr, 'r'), (ll, 'l')): kn, an = step(z, .54, .76), 1 - step(z, .13, .31); W['thigh' + s] = a * kn; W['foot' + s] = a * (1 - kn) * an; W['shin' + s] = a * (1 - kn) * (1 - an)
    t = sum(W.values()); return {k: w / np.maximum(t, 1e-6) for k, w in W.items()}


def gaunt(d, v):
    """before the bend: a hollower waist, leaner arms between shoulder and wrist; nothing is added"""
    x, y, z = v.T; tr = (d['part'] == 0) & (d['claw'] < .02); w = np.exp(-((z - 1.42) / .105) ** 2) * tr; o = v.copy(); o[:, 0] -= w * .085 * (x + .02); o[:, 1] -= w * .13 * (y - .10)
    for i, axis in ((1, ((-.44, .10, 1.86), (-.505, .15, 1.60), (-.58, .17, 1.34), (-.61, .02, 1.14))), (2, ((.38, .05, 1.88), (.425, -.01, 1.60), (.48, -.12, 1.36), (.525, -.27, 1.14)))):
        a = np.array(axis)[::-1]; k = (d['part'] == i) & (d['claw'] < .02); c = np.stack([np.interp(z[k], a[:, 2], a[:, q]) for q in (0, 1)], 1); o[k, :2] -= (.10 * step(z[k], 1.10, 1.22) * (1 - step(z[k], 1.78, 1.94)))[:, None] * (v[k, :2] - c)
    return o


def stand(d, v, f):
    A = B.laplace(f, len(v)); g = gaunt(d, v) - v
    for _ in range(60): g = A @ g
    q = v + g; W = weights(d, v, f); M = bones(); o = np.zeros_like(q)
    for k, w in W.items(): o += w[:, None] * (q @ M[k][:3, :3].T + M[k][:3, 3])
    g = (TALL - 1) * o[:, 2]
    for k in 'handr', 'handl': g += W[k] * ((TALL - 1) * (o[:, 2] * W[k]).sum() / W[k].sum() - g)          # a hand is lifted as a whole, not drawn out
    o[:, 2] += g; o[:, 2] -= np.quantile(o[:, 2], .0002); return o


if __name__ == '__main__':
    t0 = time.time(); src, skin, out = sys.argv[1:4]; d = dict(np.load(src)); d['field'] = src.replace('.npz', '_field.npy'); s = dict(np.load(skin)); v, f = s['v'].astype(float), s['f']; c, r, micro, _ = colour(d, s) if os.path.exists(d['field']) else (s['c'], s['r'], s['micro'], 0); print('coloured', f'{time.time() - t0:.0f} s', flush=True)
    o = stand(d, v, f) if len(sys.argv) < 5 else v; print('height', np.ptp(v[:, 2]).round(3), '->', np.ptp(o[:, 2]).round(3), ' lowest', o[:, 2].min().round(3), ' front', v[:, 1].min().round(2), '->', o[:, 1].min().round(2), ' width', np.ptp(v[:, 0]).round(2), '->', np.ptp(o[:, 0]).round(2))
    np.savez(out, v=o.astype(np.float32), f=f, n=B.normals(o, f).astype(np.float32), c=c.astype(np.float32), r=np.asarray(r, np.float32), micro=np.asarray(micro, np.float32), eye=s['eye'], k=s['k']); print('done', f'{time.time() - t0:.0f} s')
