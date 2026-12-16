"""Green Stalker V13 - the inside of the eye sockets: the one change from V10.

V10's skull (Skull_HD in green_stalker_v10/model/green_stalker_v10_highdetail.blend, made by V10's gs10_head,
which this module uses unchanged) is taken as it is, and only the inside of its two eye cavities changes.

The concept's sockets are hollows in a skull: its eroded bone runs on past the rim and sinks into the dark,
round a pitch-black core with the red eye in it.  V10's were lined with flat black from the rim in
(GS7_socket, and 'shade' 1 on the bone of the cut), so they read as holes cut in a mask, with lights behind
them (green_stalker_v13/proposal/README.md: the review).

What is seen inside an opening.  V10's cavities widen behind their openings, so the walls just behind each
rim are out of sight, under it; what is seen through an opening - even a centimetre inside its outline - is
the far end of the cavity, 5 to 15 cm back, round and behind the eye.  So the darkness cannot follow the
depth (all of that is deep): it follows where a point is seen in its opening - how far inside the outline,
from the front (`ins`: V10's own frame for its openings, gs10_head.open_polar) - and how near it is to the
eye.  The bone is given its colour and a darkness; the light, falling off into the cavity, does the rest.

What changes, on the cavities' walls only (the cut walls, V10's lining and any bone seen through an opening;
the face round the openings keeps V10's shading):

* Bone: the walls show the skull's bare bone - GS7_skull_crust's own path for V10's exposed, cut bone, its
  'wall' attribute (in place of the crust, which is dark brown, darkest in hollows: in a cavity, in
  shadow, it renders black) - coming in a few millimetres below the rim (TONE['lip']), so the rim's edge
  keeps the crust and no pale lip runs round the openings; browner going in (its 'depth', TONE).
* Darkness ('shade': the material's own blend to black): DARK['rim'] at the outline, black DARK['s'][1]
  inside it (as seen from the front); black round each eye (within DARK['core'] of its pupil), so the
  pitch-black core is the eye's and the eyeball's outline never shows; and darker the deeper a wall lies
  (DARK['deep'], for the walls seen side-on from other angles).  Unevenly - noise (jitter), deeper in the
  erosion's pits, sooner on the floors (which catch the light from above, and would read as a lit lower
  lid) - so the dark follows the broken bone.  Where the bone is fully black, the faces keep V10's lining
  (GS7_socket: the same black).
* Erosion (`erosion`), on every wall that is not black: the bone broken into plates a few centimetres
  across, each sunk to its own depth and tilted, with worn ridges along their edges; the bone's sheets
  broken back unevenly; streaks running down; fine pitting.  Eaten into the bone only (bar the worn ridges,
  at most ERODE['raised']): the cavities get no smaller, so the openings, the eyeballs' clearance and the
  pupils' sight lines are V10's.  Held to a share of the bone's thickness behind each point
  (ERODE['thick']), so it never breaks through.  The walls are first split finer (SPLIT), so the erosion
  has the points to show.
* Nothing within RIM_KEEP of the worn surface moves or is split: the rims, the outlines, the plates over the
  openings and the face round them are V10's, vertex for vertex.  The erosion comes in gradually behind
  them (ERODE['ramp']).

Everything else in the skull - and every other object - is V10's (gs13_build checks it).
"""
import os, sys, math
HERE = os.path.dirname(os.path.abspath(__file__))
REPO = os.path.dirname(os.path.dirname(HERE))
V10SRC = os.path.join(REPO, "green_stalker_v10", "src")
if V10SRC not in sys.path:
    sys.path.insert(0, V10SRC)
import numpy as np
import gs10_head as H                       # V10's head, unchanged (it puts V3's modules on the path)
import gs3_sdf as S
import gs3_crust as C
import gs3_body as B

