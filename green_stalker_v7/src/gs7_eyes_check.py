"""Green Stalker V7 - the eyes measured on the saved models, V7 beside V6 (jaw neutral), and V7's face
against the concept-front.

    bvenv/bin/python green_stalker_v7/src/gs7_eyes_check.py

concept    V7's eye openings against the concept-front's (gs7_concept): in the rendered front close-ups
           (renders/closeups, jaw fully open as the concept's is, and neutral), the dark round each pupil,
           put on the concept's frame by the head's width, middle and crown; for each opening its
           extent and area in head widths and, against the concept's, how much of the two overlaps
           (intersection over union), how far apart their middles are and the ratio of their areas.
           V6's front close-ups the same way, for comparison.  This reads the renders, so run
           gs7_render.py first.
openings   what the front camera sees of each socket's opening: rays are cast from the front close-up
           camera (6 m away, 2 degrees up) through a 0.75 mm grid round each opening, and a ray counts as
           going into the socket when the first thing it meets lies more than 30 mm behind the face
           (gs7_head.face_y) or is the eyeball or the pupil.  For that region: its area, width and
           height; its solidity (area / area of its convex hull: 1 for a clean rounded hole, lower the
           more broken bone juts into it, or the more its outline turns in on itself); and how much the
           distance from its centre to its edge varies round the outline (standard deviation / mean: a
           circle is 0).  This is the hole in the bone.
seen       what the renders show of each opening: in the rendered eye views (renders/eyes, the same
           cameras, lighting and settings for V6 and V7), the connected black region holding each pupil
           - luminance under 3/255, and under 8/255 - with its area at the face, width, height and
           solidity.
pupils     how much of each red pupil the camera sees, turning round the head: azimuth -60 to 60
           degrees in 5 degree steps (0: straight in front; positive: from the creature's left, as the
           renders' three-quarter camera at 35), 3 degrees up, 6 m from the eyes as in the close-ups.
           Rays are cast through a fine grid round each pupil and one counts if the first thing it
           meets is the pupil: the visible area, in mm^2 and as the diameter of a disc of that area.
brow       the bone over the sockets, from the skull's vertices (at rest): in 1.5 cm cells, 2 cm apart,
           across the face, how far its front stands in front of the face's line (gs7_head.face_y: + = in
           front), from 2.5 cm over the eyes' middles up to the forehead.  Two numbers sum it up: how far
           the bone over the sockets stands out at most, and how much lower it is over the bridge than
           over the sockets' middles (a dip there with the bone standing out either side of it is two
           brows).
symmetry   how far the eye region is from its own mirror image: each skull vertex there (at rest),
           mirrored across the middle, and its distance to the skull's surface (SYM_BOX) - for the
           sockets and the bone round them, and for the strip down the middle.  V6 was mirrored round
           the eyes; V7 is not (its two openings are the concept's, each its own shape), so here a
           larger number is intended: it says the two openings are not one shape and its mirror image.
skull      where the skull changed: for every vertex of V7's skull, its distance to V6's skull's
           surface (both at rest), in bands by the distance from the nearer opening's middle, and in
           the parts of the skull away from the eyes that V7 leaves as V6's (REGIONS).  Both
           skulls are decimated after meshing, and the decimation runs over the whole mesh, so even
           where the two are the same shape their triangles differ a little.  So, when the meshing work
           files are there (model/work/mesh_skull.npz, V6's and V7's - not kept in git), also the raw
           meshes before decimation, in bands by depth behind the face: the share of V7's vertices that
           are exactly V6's.

Writes analysis/eyes_check.json and analysis/skull_change_map.png (V7's skull from the front and the
side, each point coloured by how far it is from V6's skull: grey unchanged, then orange and red).
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs7_head as H                                 # (puts V3's src on the path)
import gs7_concept as K
import gs3_scene as SC
import gs3_body as B
import gs3_sdf as S
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from scipy import ndimage
from scipy.spatial import ConvexHull, cKDTree

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V6_ROOT = os.path.join(REPO, "green_stalker_v6")
FILES = {"V6": (os.path.join(V6_ROOT, "model", "green_stalker_v6_highdetail.blend"), "GreenStalkerV6_HeadRig"),
         "V7": (os.environ.get("GS7_OUT", os.path.join(ROOT, "model", "green_stalker_v7_highdetail.blend")), "GreenStalkerV7_HeadRig")}
OUT = os.environ.get("GS7_EYES", os.path.join(ROOT, "analysis", "eyes_check.json"))
TARGET = (0.0, -0.46, 2.11)                          # the close-up eye cameras' target
DIST = 6.0
FRONT_ELEV, TURN_ELEV = 2.0, 3.0                     # the front and the three-quarter cameras' elevations
AZIMUTHS = list(range(-60, 61, 5))
OPEN_STEP, OPEN_HALF, OPEN_DEPTH = 0.00075, 0.075, 0.030
PUPIL_STEP = 0.00015
BANDS = (0.0, 0.06, 0.09, 0.12, 0.15, 1.0)            # m from the nearer opening's middle (at the face)
# ... and the parts of the skull V7 leaves as V6's, by place in the head's frame (x across, z up from the
# eye line, w behind the face's front, m)
REGIONS = (("crown: over 17 cm above the eye line", lambda x, z, w: z > 0.17),
           ("back of the skull: over 25 cm behind the face", lambda x, z, w: w > 0.25),
           ("temples' rear: over 15 cm to either side and 12 cm behind the face", lambda x, z, w: (np.abs(x) > 0.15) & (w > 0.12)),
           ("muzzle and upper jaw: over 10 cm below the eye line", lambda x, z, w: z < -0.10),
           ("just under the openings: 7 to 10 cm below the eye line", lambda x, z, w: (z >= -0.10) & (z < -0.07)))
SKULL_REGIONS = []
FRONT = (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72)        # the close-up front camera (gs7_render.CLOSE)
V6_PUPILS_FRONT = [(397.0, 384.0), (603.0, 384.0)]   # V6's pupils in its front close-ups (1000 px), measured
# V6's sockets (gs6_head.SOCK, frozen): middle at the face (x, z), how fast the axis comes in toward the
# middle and down going back (m per m; degrees)
V6_SOCK = dict(x=0.079, z=-0.019, conv=0.10, tilt=6.0)


def opening_middle(tag, sx):
    """The middle (x, z, head frame) of side sx's opening at the face."""
    if tag == "V6":
        return sx * V6_SOCK["x"], V6_SOCK["z"]
    return H.OPEN[sx]["c"]


