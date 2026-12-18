"""Green Stalker V15 - one facial exploration's model: V10's model with the head pieces that exploration
changes rebuilt from gs15_head (gs15_explorations).  No game export, and no final V15: these are for review.

    GS15_EXPLORATION=B bvenv/bin/python green_stalker_v15/src/gs15_build.py
        env: GS15_EXPLORATION (A, B, C or D; or V10 - V10's whole head rebuilt through this pipeline, which
             should give V10's pieces exactly), HD_HEAD_H (voxel size, m, default 0.0014, as V4 to V14),
             HD_KEEP (share of the triangles the clean-up decimation keeps on the skull, the lower jaw and the
             cheek walls, default 0.24, as V4 to V14), GS15_OUT, GS15_WORK, GS15_STATS (where the .blend, the
             meshing work files and the build report go), GS15_REUSE (pieces to load from an earlier build's
             work files)

It opens V10's saved model (green_stalker_v10/model/green_stalker_v10_highdetail.blend, which it does not
change) and replaces the head pieces the exploration changes with new ones made from gs15_head: the skull
always; for an exploration that changes the mouth, both rows of teeth, both gums, the lower jaw, the tongue
and the cheek walls; for one that moves the eyes, the eyeballs and the pupils (and the two eye bones, which
sit on the pupils, go with them).  Everything else is carried over from V10's file exactly as it is - the
body, the rest of the head, every other bone of the rig, the jaw actions and every material - and each
rebuilt piece is set up as V10's was: the same object, the same bone (the skull, the upper gum and teeth and
the eyes the Head's; the lower jaw, its gum and teeth and the tongue the Jaw's; the cheek walls both, by
their weights), the same material slots.  The game construction is V10's: the same pieces, bones, skinning
and jaw actions, materials that bake to colour, normal and roughness maps.  The rig and the collection are
renamed for the exploration (GreenStalkerV15<X>_HeadRig, GreenStalkerV15<X>_HighDetail).  The models go to
model/explorations/ (not kept in the repository: each is rebuilt by this script in a few minutes).

Checks, written to analysis/build_<X>.json (V14's, extended):
  * in each jaw position, posed through the rig's actions, every vertex of every head piece is where
    gs15_head's own jaw transform puts it;
  * every object carried over from V10 is identical to V10's (vertex positions, faces, material slots,
    vertex groups and weights, attributes, transform, parent, modifiers), and so are V10's materials;
  * every bone (the eye bones too, unless the eyes moved), and the four jaw actions, are V10's;
  * the eyes are where gs15_head has them, the eye bones on the pupils;
  * with GS15_EXPLORATION=V10, every rebuilt piece is identical to V10's (vertices, faces, material
    slots, vertex groups and weights, attributes).
"""
import os, sys, json, time, math, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
from mathutils import Vector
import gs15_head as H                       # (puts V3's src on the path)
import gs15_explorations as X
EXPL = H.EXPLORATION
XP = H.XP
sys.path.insert(0, os.path.join(os.path.dirname(os.path.dirname(HERE)), "green_stalker_v10", "src"))
import gs10_materials as M8                  # V10's materials (read only): the skull's slots as V10's
import gs3_body as B
import gs3_sdf as S
import gs3_scene as SC
import gs3_materials as M

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
NAME = "V10check" if EXPL == "V10" else EXPL
OUT = os.environ.get("GS15_OUT", os.path.join(ROOT, "model", "explorations", f"green_stalker_v15_{NAME}.blend"))
WORK = os.environ.get("GS15_WORK", os.path.join(ROOT, "model", "work", NAME))
STATS = os.environ.get("GS15_STATS", os.path.join(ROOT, "analysis", f"build_{NAME}.json"))
COLL_V10, COLL = "GreenStalkerV10_HighDetail", f"GreenStalkerV15{NAME}_HighDetail"
RIG_V10, RIG = "GreenStalkerV10_HeadRig", f"GreenStalkerV15{NAME}_HeadRig"
EYE_MATS = {"eyes": "GS5_eyeball", "pupils": "GS5_pupil"}    # V5's, carried over in V10's file
HH = float(os.environ.get("HD_HEAD_H", "0.0014"))
KEEP = float(os.environ.get("HD_KEEP", "0.24"))
REUSE = [k for k in os.environ.get("GS15_REUSE", "").split(",") if k]   # pieces to load from model/work
BODY = ("Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")
# gs15_head piece -> (object name, share of triangles kept, game mesh group), as V10's
PIECES = {"skull": ("Skull", KEEP, "Head"), "eyes": ("Eyeballs", 1.0, "Eyes"), "pupils": ("Pupils", 1.0, "Eyes"),
          "gum_upper": ("GumUpper", 0.5, "Head"), "teeth_upper": ("TeethUpper", 1.0, "Head"),
          "mandible": ("Mandible", KEEP, "Jaw"), "gum_lower": ("GumLower", 0.5, "Jaw"),
          "teeth_lower": ("TeethLower", 1.0, "Jaw"), "tongue": ("Tongue", 0.5, "Jaw"),
          "cheeks": ("CheekWalls", KEEP, "Jaw")}