CRUST, DARK_SLOT, SOCKET = 0, 3, 6          # Skull_HD's slots: GS7_skull_crust, GS3_dark, GS7_socket
RIM_KEEP = 0.004            # m below the worn surface: nothing shallower moves or is split
SPLIT = 0.0016              # the eroded walls' edges at most this long (m)
# the erosion (m, into the bone): coming in from ramp[0] to ramp[1] below the worn surface; plates
# (cells per metre, depth, warp, tilt, worn ridge, its width) big and small; the sheets (thickness, step);
# streaks running down (depth); pitting (cells per metre, depth); at most `most`, at most `thick` of the
# bone behind; the worn ridges stand at most `raised` into the cavity
ERODE = dict(ramp=(0.004, 0.016),
             big=(34.0, 0.0034, 0.012, 0.035, 0.0009, 0.0028), small=(85.0, 0.0012, 0.006, 0.025, 0.0004, 0.0012),
             sheets=(0.0055, 0.0016), streaks=0.0012, pits=(150.0, 0.0004),
             most=0.0060, thick=0.40, raised=0.0006, dark=0.97, seed=1301)
# the darkness ('shade', 0..1): `rim` at the opening's outline, 1 by s[1] inside it (m, as seen from the
# front), from s[0]; 1 within core[0] of a pupil, fading out by core[1] (m); deep[2] at most for the walls
# from deep[0] to deep[1] behind the face (m, less w0) - give or take jitter (m, two scales); the erosion's
# pits count `pits` times their depth further in, the floors `floor` (m) further in
DARK = dict(rim=0.25, s=(0.003, 0.016), core=(0.022, 0.040), deep=(0.060, 0.140, 0.5), w0=0.010,
            jitter=(0.0050, 0.0015), pits=0.3, floor=0.012, seed=1341)
# the walls' bone colour: 'wall' TONE['wall'] (GS7_skull_crust: bare bone where it is high, light at 'depth'
# 0.005, dark brown by 0.028), coming in from lip[0] to lip[1] below the worn surface; 'depth' from depth[0]
# at the outline to depth[1] by over[1] inside it (as seen from the front), or within near[0] of a pupil
# (fading out by near[1]) - with the darkness's jitter - and the erosion's depth times `erosion` on top
TONE = dict(wall=1.0, lip=(0.002, 0.008), depth=(0.005, 0.024), over=(0.0, 0.014), near=(0.025, 0.050),
            erosion=1.0)
# the walls' material: GS7_skull_crust node for node, but its grime (its ambient occlusion, which takes the
# bone toward black wherever other bone is within 6 cm) reaches only `ao` (m) - inside a socket every wall
# has bone within 6 cm, so the skull's own material turns the whole cavity black whatever 'shade' says.
# The grime still darkens the walls' own pits and steps.  None: the walls keep GS7_skull_crust.
WALL = dict(name="GS13_socket_bone", ao=0.010)
WALL_SLOT = 8               # appended after V10's eight slots


def configure(**kw):
    """Override the parameters (dicts are updated, not replaced) - for previews."""
    g = globals()
    for k, v in kw.items():
        if isinstance(g.get(k), dict) and isinstance(v, dict):
            g[k].update(v)
        else:
            g[k] = v


# ----------------------------------------------------------------------------- frames

def world_to_head(Vw):
    """The inverse of gs3_body.head_to_world (as gs10_build's)."""
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    return ((np.asarray(Vw, float) - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])


def normals_to_head(Nw):
    """World normals in the head frame (the inverse transpose of head_to_world's linear part)."""
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    n = (np.asarray(Nw, float) @ R) * np.array([B.HEAD_SX, 1.0, 1.0])
    return n / np.maximum(np.linalg.norm(n, axis=1, keepdims=True), 1e-12)


def eye_box(P):
    """Where gs10_head.sockets looks for its cavities (head frame)."""
    w = P[:, 1] - H.face_y(P[:, 2], P[:, 0])
    return (np.abs(P[:, 0]) < 0.20) & (P[:, 2] > -0.13) & (P[:, 2] < 0.10) & (w > -0.06) & (w < 0.16)


# ----------------------------------------------------------------------------- V10's fields

