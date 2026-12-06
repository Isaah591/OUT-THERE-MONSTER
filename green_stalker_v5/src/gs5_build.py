"""Green Stalker V5 - the high-detail model: V4's model with the eye sockets, the brow and the eyes
rebuilt.  No game export (that waits for the head's approval in Blender).

    bvenv/bin/python green_stalker_v5/src/gs5_build.py
        env: HD_HEAD_H (skull voxel size, m, default 0.0014, as V4), HD_KEEP (share of the triangles
             the clean-up decimation keeps on the skull, default 0.24, as V4), GS5_OUT, GS5_WORK,
             GS5_STATS (where the .blend, the meshing work files and the build report go - for test
             builds)

V5 is a pass on the eyes only.  It opens V4's saved model (green_stalker_v4/model/
green_stalker_v4_highdetail.blend, which it does not change) and replaces three of its objects with
ones meshed from gs5_head: the skull (Skull_HD - the sockets, the brow and the bone round them are
rebuilt; the rest of the skull is V4's code, unchanged), the eyeballs (Eyeballs_HD) and the pupils
(Pupils_HD).  Everything else is carried over from V4's file exactly as it is: the body, the lower jaw
(Mandible_HD), both gums, both rows of teeth, the tongue, the cheek walls, the rig's Neck, Head and
Jaw bones, the hinge and the jaw actions (Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen, Jaw_Positions).
The two eye bones move to the new pupils.  The rig and the collection are renamed for V5
(GreenStalkerV5_HeadRig, GreenStalkerV5_HighDetail).

The eyeballs and the pupils get two new materials (gs5_materials: GS5_eyeball, matte black, and
GS5_pupil, a dimmer red); the shared GS3_* materials are unchanged.

Checks, written to analysis/v5_build.json:
  * in each jaw position, posed through the rig's actions, every vertex of every head piece is where
    gs5_head's own jaw transform puts it;
  * every object carried over from V4 - the body and the head pieces other than the three replaced -
    is identical to V4's (vertex positions, faces, material slots, vertex groups and weights,
    transform, parent, modifiers), and so are the GS3_* materials;
  * the Neck, Head and Jaw bones and the four jaw actions (their keyframes and pose markers) are V4's.
"""
import os, sys, json, time, math, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
from mathutils import Vector
import gs5_head as H
import gs5_materials as M5
import gs3_body as B
import gs3_sdf as S
import gs3_scene as SC
import gs3_materials as M

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V4_HD = os.path.join(REPO, "green_stalker_v4", "model", "green_stalker_v4_highdetail.blend")
OUT = os.environ.get("GS5_OUT", os.path.join(ROOT, "model", "green_stalker_v5_highdetail.blend"))
WORK = os.environ.get("GS5_WORK", os.path.join(ROOT, "model", "work"))
STATS = os.environ.get("GS5_STATS", os.path.join(ROOT, "analysis", "v5_build.json"))
COLL_V4, COLL = "GreenStalkerV4_HighDetail", "GreenStalkerV5_HighDetail"
RIG_V4, RIG = "GreenStalkerV4_HeadRig", "GreenStalkerV5_HeadRig"
HH = float(os.environ.get("HD_HEAD_H", "0.0014"))
KEEP = float(os.environ.get("HD_KEEP", "0.24"))
BODY = ("Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")
# gs5_head piece -> (object name, share of triangles kept, game mesh group); V5 meshes the first three
PIECES = {"skull": ("Skull", KEEP, "Head"), "eyes": ("Eyeballs", 1.0, "Eyes"), "pupils": ("Pupils", 1.0, "Eyes"),
          "gum_upper": ("GumUpper", 0.5, "Head"), "teeth_upper": ("TeethUpper", 1.0, "Head"),
          "mandible": ("Mandible", KEEP, "Jaw"), "gum_lower": ("GumLower", 0.5, "Jaw"),
          "teeth_lower": ("TeethLower", 1.0, "Jaw"), "tongue": ("Tongue", 0.5, "Jaw"),
          "cheeks": ("CheekWalls", KEEP, "Jaw")}