# which pieces each changed parameter rebuilds
MOUTH = ("gum_upper", "teeth_upper", "mandible", "gum_lower", "teeth_lower", "tongue", "cheeks")
EYES = ("eyes", "pupils")
NEEDS = dict(rest_open=MOUTH, upa=("skull",) + MOUTH, loa=MOUTH, cheek_front=("cheeks",), teeth=MOUTH, upper_edge=("skull",),
             lower_edge=("mandible",), gum=("gum_upper", "gum_lower"), gum_material=("gum_upper", "gum_lower", "tongue"),
             chin=("mandible",), mand_round=("mandible",), maxilla_up=("skull",), mouth_shade=("skull",),
             eye_depth=EYES, eye_r=EYES, eye_at=EYES, eye_material=("eyes",), socket_axis=(), lean_A=("skull",),
             fissures=("skull",))
if EXPL == "V10":
    REBUILT = tuple(PIECES)                          # V10 through this pipeline: every head piece
else:
    _r = set()
    for k in X.changed(EXPL):
        _r.update(NEEDS[k])
    _axis = XP["socket_axis"] or dict(depth=XP["eye_depth"], at=XP["eye_at"])
    if _axis != dict(depth=X.V10["eye_depth"], at=X.V10["eye_at"]):
        _r.add("skull")                              # (the sockets run back to where their axes end)
    REBUILT = tuple(k for k in PIECES if k in _r)
CARRIED = [k for k in PIECES if k not in REBUILT]
EYES_MOVED = EXPL != "V10" and any(k in X.changed(EXPL) for k in ("eye_depth", "eye_r", "eye_at"))
_rest = [k for k in REBUILT if k != "skull"]
_big = [k for k in ("mandible", "cheeks") if k in _rest]            # (each in its own worker)
_small = [k for k in _rest if k not in _big]
TASKS = ([("skull", HH)] if "skull" in REBUILT else []) + [(k, HH) for k in _big] + ([(",".join(_small), HH)] if _small else [])
POSITION_FRAMES = {"Neutral": 1, "PartlyOpen": 30, "FullyOpen": 60}


def log(*a):
    print(f"[gs15_build {NAME}]", *a, flush=True)


# ----------------------------------------------------------------------------- frames

def hw(p):
    return B.head_to_world(np.asarray([p], float))[0]


def world_to_head(Vw):
    """The inverse of gs3_body.head_to_world."""
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    return ((np.asarray(Vw, float) - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])


# ----------------------------------------------------------------------------- meshing

def mesh_all(tasks=TASKS):
    """Mesh the rebuilt pieces in worker processes (both at once, the slowest first); returns
    {piece: (V world metres, F, attributes)}."""
    os.makedirs(WORK, exist_ok=True)
    job = os.path.join(HERE, "gs15_meshjob.py")
    running, out = [], {}
    for name, h in tasks:
        path = os.path.join(WORK, "mesh_%s.npz" % name.split(",")[0])
        if name.split(",")[0] in REUSE and os.path.exists(path):
            running.append((name, path, None))                  # (GS15_REUSE: meshed by an earlier build)
            continue
        if os.path.exists(path):
            os.remove(path)
        running.append((name, path, subprocess.Popen([sys.executable, job, name, str(h), path])))
    while running:
        time.sleep(2.0)
        for r in list(running):
            if r[2] is None or r[2].poll() is not None:
                if r[2] is not None and r[2].returncode != 0:
                    raise RuntimeError(f"meshing {r[0]} failed ({r[2].returncode})")
                running.remove(r)
                z = np.load(r[1])
                for k in sorted({f.split(":")[0] for f in z.files}):
                    at = {a.split(":", 2)[2]: z[a] for a in z.files if a.startswith(k + ":at:")}
                    out[k] = (z[k + ":V"], z[k + ":F"], at)
                log(f"meshed {r[0]}")
    return out


