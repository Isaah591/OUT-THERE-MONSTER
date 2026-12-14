"""Green Stalker V9 - the concept-front, and a render's front measured against it (V7's module: V7's
target for the face; V8 and V9 measure the mouth's dark on the same frame - gs9_mouth_check).

The concept sheet's front view of the head (green_stalker_v3/reference/green_stalker_v3_concept_sheet.webp,
crop (172, 53, 322, 203): 150 px square) is upscaled 6 times.  It and a render from the close-up front
camera (gs9_render.CLOSE['front'], 1000 px) are put on one frame by the head: its width at eye level, its
middle and the top of its crown, measured on each (FRAMES).  One head width is the unit, measured from
the middle across (+ = the picture's right, the creature's left) and from the top of the crown down.

Each eye opening is traced as the connected dark region round its pupil: luminance (Rec. 709, 0..1)
under a threshold - the concept's blacks are lifted (0.045), the renders' are not (0.025) - found in the
dark eroded by 2 px (so a thin dark crack does not join it to another dark area) and grown back by 2 px
within the dark.  For each opening: its extent and area in head widths and its solidity (area over the
area of its convex hull: 1 for a convex outline), and against the concept's: the share of the two that
overlaps (intersection over union, on a 0.002 head-width grid), how far apart their middles are, and
the ratio of their areas.

Only numpy and PIL; gs9_render.py (the sheets) and gs9_mouth_check.py use it.
"""
import math
import os
import numpy as np
from PIL import Image, ImageDraw

HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
SHEET = os.path.join(REPO, "green_stalker_v3", "reference", "green_stalker_v3_concept_sheet.webp")
CROP = (172, 53, 322, 203)              # the concept sheet's front view of the head
SIZE = 900                              # upscaled to this
# (head width at eye level, middle x, top of the crown y), px, measured on each picture
FRAMES = {"concept": (465.0, 387.0, 42.0),          # the concept-front at SIZE px
          "front": (548.0, 500.0, 64.0)}            # the close-up front camera at 1000 px (V6's head = V7's = V8's = V9's)
CONCEPT_PUPILS = [(300.0, 295.0), (453.0, 271.0)]   # at SIZE px: the creature's right (picture's left) first
HW_M = 548.0 * 0.72 / 1000.0                     # one head width in metres (the front close-up's 548 px, 0.72 mm a pixel)
THR = {"concept": 0.045, "render": 0.025}
CUT = 2
GRID = 0.002                            # head widths per cell, for the overlap


def concept_front():
    return Image.open(SHEET).convert("RGB").crop(CROP).resize((SIZE, SIZE), Image.BICUBIC)


def project(Pw, view, res):
    """World points -> px of a gs3_scene.cam camera (azimuth, elevation, target, distance, width) at res."""
    az, el, tgt, dist, width = view
    a, e = math.radians(az), math.radians(el)
    t = np.asarray(tgt, float)
    pos = t + dist * np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])
    fwd = (t - pos) / np.linalg.norm(t - pos)
    right = np.cross(fwd, [0, 0, 1.0])
    right /= np.linalg.norm(right)
    up = np.cross(right, fwd)
    f = res * dist / width
    Q = np.asarray(Pw, float) - pos
    dep = Q @ fwd
    return np.stack([res / 2 + f * (Q @ right) / dep, res / 2 - f * (Q @ up) / dep], 1)


def lum(im):
    a = np.asarray(im.convert("RGB")).astype(float) / 255.0
    return 0.2126 * a[..., 0] + 0.7152 * a[..., 1] + 0.0722 * a[..., 2]


def _shift_or(m, r):
    out = m.copy()
    for dy in range(-r, r + 1):
        for dx in range(-r, r + 1):
            out |= np.roll(np.roll(m, dy, 0), dx, 1)
    return out


