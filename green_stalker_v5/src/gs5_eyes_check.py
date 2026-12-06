"""Green Stalker V5 - the eyes measured on the saved models, V5 beside V4 (jaw neutral).

    bvenv/bin/python green_stalker_v5/src/gs5_eyes_check.py

openings   what the front camera sees of each socket's opening: rays are cast from the front close-up
           camera (6 m away, 2 degrees up) through a 0.75 mm grid round each socket, and a ray counts as
           going into the socket when the first thing it meets lies more than 30 mm behind the face
           (gs5_head.face_y) or is the eyeball or the pupil.  For that region: its area, width and
           height; its solidity (area / area of its convex hull: 1 for a clean rounded hole, lower the
           more broken bone juts into it); and how much the distance from its centre to its edge
           varies round the outline (standard deviation / mean: a circle is 0).
pupils     how much of each red pupil the camera sees, turning round the head: azimuth -60 to 60
           degrees in 5 degree steps (0: straight in front; positive: from the creature's left, as the
           renders' three-quarter camera at 35), 3 degrees up, 6 m from the eyes as in the close-ups.
           Rays are cast through a fine grid round each pupil and one counts if the first thing it
           meets is the pupil: the visible area, in mm^2 and as the diameter of a disc of that area -
           what is left once the eyeball, the socket's walls, the brow and the bridge have hidden
           what they hide.
skull      where the skull changed: for every vertex of V5's skull, its distance to V4's skull's
           surface (both at rest), in bands by the distance from the nearer socket's opening.  Both
           skulls are decimated after meshing, and the decimation runs over the whole mesh, so even
           where the two are the same shape their triangles differ a little.  So, when the meshing
           work files are there (model/work/mesh_skull.npz, V4's and V5's - not kept in git), also
           the raw meshes before decimation, in bands by depth behind the face: the share of V5's
           vertices that are exactly V4's.

Writes analysis/eyes_check.json and analysis/skull_change_map.png (V5's skull from the front and
the side, each point coloured by how far it is from V4's skull: grey unchanged, then orange and red).
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import gs5_head as H                                 # (puts V3's src on the path)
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
FILES = {"V4": (os.path.join(REPO, "green_stalker_v4", "model", "green_stalker_v4_highdetail.blend"), "GreenStalkerV4_HeadRig"),
         "V5": (os.environ.get("GS5_OUT", os.path.join(ROOT, "model", "green_stalker_v5_highdetail.blend")), "GreenStalkerV5_HeadRig")}
OUT = os.environ.get("GS5_EYES", os.path.join(ROOT, "analysis", "eyes_check.json"))
TARGET = (0.0, -0.46, 2.11)                          # the close-up eye cameras' target
DIST = 6.0
FRONT_ELEV, TURN_ELEV = 2.0, 3.0                     # the front and the three-quarter cameras' elevations
AZIMUTHS = list(range(-60, 61, 5))
OPEN_STEP, OPEN_HALF, OPEN_DEPTH = 0.00075, 0.075, 0.030
PUPIL_STEP = 0.00015
BANDS = (0.0, 0.06, 0.09, 0.12, 0.15, 1.0)            # m from the nearer socket's opening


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


def in_tunnel(p, sx):
    """Is the head-frame point p more than OPEN_DEPTH behind the face, within 50 mm of the socket's axis
    (V5's - V4's sockets sit on the same axis, and both are well inside that)?  This keeps the deep
    places that are not the socket - the mouth behind the teeth, say - out of the measure."""
    w = p[1] - float(H.face_y(p[2], p[0]))
    if w <= OPEN_DEPTH or w > 0.16:
        return False
    xa = sx * (H.SOCK["x"] - H.SOCK["conv"] * w)
    za = H.SOCK["z"] - w * math.tan(math.radians(H.SOCK["tilt"]))
    return (p[0] - xa) ** 2 + (p[2] - za) ** 2 < 0.050 ** 2


def opening(sc, dg, sx):
    """The region of the front camera's view that goes deep into one socket."""
    xh, zh = sx * H.SOCK["x"], H.SOCK["z"]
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
                deep = in_tunnel(world_to_head(loc[None])[0], sx)
            mask[n - j, i + n] = deep                       # row 0 at the top
    lab, k = ndimage.label(mask)
    if k == 0:
        return None
    at = lab[n, n]                                          # the region round the socket's centre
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
    """V5's skull seen from the front and from its left side, each vertex coloured by d (its distance
    to V4's skull): grey under 0.5 mm, orange to 3 mm, red beyond."""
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
    dr.text((pad, size + lab + pad + 4), "V5's skull, each point coloured by its distance to V4's skull:  grey < 0.5 mm (unchanged),  orange 0.5-3 mm,  red > 3 mm",
            fill=(170, 170, 160), font=f)
    img.save(path)