REBUILT = ("skull", "eyes", "pupils")
CARRIED = [k for k in PIECES if k not in REBUILT]
TASKS = [("skull", HH), ("eyes,pupils", HH)]
POSITION_FRAMES = {"Neutral": 1, "PartlyOpen": 30, "FullyOpen": 60}


def log(*a):
    print("[gs5_build]", *a, flush=True)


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
    job = os.path.join(HERE, "gs5_meshjob.py")
    running, out = [], {}
    for name, h in tasks:
        path = os.path.join(WORK, "mesh_%s.npz" % name.split(",")[0])
        if os.path.exists(path):
            os.remove(path)
        running.append((name, path, subprocess.Popen([sys.executable, job, name, str(h), path])))
    while running:
        time.sleep(2.0)
        for r in list(running):
            if r[2].poll() is not None:
                if r[2].returncode != 0:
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


def add_piece(key, V, F, at, mats, m5, coll, ao):
    """A rebuilt piece, set up as V4's were: skinned to its bone, under the rig, decimated."""
    nm, keep, group = PIECES[key]
    ob = SC.add_mesh(nm + "_HD", dict(V=V, T=F, vattr=dict(at)), smooth=True, coll=coll)
    M.assign(ob, mats)
    if "mat" in ob.data.attributes:                 # now in the face material indices
        ob.data.attributes.remove(ob.data.attributes["mat"])
    if key == "eyes":
        M5.use(ob, m5["eyeball"])
    elif key == "pupils":
        M5.use(ob, m5["pupil"])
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
    mod.use_deform_preserve_volume = False          # linear blending, as gs5_head.blend_open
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
    """(name, head, tail) in world metres for the two eye bones: on the pupils, pointing forward."""
    out = []
    for i, c in enumerate(H.pupil_centres()):          # left first
        out.append(("LeftEye" if i == 0 else "RightEye", Vector(tuple(float(v) for v in hw(c))),
                    Vector(tuple(float(v) for v in hw(c + np.array([0.0, -0.05, 0.0]))))))
    return out


def move_eye_bones(ao):
    """Put the eye bones on the new pupils (the other bones are left as V4 made them)."""
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ao.select_set(True)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    out = {}
    for name, head, tail in eye_bones():
        eb = ao.data.edit_bones[name]
        out[name] = dict(v4_head=[round(v, 4) for v in eb.head], v5_head=[round(v, 4) for v in head],
                         moved_mm=round((head - eb.head).length * 1000.0, 2))
        roll = eb.roll
        eb.head, eb.tail = head, tail
        eb.roll = roll
    bpy.ops.object.mode_set(mode="OBJECT")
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
        log(f"Jaw_{name}: rig vs gs5_head max error {max(errs.values()) * 1000:.4f} mm")
    ao.animation_data.action = acts["Positions"]
    for name, deg in H.JAW_POSES.items():
        sc.frame_set(POSITION_FRAMES[name])
        e = max(float(np.abs(posed(ob) - expected(ob, deg)).max()) for ob in objs.values())
        out[f"action Jaw_Positions frame {POSITION_FRAMES[name]} ({name})"] = dict(degrees=deg, max_vertex_error_m=e)
    sc.frame_set(1)
    return out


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
    """Every carried-over object, the GS3 materials, the jaw actions and the bones."""
    ao = bpy.data.objects[rig]
    objs = [n + "_HD" for n in BODY] + [PIECES[k][0] + "_HD" for k in CARRIED]
    return dict(objects={n: object_hash(bpy.data.objects[n]) for n in objs},
                materials={m.name: material_hash(m) for m in bpy.data.materials if m.name.startswith("GS3_")},
                actions={a.name: action_print(a) for a in bpy.data.actions if a.name.startswith("Jaw_")},
                bones=bone_print(ao))


# ----------------------------------------------------------------------------- main