def in_socket(tag, p, sx, w):
    """Is the head-frame point p, w behind the face, round side sx's socket's line?"""
    if tag == "V6":
        xa = sx * (V6_SOCK["x"] - V6_SOCK["conv"] * w)
        za = V6_SOCK["z"] - w * math.tan(math.radians(V6_SOCK["tilt"]))
        return (p[0] - xa) ** 2 + (p[2] - za) ** 2 < 0.050 ** 2
    xa, za = H.open_axis(sx, w)
    q = np.array([[p[0] - (xa - H.OPEN[sx]["c"][0]), 0.0, p[2] - (za - H.OPEN[sx]["c"][1])]])
    return float(H.open_polar(q, sx)[0][0]) < 1.3


def world_to_head(Vw):
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    return ((np.asarray(Vw, float) - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])


def posed_world(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = ob.evaluated_get(dg)
    me = oe.to_mesh()
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    oe.to_mesh_clear()
    co = co.reshape(-1, 3)
    M = np.asarray(ob.matrix_world)
    return co @ M[:3, :3].T + M[:3, 3]


def frame(o, c):
    d = c - o
    d /= np.linalg.norm(d)
    u = np.cross(d, [0.0, 0.0, 1.0])
    u /= np.linalg.norm(u)
    return d, u, np.cross(u, d)


def first_hit(sc, dg, o, q):
    dd = q - o
    L = float(np.linalg.norm(dd))
    ok, loc, nor, idx, obj, mat = sc.ray_cast(dg, Vector(o), Vector(dd / L), distance=L + 1.0)
    return (np.array(loc), obj.name) if ok else (None, None)


def in_tunnel(tag, p, sx):
    """Is the head-frame point p more than OPEN_DEPTH behind the face and round side sx's socket's line?
    This keeps the deep places that are not the socket - the mouth behind the teeth, say - out of the
    measure."""
    w = p[1] - float(H.face_y(p[2], p[0]))
    if w <= OPEN_DEPTH or w > 0.16:
        return False
    return in_socket(tag, p, sx, w)


def opening(tag, sc, dg, sx):
    """The region of the front camera's view that goes deep into one socket."""
    xh, zh = opening_middle(tag, sx)
    c = B.head_to_world(np.array([[xh, float(H.face_y(zh, xh)), zh]]))[0]
    o = np.asarray(SC.cam(0, FRONT_ELEV, TARGET, DIST, 0.34, (1000, 1000))["pos"], float)
    d, u, v = frame(o, c)
    n = int(round(OPEN_HALF / OPEN_STEP))
    mask = np.zeros((2 * n + 1, 2 * n + 1), bool)
    for i in range(-n, n + 1):
        for j in range(-n, n + 1):
            loc, name = first_hit(sc, dg, o, c + (i * u + j * v) * OPEN_STEP)
            if loc is None:
                deep = False
            elif name in ("Eyeballs_HD", "Pupils_HD"):
                deep = True
            else:
                deep = in_tunnel(tag, world_to_head(loc[None])[0], sx)
            mask[n - j, i + n] = deep                       # row 0 at the top
    lab, k = ndimage.label(mask)
    if k == 0:
        return None
    at = lab[n, n]                                          # the region round the opening's middle
    if at == 0:
        sizes = ndimage.sum(mask, lab, range(1, k + 1))
        at = 1 + int(np.argmax(sizes))
    m = lab == at
    ys, xs = np.nonzero(m)
    area = m.sum() * OPEN_STEP ** 2
    corners = np.concatenate([np.stack([xs + a, ys + b], 1) for a in (-0.5, 0.5) for b in (-0.5, 0.5)])
    hull = ConvexHull(corners).volume * OPEN_STEP ** 2
    edge = m & ~ndimage.binary_erosion(m)
    ey, ex = np.nonzero(edge)
    rr = np.hypot(ex - xs.mean(), ey - ys.mean())
    return dict(area_cm2=round(area * 1e4, 2), width_mm=round((xs.max() - xs.min() + 1) * OPEN_STEP * 1000, 1),
                height_mm=round((ys.max() - ys.min() + 1) * OPEN_STEP * 1000, 1), solidity=round(area / hull, 3),
                edge_radius_variation=round(float(rr.std() / rr.mean()), 3))


def pupils(sc, dg, P, pup_name):
    out = {}
    for side, pts in (("left", P[P[:, 0] > 0.0]), ("right", P[P[:, 0] < 0.0])):      # the creature's left: +x
        c = pts.mean(0)
        r = float(np.linalg.norm(pts - c, axis=1).max())
        rows = []
        for az in AZIMUTHS:
            o = np.asarray(SC.cam(az, TURN_ELEV, TARGET, DIST, 0.34, (1000, 1000))["pos"], float)
            d, u, v = frame(o, c)
            n = int(math.ceil(1.2 * r / PUPIL_STEP))
            hits = sum(first_hit(sc, dg, o, c + (i * u + j * v) * PUPIL_STEP)[1] == pup_name
                       for i in range(-n, n + 1) for j in range(-n, n + 1))
            area = hits * (PUPIL_STEP * 1000.0) ** 2
            rows.append(dict(azimuth=az, visible_mm2=round(area, 2), disc_diameter_mm=round(2.0 * math.sqrt(area / math.pi), 2)))
        out[side] = dict(centre_world=[round(float(x), 4) for x in c], radius_mm=round(r * 1000.0, 2), by_azimuth=rows)
    return out


def skull_rest(ob):
    me = ob.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    M = np.asarray(ob.matrix_world)
    co = co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]
    lv = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    return co, lv.reshape(-1, 3)