# ----------------------------------------------------------------------------- objects

def decimate(ob, keep):
    """Collapse decimation (vertex groups are interpolated along with the positions)."""
    if keep >= 0.999:
        return
    m = ob.modifiers.new("dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = keep
    m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg), preserve_all_data_layers=True, depsgraph=dg)
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    me.name = old.name
    bpy.data.meshes.remove(old)


def add_group(ob, name, idx, w):
    """Vertex group `name` with weight w[i] on vertices idx[i] (weights binned to 1/2000)."""
    g = ob.vertex_groups.get(name) or ob.vertex_groups.new(name=name)
    q = np.round(np.asarray(w, float) * 2000.0).astype(np.int64)
    idx = np.asarray(idx)
    for v in np.unique(q):
        if v <= 0:
            continue
        g.add(idx[q == v].tolist(), float(v) / 2000.0, "REPLACE")
    return g


def add_piece(key, V, F, at, mats, coll, ao):
    """A rebuilt piece, set up as V4's to V10's were: skinned to its bone (the cheek walls to the head
    and the jaw by their 'jaw' weights), under the rig, decimated."""
    nm, keep, group = PIECES[key]
    vat = {k: v for k, v in at.items() if k != "jaw"}
    ob = SC.add_mesh(nm + "_HD", dict(V=V, T=F, vattr=vat), smooth=True, coll=coll)
    M.assign(ob, mats)
    if key == "skull":                              # the sockets' walls, matte black (mat 6: GS7_socket)
        ob["socket_faces"] = M8.add_slot(ob)
        ob["crust"] = M8.use_skull_crust(ob)        # V7: the crust shaded to that black by 'shade'
        ob["mouth_faces"] = M8.add_mouth_slot(ob)   # V8: the palate black (mat 7: GS9_mouth)
    elif key not in EYE_MATS:                       # V8: the mouth's own gum, black, teeth and sinew
        ob["materials"] = ",".join(M8.mouth_slots(ob))
        if XP["gum_material"] != "GS9_gum" and key in ("gum_upper", "gum_lower", "tongue"):   # V15: the body's own red-brown
            ob.data.materials[M.KEYS.index("gum")] = bpy.data.materials[XP["gum_material"]]
            ob["materials"] = ",".join(m.name for m in ob.data.materials)
        if "shade" in vat:                          # V8: the lower jaw's crust shaded to black, as the skull's
            ob["crust"] = M8.use_skull_crust(ob)

    if "mat" in ob.data.attributes:                 # now in the face material indices
        ob.data.attributes.remove(ob.data.attributes["mat"])
    if key in EYE_MATS:                             # V5's eye materials, on every face (V15: or the exploration's eyeball)
        ob.data.materials.clear()
        if key == "eyes" and XP["eye_material"] == "GS15_eyeball_wet":
            ob.data.materials.append(wet_eyeball())
            bpy.data.materials["GS5_eyeball"].use_fake_user = True   # (V10's, kept in the file though unused here)
        else:
            ob.data.materials.append(bpy.data.materials[EYE_MATS[key]])
        ob.data.polygons.foreach_set("material_index", np.zeros(len(ob.data.polygons), np.int32))
    n = len(V)
    if key == "cheeks":
        w = np.clip(at["jaw"].astype(float), 0.0, 1.0)
        add_group(ob, "Head", np.arange(n), 1.0 - w)
        add_group(ob, "Jaw", np.arange(n), w)
        bone = "Head+Jaw"
    elif key in ("eyes", "pupils"):
        left = V[:, 0] > 0.0
        add_group(ob, "LeftEye", np.nonzero(left)[0], np.ones(left.sum()))
        add_group(ob, "RightEye", np.nonzero(~left)[0], np.ones((~left).sum()))
        bone = "LeftEye/RightEye"
    else:
        bone = H.BONE_OF[key]
        add_group(ob, bone, np.arange(n), np.ones(n))
    decimate(ob, keep)
    ob.parent = ao
    mod = ob.modifiers.new("HeadRig", "ARMATURE")
    mod.object = ao
    mod.use_vertex_groups = True
    mod.use_bone_envelopes = False
    mod.use_deform_preserve_volume = False          # linear blending, as gs15_head.blend_open
    ob["bone"] = bone
    ob["group"] = group
    ob["piece"] = key
    if key == "pupils":                              # they glow; they light nothing
        ob.visible_diffuse = False
        ob.visible_glossy = False
        ob.visible_transmission = False
    return ob