def main():
    t0 = time.time()
    meshes = mesh_all()
    log(f"skull and eyes meshed ({time.time() - t0:.0f} s)")
    bpy.ops.wm.open_mainfile(filepath=V4_HD)
    v4 = fingerprint(RIG_V4)
    for k in REBUILT:
        ob = bpy.data.objects[PIECES[k][0] + "_HD"]
        me = ob.data
        bpy.data.objects.remove(ob)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.collections[COLL_V4].name = COLL
    ao = bpy.data.objects[RIG_V4]
    ao.name = RIG
    ao.data.name = RIG + "_Skeleton"
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]
    bpy.context.scene.frame_set(1)
    stats = dict(head_voxel_m=HH, keep=KEEP, from_v4=os.path.relpath(V4_HD, REPO), rebuilt={}, carried_from_v4=[PIECES[k][0] + "_HD" for k in CARRIED])
    stats["eye_bones"] = move_eye_bones(ao)
    mats = {k: bpy.data.materials["GS3_" + k] for k in M.KEYS}
    m5 = M5.get()
    for key in REBUILT:
        t = time.time()
        V, F, at = meshes[key]
        ob = add_piece(key, V, F, at, mats, m5, COLL, ao)
        stats["rebuilt"][ob.name] = dict(piece=key, bone=ob["bone"], group=ob["group"], marching_cubes_triangles=len(F),
                                         triangles=len(ob.data.polygons), materials=[m.name for m in ob.data.materials])
        log(f"{ob.name}: {len(F):,} -> {len(ob.data.polygons):,} triangles ({time.time() - t:.0f} s)")
    # objects in the order V4's file listed them in the collection
    objs = {k: bpy.data.objects[PIECES[k][0] + "_HD"] for k in H.PIECES}
    stats["checks"] = dict(jaw_positions=check_positions(ao, objs))
    ao.animation_data.action = bpy.data.actions["Jaw_Positions"]
    sc = bpy.context.scene
    sc.frame_set(1)
    obs = list(bpy.data.collections[COLL].all_objects)
    meshes_ = [o for o in obs if o.type == "MESH"]
    stats["triangles_total"] = int(sum(len(o.data.polygons) for o in meshes_))
    stats["head_triangles"] = int(sum(len(o.data.polygons) for o in objs.values()))
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    if os.path.exists(OUT + "1"):
        os.remove(OUT + "1")
    # the saved file, reopened: everything carried over is V4's
    bpy.ops.wm.open_mainfile(filepath=OUT)
    v5 = fingerprint(RIG)
    same_o = {n: v5["objects"].get(n) == h for n, h in v4["objects"].items()}
    same_m = {n: v5["materials"].get(n) == h for n, h in v4["materials"].items()}
    same_a = {n: v5["actions"].get(n) == a for n, a in v4["actions"].items()}
    same_b = {n: v5["bones"].get(n) == b for n, b in v4["bones"].items() if n not in ("LeftEye", "RightEye")}
    stats["checks"]["objects_identical_to_v4"] = same_o
    stats["checks"]["gs3_materials_identical_to_v4"] = same_m
    stats["checks"]["jaw_actions_identical_to_v4"] = same_a
    stats["checks"]["bones_identical_to_v4"] = same_b
    stats["new_materials"] = sorted(m.name for m in bpy.data.materials if m.name.startswith("GS5_"))
    stats["file_mb"] = round(os.path.getsize(OUT) / 1e6, 1)
    stats["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(STATS), exist_ok=True)
    json.dump(stats, open(STATS, "w"), indent=1)
    ok = all(same_o.values()) and all(same_m.values()) and all(same_a.values()) and all(same_b.values())
    log(f"carried over from V4 unchanged: objects {all(same_o.values())}, materials {all(same_m.values())}, "
        f"jaw actions {all(same_a.values())}, bones {all(same_b.values())}")
    log(f"saved {OUT} ({stats['file_mb']} MB, {stats['triangles_total']:,} triangles, head {stats['head_triangles']:,}; {stats['seconds']} s)")
    if not ok:
        raise SystemExit("[gs5_build] something carried over from V4 changed - see " + STATS)


if __name__ == "__main__":
    main()