def change_map(V, d, path):
    """V7's skull seen from the front and from its left side, each vertex coloured by d (its distance
    to V6's skull): grey under 0.5 mm, orange to 3 mm, red beyond."""
    from PIL import Image, ImageDraw, ImageFont
    size, pad, lab = 560, 16, 30
    lo, hi = V.min(0), V.max(0)
    span = float(max(hi - lo)) * 1.04
    col = np.where(d[:, None] < 0.0005, np.array([150, 150, 142]), np.where(d[:, None] < 0.003, np.array([235, 150, 40]), np.array([220, 40, 30])))
    img = Image.new("RGB", (2 * size + 3 * pad, size + lab + 2 * pad + 22), (14, 14, 16))
    dr = ImageDraw.Draw(img)
    try:
        f = ImageFont.truetype("/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf", 15)
    except Exception:
        f = None
    # (title, across - to the picture's right, nearness - drawn last): the front from in front (the
    # creature's left on the right), the side from the creature's left as in the close-ups (face left)
    views = (("front", V[:, 0], -V[:, 1]), ("side (from the creature's left)", V[:, 1], V[:, 0]))
    zc = (lo[2] + hi[2]) / 2
    for k, (title, a, near) in enumerate(views):
        x0 = pad + k * (size + pad)
        dr.text((x0, pad), title, fill=(220, 220, 210), font=f)
        u = ((a - (a.min() + a.max()) / 2) / span + 0.5) * size
        v = (0.5 - (V[:, 2] - zc) / span) * size
        order = np.argsort(near)                                          # far first, near last
        px = np.zeros((size, size, 3), np.uint8)
        px[:] = (14, 14, 16)
        ui, vi = np.clip(u.astype(int), 0, size - 1), np.clip(v.astype(int), 0, size - 1)
        px[vi[order], ui[order]] = col[order]
        img.paste(Image.fromarray(px), (x0, pad + lab))
    dr.text((pad, size + lab + pad + 4), "V7's skull, each point coloured by its distance to V6's skull:  grey < 0.5 mm (unchanged),  orange 0.5-3 mm,  red > 3 mm",
            fill=(170, 170, 160), font=f)
    img.save(path)