# ----------------------------------------------------------------------------- the rig

def eye_bones():
    """(name, head, tail) in world metres for the two eye bones: on the pupils, pointing forward (V4's and
    V7's)."""
    out = []
    for i, c in enumerate(H.pupil_centres()):          # left first
        out.append(("LeftEye" if i == 0 else "RightEye", Vector(tuple(float(v) for v in hw(c))),
                    Vector(tuple(float(v) for v in hw(c + np.array([0.0, -0.05, 0.0]))))))
    return out


# ----------------------------------------------------------------------------- checks

def coords(me):
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    return co.reshape(-1, 3)


def posed(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    oe = ob.evaluated_get(dg)
    me = oe.to_mesh()
    co = coords(me)
    oe.to_mesh_clear()
    return co


def group_weights(ob, name):
    gi = ob.vertex_groups[name].index
    w = np.zeros(len(ob.data.vertices))
    for v in ob.data.vertices:
        for g in v.groups:
            if g.group == gi:
                w[v.index] = g.weight
    return w


def expected(ob, deg):
    key = ob["piece"]
    rest = coords(ob.data)
    if H.BONE_OF.get(key) == "Jaw":
        return B.head_to_world(H.to_open(world_to_head(rest), deg))
    if key == "cheeks":
        wh, wj = group_weights(ob, "Head"), group_weights(ob, "Jaw")
        w = wj / np.maximum(wh + wj, 1e-9)
        return B.head_to_world(H.blend_open(world_to_head(rest), w, deg))
    return rest


def check_positions(ao, objs):
    sc = bpy.context.scene
    acts = {n: bpy.data.actions["Jaw_" + n] for n in list(H.JAW_POSES) + ["Positions"]}
    out = {}
    for name, deg in H.JAW_POSES.items():
        ao.animation_data.action = acts[name]
        sc.frame_set(1)
        errs = {ob.name: float(np.abs(posed(ob) - expected(ob, deg)).max()) for ob in objs.values()}
        out["action Jaw_" + name] = dict(degrees=deg, jaw_bone_rotation_x=round(math.degrees(ao.pose.bones["Jaw"].rotation_euler.x), 4),
                                         max_vertex_error_m=max(errs.values()), per_object=errs)
        log(f"Jaw_{name}: rig vs gs15_head max error {max(errs.values()) * 1000:.4f} mm")
    ao.animation_data.action = acts["Positions"]
    for name, deg in H.JAW_POSES.items():
        sc.frame_set(POSITION_FRAMES[name])
        e = max(float(np.abs(posed(ob) - expected(ob, deg)).max()) for ob in objs.values())
        out[f"action Jaw_Positions frame {POSITION_FRAMES[name]} ({name})"] = dict(degrees=deg, max_vertex_error_m=e)
    sc.frame_set(1)
    return out


def eye_spheres(ob):
    """Each sphere of an eye object (split by side, x > 0 the left): its centre (the mean of its vertices)
    and radius (their mean distance from it), world metres."""
    co = coords(ob.data) @ np.asarray(ob.matrix_world)[:3, :3].T + np.asarray(ob.matrix_world)[:3, 3]
    out = {}
    for side, m in (("left", co[:, 0] > 0.0), ("right", co[:, 0] <= 0.0)):
        c = co[m].mean(0)
        out[side] = dict(centre=c, radius=float(np.linalg.norm(co[m] - c, axis=1).mean()))
    return out


def check_eyes(ao):
    """V11's: the eyes where gs15_head has them (its centres; the eye bones' heads on the pupils, their tails
    5 cm straight forward), and their materials (V5's, or the exploration's eyeball)."""
    out = {}
    want = {"Eyeballs_HD": dict(zip(("left", "right"), H.eye_centres())),
            "Pupils_HD": dict(zip(("left", "right"), H.pupil_centres()))}
    for n, centres in want.items():
        now = eye_spheres(bpy.data.objects[n])
        out[n] = {side: dict(radius_mm=round(now[side]["radius"] * 1000.0, 3),
                             off_gs15_head_mm=round(float(np.linalg.norm(now[side]["centre"] - hw(centres[side]))) * 1000.0, 3))
                  for side in ("left", "right")}
        out[n]["materials"] = [m.name for m in bpy.data.objects[n].data.materials]
    bones = {}
    for name, head, tail in eye_bones():
        b = ao.data.bones[name]
        bones[name] = dict(head_off_pupil_mm=round((b.head_local - head).length * 1000.0, 4),
                           tail_off_mm=round((b.tail_local - tail).length * 1000.0, 4), parent=b.parent.name)
    out["eye_bones"] = bones
    ok = all(out[n][s]["off_gs15_head_mm"] < 0.05 for n in want for s in ("left", "right"))
    ok = ok and out["Eyeballs_HD"]["materials"] == [XP["eye_material"]] and out["Pupils_HD"]["materials"] == ["GS5_pupil"]
    ok = ok and all(b["head_off_pupil_mm"] < 0.01 and b["tail_off_mm"] < 0.01 and b["parent"] == "Head" for b in bones.values())
    out["ok"] = bool(ok)
    return out


def move_eye_bones(ao):
    """V15: the two eye bones onto the moved pupils (their heads on the pupils, tails 5 cm straight forward,
    as V4's to V10's); their parent, roll and deform setting are kept."""
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail in eye_bones():
        eb = ao.data.edit_bones[name]
        roll = eb.roll
        eb.head, eb.tail = head, tail
        eb.roll = roll
    bpy.ops.object.mode_set(mode="OBJECT")


def wet_eyeball():
    """V15 (exploration A's eyes): a wet, black eyeball - near-black with a trace of burgundy, glossy, a clear
    coat - so the eye catches the light as a dark, living thing; it bakes to colour and roughness maps."""
    m = bpy.data.materials.get("GS15_eyeball_wet")
    if m is not None:
        return m
    m = bpy.data.materials.new("GS15_eyeball_wet")
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = (0.016, 0.0045, 0.0050, 1.0)
    b.inputs["Roughness"].default_value = 0.38            # (a faint sheen over the eye, so it is just made out: round 1's
    b.inputs["Specular IOR Level"].default_value = 0.32   # glossy coat caught each lamp as a white square, round 2's
    b.inputs["Coat Weight"].default_value = 0.0           # sheen lay over it as a grey blob, outshining the pupil)
    return m


def mesh_hash(ob):
    me = ob.data
    h = hashlib.sha256()
    co = np.zeros(len(me.vertices) * 3, np.float32)
    me.vertices.foreach_get("co", co)
    h.update(co.tobytes())
    lv = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    h.update(lv.tobytes())
    mi = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mi)
    h.update(mi.tobytes())
    h.update(",".join(m.name if m else "-" for m in me.materials).encode())
    return h.hexdigest()