def fields(P):
    """V10's measures at points P (head frame): the worn surface's field F and how far below it each
    point is (wl), the sockets' distance (sd), the distance to the outline across the cavity (across,
    negative inside it), the depth behind the face's front (w), and whether the point is on a socket's cut
    wall (wall_in) - all as gs10_head._skull_tags_raw computes them."""
    c = H.skull_field(P, parts=True)
    wl = np.clip(-c["F"], 0, None)
    sd, across, w = H.sockets(P, wl=wl)
    wall_in = (sd < 0.004) & (c["Fs"] > c["F"] + 0.0005)
    ins = np.full(len(P), -1.0)
    for sx in (-1, 1):                      # how far inside an opening's outline, seen from the front (m)
        rho, _, th = H.open_polar(P, sx)
        ins = np.maximum(ins, (1.0 - rho) * H.outline_r(sx, th))
    return dict(F=c["F"], wl=wl, sd=sd, across=across, w=w, wall_in=wall_in, ins=ins)


def cavity(f, socket_v):
    """The points whose darkness V13 sets: on a socket's cut walls, or within 4 mm of an opening's outline
    across the cavity (inside it, or on the face just outside its edge), or on V10's lining - near an eye,
    not out at the back of the skull."""
    near = (f["w"] > -0.015) & (f["w"] < H.SHADE["back"]) & (f["sd"] < 0.06)
    return near & (f["wall_in"] | (f["across"] < 0.004) | socket_v)


def recess(f):
    """How far in a point is (m): below the worn surface, or for the bone seen through an opening, behind
    the face's front less DARK['w0']."""
    return np.maximum(f["wl"], f["w"] - DARK["w0"])


def erodible(f, cav, g0):
    """The walls eroded: in a cavity, below RIM_KEEP, and not black (g0: their darkness, the erosion's own
    part left out) - erosion in the black would never be seen."""
    return cav & (f["wl"] > RIM_KEEP) & (g0 < ERODE["dark"])


# ----------------------------------------------------------------------------- the erosion

def _plates(P, scale, depth, warp, tilt, ridge, ridge_w, seed):
    """gs3_crust.plates with the worn ridge's width as a parameter (the walls' plates are smaller than the
    skull's): each plate sunk to its own depth and tilted its own way, a worn ridge along its edge."""
    f1 = 0.875 * scale                      # gs3_crust.plates: warp noise at 7 per metre for plates at 8
    W = np.stack([S.fbm(P, f1, 2, seed=seed + 31 + i) for i in range(3)], 1)
    W = W + 0.40 * np.stack([S.fbm(P, 3.0 * f1, 2, seed=seed + 34 + i) for i in range(3)], 1)
    F1, F2, cid, D = C.cells_fp(P + warp * W, scale, seed=seed)
    k = (cid * 1e6).astype(np.int64)
    dv = np.stack([S.hash01(k, seed + 11), S.hash01(k, seed + 12), S.hash01(k, seed + 13)], 1) - 0.5
    dv /= np.maximum(np.linalg.norm(dv, axis=1, keepdims=True), 1e-6)
    e = 0.5 * (F2 - F1)
    return depth * (0.12 + 0.88 * cid) + tilt * (D * dv).sum(1) - ridge * np.exp(-(e / ridge_w) ** 2), cid


def erosion(P, f):
    """How far each wall point is eaten into the bone (m; negative: a worn ridge standing out), before the
    thickness limit - 0 within RIM_KEEP of the worn surface, coming in to all of it by ERODE['ramp'][1]."""
    s = ERODE["seed"]
    wl = f["wl"]
    big, cid = _plates(P, *ERODE["big"], seed=s)
    small, _ = _plates(P, *ERODE["small"], seed=s + 10)
    # the bone's sheets, broken back unevenly where the cut goes through them: a step down every few
    # millimetres going in, the steps wandering, and shifted plate by plate so no step runs round the hole
    n = S.fbm(P, 30.0, 2, seed=s + 20) + 0.4 * S.fbm(P, 75.0, 2, seed=s + 21)
    lv = (wl + 0.010 * n + 0.006 * cid) / ERODE["sheets"][0]
    sheets = ERODE["sheets"][1] * S.sstep(0.55, 0.95, lv - np.floor(lv))
    # streaks running down (long in z), and fine pitting
    st = S.fbm(np.stack([P[:, 0] * 90.0, P[:, 1] * 90.0, P[:, 2] * 9.0], 1), 1.0, 2, seed=s + 30)
    streaks = ERODE["streaks"] * S.sstep(0.0, 0.6, st)
    pits = ERODE["pits"][1] * np.clip(S.fbm(P, ERODE["pits"][0], 2, seed=s + 40), -0.2, 1.0)
    E = big + small + sheets + streaks + pits
    E = np.clip(E, -ERODE["raised"], ERODE["most"])
    return E * S.sstep(ERODE["ramp"][0], ERODE["ramp"][1], wl)