def skull_change(old, new):
    """V7's skull vertices' distances to V6's skull, by distance from the nearer opening's middle."""
    tree = BVHTree.FromPolygons([tuple(v) for v in old[0]], [tuple(int(i) for i in t) for t in old[1]])
    d = np.array([(Vector(p) - tree.find_nearest(Vector(p))[0]).length for p in new[0]])
    change_map(new[0], d, os.path.join(os.path.dirname(OUT), "skull_change_map.png"))
    ph = world_to_head(new[0])
    ce = []
    for sx in (1, -1):
        x, z = opening_middle("V7", sx)
        ce.append(np.array([x, float(H.face_y(z, x)), z]))
    r = np.min([np.linalg.norm(ph - c, axis=1) for c in ce], axis=0)
    out = []
    for a, b in zip(BANDS[:-1], BANDS[1:]):
        m = (r >= a) & (r < b)
        if m.any():
            out.append(dict(from_opening_m=[a, b], vertices=int(m.sum()), mean_mm=round(float(d[m].mean()) * 1000, 2),
                            p99_mm=round(float(np.percentile(d[m], 99)) * 1000, 2), max_mm=round(float(d[m].max()) * 1000, 2),
                            share_over_1mm=round(float((d[m] > 0.001).mean()), 4)))
    w = ph[:, 1] - H.face_y(ph[:, 2], ph[:, 0])
    for name, f in REGIONS:
        m = f(ph[:, 0], ph[:, 2], w)
        if m.any():
            SKULL_REGIONS.append(dict(region=name, vertices=int(m.sum()), mean_mm=round(float(d[m].mean()) * 1000, 2),
                                      max_mm=round(float(d[m].max()) * 1000, 2),
                                      share_over_1mm=round(float((d[m] > 0.001).mean()), 4)))
    return out