def object_hash(ob):
    """The mesh (mesh_hash), its vertex groups and weights, its attributes, the object's transform,
    parent and modifiers."""
    h = hashlib.sha256(mesh_hash(ob).encode())
    for g in ob.vertex_groups:
        h.update(g.name.encode())
        h.update(group_weights(ob, g.name).astype(np.float32).tobytes())
    for a in sorted(ob.data.attributes, key=lambda a: a.name):
        if a.name.startswith(".") or a.domain != "POINT" or a.data_type != "FLOAT":
            continue
        v = np.zeros(len(a.data), np.float32)
        a.data.foreach_get("value", v)
        h.update(a.name.encode())
        h.update(v.tobytes())
    h.update(np.asarray(ob.matrix_world, np.float32).tobytes())
    h.update((ob.parent.type if ob.parent else "-").encode())
    for m in ob.modifiers:
        h.update((m.type + m.name).encode())
    return h.hexdigest()


def material_hash(m):
    """The material's node graph: node types, names and every unlinked input value."""
    h = hashlib.sha256()
    if m.node_tree is None:
        return h.hexdigest()
    for n in sorted(m.node_tree.nodes, key=lambda n: n.name):
        h.update((n.bl_idname + n.name).encode())
        for s in n.inputs:
            v = getattr(s, "default_value", None)
            if v is not None and not s.is_linked:
                try:
                    h.update(np.asarray(v, float).tobytes())
                except Exception:
                    h.update(str(v).encode())
    for l in m.node_tree.links:
        h.update((l.from_node.name + l.from_socket.identifier + l.to_node.name + l.to_socket.identifier).encode())
    return h.hexdigest()


