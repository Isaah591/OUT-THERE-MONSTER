"""Green Stalker - the creature's pieces (base geometry shared by the high-detail and the game model).

Every piece is a closed, low-poly solid that follows one bone of the rig.  The high-detail model
(gs_highdetail.py) is these pieces bevelled, densified and weathered; the game model (gs_game.py)
is these pieces lightly bevelled.  Dimensions: docs/MODEL_PLAN.md (metres; the creature faces -Y,
its left is +X, Z up; the soles stand on z = 0).

Where a piece meets its parent it ends in a knuckle centred on the joint - a sphere for a ball
joint, a cylinder for a hinge - buried in the parent at rest, so a bent joint shows the knuckle and
never a gap.  Face materials are material slots named after gs_materials.KEYS.
"""
import math
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector

# ------------------------------------------------------------------------------- dimensions

TORSO_TOP = 1.70
CHEST = dict(hx=0.37, hy=0.20, z0=1.00, z1=TORSO_TOP)
PELVIS = dict(hx=0.355, hy=0.19, z0=0.84, z1=1.02)
WAIST = (0.0, 0.0, 1.02)

HEAD = dict(R=0.29, H=0.56, z0=TORSO_TOP, cy=-0.02, n=24, t=0.20)   # apothem, height, base, centre y, staves, mouth depth
HEAD["z1"] = HEAD["z0"] + HEAD["H"]
JAW_SPLIT = HEAD["z1"] - 0.51 * HEAD["H"]           # the level line round the sides and back
JAW_HINGE = (0.0, HEAD["cy"] + 0.22, JAW_SPLIT - 0.015)
NECK = (0.0, HEAD["cy"], 1.66)
HEAD_PIVOT = (0.0, HEAD["cy"], 1.72)
MOUTH_SPAN = 60.0                                     # degrees either side of the face centre
EYE_ANGLE = 32.0

ARM_X = 0.525
SHOULDER_TOP = TORSO_TOP
PAULDRON = dict(hx=0.15, hy=0.18, z0=1.56, z1=SHOULDER_TOP)
SHOULDER = dict(clav=0.30, z=1.62, pivot_z=1.59, r=0.105)
UPPER_ARM = dict(hx=0.145, hy=0.17, z0=1.555, z1=1.225)
ELBOW_Z = 1.22
FOREARM = dict(hx=0.135, hy=0.155, z0=1.215, z1=0.92)
WRIST_Z = 0.94
PALM = dict(hx=0.05, hy=0.12, z0=0.915, z1=0.79)
FINGER = dict(hx=0.035, hy=0.03, base_z=0.80, len1=0.08, len2=0.07, ys=(-0.075, 0.0, 0.075))

LEG_X = 0.19
HIP_Z = 0.90
THIGH = dict(hx=0.17, hy=0.19, z0=0.835, z1=0.505, r=0.15)
KNEE_Z = 0.50
SHIN = dict(hx=0.155, hy=0.17, z0=0.495, z1=0.135)
ANKLE_Z = 0.16
FOOT = dict(hx=0.17, y0=-0.30, y1=0.14, z0=0.0, z1=0.13)
TOES = dict(y0=-0.43, y1=-0.305, z0=0.0, z1=0.10, joint_y=-0.30, joint_z=0.055)


def theta_dir(theta_deg):
    """Unit direction round the head: 0 = straight ahead (-Y), positive toward the creature's left (+X)."""
    a = math.radians(theta_deg)
    return np.array([math.sin(a), -math.cos(a), 0.0])


def head_point(theta_deg, r, z):
    d = theta_dir(theta_deg)
    return np.array([d[0] * r, HEAD["cy"] + d[1] * r, z])


# ------------------------------------------------------------------------------- the grin