RAW = {"V6": os.path.join(V6_ROOT, "model", "work", "mesh_skull.npz"),
       "V7": os.path.join(ROOT, "model", "work", "mesh_skull.npz")}
DEPTHS = (-1.0, 0.03, 0.06, 0.115, 0.16, 0.25, 1.0)    # m behind the face


def raw_change():
    """V7's raw skull vertices: how many are exactly V6's (to 1 nm), by depth behind the face."""
    if not all(os.path.exists(p) for p in RAW.values()):
        return None
    V6 = np.load(RAW["V6"])["skull:V"]
    V7 = np.load(RAW["V7"])["skull:V"]
    d, _ = cKDTree(V6).query(V7)
    ph = world_to_head(V7)
    w = ph[:, 1] - H.face_y(ph[:, 2], ph[:, 0])
    out = []
    for a, b in zip(DEPTHS[:-1], DEPTHS[1:]):
        m = (w >= a) & (w < b)
        if m.any():
            out.append(dict(depth_behind_face_m=[a, b], vertices=int(m.sum()), exactly_v6=round(float((d[m] < 1e-9).mean()), 5),
                            max_mm=round(float(d[m].max()) * 1000, 3)))
    return dict(v6_vertices=len(V6), v7_vertices=len(V7), by_depth=out)


SYM_BOX = dict(x=0.140, z=(-0.060, 0.070), w=0.045, middle=0.036)   # the eye region measured for symmetry (head frame, m)


def symmetry(V, F):
    """How far the eye region is from its own mirror image: every skull vertex (at rest) within SYM_BOX -
    |x| under 14 cm, from 6 cm below the eyes' middles to 7 cm above, less than 4.5 cm behind the face -
    mirrored across the middle (x -> -x), and its distance to the skull's surface.  In two parts: the
    sockets and the bone round them (|x| 3.6 cm and more), and the strip down the middle."""
    ph = world_to_head(V)
    tree = BVHTree.FromPolygons([tuple(v) for v in ph], [tuple(int(i) for i in t) for t in F])
    w = ph[:, 1] - H.face_y(ph[:, 2], ph[:, 0])
    m = ((np.abs(ph[:, 0]) < SYM_BOX["x"]) & (ph[:, 2] > SYM_BOX["z"][0]) & (ph[:, 2] < SYM_BOX["z"][1])
         & (w < SYM_BOX["w"]))
    Q = ph[m] * np.array([-1.0, 1.0, 1.0])
    d = np.array([(Vector(q) - tree.find_nearest(Vector(q))[0]).length for q in Q])
    out = {}
    for part, sel in (("sockets", np.abs(Q[:, 0]) >= SYM_BOX["middle"]), ("middle", np.abs(Q[:, 0]) < SYM_BOX["middle"])):
        e = d[sel]
        out[part] = dict(vertices=int(sel.sum()), mean_mm=round(float(e.mean()) * 1000, 2),
                         p95_mm=round(float(np.percentile(e, 95)) * 1000, 2), max_mm=round(float(e.max()) * 1000, 1),
                         share_over_1mm=round(float((e > 0.001).mean()), 4), share_over_3mm=round(float((e > 0.003).mean()), 4))
    return out


SEEN = {"V6": os.path.join(V6_ROOT, "renders", "eyes", "V6_{view}.png"),
        "V7": os.path.join(ROOT, "renders", "eyes", "V7_{view}.png")}
SEEN_WIDTH = {"front": 0.34, "three_quarter": 0.36}       # m across the eye views (gs7_render.EYES), 1000 px
SEEN_LEVELS = (3, 8)                                       # "black": luminance under 3/255; "near-black": under 8/255