def action_print(act):
    """Keyframes (every channel's frames and values) and pose markers."""
    out = []
    fcs = []
    for layer in getattr(act, "layers", []):                    # layered actions (Blender 4.4+)
        for strip in layer.strips:
            for bag in getattr(strip, "channelbags", []):
                fcs.extend(bag.fcurves)
    if not fcs and hasattr(act, "fcurves"):
        fcs = list(act.fcurves)
    for fc in sorted(fcs, key=lambda f: (f.data_path, f.array_index)):
        kp = np.zeros(len(fc.keyframe_points) * 2)
        fc.keyframe_points.foreach_get("co", kp)
        out.append([fc.data_path, fc.array_index, [round(float(v), 6) for v in kp]])
    out.append(sorted([m.name, m.frame] for m in act.pose_markers))
    return out


def bone_print(ao):
    return {b.name: dict(head=[round(v, 6) for v in b.head_local], tail=[round(v, 6) for v in b.tail_local],
                         parent=b.parent.name if b.parent else None, deform=b.use_deform,
                         matrix=[round(v, 6) for row in b.matrix_local for v in row]) for b in ao.data.bones}


def fingerprint(rig):
    """Every carried-over object, the GS3_, GS5_, GS7_ and GS9_ materials, the jaw actions and the bones."""
    ao = bpy.data.objects[rig]
    objs = [n + "_HD" for n in BODY] + [PIECES[k][0] + "_HD" for k in CARRIED]
    return dict(objects={n: object_hash(bpy.data.objects[n]) for n in objs},
                materials={m.name: material_hash(m) for m in bpy.data.materials if m.name.startswith(("GS3_", "GS5_", "GS7_", "GS9_"))},
                actions={a.name: action_print(a) for a in bpy.data.actions if a.name.startswith("Jaw_")},
                bones=bone_print(ao))


# ----------------------------------------------------------------------------- main

