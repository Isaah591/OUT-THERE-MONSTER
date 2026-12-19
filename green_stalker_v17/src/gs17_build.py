"""Green Stalker V17 - one left-eye variation's model: V10's model with the skull, the eyeballs and the pupils
rebuilt from gs17_head (gs17_variants) - the right eye V16 R4's, the left eye the variation's.  No game export,
and no final V17: these are for review.

    GS17_VARIANT=L2 bvenv/bin/python green_stalker_v17/src/gs17_build.py
        env: GS17_VARIANT (L1 to L4; or V16_R4 - V16 R4's skull, eyeballs and pupils rebuilt through this
             pipeline, which should give V16 R4's pieces exactly; or V10, which should give V10's), HD_HEAD_H
             (voxel size, m, default 0.0014, as V4 to V16), HD_KEEP (share of the skull's triangles the clean-up
             decimation keeps, default 0.24, as V4 to V16), GS17_OUT, GS17_WORK, GS17_STATS (where the .blend, the
             meshing work files and the build report go), GS17_REUSE (pieces to load from an earlier build's work
             files)

"The left eye" is the eye on the left as one looks at the creature: its own right eye (sx = -1), the larger and
lower of the two.  As V16's builds did, it opens V10's saved model (green_stalker_v10/model/
green_stalker_v10_highdetail.blend, which it does not change) and replaces three objects with new ones made from
gs17_head: the skull (both eyes' openings, the plates round them and the bone round them are in it), the eyeballs
and the pupils (both eyes are one object each).  The right eye's bone (the rig's LeftEye, named for the
creature's own side) moves onto its pupil as in V16 R4, and the left eye's (RightEye) onto its own if the
variation moves it.  Everything else is carried over from V10's file exactly as it is - the body, the mouth, the
jaw, the teeth, the gums, the tongue, the cheek walls, every other bone of the rig, the jaw actions and every
material - and each rebuilt piece is set up as V10's was.  The rig and the collection are renamed for the
variation (GreenStalkerV17<X>_HeadRig, GreenStalkerV17<X>_HighDetail).  The models go to model/variants/ (not
kept in the repository: each is rebuilt by this script in 5 to 11 minutes).

Checks, written to analysis/build_<X>.json (V16's, for the left eye):
  * every object carried over from V10 is identical to V10's (vertex positions, faces, material slots, vertex
    groups and weights, attributes, transform, parent, modifiers), and so are V10's materials and jaw actions;
  * every bone is V10's except the eye bones that move: the right eye's (LeftEye) as V16 R4's, the left eye's
    (RightEye) only if the variation moves its eye;
  * the right eye (on the right as one looks at it: the creature's left, sx +1): its eyeball's and pupil's
    vertices, and its bone, are V16 R4's exactly (from V16 R4's saved model,
    green_stalker_v16/model/variants/green_stalker_v16_R4.blend, which it opens and does not change);
  * the left eye's eyeball and pupil are V10's exactly where the variation does not move it;
  * the eyes are where gs17_head has them, the eye bones on the pupils;
  * in each jaw position, posed through the rig's actions, every head piece is where gs17_head puts it;
  * with GS17_VARIANT=V16_R4, the rebuilt skull, eyeballs and pupils are identical to V16 R4's; with V10, to V10's.
"""
import os, sys, json, time, math, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
from mathutils import Vector
import gs17_head as H                       # (puts V3's src on the path)
import gs17_variants as X
VAR = H.VARIANT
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
R4_HD = os.path.join(REPO, "green_stalker_v16", "model", "variants", "green_stalker_v16_R4.blend")     # V16 R4 (read only)
RIG_R4 = "GreenStalkerV16R4_HeadRig"
NAME = {"V10": "V10check", "V16_R4": "R4check"}.get(VAR, VAR)
OUT = os.environ.get("GS17_OUT", os.path.join(ROOT, "model", "variants", f"green_stalker_v17_{NAME}.blend"))
WORK = os.environ.get("GS17_WORK", os.path.join(ROOT, "model", "work", NAME))
STATS = os.environ.get("GS17_STATS", os.path.join(ROOT, "analysis", f"build_{NAME}.json"))
COLL_V10, COLL = "GreenStalkerV10_HighDetail", f"GreenStalkerV17{NAME}_HighDetail"
RIG_V10, RIG = "GreenStalkerV10_HeadRig", f"GreenStalkerV17{NAME}_HeadRig"
EYE_MATS = {"eyes": "GS5_eyeball", "pupils": "GS5_pupil"}    # V5's, carried over in V10's file
HH = float(os.environ.get("HD_HEAD_H", "0.0014"))
KEEP = float(os.environ.get("HD_KEEP", "0.24"))
REUSE = [k for k in os.environ.get("GS17_REUSE", "").split(",") if k]   # pieces to load from model/work
BODY = ("Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")
# gs17_head piece -> (object name, share of triangles kept, game mesh group), as V10's
PIECES = {"skull": ("Skull", KEEP, "Head"), "eyes": ("Eyeballs", 1.0, "Eyes"), "pupils": ("Pupils", 1.0, "Eyes"),
          "gum_upper": ("GumUpper", 0.5, "Head"), "teeth_upper": ("TeethUpper", 1.0, "Head"),
          "mandible": ("Mandible", KEEP, "Jaw"), "gum_lower": ("GumLower", 0.5, "Jaw"),
          "teeth_lower": ("TeethLower", 1.0, "Jaw"), "tongue": ("Tongue", 0.5, "Jaw"),
          "cheeks": ("CheekWalls", KEEP, "Jaw")}