def openings_seen(path, width, view, centres):
    """The black round each pupil in a rendered eye view: the connected region, holding the pupil, of
    pixels whose luminance (3 x 3 mean) is under each of SEEN_LEVELS, its holes (the pupil) filled - its
    area at the face (cm^2), width and height (mm) and solidity.  Each pupil is found where the
    model's pupil (centres: its middle, world, by side) falls in the picture (gs7_render.EYES[view]);
    when no red shows there, that pupil is hidden (None).  (Not by the picture's halves: from the
    three-quarter camera V7's near pupil is just left of the middle.)"""
    from PIL import Image
    import gs7_render as R
    im = np.asarray(Image.open(path).convert("RGB"), float) / 255.0
    Hh, W, _ = im.shape
    mm = width * 1000.0 / W
    red = (im[..., 0] > 0.3) & (im[..., 1] < 0.2) & (im[..., 0] > 2.5 * im[..., 1])
    lum = ndimage.uniform_filter(0.2126 * im[..., 0] + 0.7152 * im[..., 1] + 0.0722 * im[..., 2], 3)
    ry, rx = np.nonzero(red)
    out = {}
    for side in ("left", "right"):
        px, py = K.project(np.array([centres[side]]), R.EYES[view], W)[0]
        sel = (rx - px) ** 2 + (ry - py) ** 2 < (0.03 * W) ** 2
        if not sel.any():
            out[side] = None                                # that pupil is hidden
            continue
        cy, cx = int(ry[sel].mean()), int(rx[sel].mean())
        res = {}
        for lv in SEEN_LEVELS:
            lab, k = ndimage.label((lum < lv / 255.0) | ndimage.binary_dilation(red, iterations=3))
            win = lab[cy - 6:cy + 7, cx - 6:cx + 7]
            ids, cnt = np.unique(win[win > 0], return_counts=True)
            if not len(ids):
                res["under_%d" % lv] = None
                continue
            m = ndimage.binary_fill_holes(lab == ids[np.argmax(cnt)])
            ys, xs = np.nonzero(m)
            corners = np.concatenate([np.stack([xs + a, ys + b], 1) for a in (-0.5, 0.5) for b in (-0.5, 0.5)])
            res["under_%d" % lv] = dict(area_cm2=round(m.sum() * mm * mm / 100.0, 1), width_mm=round((xs.max() - xs.min() + 1) * mm, 1),
                                        height_mm=round((ys.max() - ys.min() + 1) * mm, 1),
                                        solidity=round(float(m.sum() / ConvexHull(corners).volume), 3))
        out[side] = res
    return out


BROW_X = np.round(np.arange(-0.14, 0.141, 0.02), 3)    # cell centres across the face (m)
BROW_Z = np.round(np.arange(0.025, 0.101, 0.01), 3)     # and up it, from 2.5 cm over the eyes' middles to the forehead


def brow(V, F):
    """The front of the bone over the sockets (see the module's notes)."""
    ph = world_to_head(V)
    ahead = H.face_y(ph[:, 2], ph[:, 0]) - ph[:, 1]
    table = {}
    for z in BROW_Z:
        row = []
        for x in BROW_X:
            m = (np.abs(ph[:, 0] - x) < 0.0075) & (np.abs(ph[:, 2] - z) < 0.0075) & (ahead > -0.06)
            row.append(round(float(np.percentile(ahead[m], 97)) * 1000, 1) if m.sum() > 10 else None)
        table["%.3f" % z] = row
    over = [v for z in BROW_Z if z <= 0.065 for x, v in zip(BROW_X, table["%.3f" % z]) if v is not None and 0.03 <= abs(x) <= 0.13]
    dips = []
    for z in BROW_Z:
        if 0.045 <= z <= 0.075:
            r = dict(zip(BROW_X, table["%.3f" % z]))
            mid, sides = r.get(0.0), [r.get(0.08), r.get(-0.08)]
            if mid is not None and None not in sides:
                dips.append(float(np.mean(sides)) - mid)
    return dict(x_m=[float(x) for x in BROW_X], ahead_of_face_mm_by_z=table,
                stands_out_over_sockets_mm=round(max(over), 1), dip_over_bridge_mm=round(max(dips), 1))