def skull_change(v4, v5):
    """V5's skull vertices' distances to V4's skull, by distance from the nearer socket's opening."""
    tree = BVHTree.FromPolygons([tuple(v) for v in v4[0]], [tuple(int(i) for i in t) for t in v4[1]])
    d = np.array([(Vector(p) - tree.find_nearest(Vector(p))[0]).length for p in v5[0]])
    change_map(v5[0], d, os.path.join(os.path.dirname(OUT), "skull_change_map.png"))
    ph = world_to_head(v5[0])
    ce = [np.array([sx * H.SOCK["x"], float(H.face_y(H.SOCK["z"], sx * H.SOCK["x"])), H.SOCK["z"]]) for sx in (1, -1)]
    r = np.min([np.linalg.norm(ph - c, axis=1) for c in ce], axis=0)
    out = []
    for a, b in zip(BANDS[:-1], BANDS[1:]):
        m = (r >= a) & (r < b)
        if m.any():
            out.append(dict(from_socket_m=[a, b], vertices=int(m.sum()), mean_mm=round(float(d[m].mean()) * 1000, 2),
                            p99_mm=round(float(np.percentile(d[m], 99)) * 1000, 2), max_mm=round(float(d[m].max()) * 1000, 2),
                            share_over_1mm=round(float((d[m] > 0.001).mean()), 4)))
    return out


RAW = {"V4": os.path.join(REPO, "green_stalker_v4", "model", "work", "mesh_skull.npz"),
       "V5": os.path.join(ROOT, "model", "work", "mesh_skull.npz")}
DEPTHS = (-1.0, 0.03, 0.06, 0.115, 0.16, 0.25, 1.0)    # m behind the face


def raw_change():
    """V5's raw skull vertices: how many are exactly V4's (to 1 nm), by depth behind the face."""
    if not all(os.path.exists(p) for p in RAW.values()):
        return None
    V4 = np.load(RAW["V4"])["skull:V"]
    V5 = np.load(RAW["V5"])["skull:V"]
    d, _ = cKDTree(V4).query(V5)
    ph = world_to_head(V5)
    w = ph[:, 1] - H.face_y(ph[:, 2], ph[:, 0])
    out = []
    for a, b in zip(DEPTHS[:-1], DEPTHS[1:]):
        m = (w >= a) & (w < b)
        if m.any():
            out.append(dict(depth_behind_face_m=[a, b], vertices=int(m.sum()), exactly_v4=round(float((d[m] < 1e-9).mean()), 5),
                            max_mm=round(float(d[m].max()) * 1000, 3)))
    return dict(v4_vertices=len(V4), v5_vertices=len(V5), by_depth=out)


SKULLS = {}


def measure(path, rig):
    bpy.ops.wm.open_mainfile(filepath=path)
    sc = bpy.context.scene
    ao = bpy.data.objects[rig]
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]
    sc.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    pup = bpy.data.objects["Pupils_HD"]
    SKULLS[path] = skull_rest(bpy.data.objects["Skull_HD"])
    return dict(openings={"left": opening(sc, dg, 1), "right": opening(sc, dg, -1)},
                pupils=pupils(sc, dg, posed_world(pup), pup.name))


def main():
    res = {tag: measure(path, rig) for tag, (path, rig) in FILES.items()}
    res["skull_V5_vs_V4"] = skull_change(SKULLS[FILES["V4"][0]], SKULLS[FILES["V5"][0]])
    res["skull_raw_V5_vs_V4"] = raw_change()
    res["about"] = dict(openings=("front camera %.0f m away, %.0f deg up; a ray is in the opening when it meets the eyeball, "
                                  "the pupil or anything more than %.0f mm behind the face" % (DIST, FRONT_ELEV, OPEN_DEPTH * 1000)),
                        skull="distance from each V5 skull vertex to V4's skull, both at rest, by distance from the nearer socket's opening",
                        skull_raw="the raw (undecimated) skull meshes: share of V5's vertices at exactly a V4 vertex, by depth behind the face",
                        pupils=("visible area of each pupil, camera %.0f m from %s, %.0f deg up; azimuth 0 = front, + = from "
                                "the creature's left (the renders' three-quarter view is +35)" % (DIST, TARGET, TURN_ELEV)))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    json.dump(res, open(OUT, "w"), indent=1)
    for tag in FILES:
        for side in ("left", "right"):
            print("[gs5_eyes] %s %s opening: %s" % (tag, side, res[tag]["openings"][side]), flush=True)
    print("[gs5_eyes] pupil seen, disc diameter in mm (left / right)", flush=True)
    for k, az in enumerate(AZIMUTHS):
        line = "  az %4d:" % az
        for tag in FILES:
            p = res[tag]["pupils"]
            line += "   %s %5.2f / %5.2f" % (tag, p["left"]["by_azimuth"][k]["disc_diameter_mm"], p["right"]["by_azimuth"][k]["disc_diameter_mm"])
        print(line, flush=True)
    for row in res["skull_V5_vs_V4"]:
        print("[gs5_eyes] skull, V5 to V4:", row, flush=True)
    if res["skull_raw_V5_vs_V4"]:
        for row in res["skull_raw_V5_vs_V4"]["by_depth"]:
            print("[gs5_eyes] raw skull mesh, V5 to V4:", row, flush=True)
    print("[gs5_eyes] wrote", OUT, flush=True)


if __name__ == "__main__":
    main()