REBUILT = ("skull", "eyes", "pupils")               # both eyes are in these three; nothing else changes
CARRIED = [k for k in PIECES if k not in REBUILT]
EYE_MOVED = tuple(XP["r_eye"]) != tuple(X.V10_EYE)                 # the right eye's (V16 R4's: lowered 1 cm)
LEFT_MOVED = tuple(XP["l_eye"]) != tuple(X.V10_EYE_L)              # V17: the left eye's, if the variation moves it
TASKS = [("skull", HH), ("eyes,pupils", HH)]
POSITION_FRAMES = {"Neutral": 1, "PartlyOpen": 30, "FullyOpen": 60}


def log(*a):
    print(f"[gs17_build {NAME}]", *a, flush=True)


# ----------------------------------------------------------------------------- frames

def hw(p):
    return B.head_to_world(np.asarray([p], float))[0]


def world_to_head(Vw):
    """The inverse of gs3_body.head_to_world."""
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    return ((np.asarray(Vw, float) - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])


# ----------------------------------------------------------------------------- meshing

def mesh_all(tasks=TASKS):
    """Mesh the rebuilt pieces in worker processes; returns {piece: (V world metres, F, attributes)}."""
    os.makedirs(WORK, exist_ok=True)
    job = os.path.join(HERE, "gs17_meshjob.py")
    running, out = [], {}
    for name, h in tasks:
        path = os.path.join(WORK, "mesh_%s.npz" % name.split(",")[0])
        if name.split(",")[0] in REUSE and os.path.exists(path):
            running.append((name, path, None))                  # (GS17_REUSE: meshed by an earlier build)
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
    """A rebuilt piece, set up as V10's was: skinned to its bone, under the rig, decimated."""
    nm, keep, group = PIECES[key]
    vat = {k: v for k, v in at.items() if k != "jaw"}
    ob = SC.add_mesh(nm + "_HD", dict(V=V, T=F, vattr=vat), smooth=True, coll=coll)
    M.assign(ob, mats)
    if key == "skull":                              # the sockets' walls, matte black (mat 6: GS7_socket)
        ob["socket_faces"] = M8.add_slot(ob)
        ob["crust"] = M8.use_skull_crust(ob)        # V7: the crust shaded to that black by 'shade'
        ob["mouth_faces"] = M8.add_mouth_slot(ob)   # V8: the palate black (mat 7: GS9_mouth)
    if "mat" in ob.data.attributes:                 # now in the face material indices
        ob.data.attributes.remove(ob.data.attributes["mat"])
    if key in EYE_MATS:                             # V5's eye materials, on every face
        ob.data.materials.clear()
        ob.data.materials.append(bpy.data.materials[EYE_MATS[key]])
        ob.data.polygons.foreach_set("material_index", np.zeros(len(ob.data.polygons), np.int32))
    n = len(V)
    if key in ("eyes", "pupils"):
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
    mod.use_deform_preserve_volume = False          # linear blending, as gs17_head.blend_open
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
    V7's).  LeftEye is the creature's left eye - the right eye as one looks at it."""
    out = []
    for i, c in enumerate(H.pupil_centres()):          # the creature's left first
        out.append(("LeftEye" if i == 0 else "RightEye", Vector(tuple(float(v) for v in hw(c))),
                    Vector(tuple(float(v) for v in hw(c + np.array([0.0, -0.05, 0.0]))))))
    return out


def move_eye_bone(ao):
    """The moved eyes' bones onto their pupils: head on the pupil, tail 5 cm straight forward, as V4's to V10's;
    their parent, roll and deform setting kept - the right eye's (LeftEye) as V16 R4's, the left eye's (RightEye)
    if the variation moves it."""
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    for name, head, tail in eye_bones():
        if name not in moved_bones():
            continue
        eb = ao.data.edit_bones[name]
        roll = eb.roll
        eb.head, eb.tail = head, tail
        eb.roll = roll
    bpy.ops.object.mode_set(mode="OBJECT")


def moved_bones():
    return tuple(n for n, m in (("LeftEye", EYE_MOVED), ("RightEye", LEFT_MOVED)) if m)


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
        log(f"Jaw_{name}: rig vs gs17_head max error {max(errs.values()) * 1000:.4f} mm")
    ao.animation_data.action = acts["Positions"]
    for name, deg in H.JAW_POSES.items():
        sc.frame_set(POSITION_FRAMES[name])
        e = max(float(np.abs(posed(ob) - expected(ob, deg)).max()) for ob in objs.values())
        out[f"action Jaw_Positions frame {POSITION_FRAMES[name]} ({name})"] = dict(degrees=deg, max_vertex_error_m=e)
    sc.frame_set(1)
    return out


def world_coords(ob):
    return coords(ob.data) @ np.asarray(ob.matrix_world)[:3, :3].T + np.asarray(ob.matrix_world)[:3, 3]


def eye_spheres(ob):
    """Each sphere of an eye object (split by side, x > 0 the creature's left = the right eye as seen): its centre
    (the mean of its vertices) and radius (their mean distance from it), world metres."""
    co = world_coords(ob)
    out = {}
    for side, m in (("left", co[:, 0] > 0.0), ("right", co[:, 0] <= 0.0)):
        c = co[m].mean(0)
        out[side] = dict(centre=c, radius=float(np.linalg.norm(co[m] - c, axis=1).mean()))
    return out


SIDE_NAME = {"left": "sx +1 (the creature's left: the RIGHT eye as one looks at it - V16 R4's)",
             "right": "sx -1 (the creature's right: the LEFT eye as one looks at it - the one varied)"}


def check_eyes(ao):
    """The eyes where gs17_head has them (its centres; the eye bones' heads on the pupils, their tails 5 cm
    straight forward), and their materials (V5's)."""
    out = {}
    want = {"Eyeballs_HD": dict(zip(("left", "right"), H.eye_centres())),
            "Pupils_HD": dict(zip(("left", "right"), H.pupil_centres()))}
    for n, centres in want.items():
        now = eye_spheres(bpy.data.objects[n])
        out[n] = {SIDE_NAME[side]: dict(centre_head_frame_m=[round(float(v), 5) for v in centres[side]],
                                        radius_mm=round(now[side]["radius"] * 1000.0, 3),
                                        off_gs17_head_mm=round(float(np.linalg.norm(now[side]["centre"] - hw(centres[side]))) * 1000.0, 3))
                  for side in ("left", "right")}
        out[n]["materials"] = [m.name for m in bpy.data.objects[n].data.materials]
    bones = {}
    for name, head, tail in eye_bones():
        b = ao.data.bones[name]
        bones[name] = dict(head_off_pupil_mm=round((b.head_local - head).length * 1000.0, 4),
                           tail_off_mm=round((b.tail_local - tail).length * 1000.0, 4), parent=b.parent.name)
    out["eye_bones"] = bones
    ok = all(out[n][SIDE_NAME[s]]["off_gs17_head_mm"] < 0.05 for n in want for s in ("left", "right"))
    ok = ok and out["Eyeballs_HD"]["materials"] == ["GS5_eyeball"] and out["Pupils_HD"]["materials"] == ["GS5_pupil"]
    ok = ok and all(b["head_off_pupil_mm"] < 0.01 and b["tail_off_mm"] < 0.01 and b["parent"] == "Head" for b in bones.values())
    out["ok"] = bool(ok)
    return out


def left_eye(obname):
    """The left eye's (on the left as one looks at it: sx -1, x <= 0) vertices of an eye object, world metres, in order."""
    co = world_coords(bpy.data.objects[obname])
    return co[co[:, 0] <= 0.0]


def right_eye(obname):
    """V17: the right eye's (on the right as one looks at it: sx +1, x > 0) vertices of an eye object, world metres, in order."""
    co = world_coords(bpy.data.objects[obname])
    return co[co[:, 0] > 0.0]


def same_vertices(now, then):
    return dict(vertices=len(now), same_count=len(now) == len(then),
                max_difference_mm=round(float(np.abs(now - then).max()) * 1000.0, 6) if len(now) == len(then) else None)


def r4_reference():
    """V17: from V16 R4's saved model (opened, never saved): the right eye's eyeball and pupil vertices, its bone
    (LeftEye), and the rebuilt pieces' hashes (for GS17_VARIANT=V16_R4)."""
    if not os.path.exists(R4_HD):
        raise SystemExit(f"[gs17_build {NAME}] V16 R4's model is missing ({R4_HD}): rebuild it with "
                         "GS16_VARIANT=R4 bvenv/bin/python green_stalker_v16/src/gs16_build.py")
    bpy.ops.wm.open_mainfile(filepath=R4_HD)
    return dict(right={n: right_eye(n) for n in ("Eyeballs_HD", "Pupils_HD")},
                bone=bone_print(bpy.data.objects[RIG_R4])["LeftEye"],
                rebuilt={k: object_hash(bpy.data.objects[PIECES[k][0] + "_HD"]) for k in REBUILT})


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
    log(f"changes from V16 R4 {X.changed(VAR) if VAR not in ('V10', X.START) else 'nothing (' + VAR + ' through the pipeline)'}; "
        f"rebuilds {', '.join(REBUILT)}")
    meshes = mesh_all()
    log(f"meshed ({time.time() - t0:.0f} s)")
    r4 = r4_reference()
    bpy.ops.wm.open_mainfile(filepath=V10_HD)
    v10 = fingerprint(RIG_V10)
    v10_rebuilt = {k: object_hash(bpy.data.objects[PIECES[k][0] + "_HD"]) for k in REBUILT}
    v10_left = {n: left_eye(n) for n in ("Eyeballs_HD", "Pupils_HD")}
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
    if moved_bones():
        move_eye_bone(ao)
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]
    bpy.context.scene.frame_set(1)
    stats = dict(variant=VAR, name=X.NAMES.get(VAR, VAR), changes_from_v16_r4={k: XP[k] for k in X.changed(VAR)} if VAR != "V10" else {},
                 left_eye="the eye on the left as one looks at the creature: its own right eye (sx = -1, the rig's RightEye bone)",
                 opening_centre_m=[round(float(v), 5) for v in H.OPEN_C[-1]], eye_centre_m=[round(float(v), 5) for v in H.EYE["at"][-1]],
                 head_voxel_m=HH, keep=KEEP, from_v10=os.path.relpath(V10_HD, REPO), right_eye_from=os.path.relpath(R4_HD, REPO), rebuilt={},
                 carried_from_v10=[PIECES[k][0] + "_HD" for k in CARRIED], eye_bones_moved=list(moved_bones()))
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
    v17 = fingerprint(RIG)
    moved = moved_bones()
    same_o = {n: v17["objects"].get(n) == h for n, h in v10["objects"].items()}
    same_m = {n: v17["materials"].get(n) == h for n, h in v10["materials"].items()}
    same_a = {n: v17["actions"].get(n) == a for n, a in v10["actions"].items()}
    same_b = {n: v17["bones"].get(n) == b for n, b in v10["bones"].items() if n not in moved}
    eyes = check_eyes(bpy.data.objects[RIG])
    # V17: the right eye V16 R4's exactly - its eyeball's and pupil's vertices and its bone
    right = {n: same_vertices(right_eye(n), co) for n, co in r4["right"].items()}
    right_bone = v17["bones"]["LeftEye"] == r4["bone"] if VAR != "V10" else True
    right_ok = (all(v["same_count"] and v["max_difference_mm"] == 0.0 for v in right.values()) and right_bone) if VAR != "V10" else True
    left = {n: same_vertices(left_eye(n), co) for n, co in v10_left.items()}
    left_same = all(v["same_count"] and v["max_difference_mm"] == 0.0 for v in left.values())
    left_ok = left_same or LEFT_MOVED                   # (moved: its new place is checked by check_eyes)
    stats["checks"]["eyes"] = eyes
    stats["checks"]["right_eye_identical_to_v16_r4"] = dict(ok=right_ok, bone_identical=right_bone, note=SIDE_NAME["left"] +
                                                            ": its eyeball's and pupil's vertices, world metres, and its bone against "
                                                            "V16 R4's saved model" + (" (not checked for V10)" if VAR == "V10" else ""), **right)
    stats["checks"]["left_eye_identical_to_v10"] = dict(ok=left_same, moved=LEFT_MOVED, note=SIDE_NAME["right"] + ": its eyeball's and "
                                                        "pupil's vertices, world metres, against V10's (expected unless the variation "
                                                        "moves it)", **left)
    stats["checks"]["objects_identical_to_v10"] = same_o
    stats["checks"]["materials_identical_to_v10"] = same_m
    stats["checks"]["jaw_actions_identical_to_v10"] = same_a
    stats["checks"]["bones_identical_to_v10"] = same_b
    stats["checks"]["bones_moved"] = {n: dict(v10=v10["bones"][n], now=v17["bones"][n]) for n in moved}
    stats["skull_materials"] = [m.name for m in bpy.data.objects["Skull_HD"].data.materials]
    rebuilt_same = {PIECES[k][0] + "_HD": object_hash(bpy.data.objects[PIECES[k][0] + "_HD"]) == v10_rebuilt[k] for k in REBUILT}
    stats["checks"]["rebuilt_identical_to_v10"] = rebuilt_same      # (expected only with GS17_VARIANT=V10)
    rebuilt_r4 = {PIECES[k][0] + "_HD": object_hash(bpy.data.objects[PIECES[k][0] + "_HD"]) == r4["rebuilt"][k] for k in REBUILT}
    stats["checks"]["rebuilt_identical_to_v16_r4"] = rebuilt_r4     # (expected only with GS17_VARIANT=V16_R4)
    stats["file_mb"] = round(os.path.getsize(OUT) / 1e6, 1)
    stats["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(STATS), exist_ok=True)
    json.dump(stats, open(STATS, "w"), indent=1, default=str)
    ok = all(same_o.values()) and all(same_m.values()) and all(same_a.values()) and all(same_b.values()) and eyes["ok"] and left_ok and right_ok
    if VAR == "V10":
        ok = ok and all(rebuilt_same.values())
        log(f"V10's skull, eyeballs and pupils rebuilt through this pipeline, identical to V10's: {rebuilt_same}")
    if VAR == X.START:
        ok = ok and all(rebuilt_r4.values())
        log(f"V16 R4's skull, eyeballs and pupils rebuilt through this pipeline, identical to V16 R4's: {rebuilt_r4}")
    log(f"carried over from V10 unchanged: objects {all(same_o.values())}, materials {all(same_m.values())}, "
        f"jaw actions {all(same_a.values())}, bones {all(same_b.values())} (moved: {', '.join(moved) or 'none'}); "
        f"the right eye V16 R4's exactly {right_ok}; the left eye V10's exactly {left_same}{' (moved)' if LEFT_MOVED else ''}; "
        f"the eyes where gs17_head has them {eyes['ok']}")
    log(f"saved {OUT} ({stats['file_mb']} MB, {stats['triangles_total']:,} triangles, head {stats['head_triangles']:,}; {stats['seconds']} s)")
    if not ok:
        raise SystemExit(f"[gs17_build {NAME}] something carried over changed, or the eyes are off - see " + STATS)


if __name__ == "__main__":
    main()