def flood(mask, seed):
    """The connected region of mask (4-neighbour) holding the mask pixel nearest seed (x, y), within 6 px."""
    x, y = int(round(seed[0])), int(round(seed[1]))
    reg = np.zeros_like(mask)
    x0, y0 = max(0, x - 6), max(0, y - 6)
    ys, xs = np.nonzero(mask[y0:y + 7, x0:x + 7])
    if len(xs) == 0:
        return reg
    k = np.argmin((xs + x0 - x) ** 2 + (ys + y0 - y) ** 2)
    reg[ys[k] + y0, xs[k] + x0] = True
    while True:
        g = reg.copy()
        g[1:] |= reg[:-1]
        g[:-1] |= reg[1:]
        g[:, 1:] |= reg[:, :-1]
        g[:, :-1] |= reg[:, 1:]
        g &= mask
        if g.sum() == reg.sum():
            return reg
        reg = g


def openings(im, pupils, thr):
    """The dark opening round each pupil (px), the picture's left one first."""
    m = lum(im) < thr
    er = ~_shift_or(~m, CUT)
    return [_shift_or(flood(er, s), CUT) & m for s in sorted(pupils, key=lambda p: p[0])]


def to_units(reg, frame):
    """A region's pixels as (across, down) in head widths."""
    w, cx, top = frame
    ys, xs = np.nonzero(reg)
    return np.stack([(xs + 0.5 - cx) / w, (ys + 0.5 - top) / w], 1)


def solidity(reg):
    """The region's area over its convex hull's (pixels as squares): 1 for a convex outline, lower the
    deeper its outline turns in on itself."""
    ys, xs = np.nonzero(reg)
    pts = []
    for y in np.unique(ys):
        row = xs[ys == y]
        for x in (row.min() - 0.5, row.max() + 0.5):
            pts += [(float(x), y - 0.5), (float(x), y + 0.5)]
    pts = sorted(set(pts))

    def half(seq):
        h = []
        for p in seq:
            while len(h) > 1 and ((h[-1][0] - h[-2][0]) * (p[1] - h[-2][1]) - (h[-1][1] - h[-2][1]) * (p[0] - h[-2][0])) <= 0:
                h.pop()
            h.append(p)
        return h[:-1]
    hull = np.array(half(pts) + half(pts[::-1]))
    x, y = hull[:, 0], hull[:, 1]
    area = 0.5 * abs(float(np.dot(x, np.roll(y, -1)) - np.dot(y, np.roll(x, -1))))
    return float(reg.sum()) / area


def describe(reg, frame):
    if not reg.any():
        return None
    u = to_units(reg, frame)
    return dict(across=[round(float(u[:, 0].min()), 3), round(float(u[:, 0].max()), 3)],
                down=[round(float(u[:, 1].min()), 3), round(float(u[:, 1].max()), 3)],
                middle=[round(float(u[:, 0].mean()), 3), round(float(u[:, 1].mean()), 3)],
                area=round(float(reg.sum()) / frame[0] ** 2, 4),
                solidity=round(solidity(reg), 3))


def _cells(reg, frame):
    u = to_units(reg, frame)
    # each pixel covers 1/w head widths: fill the cells under it
    w = frame[0]
    n = max(1, int(math.ceil(1.0 / (w * GRID))))
    off = (np.arange(n) + 0.5) / n - 0.5
    ox, oy = np.meshgrid(off / w, off / w)
    pts = (u[:, None, :] + np.stack([ox.ravel(), oy.ravel()], 1)[None]).reshape(-1, 2)
    return set(map(tuple, np.floor(pts / GRID).astype(np.int64).tolist()))


def against(reg, frame, ref, ref_frame):
    """reg (on frame) against ref (on ref_frame): overlap (IoU), how far apart their middles are and
    the ratio of their areas (both in head widths)."""
    if not reg.any() or not ref.any():
        return None
    a, b = _cells(reg, frame), _cells(ref, ref_frame)
    ua, ub = to_units(reg, frame).mean(0), to_units(ref, ref_frame).mean(0)
    return dict(overlap=round(len(a & b) / len(a | b), 3), middles_apart=round(float(np.linalg.norm(ua - ub)), 3),
                area_ratio=round((reg.sum() / frame[0] ** 2) / (ref.sum() / ref_frame[0] ** 2), 3))