def thickness(bvh, Vw, Nw, reach=0.05):
    """How much bone lies behind each wall point (m): from just inside it, along its inward normal, to the
    skull's next surface (reach if none)."""
    from mathutils import Vector
    out = np.full(len(Vw), reach)
    for i, (v, n) in enumerate(zip(Vw, Nw)):
        d = Vector((-n[0], -n[1], -n[2]))
        hit = bvh.ray_cast(Vector((v[0], v[1], v[2])) + d * 0.0004, d, reach)
        if hit[0] is not None:
            out[i] = hit[3] + 0.0004
    return out


# ----------------------------------------------------------------------------- the darkness

def darkness(P, f, E, nz, pupils):
    """How far the bone goes to black (0..1), and how far its colour has gone from light bone to dark
    brown (0..1): both by how far in a point lies (recess), unevenly, deeper in the erosion's pits and on
    the floors (nz: the normal's upward part, head frame) - and black round each eye (pupils: their
    centres, head frame)."""
    s = DARK["seed"]
    j = DARK["jitter"][0] * S.fbm(P, 40.0, 2, seed=s) + DARK["jitter"][1] * S.fbm(P, 110.0, 2, seed=s + 1)
    more = j + DARK["pits"] * np.clip(E, 0.0, None) + DARK["floor"] * S.sstep(0.15, 0.75, nz)
    u = f["ins"] + more                                   # how far in, as seen from the front
    d = np.min(np.stack([np.linalg.norm(P - p, axis=1) for p in pupils], 1), 1) - more
    t = np.maximum(S.sstep(DARK["s"][0], DARK["s"][1], u), S.sstep(DARK["core"][1], DARK["core"][0], d))
    t = np.maximum(t, DARK["deep"][2] * S.sstep(DARK["deep"][0], DARK["deep"][1], recess(f)))
    tone = np.maximum(S.sstep(TONE["over"][0], TONE["over"][1], u), S.sstep(TONE["near"][1], TONE["near"][0], d))
    return DARK["rim"] + (1.0 - DARK["rim"]) * t, tone


def pupil_centres():
    """V10's two pupils (Pupils_HD, split by side), head frame."""
    import bpy
    me = bpy.data.objects["Pupils_HD"].data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) @ np.asarray(bpy.data.objects["Pupils_HD"].matrix_world)[:3, :3].T \
        + np.asarray(bpy.data.objects["Pupils_HD"].matrix_world)[:3, 3]
    return world_to_head(np.array([co[co[:, 0] > 0].mean(0), co[co[:, 0] <= 0].mean(0)]))


def cut_depth(tone, E):
    """'depth' (GS7_skull_crust: the bare bone's colour, light to dark brown) on the walls: by tone (from
    darkness), and the erosion's depth on top."""
    d0, d1 = TONE["depth"]
    return d0 + (d1 - d0) * tone + TONE["erosion"] * np.clip(E, 0.0, None)


# ----------------------------------------------------------------------------- on the mesh

def wall_material(base):
    """GS13_socket_bone: a copy of base (GS7_skull_crust) with its ambient occlusion's reach WALL['ao']."""
    import bpy
    m = bpy.data.materials.get(WALL["name"])
    if m is None:
        m = base.copy()
        m.name = WALL["name"]
        ao = next(n for n in m.node_tree.nodes if n.type == "AMBIENT_OCCLUSION")
        ao.inputs["Distance"].default_value = WALL["ao"]
    return m