def mouth_columns():
    """The grin is cut through the staves in half-stave columns; each column has its own top and
    bottom edge, so the outline steps like a staircase.  Returns [(theta0, theta1, z_top, z_bot)]."""
    H, z1 = HEAD["H"], HEAD["z1"]
    n = int(round(2 * MOUTH_SPAN / 7.5))
    tops = {0: 0.62, 1: 0.565, 2: 0.552, 3: 0.545, 4: 0.536, 5: 0.527, 6: 0.518, 7: 0.511}
    jitter_t = [0.004, -0.003, 0.002, 0.0, -0.004, 0.003, -0.002, 0.001, 0.0, 0.003, -0.002, 0.004, -0.003, 0.002, 0.0, -0.001]
    jitter_b = [-0.006, 0.004, -0.002, 0.005, 0.0, -0.004, 0.006, -0.003, 0.004, -0.005, 0.002, 0.0, 0.005, -0.004, 0.003, -0.002]
    cols = []
    for k in range(n):
        t0 = -MOUTH_SPAN + 7.5 * k
        t1 = t0 + 7.5
        u = abs((t0 + t1) / 2) / MOUTH_SPAN
        ring = min(int(abs((t0 + t1) / 2) // 7.5), 7)
        top = tops[ring] + jitter_t[k]
        bot = 0.53 + 0.31 * max(1 - u * u, 0.0) ** 0.9 + jitter_b[k]
        cols.append((t0, t1, z1 - top * H, z1 - bot * H))
    return cols


# ------------------------------------------------------------------------------- mesh builders

class Shape:
    """Closed shells in one mesh: vertices, faces (quads / n-gons) and a material key per face."""

    def __init__(self):
        self.V, self.F, self.M = [], [], []

    def add(self, V, F, mat):
        o = len(self.V)
        self.V += [tuple(map(float, v)) for v in V]
        self.F += [[i + o for i in f] for f in F]
        self.M += [mat] * len(F)
        return self

    def extend(self, other):
        o = len(self.V)
        self.V += other.V
        self.F += [[i + o for i in f] for f in other.F]
        self.M += other.M
        return self


def box_vf(c, h, R=None):
    """Box: centre c, half sizes h, optional 3x3 rotation."""
    s = np.array([[-1, -1, -1], [1, -1, -1], [1, 1, -1], [-1, 1, -1], [-1, -1, 1], [1, -1, 1], [1, 1, 1], [-1, 1, 1]], float)
    V = s * np.asarray(h, float)
    if R is not None:
        V = V @ np.asarray(R, float).T
    V = V + np.asarray(c, float)
    F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
    return V, F


def box_z(x0, x1, y0, y1, z0, z1):
    lo, hi = np.array([min(x0, x1), min(y0, y1), min(z0, z1)]), np.array([max(x0, x1), max(y0, y1), max(z0, z1)])
    return box_vf((lo + hi) / 2, (hi - lo) / 2)


def cylinder_vf(c, axis, r, half_len, segs=16):
    """Closed cylinder along `axis` ('x', 'y', 'z' or a vector)."""
    ax = {"x": np.array([1.0, 0, 0]), "y": np.array([0, 1.0, 0]), "z": np.array([0, 0, 1.0])}.get(axis) if isinstance(axis, str) else np.asarray(axis, float)
    ax = ax / np.linalg.norm(ax)
    u = np.cross(ax, [0, 0, 1.0]) if abs(ax[2]) < 0.9 else np.cross(ax, [1.0, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(ax, u)
    a = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    ring = np.outer(np.cos(a), u) * r + np.outer(np.sin(a), v) * r
    c = np.asarray(c, float)
    V = np.vstack([c - ax * half_len + ring, c + ax * half_len + ring])
    F = [[i, (i + 1) % segs, segs + (i + 1) % segs, segs + i] for i in range(segs)]
    F.append(list(range(segs))[::-1])
    F.append([segs + i for i in range(segs)])
    return V, F


def ellipsoid_vf(c, radii, segs=16, rings=10, lower_half=False, upper_half=False):
    """UV ellipsoid (closed); optionally only the lower or upper half (closed by a flat cap)."""
    c = np.asarray(c, float)
    rx, ry, rz = radii
    p0, p1 = 0.0, np.pi
    if lower_half:
        p0 = np.pi / 2
    if upper_half:
        p1 = np.pi / 2
    V, F = [], []
    phis = np.linspace(p0, p1, rings + 1)
    a = np.linspace(0, 2 * np.pi, segs, endpoint=False)
    rows = []
    for ph in phis:
        if abs(np.sin(ph)) < 1e-9:
            rows.append([len(V)])
            V.append(c + np.array([0, 0, rz * np.cos(ph)]))
            continue
        row = []
        for t in a:
            row.append(len(V))
            V.append(c + np.array([rx * np.sin(ph) * np.cos(t), ry * np.sin(ph) * np.sin(t), rz * np.cos(ph)]))
        rows.append(row)
    for r0, r1 in zip(rows[:-1], rows[1:]):
        if len(r0) == 1:
            F += [[r0[0], r1[(i + 1) % segs], r1[i]] for i in range(segs)]
        elif len(r1) == 1:
            F += [[r0[i], r0[(i + 1) % segs], r1[0]] for i in range(segs)]
        else:
            F += [[r0[i], r0[(i + 1) % segs], r1[(i + 1) % segs], r1[i]] for i in range(segs)]
    # normals: faces were built for a top-to-bottom sweep; make every side face point outward
    V = np.array(V)
    out = []
    for f in F:
        P = V[f]
        n = np.cross(P[1] - P[0], P[2] - P[0]) if len(f) == 3 else np.cross(P[2] - P[0], P[3] - P[1])
        out.append(f if n @ (P.mean(0) - c) >= 0 else f[::-1])
    # the flat caps of a half ellipsoid pass through its centre, so orient them by their side:
    # the lower half's cap faces up, the upper half's faces down
    def cap(ring, up):
        P = V[ring]
        n = np.cross(P[1] - P[0], P[2] - P[0])
        return ring if (n[2] > 0) == up else ring[::-1]
    if len(rows[0]) > 1:
        out.append(cap(rows[0], up=bool(lower_half)))
    if len(rows[-1]) > 1:
        out.append(cap(rows[-1], up=not upper_half))
    return V, out


def prism_vf(poly, z0, z1):
    """Vertical prism over a convex XY polygon (counter-clockwise)."""
    P = np.asarray(poly, float)
    n = len(P)
    V = np.vstack([np.column_stack([P, np.full(n, z0)]), np.column_stack([P, np.full(n, z1)])])
    F = [list(range(n))[::-1], [n + i for i in range(n)]]
    F += [[i, (i + 1) % n, n + (i + 1) % n, n + i] for i in range(n)]
    return V, F


def sector_prism(theta0, theta1, r0, r1, z0, z1, steps=1):
    """A piece of a ring sector (round the head axis) between two angles and radii."""
    ts = np.linspace(theta0, theta1, steps + 1)
    inner = [head_point(t, r0, 0)[:2] for t in ts]
    outer = [head_point(t, r1, 0)[:2] for t in ts]
    poly = inner + outer[::-1]
    # orient counter-clockwise
    P = np.array(poly)
    area = 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1])
    if area < 0:
        poly = poly[::-1]
    return prism_vf(poly, z0, z1)


def rot(axis, deg):
    return np.array(Matrix.Rotation(math.radians(deg), 3, axis))


# ------------------------------------------------------------------------------- Blender objects

def to_object(name, shape, mats, coll):
    """Shape -> mesh object; material slots in the order of `mats` (material keys)."""
    me = bpy.data.meshes.new(name)
    me.from_pydata([tuple(v) for v in shape.V], [], [tuple(f) for f in shape.F])
    me.update(calc_edges=True)
    keys = list(dict.fromkeys(shape.M))
    for k in keys:
        me.materials.append(mats[k])
    idx = {k: i for i, k in enumerate(keys)}
    me.polygons.foreach_set("material_index", np.array([idx[m] for m in shape.M], np.int32))
    me.validate(verbose=False)
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    return ob


def boolean(target, cutter, op):
    """Exact boolean of two objects; the cutter's material comes with its faces.  Replaces the
    target's mesh; the cutter object is removed."""
    mod = target.modifiers.new("bool", "BOOLEAN")
    mod.operation = op
    mod.object = cutter
    mod.solver = "EXACT"
    mod.use_self = True
    mod.material_mode = "TRANSFER"
    cutter.hide_render = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(target.evaluated_get(dg))
    target.modifiers.remove(mod)
    old = target.data
    target.data = me
    bpy.data.meshes.remove(old)
    return target


def append(target, other):
    """Add another object's geometry (and materials) to target, as separate shells."""
    bm = bmesh.new()
    bm.from_mesh(target.data)
    mats = list(target.data.materials)
    tmp = other.data.copy()
    remap = []
    for m in tmp.materials:
        if m not in mats:
            mats.append(m)
        remap.append(mats.index(m))
    for p in tmp.polygons:
        p.material_index = remap[p.material_index]
    bm.from_mesh(tmp)
    bm.to_mesh(target.data)
    bm.free()
    bpy.data.meshes.remove(tmp)
    target.data.materials.clear()
    for m in mats:
        target.data.materials.append(m)
    remove(other)


def copy_object(ob, name, coll):
    o = ob.copy()
    o.data = ob.data.copy()
    o.name = name
    coll.objects.link(o)
    return o


def remove(ob):
    me = ob.data
    bpy.data.objects.remove(ob)
    if me.users == 0:
        bpy.data.meshes.remove(me)


# ------------------------------------------------------------------------------- the head

def head_drum():
    """24-stave drum, a stave facing straight ahead; plus the raised rim round the top."""
    R, H, n = HEAD["R"], HEAD["H"], HEAD["n"]
    Rc = R / math.cos(math.pi / n)
    poly = [head_point(7.5 + 15.0 * k, Rc, 0)[:2] for k in range(n)]
    s = Shape().add(*prism_vf(poly[::-1] if _cw(poly) else poly, HEAD["z0"], HEAD["z1"]), "metal")
    return s


def _cw(poly):
    P = np.array(poly)
    return 0.5 * np.sum(P[:, 0] * np.roll(P[:, 1], -1) - np.roll(P[:, 0], -1) * P[:, 1]) < 0


def head_extras():
    """Proud face stave, brow plates, the rim round the top (unioned onto the skull)."""
    R, z1 = HEAD["R"], HEAD["z1"]
    s = Shape()
    cols = mouth_columns()
    centre_top = min(c[2] for c in cols if abs((c[0] + c[1]) / 2) < 7.5)
    # the face stave stands 12 mm proud, from just under the rim down into the stepped upper lip
    hw = R * math.tan(math.radians(7.5)) * 0.92
    c = head_point(0.0, R + 0.006, 0)
    V, F = box_z(-hw, hw, c[1] - 0.012, c[1] + 0.02, centre_top, z1 - 0.025)
    s.add(V, F, "metal")
    # brow plates: heavy slabs over the sockets, their inner ends lower (an angry stare)
    sz = socket_box()
    for side in (-1, 1):
        th = side * EYE_ANGLE
        d = theta_dir(th)
        t = np.array([math.cos(math.radians(th)), math.sin(math.radians(th)), 0.0])   # tangent (toward +theta)
        zc = sz["zc"] + sz["hz"] + 0.018
        ctr = head_point(th, R + 0.004, zc)
        tilt = 13.0 * side                                  # inner end (toward theta = 0) lower
        Rm = np.column_stack([t, -d, [0, 0, 1.0]])         # local x = tangent, y = inward, z = up
        Rt = Rm @ rot("Y", tilt).T @ np.eye(3)
        V, F = box_vf(ctr, (0.072, 0.024, 0.017), Rt)
        s.add(V, F, "metal")
    # rim: a raised lip round the top edge
    n = HEAD["n"]
    Ro, Ri = (R + 0.004) / math.cos(math.pi / n), (R - 0.034) / math.cos(math.pi / n)
    for k in range(n):
        a0, a1 = 7.5 + 15.0 * k, 22.5 + 15.0 * k
        P = [head_point(a0, Ri, 0)[:2], head_point(a1, Ri, 0)[:2], head_point(a1, Ro, 0)[:2], head_point(a0, Ro, 0)[:2]]
        P = P[::-1] if _cw(P) else P
        s.add(*prism_vf(P, z1 - 0.004, z1 + 0.012), "metal")
    return s


def socket_box():
    H, z1 = HEAD["H"], HEAD["z1"]
    return dict(zc=z1 - 0.36 * H, hz=0.10 * H, hw=0.040, depth=0.075)


def head_cutters():
    """Mouth cavity (stepped grin, 0.20 m deep), eye sockets, tear grooves."""
    R, t = HEAD["R"], HEAD["t"]
    mouth = Shape()
    for (t0, t1, ztop, zbot) in mouth_columns():
        mouth.add(*sector_prism(t0 - 0.25, t1 + 0.25, R - t, R + 0.06, zbot, ztop), "dark")
    sock = Shape()
    sz = socket_box()
    for side in (-1, 1):
        th = side * EYE_ANGLE
        d = theta_dir(th)
        tng = np.array([math.cos(math.radians(th)), math.sin(math.radians(th)), 0.0])
        Rm = np.column_stack([tng, -d, [0, 0, 1.0]])
        c = head_point(th, R - sz["depth"] / 2 + 0.03, sz["zc"])
        V, F = box_vf(c, (sz["hw"], sz["depth"] / 2 + 0.03, sz["hz"]), Rm)
        sock.add(V, F, "dark")
        # tear groove from the socket's inner bottom corner down to the grin
        inner = th - side * 4.0
        zt = sz["zc"] - sz["hz"] + 0.004
        zb = min(c_[2] for c_ in mouth_columns() if c_[0] <= inner <= c_[1]) - 0.002
        g = head_point(inner, R + 0.01, (zt + zb) / 2)
        V, F = box_vf(g, (0.006, 0.019, (zt - zb) / 2), Rm)
        sock.add(V, F, "groove")
    return mouth, sock


def jaw_region():
    """Everything of the head that belongs to the jaw: below the level split line, except the
    upper lip (the drum's skin between the grin's top edge and the split line)."""
    R, t = HEAD["R"], HEAD["t"]
    big = Shape().add(*box_z(-1, 1, -1, 1, HEAD["z0"] - 0.5, JAW_SPLIT), "dark")
    lip = Shape()
    for (t0, t1, ztop, zbot) in mouth_columns():
        if ztop < JAW_SPLIT - 1e-4:
            lip.add(*sector_prism(t0 - 0.3, t1 + 0.3, R - t - 0.001, R + 0.08, ztop - 0.0005, JAW_SPLIT + 0.01), "dark")
    return big, lip


def gums_and_teeth(rng):
    """Dark-red gum ledges along both stepped edges and 26 individual cuboid teeth.
    Returns (upper parts, lower parts): lists of (name, Shape)."""
    R = HEAD["R"]
    cols = mouth_columns()
    up, lo = Shape(), Shape()
    for (t0, t1, ztop, zbot) in cols:
        up.add(*sector_prism(t0 - 0.2, t1 + 0.2, R - 0.10, R - 0.008, ztop - 0.021, ztop + 0.006), "gum")
        lo.add(*sector_prism(t0 - 0.2, t1 + 0.2, R - 0.10, R - 0.008, zbot - 0.006, zbot + 0.025), "gum")

    def col_at(th):
        for c in cols:
            if c[0] - 1e-6 <= th <= c[1] + 1e-6:
                return c
        return cols[0] if th < 0 else cols[-1]

    def tooth(th, hang, w, h, dpt, tilt, lean, yaw, r_off):
        c = col_at(th)
        open_h = c[2] - c[3]
        h = min(h, 0.66 * open_h + 0.014)
        d = theta_dir(th)
        tng = np.array([math.cos(math.radians(th)), math.sin(math.radians(th)), 0.0])
        Rm = np.column_stack([tng, -d, [0, 0, 1.0]])
        Rm = Rm @ rot("Z", yaw) @ rot("X", lean) @ rot("Y", tilt)
        r = R - 0.034 + r_off
        if hang:
            ctr = head_point(th, r, c[2] - 0.016 - h / 2 + 0.010)
        else:
            ctr = head_point(th, r, c[3] + 0.019 + h / 2 - 0.010)
        return box_vf(ctr, (w / 2, dpt / 2, h / 2), Rm)

    uppers, lowers = [], []
    # the front row, as on the old model: 12 hanging from the top edge, 14 standing on the bottom one
    for i, th in enumerate(np.linspace(-55, 55, 12) + rng.uniform(-2.6, 2.6, 12)):
        w, h, dpt = rng.uniform(0.030, 0.052), rng.uniform(0.036, 0.066), rng.uniform(0.026, 0.040)
        V, F = tooth(th, True, w, h, dpt, rng.uniform(-17, 17), rng.uniform(-10, 10), rng.uniform(-12, 12), rng.uniform(-0.004, 0.004))
        uppers.append((f"ToothUpper{i:02d}", Shape().add(V, F, "tooth")))
    for i, th in enumerate(np.linspace(-56.5, 56.5, 14) + rng.uniform(-2.2, 2.2, 14)):
        w, h, dpt = rng.uniform(0.028, 0.050), rng.uniform(0.034, 0.064), rng.uniform(0.026, 0.040)
        V, F = tooth(th, False, w, h, dpt, rng.uniform(-18, 18), rng.uniform(-10, 10), rng.uniform(-14, 14), rng.uniform(-0.004, 0.004))
        lowers.append((f"ToothLower{i:02d}", Shape().add(V, F, "tooth")))
    # a sparse second row further in, smaller, so the mouth has depth
    for i, th in enumerate(np.linspace(-36, 36, 4) + rng.uniform(-4, 4, 4)):
        w, h, dpt = rng.uniform(0.022, 0.034), rng.uniform(0.028, 0.044), rng.uniform(0.022, 0.030)
        V, F = tooth(th, True, w, h, dpt, rng.uniform(-20, 20), rng.uniform(-12, 12), rng.uniform(-20, 20), -0.040)
        uppers.append((f"ToothUpperInner{i:02d}", Shape().add(V, F, "tooth")))
    for i, th in enumerate(np.linspace(-40, 40, 5) + rng.uniform(-4, 4, 5)):
        w, h, dpt = rng.uniform(0.022, 0.034), rng.uniform(0.028, 0.044), rng.uniform(0.022, 0.030)
        V, F = tooth(th, False, w, h, dpt, rng.uniform(-20, 20), rng.uniform(-12, 12), rng.uniform(-20, 20), -0.042)
        lowers.append((f"ToothLowerInner{i:02d}", Shape().add(V, F, "tooth")))
    return up, lo, uppers, lowers


def pupils():
    """One glowing point deep in each socket, each placed on its own (not mirrored)."""
    sz = socket_box()
    out = {}
    for name, th, dz, depth in (("RightPupil", -31.0, -0.009, 0.050), ("LeftPupil", 32.6, 0.001, 0.046)):
        c = head_point(th, HEAD["R"] - depth, sz["zc"] + dz)
        V, F = ellipsoid_vf(c, (0.016, 0.016, 0.016), segs=12, rings=8)
        out[name] = (Shape().add(V, F, "eye"), c)
    return out


# ------------------------------------------------------------------------------- torso

def chest_shapes():
    """The chest block, its waist knuckle (added after the cavity is cut, as a shell of its own) and
    the cavity cutter."""
    c = CHEST
    s = Shape().add(*box_z(-c["hx"], c["hx"], -c["hy"], c["hy"], c["z0"], c["z1"]), "metal")
    # the knuckle that turns in the pelvis block: the lower half of a flat ellipsoid under the waist
    V, F = ellipsoid_vf(WAIST, (0.31, 0.165, 0.135), segs=20, rings=6, lower_half=True)
    knuckle = Shape().add(V, F, "joint")
    # cavity cutter: an elongated octagon through the chest front, 0.16 m deep
    hw, za, zb, ch = 0.1925, 1.06, 1.60, 0.07
    oct_xz = [(-hw + ch, za), (hw - ch, za), (hw, za + ch), (hw, zb - ch), (hw - ch, zb), (-hw + ch, zb), (-hw, zb - ch), (-hw, za + ch)]
    y0, y1 = -c["hy"] - 0.05, -c["hy"] + 0.16
    n = len(oct_xz)
    V = [(x, y0, z) for (x, z) in oct_xz] + [(x, y1, z) for (x, z) in oct_xz]
    F = [list(range(n)), [n + i for i in range(n)][::-1]] + [[i, n + i, n + (i + 1) % n, (i + 1) % n] for i in range(n)]
    cav = Shape().add(np.array(V, float), F, "dark")
    return s, knuckle, cav


def ribs():
    """Six planks nailed across the chest cavity in three chevrons that stop short of the middle."""
    out = []
    L, th, dp, ang = 0.31, 0.075, 0.05, 21.0
    y_face = -CHEST["hy"]
    for p, zo in enumerate((1.565, 1.355, 1.145)):
        for side, nm in ((-1, "Right"), (1, "Left")):
            xo = side * 0.315
            dx, dz = -side * math.cos(math.radians(ang)), -math.sin(math.radians(ang))
            cx, cz = xo + dx * L / 2, zo + dz * L / 2
            Rm = np.column_stack([[dx, 0, dz], [0, 1.0, 0], [-dz * 1.0, 0, dx]]) if side > 0 else np.column_stack([[-dx, 0, -dz], [0, 1.0, 0], [dz, 0, -dx]])
            Rm = np.column_stack([Rm[:, 0], [0, 1.0, 0], np.cross(Rm[:, 0], [0, 1.0, 0])])
            V, F = box_vf((cx, y_face - dp / 2 + 0.004, cz), (L / 2, dp / 2, th / 2), Rm)
            s = Shape().add(V, F, "wood")
            # two nails near the outer end
            for k in (0.035, 0.095):
                px, pz = xo + dx * k, zo + dz * k
                Vn, Fn = cylinder_vf((px, y_face - dp - 0.001, pz), "y", 0.0085, 0.005, segs=8)
                s.add(Vn, Fn, "metal")
            out.append((f"Rib{nm}{p + 1}", s))
    return out


def pelvis_shape():
    p = PELVIS
    return Shape().add(*box_z(-p["hx"], p["hx"], -p["hy"], p["hy"], p["z0"], p["z1"]), "metal")


def neck_shape():
    V, F = cylinder_vf((NECK[0], NECK[1], 1.70), "z", 0.12, 0.10, segs=16)
    return Shape().add(V, F, "joint")


# ------------------------------------------------------------------------------- limbs

def arm_shapes(side):
    """side = +1 left (+X), -1 right.  Shoulder cap, upper arm, forearm, palm, fingers, thumb."""
    x = side * ARM_X
    out = {}
    p = PAULDRON
    out["Shoulder"] = Shape().add(*box_z(x - p["hx"], x + p["hx"], -p["hy"], p["hy"], p["z0"], p["z1"]), "metal")
    u = UPPER_ARM
    s = Shape().add(*box_z(x - u["hx"], x + u["hx"], -u["hy"], u["hy"], u["z1"], u["z0"]), "metal")
    s.add(*ellipsoid_vf((x, 0, SHOULDER["pivot_z"]), (SHOULDER["r"],) * 3, segs=16, rings=10), "joint")
    out["UpperArm"] = s
    f = FOREARM
    s = Shape().add(*box_z(x - f["hx"], x + f["hx"], -f["hy"], f["hy"], f["z1"], f["z0"]), "metal")
    s.add(*cylinder_vf((x, 0, ELBOW_Z), "x", 0.148, f["hx"] - 0.012, segs=18), "joint")
    out["LowerArm"] = s
    pm = PALM
    s = Shape().add(*box_z(x - pm["hx"], x + pm["hx"], -pm["hy"], pm["hy"], pm["z1"], pm["z0"]), "metal")
    s.add(*cylinder_vf((x, 0, WRIST_Z), "y", 0.048, pm["hy"] - 0.01, segs=14), "joint")
    out["Hand"] = s
    fg = FINGER
    for nm, y in zip(("Index", "Middle", "Ring"), fg["ys"] if side > 0 else fg["ys"]):
        z_base = fg["base_z"]
        s1 = Shape().add(*box_z(x - fg["hx"], x + fg["hx"], y - fg["hy"], y + fg["hy"], z_base - 0.015, z_base - 0.015 - fg["len1"]), "metal")
        s1.add(*cylinder_vf((x, y, z_base), "y", 0.033, fg["hy"] - 0.004, segs=12), "joint")
        out[f"{nm}1"] = s1
        z2 = z_base - fg["len1"] - 0.005
        s2 = Shape()
        # distal segment tapers to a blunt, chipped claw
        top = np.array([[x - fg["hx"] * 0.95, y - fg["hy"] * 0.95], [x + fg["hx"] * 0.95, y - fg["hy"] * 0.95],
                        [x + fg["hx"] * 0.95, y + fg["hy"] * 0.95], [x - fg["hx"] * 0.95, y + fg["hy"] * 0.95]])
        tip_c = np.array([x - side * 0.010, y])          # the claw bends a little toward the palm
        bot = tip_c + (top - top.mean(0)) * 0.45
        V = np.vstack([np.column_stack([top, np.full(4, z2 - 0.013)]), np.column_stack([bot, np.full(4, z2 - 0.013 - fg["len2"])])])
        F = [[0, 3, 2, 1], [4, 5, 6, 7], [0, 1, 5, 4], [1, 2, 6, 5], [2, 3, 7, 6], [3, 0, 4, 7]]
        s2.add(V, F, "metal")
        s2.add(*cylinder_vf((x, y, z2), "y", 0.030, fg["hy"] * 0.95 - 0.004, segs=12), "joint")
        out[f"{nm}2"] = s2
    # thumb: on the front edge of the palm, reaching down and forward
    tb = np.array([x, -pm["hy"] - 0.005, 0.865])
    dvec = np.array([0.0, -0.45, -0.89])
    dvec /= np.linalg.norm(dvec)
    Rm = np.column_stack([[1.0, 0, 0], np.cross(dvec, [1.0, 0, 0]), -dvec])
    Rm = np.column_stack([[1.0, 0, 0], np.cross([1.0, 0, 0], -dvec) * -1, -dvec])
    s1 = Shape().add(*box_vf(tb + dvec * 0.045, (0.032, 0.028, 0.034), Rm), "metal")
    s1.add(*cylinder_vf(tb, "x", 0.030, 0.026, segs=12), "joint")
    out["Thumb1"] = s1
    t2 = tb + dvec * 0.085
    s2 = Shape().add(*box_vf(t2 + dvec * 0.035, (0.028, 0.025, 0.030), Rm), "metal")
    s2.add(*cylinder_vf(t2, "x", 0.026, 0.022, segs=12), "joint")
    out["Thumb2"] = s2
    return out


def leg_shapes(side):
    x = side * LEG_X
    out = {}
    t = THIGH
    s = Shape().add(*box_z(x - t["hx"], x + t["hx"], -t["hy"], t["hy"], t["z1"], t["z0"]), "metal")
    s.add(*ellipsoid_vf((x, 0, HIP_Z), (t["r"],) * 3, segs=16, rings=10), "joint")
    out["UpperLeg"] = s
    sh = SHIN
    s = Shape().add(*box_z(x - sh["hx"], x + sh["hx"], -sh["hy"], sh["hy"], sh["z1"], sh["z0"]), "metal")
    s.add(*cylinder_vf((x, 0, KNEE_Z), "x", 0.162, sh["hx"] - 0.012, segs=18), "joint")
    out["LowerLeg"] = s
    fo = FOOT
    s = Shape().add(*box_z(x - fo["hx"], x + fo["hx"], fo["y0"], fo["y1"], fo["z0"], fo["z1"]), "metal")
    s.add(*ellipsoid_vf((x, 0, ANKLE_Z), (0.12, 0.12, 0.12), segs=16, rings=10), "joint")
    out["Foot"] = s
    to = TOES
    s = Shape()
    w = (2 * fo["hx"] - 2 * 0.008) / 3
    for k in range(3):
        x0 = x - fo["hx"] + k * (w + 0.008)
        rank = k if side > 0 else 2 - k                     # 0 = the inner toe (longest)
        y_front = to["y0"] + (0.0, 0.014, 0.030)[rank]
        s.add(*box_z(x0, x0 + w, y_front, to["y1"], to["z0"], to["z1"] - 0.008 * rank), "metal")
    s.add(*cylinder_vf((x, to["joint_y"], to["joint_z"]), "x", 0.05, fo["hx"] - 0.01, segs=12), "joint")
    out["Toes"] = s
    return out


# ------------------------------------------------------------------------------- assembly

def build(mats, coll, seed=7):
    """All pieces as Blender objects in `coll`.  Each object carries ob["bone"] and ob["group"]
    (Body / Head / Eyes).  Returns {piece name: object}."""
    rng = np.random.default_rng(seed)
    P = {}

    def put(name, shape, bone, group):
        ob = to_object(name, shape, mats, coll)
        ob["bone"], ob["group"] = bone, group
        P[name] = ob
        return ob

    # ---- head: drum -> grin, sockets, grooves cut -> split into skull and jaw
    drum = put("Skull", head_drum(), "Head", "Head")
    mouth, sock = head_cutters()
    boolean(drum, to_object("cut_mouth", mouth, mats, coll), "DIFFERENCE")
    extras = to_object("head_extras", head_extras(), mats, coll)
    boolean(drum, extras, "UNION")
    boolean(drum, to_object("cut_sockets", sock, mats, coll), "DIFFERENCE")
    big, lip = jaw_region()
    region = to_object("jaw_region", big, mats, coll)
    if lip.F:
        boolean(region, to_object("lip", lip, mats, coll), "DIFFERENCE")
    jaw = copy_object(drum, "Jaw", coll)
    region2 = copy_object(region, "jaw_region2", coll)
    boolean(jaw, region, "INTERSECT")
    boolean(drum, region2, "DIFFERENCE")
    jaw["bone"], jaw["group"] = "Jaw", "Head"
    P["Jaw"] = jaw
    for o in [o for o in coll.objects if o.name.startswith(("cut_", "head_extras", "jaw_region", "lip"))]:
        remove(o)
    up_gum, lo_gum, uppers, lowers = gums_and_teeth(rng)
    put("GumUpper", up_gum, "Head", "Head")
    put("GumLower", lo_gum, "Jaw", "Head")
    for nm, s in uppers:
        put(nm, s, "Head", "Head")
    for nm, s in lowers:
        put(nm, s, "Jaw", "Head")
    for nm, (s, c) in pupils().items():
        ob = put(nm, s, "RightEye" if nm.startswith("Right") else "LeftEye", "Eyes")
        ob["centre"] = [float(v) for v in c]
    # ---- torso
    chest, knuckle, cav = chest_shapes()
    ch = put("Chest", chest, "Chest", "Body")
    boolean(ch, to_object("cut_cavity", cav, mats, coll), "DIFFERENCE")
    append(ch, to_object("chest_knuckle", knuckle, mats, coll))
    for nm, s in ribs():
        put(nm, s, "Chest", "Body")
    pv = pelvis_shape()
    put("Pelvis", pv, "Pelvis", "Body")
    put("Neck", neck_shape(), "Neck", "Body")
    # ---- limbs
    for side, S in ((1, "Left"), (-1, "Right")):
        for nm, s in arm_shapes(side).items():
            put(f"{S}{nm}", s, f"{S}{nm}", "Body")
        for nm, s in leg_shapes(side).items():
            put(f"{S}{nm}", s, f"{S}{nm}", "Body")
    for o in [o for o in coll.objects if o.name.startswith("cut_")]:
        remove(o)
    return P


# ------------------------------------------------------------------------------- skeleton

def skeleton():
    """[(bone, parent, head, tail)] in metres.  Heads are the joint pivots of the pieces above."""
    B = []
    up = (0, 0, 1.0)

    def add(name, parent, head, tail):
        B.append((name, parent, tuple(map(float, head)), tuple(map(float, tail))))
    add("Root", None, (0, 0, 0), (0, 0, 0.30))
    # (the pelvis pivot sits 4 mm off the Root's axis: FBX readers that size a bone to reach its only
    # child would otherwise "connect" Pelvis to Root and ignore its translation)
    add("Pelvis", "Root", (0, 0.004, 0.93), WAIST)
    add("Chest", "Pelvis", WAIST, (0, 0, TORSO_TOP - 0.06))
    add("Neck", "Chest", NECK, HEAD_PIVOT)
    add("Head", "Neck", HEAD_PIVOT, (0, HEAD["cy"], HEAD["z1"]))
    add("Jaw", "Head", JAW_HINGE, (0, HEAD["cy"] - HEAD["R"], JAW_SPLIT - 0.13))
    sz = socket_box()
    for nm, th, dz, depth in (("RightEye", -31.0, -0.009, 0.050), ("LeftEye", 32.6, 0.001, 0.046)):
        c = head_point(th, HEAD["R"] - depth, sz["zc"] + dz)
        back = head_point(th, HEAD["R"] - depth - 0.06, sz["zc"] + dz)
        add(nm, "Head", back, c)
    for side, S in ((1, "Left"), (-1, "Right")):
        x = side * ARM_X
        add(f"{S}Shoulder", "Chest", (side * SHOULDER["clav"], 0, SHOULDER["z"]), (x, 0, SHOULDER["z"]))
        add(f"{S}UpperArm", f"{S}Shoulder", (x, 0, SHOULDER["pivot_z"]), (x, 0, ELBOW_Z))
        add(f"{S}LowerArm", f"{S}UpperArm", (x, 0, ELBOW_Z), (x, 0, WRIST_Z))
        add(f"{S}Hand", f"{S}LowerArm", (x, 0, WRIST_Z), (x, 0, FINGER["base_z"]))
        for nm, y in zip(("Index", "Middle", "Ring"), FINGER["ys"]):
            z1 = FINGER["base_z"]
            z2 = z1 - FINGER["len1"] - 0.005
            add(f"{S}{nm}1", f"{S}Hand", (x, y, z1), (x, y, z2))
            add(f"{S}{nm}2", f"{S}{nm}1", (x, y, z2), (x, y, z2 - FINGER["len2"] - 0.013))
        tb = np.array([x, -PALM["hy"] - 0.005, 0.865])
        dvec = np.array([0.0, -0.45, -0.89])
        dvec /= np.linalg.norm(dvec)
        add(f"{S}Thumb1", f"{S}Hand", tb, tb + dvec * 0.085)
        add(f"{S}Thumb2", f"{S}Thumb1", tb + dvec * 0.085, tb + dvec * 0.155)
        lx = side * LEG_X
        add(f"{S}UpperLeg", "Pelvis", (lx, 0, HIP_Z), (lx, 0, KNEE_Z))
        add(f"{S}LowerLeg", f"{S}UpperLeg", (lx, 0, KNEE_Z), (lx, 0, ANKLE_Z))
        add(f"{S}Foot", f"{S}LowerLeg", (lx, 0, ANKLE_Z), (lx, TOES["joint_y"], TOES["joint_z"]))
        add(f"{S}Toes", f"{S}Foot", (lx, TOES["joint_y"], TOES["joint_z"]), (lx, TOES["y0"], TOES["joint_z"]))
    return B