def to_panel(im, frame, hw=360, above=0.10, below=1.35, half=0.80):
    """Scaled so the head is hw px wide, cut from `above` head widths over the crown to `below` under it
    and `half` head widths either side of the middle.  Returns (panel, image px -> panel px)."""
    w, cx, top = frame
    k = hw / w
    im2 = im.resize((int(round(im.width * k)), int(round(im.height * k))), Image.LANCZOS)
    x0, y0 = cx * k - half * hw, top * k - above * hw
    box = (int(round(x0)), int(round(y0)), int(round(x0 + 2 * half * hw)), int(round(y0 + (above + below) * hw)))
    pan = Image.new("RGB", (box[2] - box[0], box[3] - box[1]), (11, 12, 13))
    pan.paste(im2.crop((max(0, box[0]), max(0, box[1]), min(im2.width, box[2]), min(im2.height, box[3]))),
              (max(0, -box[0]), max(0, -box[1])))
    return pan, (lambda p: (p[0] * k - box[0], p[1] * k - box[1]))


def outline(reg):
    e = reg & ~(np.roll(reg, 1, 0) & np.roll(reg, -1, 0) & np.roll(reg, 1, 1) & np.roll(reg, -1, 1))
    ys, xs = np.nonzero(e)
    return xs, ys


def draw_outlines(pan, regs, fmap, col, width=1):
    d = ImageDraw.Draw(pan)
    for r in regs:
        xs, ys = outline(r)
        for x, y in zip(xs, ys):
            px, py = fmap((x, y))
            d.rectangle((px - (width - 1) / 2, py - (width - 1) / 2, px + (width - 1) / 2, py + (width - 1) / 2), fill=col)


def concept_on(frame):
    """concept px -> px of a picture on `frame` (through head widths)."""
    cw, ccx, ctop = FRAMES["concept"]
    w, cx, top = frame
    return lambda p: (cx + (p[0] - ccx) / cw * w, top + (p[1] - ctop) / cw * w)


def concept_like(view, res, front_view):
    """The concept-front laid out as a `view` camera (at res px) would see it: through the face's plane
    from the close-up front camera (front_view, 1000 px) - for the eye close-ups, same scale and place."""
    W = np.array([[0.0, -0.55, 2.10], [0.10, -0.55, 2.10], [0.0, -0.55, 2.20]])      # three points at the face
    pe = project(W, view, res)
    pc = project(W, front_view, 1000)
    A = np.linalg.solve(np.c_[pe, np.ones(3)], pc).T                                  # view px -> front px
    cw, ccx, ctop = FRAMES["concept"]
    fw, fcx, ftop = FRAMES["front"]

    def v2c(u, v):
        cu, cv = A @ np.array([u, v, 1.0])
        return np.array([ccx + (cu - fcx) / fw * cw, ctop + (cv - ftop) / fw * cw])
    o0, ox, oy = v2c(0, 0), v2c(1, 0), v2c(0, 1)
    coeffs = (ox[0] - o0[0], oy[0] - o0[0], o0[0], ox[1] - o0[1], oy[1] - o0[1], o0[1])
    return concept_front().transform((res, res), Image.AFFINE, coeffs, resample=Image.BICUBIC)


def measure(im, pupils_px, res_frame=None):
    """A front close-up's openings (round its pupils, px) against the concept's."""
    s = im.width / 1000.0
    fr = res_frame or tuple(v * s for v in FRAMES["front"])
    regs = openings(im, pupils_px, THR["render"])
    con = concept_front()
    cregs = openings(con, CONCEPT_PUPILS, THR["concept"])
    out = {}
    for side, r, c in zip(("right", "left"), regs, cregs):          # picture's left = the creature's right
        out[side] = dict(render=describe(r, fr), concept=describe(c, FRAMES["concept"]),
                         against_concept=against(r, fr, c, FRAMES["concept"]))
    return out, regs, cregs, fr