def concept_front():
    """V6's and V7's front close-ups' eye openings against the concept-front's (gs7_concept)."""
    from PIL import Image
    import gs7_render as R
    out = {}
    for tag, folder, pup in (("V6", os.path.join(V6_ROOT, "renders", "closeups"), V6_PUPILS_FRONT),
                             ("V7", os.path.join(ROOT, "renders", "closeups"), None)):
        out[tag] = {}
        for pos in ("FullyOpen", "Neutral"):
            p = os.path.join(folder, "%s_%s_front.png" % (tag, pos))
            if not os.path.exists(p):
                out[tag][pos] = "no render"
                continue
            if tag == "V7" and os.path.getmtime(p) < os.path.getmtime(FILES["V7"][0]):
                out[tag][pos] = "render older than the model - run gs7_render.py first"
                continue
            im = Image.open(p).convert("RGB")
            px = pup if pup is not None else R.pupils_px(R.CLOSE["front"], im.width)
            if pup is not None and im.width != 1000:
                px = [(x * im.width / 1000.0, y * im.width / 1000.0) for x, y in px]
            out[tag][pos] = K.measure(im, px)[0]
    return out


SKULLS = {}
PUPILS_W = {}                                         # each model's pupils' middles (world), by side


def measure(tag, path, rig):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    ao = bpy.data.objects[rig]
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]
    sc.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    pup = bpy.data.objects["Pupils_HD"]
    SKULLS[tag] = skull_rest(bpy.data.objects["Skull_HD"])
    Pw = posed_world(pup)
    PUPILS_W[tag] = {"left": Pw[Pw[:, 0] > 0.0].mean(0), "right": Pw[Pw[:, 0] < 0.0].mean(0)}
    return dict(openings={"left": opening(tag, sc, dg, 1), "right": opening(tag, sc, dg, -1)},
                brow=brow(*SKULLS[tag]),
                symmetry=symmetry(*SKULLS[tag]),
                pupils=pupils(sc, dg, posed_world(pup), pup.name))