def main():
    t0 = time.time()
    log(f"changes {X.changed(EXPL) if EXPL != 'V10' else 'nothing (V10 through the pipeline)'}; rebuilds {', '.join(REBUILT)}")
    meshes = mesh_all()
    log(f"meshed ({time.time() - t0:.0f} s)")
    bpy.ops.wm.open_mainfile(filepath=V10_HD)
    v10 = fingerprint(RIG_V10)
    v10_rebuilt = {k: object_hash(bpy.data.objects[PIECES[k][0] + "_HD"]) for k in REBUILT}
    for k in REBUILT:
        ob = bpy.data.objects[PIECES[k][0] + "_HD"]
        me = ob.data
        bpy.data.objects.remove(ob)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.collections[COLL_V10].name = COLL
    ao = bpy.data.objects[RIG_V10]
    ao.name = RIG
    ao.data.name = RIG + "_Skeleton"
    if EYES_MOVED:
        move_eye_bones(ao)
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]
    bpy.context.scene.frame_set(1)
    stats = dict(exploration=EXPL, changes={k: XP[k] for k in X.changed(EXPL)} if EXPL != "V10" else {},
                 head_voxel_m=HH, keep=KEEP, from_v10=os.path.relpath(V10_HD, REPO), rest_open_degrees=H.REST_OPEN,
                 rebuilt={}, carried_from_v10=[PIECES[k][0] + "_HD" for k in CARRIED], eye_bones_moved=EYES_MOVED)
    mats = {k: bpy.data.materials["GS3_" + k] for k in M.KEYS}
    had_mats = {m.name for m in bpy.data.materials}
    for key in REBUILT:
        t = time.time()
        V, F, at = meshes[key]
        ob = add_piece(key, V, F, at, mats, COLL, ao)
        stats["rebuilt"][ob.name] = dict(piece=key, bone=ob["bone"], group=ob["group"], marching_cubes_triangles=len(F),
                                         triangles=len(ob.data.polygons), materials=[m.name for m in ob.data.materials],
                                         socket_faces=ob.get("socket_faces"), mouth_faces=ob.get("mouth_faces"))
        log(f"{ob.name}: {len(F):,} -> {len(ob.data.polygons):,} triangles ({time.time() - t:.0f} s)")
    stats["new_materials"] = sorted(m.name for m in bpy.data.materials if m.name not in had_mats)
    objs = {k: bpy.data.objects[PIECES[k][0] + "_HD"] for k in H.PIECES}
    stats["checks"] = dict(jaw_positions=check_positions(ao, objs))
    ao.animation_data.action = bpy.data.actions["Jaw_Positions"]
    sc = bpy.context.scene
    sc.frame_set(1)
    obs = list(bpy.data.collections[COLL].all_objects)
    meshes_ = [o for o in obs if o.type == "MESH"]
    stats["triangles_total"] = int(sum(len(o.data.polygons) for o in meshes_))
    stats["head_triangles"] = int(sum(len(o.data.polygons) for o in objs.values()))
    stats["head_triangles_per_piece"] = {o.name: len(o.data.polygons) for o in objs.values()}
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    if os.path.exists(OUT + "1"):
        os.remove(OUT + "1")
    # the saved file, reopened: everything carried over is V10's
    bpy.ops.wm.open_mainfile(filepath=OUT)
    v15 = fingerprint(RIG)
    moved = ("LeftEye", "RightEye") if EYES_MOVED else ()
    same_o = {n: v15["objects"].get(n) == h for n, h in v10["objects"].items()}
    same_m = {n: v15["materials"].get(n) == h for n, h in v10["materials"].items()}
    same_a = {n: v15["actions"].get(n) == a for n, a in v10["actions"].items()}
    same_b = {n: v15["bones"].get(n) == b for n, b in v10["bones"].items() if n not in moved}
    eyes = check_eyes(bpy.data.objects[RIG])
    stats["checks"]["eyes"] = eyes
    stats["checks"]["objects_identical_to_v10"] = same_o
    stats["checks"]["materials_identical_to_v10"] = same_m
    stats["checks"]["jaw_actions_identical_to_v10"] = same_a
    stats["checks"]["bones_identical_to_v10"] = same_b
    stats["checks"]["bones_moved"] = {n: v15["bones"][n] for n in moved}
    stats["skull_materials"] = [m.name for m in bpy.data.objects["Skull_HD"].data.materials]
    rebuilt_same = {PIECES[k][0] + "_HD": object_hash(bpy.data.objects[PIECES[k][0] + "_HD"]) == v10_rebuilt[k] for k in REBUILT}
    stats["checks"]["rebuilt_identical_to_v10"] = rebuilt_same      # (expected only with GS15_EXPLORATION=V10)
    stats["file_mb"] = round(os.path.getsize(OUT) / 1e6, 1)
    stats["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(STATS), exist_ok=True)
    json.dump(stats, open(STATS, "w"), indent=1, default=str)
    ok = all(same_o.values()) and all(same_m.values()) and all(same_a.values()) and all(same_b.values()) and eyes["ok"]
    if EXPL == "V10":
        ok = ok and all(rebuilt_same.values())
        log(f"V10's head rebuilt through this pipeline, identical to V10's: {rebuilt_same}")
    log(f"carried over from V10 unchanged: objects {all(same_o.values())}, materials {all(same_m.values())}, "
        f"jaw actions {all(same_a.values())}, bones {all(same_b.values())}{' (the eye bones moved with the eyes)' if moved else ''}; "
        f"the eyes where gs15_head has them {eyes['ok']}")
    log(f"saved {OUT} ({stats['file_mb']} MB, {stats['triangles_total']:,} triangles, head {stats['head_triangles']:,}; {stats['seconds']} s)")
    if not ok:
        raise SystemExit(f"[gs15_build {NAME}] something carried over from V10 changed, or the eyes are off - see " + STATS)


if __name__ == "__main__":
    main()
