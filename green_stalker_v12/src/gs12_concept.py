"""Green Stalker V12 - V10's module, unchanged: V12's pupils are placed and measured in the openings on
the same frames (gs12_eye_check, gs12_render).  V10's notes follow.

Green Stalker V10 - the concept's front and head detail, and a render's front measured against them
(V7's module: V7's target for the face; V8 and V9 measured the mouth's dark on the same frame, V10 the
eyes again - gs12_eye_check).

The concept sheet's front view of the head (green_stalker_v3/reference/green_stalker_v3_concept_sheet.webp,
crop (172, 53, 322, 203): 150 px square) is upscaled 6 times.  It and a render from the close-up front
camera (gs12_render.CLOSE['front'], 1000 px) are put on one frame by the head: its width at eye level, its
middle and the top of its crown, measured on each (FRAMES).  One head width is the unit, measured from
the middle across (+ = the picture's right, the creature's left) and from the top of the crown down.
V10: the sheet's head-detail panel - the face larger and sharper (HD_CROP) - is laid on the concept-front
by its two pupils (a similarity: scale, turn and shift; head_detail), so its openings are measured on the
same frame.  It shows the head turned about HD_TURN degrees to its right (gs12_head.TURN), so a render is
measured against it from that far round (gs12_render's off_front cameras), laid on by the pupils
(pupil_frame), and against the concept-front from the front.

Each eye opening is traced as the connected dark region round its pupil: luminance (Rec. 709, 0..1)
under a threshold - the concept's blacks are lifted (0.045; the head detail's 0.06), the renders' are not
(0.025) - found in the dark eroded by 2 px (so a thin dark crack does not join it to another dark area)
and grown back by 2 px within the dark.  For each opening: its extent and area in head widths and its
solidity (area over the area of its convex hull: 1 for a convex outline), and against the concept's: the
share of the two that overlaps (intersection over union, on a 0.002 head-width grid), how far apart
their middles are, and the ratio of their areas.  V10: and where its pupil sits in it (pupil_place).

Only numpy and PIL; gs12_render.py (the sheets) and gs12_eye_check.py use it.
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
THR = {"concept": 0.045, "render": 0.025, "head_detail": 0.06}
HD_CROP = (6, 556, 430, 984)            # V10: the concept sheet's head-detail panel
HD_PUPILS = [(161.7, 677.7), (235.7, 668.7)]        # V10: its pupils, sheet px (the creature's right first)
HD_TURN = 14.0                          # V10: the head detail's head is turned this far to its right (degrees)
CUT = 2
GRID = 0.002                            # head widths per cell, for the overlap


def concept_front():
    return Image.open(SHEET).convert("RGB").crop(CROP).resize((SIZE, SIZE), Image.BICUBIC)


def head_detail():
    """V10: the concept sheet's head detail laid on the concept-front (SIZE px) by its pupils: scaled, turned
    and moved so they fall on CONCEPT_PUPILS."""
    ref = Image.open(SHEET).convert("RGB")
    a = np.subtract(HD_PUPILS[1], HD_PUPILS[0])
    b = np.subtract(CONCEPT_PUPILS[1], CONCEPT_PUPILS[0])
    k = np.linalg.norm(b) / np.linalg.norm(a)
    ang = math.atan2(b[1], b[0]) - math.atan2(a[1], a[0])
    R = k * np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])
    t = np.asarray(CONCEPT_PUPILS[0]) - R @ np.asarray(HD_PUPILS[0])
    Ri = np.linalg.inv(R)
    c = (Ri[0, 0], Ri[0, 1], -(Ri @ t)[0], Ri[1, 0], Ri[1, 1], -(Ri @ t)[1])   # output px -> sheet px
    return ref.transform((SIZE, SIZE), Image.AFFINE, c, resample=Image.BICUBIC)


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
    """The connected region of mask (4-neighbour) holding the mask pixel nearest seed (x, y), within 12 px
    (V10: 6 px before - a blurred pupil's glow can push the dark, eroded, just past that; the nearest one is
    taken either way)."""
    x, y = int(round(seed[0])), int(round(seed[1]))
    reg = np.zeros_like(mask)
    x0, y0 = max(0, x - 12), max(0, y - 12)
    ys, xs = np.nonzero(mask[y0:y + 13, x0:x + 13])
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


def pupil_frame(pupils_px):
    """V10: the frame (head width px, middle x, top of the crown y) of a render from any camera, by its
    pupils (px, the picture's left first): the one on which they fall where the concept's pupils do (least
    squares; no turn) - the render laid on the concept as the head detail is, by the pupils."""
    cw, ccx, ctop = FRAMES["concept"]
    A, b = [], []
    for (cx, cy), (px, py) in zip(sorted(CONCEPT_PUPILS), sorted(tuple(map(float, p)) for p in pupils_px)):
        A += [[(cx - ccx) / cw, 1.0, 0.0], [(cy - ctop) / cw, 0.0, 1.0]]
        b += [px, py]
    return tuple(float(v) for v in np.linalg.lstsq(np.array(A), np.array(b), rcond=None)[0])


def concept_on_frame(frame, res, src=None):
    """V10: the head detail (or src: a picture on the concept's frame) laid out on a render's frame (res px)
    - by pupil_frame, the head detail's pupils on the render's."""
    cw, ccx, ctop = FRAMES["concept"]
    w, cx, top = frame
    k = cw / w
    return (src or head_detail()).transform((res, res), Image.AFFINE, (k, 0.0, ccx - cx * k, 0.0, k, ctop - top * k),
                                            resample=Image.BICUBIC)


def concept_like(view, res, front_view, src=None):
    """The concept-front (or src: V10, the head detail laid on it) laid out as a `view` camera (at res px)
    would see it: through the face's plane from the close-up front camera (front_view, 1000 px) - for the
    eye close-ups, same scale and place."""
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
    return (src or concept_front()).transform((res, res), Image.AFFINE, coeffs, resample=Image.BICUBIC)


def pupil_place(reg, pupil, frame, side):
    """V10: where a pupil (px) sits in its opening's dark: at its column, the share of the dark above it
    (0: at the top edge, 1: at the bottom) and how much dark is above and below it; at its row, the share
    of the dark from the outer edge to it (1: at the inner edge, toward the bridge) and how much is either
    side of it (head widths); and the pupil itself (across, down).  side: 'right' (the creature's right,
    the picture's left) or 'left'."""
    px, py = pupil
    c, r = int(round(px)), int(round(py))
    col = np.nonzero(reg[:, max(c - 1, 0):c + 2].any(1))[0]
    row = np.nonzero(reg[max(r - 1, 0):r + 2, :].any(0))[0]
    if len(col) == 0 or len(row) == 0:
        return None
    w = frame[0]
    top, bot = col.min(), col.max() + 1
    lft, rgt = row.min(), row.max() + 1
    outer, inner = (px - lft, rgt - px) if side == "right" else (rgt - px, px - lft)
    return dict(down=round(float((py - top) / (bot - top)), 3), dark_above=round(float((py - top) / w), 3),
                dark_below=round(float((bot - py) / w), 3), toward_bridge=round(float(outer / (outer + inner)), 3),
                dark_outside=round(float(outer / w), 3), dark_inside=round(float(inner / w), 3),
                at=[round(float((px - frame[1]) / w), 4), round(float((py - frame[2]) / w), 4)])


def measure(im, pupils_px, res_frame=None):
    """A front close-up's openings (round its pupils, px) against the concept's - its front and (V10) its
    head detail - and where the pupils sit in them.  Returns (numbers, the render's openings, the
    concept-front's, the head detail's, the render's frame); each list the picture's left one first.
    res_frame: the render's frame (default: the front close-up's at its size; V10: pupil_frame, for a
    render from HD_TURN round, against the head detail)."""
    s = im.width / 1000.0
    fr = res_frame or tuple(v * s for v in FRAMES["front"])
    pupils_px = sorted(tuple(float(v) for v in p) for p in pupils_px)      # the picture's left first
    regs = openings(im, pupils_px, THR["render"])
    cregs = openings(concept_front(), CONCEPT_PUPILS, THR["concept"])
    hregs = openings(head_detail(), CONCEPT_PUPILS, THR["head_detail"])
    cf = FRAMES["concept"]
    out = {}
    for i, side in enumerate(("right", "left")):          # the picture's left = the creature's right
        r, c, h = regs[i], cregs[i], hregs[i]
        out[side] = dict(render=describe(r, fr), concept_front=describe(c, cf), concept_head_detail=describe(h, cf),
                         against_concept_front=against(r, fr, c, cf), against_concept_head_detail=against(r, fr, h, cf),
                         pupil=pupil_place(r, pupils_px[i], fr, side),
                         concept_front_pupil=pupil_place(c, CONCEPT_PUPILS[i], cf, side),
                         concept_head_detail_pupil=pupil_place(h, CONCEPT_PUPILS[i], cf, side))
    return out, regs, cregs, hregs, fr