def main():
    res = {"concept_front": concept_front()}
    for tag, (path, rig) in FILES.items():
        res[tag] = measure(tag, path, rig)
    res["skull_V7_vs_V6"] = skull_change(SKULLS["V6"], SKULLS["V7"])
    res["skull_V7_vs_V6_by_region"] = SKULL_REGIONS
    res["skull_raw_V7_vs_V6"] = raw_change()
    seen = {}
    for tag, (model, _) in FILES.items():
        seen[tag] = {}
        for view, width in SEEN_WIDTH.items():
            img = SEEN[tag].format(view=view)
            if not os.path.exists(img):
                seen[tag][view] = "no render"
            elif tag == "V7" and os.path.getmtime(img) < os.path.getmtime(model):
                seen[tag][view] = "render older than the model - run gs7_render.py first"
            else:
                seen[tag][view] = openings_seen(img, width, view, PUPILS_W[tag])
    res["openings_seen"] = seen
    res["about"] = dict(concept_front=("the front close-ups (renders/closeups, 1000 px), jaw fully open and neutral: the dark round "
                                       "each pupil (luminance < 0.025; the concept's < 0.045), on the concept-front's frame by the "
                                       "head's width, middle and crown (gs7_concept); extent and area in head widths, and against "
                                       "the concept's opening: intersection over union, distance between the middles, ratio of areas"),
                        openings=("front camera %.0f m away, %.0f deg up; a ray is in the opening when it meets the eyeball, "
                                  "the pupil or anything more than %.0f mm behind the face round the socket's line"
                                  % (DIST, FRONT_ELEV, OPEN_DEPTH * 1000)),
                        openings_seen=("in the rendered eye views (renders/eyes, 1000 px, the same cameras and lighting for "
                                       "V6 and V7), the connected black region holding each pupil: luminance (3 x 3 mean) under "
                                       "3/255 and under 8/255; area at the face, width, height, solidity"),
                        brow=("the front of the bone over the sockets in 1.5 cm cells (97th percentile of the vertices' "
                              "distance in front of the face's line), from 2.5 cm over the eyes' middles up; the largest "
                              "over the sockets (|x| 3-13 cm, up to z 0.065) and the most it is lower over the bridge "
                              "(x 0) than over the sockets' middles (x +-8 cm), z 0.045-0.075"),
                        symmetry=("each skull vertex (at rest) in the eye region - |x| < %.0f cm, z %.0f to %.0f cm, less than "
                                  "%.1f cm behind the face - mirrored across the middle, and its distance to the skull's "
                                  "surface; 'sockets': |x| %.1f cm and more, 'middle': the strip between.  V7 is not "
                                  "mirrored: its openings are the concept's, each its own"
                                  % (SYM_BOX["x"] * 100, SYM_BOX["z"][0] * 100, SYM_BOX["z"][1] * 100, SYM_BOX["w"] * 100,
                                     SYM_BOX["middle"] * 100)),
                        skull="distance from each V7 skull vertex to V6's skull, both at rest, by distance from the nearer opening's middle",
                        skull_by_region=("the same, in the parts of the skull away from the eyes (REGIONS: the head's frame - "
                                         "z up from the eye line, w behind the face's front)"),
                        skull_raw="the raw (undecimated) skull meshes: share of V7's vertices at exactly a V6 vertex, by depth behind the face",
                        pupils=("visible area of each pupil, camera %.0f m from %s, %.0f deg up; azimuth 0 = front, + = from "
                                "the creature's left (the renders' three-quarter view is +35)" % (DIST, TARGET, TURN_ELEV)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    for tag in res["concept_front"]:
        for pos, m in res["concept_front"][tag].items():
            if isinstance(m, dict):
                for side in ("right", "left"):
                    print("[gs7_eyes] %s %s, creature's %s opening against the concept-front: %s"
                          % (tag, pos, side, m[side]["against_concept"]), flush=True)
            else:
                print("[gs7_eyes] %s %s: %s" % (tag, pos, m), flush=True)
    for tag in FILES:
        for side in ("left", "right"):
            print("[gs7_eyes] %s %s opening: %s" % (tag, side, res[tag]["openings"][side]), flush=True)
        b = res[tag]["brow"]
        print("[gs7_eyes] %s brow: stands out over the sockets %.1f mm, dip over the bridge %.1f mm"
              % (tag, b["stands_out_over_sockets_mm"], b["dip_over_bridge_mm"]), flush=True)
        print("[gs7_eyes] %s symmetry of the eye region: %s" % (tag, res[tag]["symmetry"]), flush=True)
        for view in SEEN_WIDTH:
            print("[gs7_eyes] %s black opening seen, %s view: %s" % (tag, view, seen[tag][view]), flush=True)
    print("[gs7_eyes] pupil seen, disc diameter in mm (left / right)", flush=True)
    for k, az in enumerate(AZIMUTHS):
        line = "  az %4d:" % az
        for tag in FILES:
            p = res[tag]["pupils"]
            line += "   %s %5.2f / %5.2f" % (tag, p["left"]["by_azimuth"][k]["disc_diameter_mm"], p["right"]["by_azimuth"][k]["disc_diameter_mm"])
        print(line, flush=True)
    for row in res["skull_V7_vs_V6"]:
        print("[gs7_eyes] skull, V7 to V6:", row, flush=True)
    for row in res["skull_V7_vs_V6_by_region"]:
        print("[gs7_eyes] skull, V7 to V6, %s" % row, flush=True)
    if res["skull_raw_V7_vs_V6"]:
        for row in res["skull_raw_V7_vs_V6"]["by_depth"]:
            print("[gs7_eyes] raw skull mesh, V7 to V6:", row, flush=True)
    print("[gs7_eyes] wrote", OUT, flush=True)


if __name__ == "__main__":
    main()
