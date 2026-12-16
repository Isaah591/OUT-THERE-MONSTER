"""Green Stalker V13 - the eye sockets cut through their pupils: what a camera can see inside them.

    bvenv/bin/python green_stalker_v13/src/gs13_section.py      -> renders/GreenStalkerV13_section.png

Each socket is cut through its pupil, across (seen from above) and down (seen from the side).  The cut is
V13's skull, which is V10's but for the eroded walls inside the cavities; the rims are V10's.

* thick lines: the surface the camera sees, in V13's darkness for it (the 'shade' value: the bone's own
  colour at 0, black at 1; V10's black lining is black);
* thin grey lines: what the camera cannot see;
* light blue: the camera's view through the opening, to the first surface it meets;
* the eyeball (grey) and the pupil (red).

The cameras are V5's eye cameras (6 m away, so their sight lines are all but parallel): from the front, and
14 degrees round to the creature's left (the concept's head detail).  The cuts lie in the plane of the sight
lines (across) or near it (down: the cameras look 2 degrees down), so what is drawn as seen is what the camera
sees in that plane.
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(HERE)
import numpy as np
import bpy
from PIL import Image, ImageDraw, ImageFont

V13_HD = os.environ.get("GS13_OUT", os.path.join(ROOT, "model", "green_stalker_v13_highdetail.blend"))
OUT = os.path.join(ROOT, "renders", "GreenStalkerV13_section.png")
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
PAPER, INK, GREY, SIGHT = (246, 244, 238), (40, 40, 40), (170, 170, 165), (196, 222, 242)
BONE = np.array([214.0, 178.0, 122.0])              # the bone's own colour (drawn); black at shade 1
EYE_FILL, PUPIL = (150, 150, 150), (220, 30, 30)
LINING = 6                                           # V10's black lining (GS7_socket)
HALF = 0.075                                         # the window: 7.5 cm either side of the pupil
FRONT, BACK = 0.105, 0.130                           # in front of the pupil, behind it (m)
PX = 3000.0                                          # px a metre (3 a mm)


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


def mesh(name):
    ob = bpy.data.objects[name]
    me = ob.data
    n = len(me.vertices)
    co = np.zeros(n * 3)
    me.vertices.foreach_get("co", co)
    M = np.asarray(ob.matrix_world)
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    me.calc_loop_triangles()
    tri = np.zeros(len(me.loop_triangles) * 3, np.int32)
    me.loop_triangles.foreach_get("vertices", tri)
    mi = np.zeros(len(me.loop_triangles), np.int32)
    me.loop_triangles.foreach_get("material_index", mi)
    shade = np.zeros(n)
    if "shade" in me.attributes:
        me.attributes["shade"].data.foreach_get("value", shade)
    return co, tri.reshape(-1, 3), mi, shade


def cut(co, tri, mi, val, k, c):
    """The mesh cut by the plane (axis k) = c: segments (S, 2, 3), their material, and the value along them."""
    P = co[tri]
    s = P[:, :, k] - c
    keep = (s.min(1) < 0) & (s.max(1) > 0)
    P, s, V, m = P[keep], s[keep], val[tri][keep], mi[keep]
    X, W, C = [], [], []
    for a, b in ((0, 1), (1, 2), (2, 0)):
        t = s[:, a] / np.where(s[:, a] == s[:, b], 1e-30, s[:, a] - s[:, b])
        X.append(P[:, a] + (P[:, b] - P[:, a]) * t[:, None])
        W.append(V[:, a] + (V[:, b] - V[:, a]) * t)
        C.append((s[:, a] < 0) != (s[:, b] < 0))
    X, W, C = np.stack(X, 1), np.stack(W, 1), np.stack(C, 1)
    o = np.argsort(~C, axis=1, kind="stable")[:, :2]
    r = np.arange(len(X))
    return np.stack([X[r, o[:, 0]], X[r, o[:, 1]]], 1), m, 0.5 * (W[r, o[:, 0]] + W[r, o[:, 1]])


def hits(orig, d, A, B):
    """For rays orig + t d (orig: (N, 2)), the nearest t > 0 at which each meets a segment A-B (inf if none)."""
    e = B - A
    out = np.full(len(orig), np.inf)
    for i in range(0, len(orig), 400):
        o = orig[i:i + 400, None, :]
        q = A[None] - o
        den = d[0] * e[None, :, 1] - d[1] * e[None, :, 0]
        den = np.where(np.abs(den) < 1e-14, 1e-14, den)
        t = (q[..., 0] * e[None, :, 1] - q[..., 1] * e[None, :, 0]) / den
        u = (q[..., 0] * d[1] - q[..., 1] * d[0]) / den
        ok = (t > 1e-6) & (u >= 0) & (u <= 1)
        out[i:i + 400] = np.where(ok, t, np.inf).min(1)
    return out


def panel(parts, pupil, k, view_d, title):
    """One cut: k = 2 across (x, y: seen from above, the face at the bottom), k = 0 down (y, z: seen from the
    side, the face on the left).  view_d: the cameras' sight line in the cut's plane (2D)."""
    ax = (0, 1) if k == 2 else (1, 2)
    c2 = np.array([pupil[ax[0]], pupil[ax[1]]])
    if k == 2:     # x across, y up the page (into the head): the window round the pupil
        lo, hi = c2 - np.array([HALF, FRONT]), c2 + np.array([HALF, BACK])
    else:          # y to the right (into the head), z up the page
        lo, hi = c2 - np.array([FRONT, HALF]), c2 + np.array([BACK, HALF])
    W, H = int(round((hi[0] - lo[0]) * PX)), int(round((hi[1] - lo[1]) * PX))
    im = Image.new("RGB", (W, H), PAPER)
    dr = ImageDraw.Draw(im)

    def px(p):
        return (p[..., 0] - lo[0]) * PX, (hi[1] - p[..., 1]) * PX

    segs = {}
    for name, (S, m, v) in parts.items():
        S2 = S[:, :, ax]
        inside = ((S2[..., 0] > lo[0] - 0.01) & (S2[..., 0] < hi[0] + 0.01) & (S2[..., 1] > lo[1] - 0.01) &
                  (S2[..., 1] < hi[1] + 0.01)).any(1)
        segs[name] = (S2[inside], m[inside], v[inside])
    A = np.concatenate([s[0][:, 0] for s in segs.values()])
    B = np.concatenate([s[0][:, 1] for s in segs.values()])
    d = np.asarray(view_d, float) / np.linalg.norm(view_d)
    # the camera's view: rays across the window, from in front of it to the first surface they meet
    perp = np.array([-d[1], d[0]])
    span = np.linalg.norm(hi - lo)
    mid = 0.5 * (lo + hi)
    offs = np.arange(-span, span, 0.5 / PX)
    orig = mid[None] - span * d[None] + offs[:, None] * perp[None]
    t = hits(orig, d, A, B)
    for o, tt in zip(orig, t):
        if np.isfinite(tt):
            p0, p1 = o, o + tt * d
            x0, y0 = px(p0)
            x1, y1 = px(p1)
            dr.line([(x0, y0), (x1, y1)], fill=SIGHT, width=2)
    # the surfaces: seen (thick, in V13's darkness) or not (thin grey)
    seen = {nm: ~np.isfinite(hits(S2.mean(1), -d, A, B)) if len(S2) else np.zeros(0, bool) for nm, (S2, m, v) in segs.items()}
    for nm, (S2, m, v) in segs.items():
        x, y = px(S2)
        for i in np.nonzero(~seen[nm])[0]:
            dr.line([(x[i, 0], y[i, 0]), (x[i, 1], y[i, 1])], fill=GREY, width=1)
    for nm, (S2, m, v) in segs.items():
        x, y = px(S2)
        for i in range(len(S2)):
            if nm == "Pupils_HD":
                col, w = PUPIL, 5
            elif not seen[nm][i]:
                continue
            elif nm == "Skull_HD":
                g = 1.0 if m[i] == LINING else float(np.clip(v[i], 0, 1))
                col, w = tuple(int(c) for c in BONE * (1.0 - g) ** 1.6), 5
            elif nm == "Eyeballs_HD":
                col, w = EYE_FILL, 4
            else:
                col, w = (125, 125, 120), 3
            dr.line([(x[i, 0], y[i, 0]), (x[i, 1], y[i, 1])], fill=col, width=w)
    # the camera's direction (an arrow), and a 5 cm scale
    di = np.array([d[0], -d[1]])                          # on the page (y down)
    a0 = np.array([W * 0.5, H - 95.0]) if k == 2 else np.array([40.0, H * 0.5])
    base, tip = a0 - di * 35, a0 + di * 35
    dr.line([tuple(base), tuple(tip)], fill=INK, width=3)
    ang = math.atan2(di[1], di[0])
    for s_ in (1, -1):
        dr.line([tuple(tip), (tip[0] - 14 * math.cos(ang + s_ * 0.45), tip[1] - 14 * math.sin(ang + s_ * 0.45))], fill=INK, width=3)
    sx, sy = W - 20 - 0.05 * PX, H - 18
    dr.line([(sx, sy), (sx + 0.05 * PX, sy)], fill=INK, width=3)
    dr.text((sx + 0.025 * PX - 16, sy - 22), "5 cm", fill=INK, font=font(15))
    out = Image.new("RGB", (W, H + 52), PAPER)
    out.paste(im, (0, 52))
    dd = ImageDraw.Draw(out)
    dd.text((8, 6), title[0], fill=INK, font=font(17, True))
    dd.text((8, 28), title[1], fill=INK, font=font(15))
    return out


def main():
    bpy.ops.wm.open_mainfile(filepath=V13_HD)
    co, tri, mi, shade = mesh("Skull_HD")
    others = {nm: mesh(nm) for nm in ("Eyeballs_HD", "Pupils_HD", "TeethUpper_HD", "GumUpper_HD", "CheekWalls_HD")}
    pc, _, _, _ = others["Pupils_HD"]
    pupils = {"right": pc[pc[:, 0] <= 0].mean(0), "left": pc[pc[:, 0] > 0].mean(0)}     # the creature's right: -x
    a14 = math.radians(14.0)
    tiles = []
    for side in ("right", "left"):
        p = pupils[side]
        row = []
        for k, view_d, what in ((2, (0.0, 1.0), "cut across, seen from above; the camera in front"),
                                (2, (-math.sin(a14), math.cos(a14)), "cut across, seen from above; the camera 14 deg round"),
                                (0, (1.0, -math.tan(math.radians(2.0))), "cut down, seen from the side; the camera in front")):
            parts = {"Skull_HD": cut(co, tri, mi, shade, k, p[k])}
            for nm, (c2, t2, m2, s2) in others.items():
                parts[nm] = cut(c2, t2, m2, s2, k, p[k])
            row.append(panel(parts, p, k, view_d, (f"The creature's {side} eye", what)))
        tiles.append(row)
    pad = 16
    W = pad + sum(t.width + pad for t in tiles[0])
    notes = ["The skull cut through each pupil (V13: V10's skull but for the eroded walls inside the cavities; the rims are V10's).  Thick: the surface the camera sees, "
             "in V13's darkness for it (light: the bone's own colour; black: dark); thin grey: what the camera cannot see.  Light blue: the camera's view through the "
             "opening, to the first surface it meets.  Grey: the eyeball; red: the pupil.  The arrow: the camera's direction.",
             "Each rim is a thin plate with the cavity widening behind it: the roof and the outer wall go back out of sight behind the rim (thin grey).  Through the "
             "opening the camera sees the floor at a grazing angle, the inner wall beside the bridge, and the back of the cavity round and behind the eye, about 10 cm "
             "behind the rims.  V13 keeps all of these near black, as the dark core the pupils sit in (V10 lined them in black).  Lit, the floor would show as a pale "
             "crescent under each eye and the back wall as a lit backdrop behind the eye; the walls that could carry a gradual fade into the dark are the ones hidden "
             "behind the rims."]
    lines = []
    for n_ in notes:
        cur = ""
        for w in n_.split(" "):
            tt = cur + " " + w if cur else w
            if cur and font(15).getlength(tt) > W - 2 * pad:
                lines.append(cur)
                cur = w
            else:
                cur = tt
        lines.append(cur)
    Hh = 56 + sum(max(t.height for t in row) + pad for row in tiles) + 22 * len(lines) + 10
    o = Image.new("RGB", (W, Hh), PAPER)
    d = ImageDraw.Draw(o)
    d.text((pad, 14), "Green Stalker V13 - the eye sockets cut through the pupils: what a camera can see inside them", fill=INK, font=font(22, True))
    y = 56
    for row in tiles:
        x = pad
        for t in row:
            o.paste(t, (x, y))
            d.rectangle([x - 1, y - 1, x + t.width, y + t.height], outline=(205, 203, 196))
            x += t.width + pad
        y += max(t.height for t in row) + pad
    for i, l in enumerate(lines):
        d.text((pad, y + 22 * i), l, fill=INK, font=font(15))
    o.save(OUT)
    print("[gs13_section] wrote", OUT, o.size, {s: [round(c, 4) for c in p] for s, p in pupils.items()})


if __name__ == "__main__":
    main()