def apply(ob, log=print):
    """Change Skull_HD (ob) in place: split the eroded walls finer, erode them, and set 'shade', 'depth',
    'wall' and the faces' slots inside the cavities.  Returns a report (dict)."""
    import bpy, bmesh
    from mathutils.bvhtree import BVHTree
    me = ob.data
    rep = {}
    bm = bmesh.new()
    bm.from_mesh(me)
    bm.verts.ensure_lookup_table()
    lay = {k: bm.verts.layers.float[k] for k in ("shade", "depth", "wall")}
    n0 = len(bm.verts)
    rep["verts_v10"], rep["faces_v10"] = n0, len(bm.faces)
    V = np.array([v.co[:] for v in bm.verts])
    P = world_to_head(V)
    box = eye_box(P)
    socket_v = np.zeros(n0, bool)
    for fc in bm.faces:
        if fc.material_index == SOCKET:
            for v in fc.verts:
                socket_v[v.index] = True
    f = {k: np.zeros(n0) for k in ("F", "wl", "sd", "across", "w", "ins")}
    f["wall_in"] = np.zeros(n0, bool)
    fb = fields(P[box])
    for k, v in fb.items():
        f[k][box] = v
    f["sd"][~box] = 1.0
    cav = box & cavity(f, socket_v)
    pupils = pupil_centres()
    i0 = np.nonzero(cav)[0]
    g0 = np.ones(n0)
    g0[i0] = darkness(P[i0], {k: v[i0] for k, v in f.items()}, np.zeros(len(i0)), np.zeros(len(i0)), pupils)[0]
    ero = erodible(f, cav, g0)
    rep["cavity_verts_v10"], rep["eroded_verts_v10"] = int(cav.sum()), int(ero.sum())
    rep["_cav_v10"], rep["_ero_v10"] = cav.copy(), ero.copy()      # (for gs13_build's checks)
    log("cavity %d, eroded %d of %d vertices" % (cav.sum(), ero.sum(), n0))

    # split the eroded walls finer: an edge between two eroded points, longer than SPLIT, is halved (its
    # new point is eroded too); faces left with more than three sides are triangulated
    ero_l = list(ero)
    for it in range(5):
        bm.verts.index_update()
        edges = [e for e in bm.edges if ero_l[e.verts[0].index] and ero_l[e.verts[1].index] and e.calc_length() > SPLIT]
        if not edges:
            break
        res = bmesh.ops.subdivide_edges(bm, edges=edges, cuts=1, use_grid_fill=True)
        new = [g for g in res["geom_split"] if isinstance(g, bmesh.types.BMVert)]
        new += [g for g in res["geom_inner"] if isinstance(g, bmesh.types.BMVert)]
        bmesh.ops.triangulate(bm, faces=[fc for fc in bm.faces if len(fc.verts) > 3])
        bm.verts.index_update()
        bm.verts.ensure_lookup_table()
        ero_l = ero_l + [False] * (len(bm.verts) - len(ero_l))
        for v in new:
            ero_l[v.index] = True
        log("split pass %d: %d edges, %d vertices" % (it + 1, len(edges), len(bm.verts)))
    bm.verts.ensure_lookup_table()
    bm.faces.ensure_lookup_table()
    n1 = len(bm.verts)
    ero = np.array(ero_l, bool)
    cav = np.concatenate([cav, np.ones(n1 - n0, bool)])
    socket_v = np.concatenate([socket_v, np.zeros(n1 - n0, bool)])
    for fc in bm.faces:                                   # the new faces in V10's lining are lining too
        if fc.material_index == SOCKET:
            for v in fc.verts:
                socket_v[v.index] = True

    # V10's measures at every cavity point (the new ones included), the normals, the erosion
    bm.normal_update()
    V = np.array([v.co[:] for v in bm.verts])
    Nw = np.array([v.normal[:] for v in bm.verts])
    P = world_to_head(V)
    idx = np.nonzero(cav)[0]
    fc_ = fields(P[idx])
    E = np.zeros(n1)
    e_idx = np.nonzero(ero)[0]
    fe = {k: v[np.isin(idx, e_idx)] for k, v in fc_.items()}
    E_raw = erosion(P[e_idx], fe)
    bvh = BVHTree.FromBMesh(bm)
    th = thickness(bvh, V[e_idx], Nw[e_idx])
    E_e = np.minimum(E_raw, ERODE["thick"] * th)
    E[e_idx] = E_e
    rep["erosion_mm"] = dict(max=round(float(E_e.max()) * 1000, 2), mean_in=round(float(E_e[E_e > 0].mean()) * 1000, 2),
                             most_raised=round(float(-E_e.min()) * 1000, 2), held_by_thickness=int((E_raw > ERODE["thick"] * th).sum()))
    for i, e in zip(e_idx, E_e):                          # into the bone: against the outward normal
        if e != 0.0:
            v = bm.verts[int(i)]
            v.co -= v.normal * float(e)
    bm.normal_update()
    Nh = normals_to_head(np.array([bm.verts[int(i)].normal[:] for i in idx]))

    # the darkness, 'depth' and 'wall' at the cavity points
    Ec = E[idx]
    g, tone = darkness(P[idx], fc_, Ec, Nh[:, 2], pupils)
    old = np.array([bm.verts[int(i)][lay["shade"]] for i in idx])
    old = np.where(idx >= n0, 1.0, old)                   # the new points: all inside the cut, black in V10
    wall_pts = fc_["wall_in"] | socket_v[idx] | (idx >= n0)
    shade = np.where(wall_pts, np.minimum(old, g), old)      # the face round the openings keeps V10's
    dep_old = np.array([bm.verts[int(i)][lay["depth"]] for i in idx])
    depth = np.where(wall_pts, cut_depth(tone, Ec), dep_old)
    wall_old = np.array([bm.verts[int(i)][lay["wall"]] if i < n0 else 0.0 for i in idx])
    wallv = np.where(wall_pts, np.maximum(wall_old, TONE["wall"] * S.sstep(TONE["lip"][0], TONE["lip"][1], fc_["wl"])), wall_old)
    for j, i in enumerate(idx):
        v = bm.verts[int(i)]
        v[lay["shade"]] = float(shade[j])
        v[lay["depth"]] = float(depth[j])
        v[lay["wall"]] = float(wallv[j])
    shade_all = np.array([v[lay["shade"]] for v in bm.verts])

    # the faces inside the cavities: V10's lining (and GS3_dark there) becomes the bone wherever the bone
    # is not fully black, and stays (or becomes) the lining - the same black - where it is; V10's bone
    # stays bone
    wlim = H.V4_CUT_ZONE[0]
    w_all = np.full(n1, 1.0)
    w_all[idx] = fc_["w"]
    moved = {"lining_to_bone": 0, "dark_to_bone": 0, "dark_to_lining": 0}
    for fc in bm.faces:
        m = fc.material_index
        if m not in (DARK_SLOT, SOCKET):
            continue
        ii = [v.index for v in fc.verts]
        if not all(cav[i] for i in ii):
            continue
        if m == DARK_SLOT and not all(w_all[i] < wlim for i in ii):
            continue                                       # V4's marks deep behind the eyeballs stand
        black = min(shade_all[i] for i in ii) >= 0.995
        if m == SOCKET and not black:
            fc.material_index = CRUST
            moved["lining_to_bone"] += 1
        elif m == DARK_SLOT:
            fc.material_index = SOCKET if black else CRUST
            moved["dark_to_lining" if black else "dark_to_bone"] += 1
    # the walls (every point of the face on a cut wall, V10's lining or new) in GS13_socket_bone, where bone
    if WALL is not None:
        wall_all = np.zeros(n1, bool)
        wall_all[idx] = wall_pts
        n_w = 0
        for fc in bm.faces:
            if fc.material_index == CRUST and all(wall_all[v.index] for v in fc.verts):
                fc.material_index = WALL_SLOT
                n_w += 1
        moved["walls_in_" + WALL["name"]] = n_w
    rep["faces"] = moved
    bm.to_mesh(me)
    if WALL is not None:
        if len(me.materials) != WALL_SLOT:
            raise RuntimeError("Skull_HD's slots are not V10's eight")
        else:
            me.materials.append(wall_material(me.materials[CRUST]))
    me.update()
    bm.free()
    rep["verts_v13"], rep["faces_v13"] = len(me.vertices), len(me.polygons)
    log("faces %s; %d vertices, %d faces" % (moved, len(me.vertices), len(me.polygons)))
    return rep
