"""Purple Monster V5 R5, rig: quick pictures of the mesh in any pose (clay, one colour per point), for judging form. Needs embreex."""
import numpy as np
from PIL import Image, ImageDraw
DIR = dict(front=(0, -1, 0), back=(0, 1, 0), left=(1, 0, 0), right=(-1, 0, 0), q34=(.62, -.78, .08), q34r=(-.62, -.78, .08), low=(.35, -.85, -.4), top=(0, -.25, 1), qback=(.6, .8, .1))


def frame(d):
    d = np.array(DIR[d] if isinstance(d, str) else d, float); d /= np.linalg.norm(d); r = np.cross((0, 0, 1), d); r /= np.linalg.norm(r); return d, r, np.cross(d, r)


def look(V, F, view='front', at=(0, 0, 1.2), size=2.6, px=700, col=None, aspect=1.0, grid=False):
    """parallel picture: size metres tall, centred on `at`. Only the front of a surface is drawn, as in Roblox"""
    from embreex import rtcore_scene as rs
    from embreex.mesh_construction import TriangleMesh
    d, r, u = frame(view); at = np.array(at, float); h, w = px, int(px * aspect); sc = rs.EmbreeScene(); keep = TriangleMesh(sc, V[F].astype(np.float32)); x, y = np.meshgrid((np.arange(w) + .5 - w / 2) * size / h, (h / 2 - np.arange(h) - .5) * size / h); O = (at + d * 8 + x[..., None] * r + y[..., None] * u).reshape(-1, 3).astype(np.float32); D = np.tile((-d).astype(np.float32), (len(O), 1)); n = np.cross(V[F[:, 1]] - V[F[:, 0]], V[F[:, 2]] - V[F[:, 0]]); n /= np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12); vn = np.zeros_like(V)
    for k in range(3): np.add.at(vn, F[:, k], n)
    vn /= np.maximum(np.linalg.norm(vn, axis=1, keepdims=True), 1e-12); hit = np.full(len(O), -1); live = np.arange(len(O)); o = O.copy()
    for _ in range(6):
        q = sc.run(o[live], D[live], output=True); i = q['primID']; ok = i >= 0; front = np.zeros(len(live), bool); front[ok] = (n[i[ok]] @ d) > 0; hit[live[front]] = i[front]; back = ok & ~front; o[live[back]] += D[live[back]] * (q['tfar'][back, None] + 1e-4); live = live[back]
        if not len(live): break
    img = np.full((len(O), 3), (26, 26, 29), float); k = np.flatnonzero(hit >= 0); i = hit[k]; P = V[F[i]]; e1, e2 = P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]; t = O[k] - P[:, 0]; c = np.cross(e1, e2); a = (c * c).sum(1); t = t - c * ((t * c).sum(1) / (c @ d))[:, None] * 0 + 0; s = -((t * c).sum(1) / (c @ -d))[:, None]; p = t + s * -d; b1 = (np.cross(p, e2) * c).sum(1) / a; b2 = (np.cross(e1, p) * c).sum(1) / a; B = np.stack([1 - b1 - b2, b1, b2], 1); N = (vn[F[i]] * B[..., None]).sum(1); N /= np.maximum(np.linalg.norm(N, axis=1, keepdims=True), 1e-9)
    key = d * .55 + u * .65 + r * .5; key /= np.linalg.norm(key); fill = d * .8 - r * .6; fill /= np.linalg.norm(fill); s = .16 + .78 * np.clip(N @ key, 0, 1) + .22 * np.clip(N @ fill, 0, 1); base = np.full((len(k), 3), (196, 180, 205), float) if col is None else (col[F[i]] * B[..., None]).sum(1); img[k] = np.clip(base * s[:, None] ** .9, 0, 255); im = Image.fromarray(img.reshape(h, w, 3).astype(np.uint8))
    im.proj = lambda q: ((np.asarray(q, float) - at) @ r * h / size + w / 2, h / 2 - (np.asarray(q, float) - at) @ u * h / size)
    if grid:
        dr = ImageDraw.Draw(im)
        for z in np.arange(np.floor((at @ u - size / 2) * 10) / 10, at @ u + size / 2, .1): yy = h / 2 - (z - at @ u) * h / size; dr.line((0, yy, w, yy), fill=(90, 90, 60) if round(z * 10) % 5 else (170, 150, 60)); dr.text((2, yy - 11), f'{z:.1f}', fill=(200, 200, 90))
        for z in np.arange(np.floor((at @ r - w * size / h / 2) * 10) / 10, at @ r + w * size / h / 2, .1): xx = w / 2 + (z - at @ r) * h / size; dr.line((xx, 0, xx, h), fill=(70, 70, 90) if round(z * 10) % 5 else (120, 120, 200)); dr.text((xx + 2, h - 12), f'{z:.1f}', fill=(150, 150, 255))
    return im


def row(ims, gap=8):
    o = Image.new('RGB', (sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims))); x = 0
    for i in ims: o.paste(i, (x, 0)); x += i.width + gap
    return o


def rows(L, gap=8):
    o = Image.new('RGB', (max(i.width for i in L), sum(i.height for i in L) + gap * (len(L) - 1))); y = 0
    for i in L: o.paste(i, (0, y)); y += i.height + gap
    return o
