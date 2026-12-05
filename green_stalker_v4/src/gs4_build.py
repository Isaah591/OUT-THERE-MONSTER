"""Green Stalker V4 - the high-detail model: V3's body, unchanged, with the reconstructed head and its
jaw rig.  No game export (that waits for the head's approval in Blender).

    bvenv/bin/python green_stalker_v4/src/gs4_build.py
        env: HD_HEAD_H (head voxel size, m, default 0.0014), HD_KEEP (share of the triangles the
             clean-up decimation keeps on the skull, mandible and cheek walls, default 0.24),
             HD_JOBS (meshing worker processes at once, default 2); GS4_OUT, GS4_WORK, GS4_STATS
             (where the .blend, the meshing work files and the build report go - for test builds)

The body's five pieces (Torso_HD, LeftArm_HD, RightArm_HD, LeftLeg_HD, RightLeg_HD) and the materials
are V3's, taken as they are from green_stalker_v3/model/green_stalker_v3_highdetail.blend; V3's head
objects are left out.  The head pieces come from gs4_head, meshed in worker processes (gs4_meshjob.py)
in the rest pose: the jaw closed.

The rig, GreenStalkerV4_HeadRig: Neck > Head > Jaw, LeftEye, RightEye - V3's bone names, the Neck and
the Head on V3's joints, so the head can later go onto V3's game skeleton as it is.
  * Jaw: its head on the hinge (gs4_head.HINGE, behind the cheekbones, at the condyles), its tail at
    the chin; its X axis is the hinge axis, so the jaw opens by turning the bone about X (+ = open).
  * Skull, upper gum, upper teeth -> Head; mandible, lower gum, lower teeth, tongue -> Jaw (they move
    together, rigidly); eyeballs and pupils -> LeftEye / RightEye; the cheek walls and the throat
    curtain blend from Head (top) to Jaw (bottom), so they stretch as the jaw opens.
  * Actions: Jaw_Neutral (0 degrees - the rest pose), Jaw_PartlyOpen (18), Jaw_FullyOpen (40) and
    Jaw_Positions, the three in a row (frames 1, 30, 60, with pose markers named after them).

Checks, written to analysis/v4_build.json: in each jaw position, posed through the rig's actions, every
vertex is where gs4_head's own jaw transform puts it (within 0.1 mm); the body's meshes and the
materials in the saved file are V3's, unchanged (hashes compared with V3's file).
"""
import os, sys, json, time, math, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
from mathutils import Vector
import gs4_head as H
import gs3_head as H3
import gs3_body as B
import gs3_sdf as S
import gs3_scene as SC
import gs3_materials as M

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V3_HD = os.path.join(REPO, "green_stalker_v3", "model", "green_stalker_v3_highdetail.blend")
OUT = os.environ.get("GS4_OUT", os.path.join(ROOT, "model", "green_stalker_v4_highdetail.blend"))
WORK = os.environ.get("GS4_WORK", os.path.join(ROOT, "model", "work"))
STATS = os.environ.get("GS4_STATS", os.path.join(ROOT, "analysis", "v4_build.json"))
COLL = "GreenStalkerV4_HighDetail"
RIG = "GreenStalkerV4_HeadRig"
HH = float(os.environ.get("HD_HEAD_H", "0.0014"))
KEEP = float(os.environ.get("HD_KEEP", "0.24"))
JOBS = int(os.environ.get("HD_JOBS", "2"))
BODY = ("Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")
V3_HEAD = ("Skull_HD", "Mandible_HD", "CheekFibres_HD", "TeethUpper_HD", "TeethLower_HD", "Pupils_HD")
# gs4_head piece -> (object name, share of triangles kept, game mesh group)
PIECES = {"skull": ("Skull", KEEP, "Head"), "gum_upper": ("GumUpper", 0.5, "Head"),
          "teeth_upper": ("TeethUpper", 1.0, "Head"), "eyes": ("Eyeballs", 1.0, "Eyes"),
          "pupils": ("Pupils", 1.0, "Eyes"), "mandible": ("Mandible", KEEP, "Jaw"),
          "gum_lower": ("GumLower", 0.5, "Jaw"), "teeth_lower": ("TeethLower", 1.0, "Jaw"),
          "tongue": ("Tongue", 0.5, "Jaw"), "cheeks": ("CheekWalls", KEEP, "Jaw")}
TASKS = [("skull", HH), ("cheeks,mandible", HH),
         ("gum_upper,gum_lower,tongue,teeth_upper,teeth_lower,eyes,pupils", HH)]
POSITION_FRAMES = {"Neutral": 1, "PartlyOpen": 30, "FullyOpen": 60}


def log(*a):
    print("[gs4_build]", *a, flush=True)


# ----------------------------------------------------------------------------- frames

def hw(p):
    return B.head_to_world(np.asarray([p], float))[0]


def world_to_head(Vw):
    """The inverse of gs3_body.head_to_world."""
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    return ((np.asarray(Vw, float) - B.HEAD_T) @ R) / np.array([B.HEAD_SX, 1.0, 1.0])


# ----------------------------------------------------------------------------- meshing

def mesh_all(tasks=TASKS):
    """Mesh the head pieces in worker processes (JOBS at a time, the slowest first); returns
    {piece: (V world metres, F, attributes)}."""
    os.makedirs(WORK, exist_ok=True)
    job = os.path.join(HERE, "gs4_meshjob.py")
    running, out = [], {}
    pending = list(tasks)
    while pending or running:
        while pending and len(running) < JOBS:
            name, h = pending.pop(0)
            path = os.path.join(WORK, "mesh_%s.npz" % name.split(",")[0])
            if os.path.exists(path):
                os.remove(path)
            running.append((name, path, subprocess.Popen([sys.executable, job, name, str(h), path])))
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


def add_piece(key, V, F, at, mats, coll, ao):
    nm, keep, group = PIECES[key]
    vat = {k: v for k, v in at.items() if k != "jaw"}
    ob = SC.add_mesh(nm + "_HD", dict(V=V, T=F, vattr=vat), smooth=True, coll=coll)
    M.assign(ob, mats)
    if "mat" in ob.data.attributes:                 # now in the face material indices
        ob.data.attributes.remove(ob.data.attributes["mat"])
    n = len(V)
    bone = H.BONE_OF[key]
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
        add_group(ob, bone, np.arange(n), np.ones(n))
    decimate(ob, keep)
    ob.parent = ao
    mod = ob.modifiers.new("HeadRig", "ARMATURE")
    mod.object = ao
    mod.use_vertex_groups = True
    mod.use_bone_envelopes = False
    mod.use_deform_preserve_volume = False          # linear blending, as gs4_head.blend_open
    ob["bone"] = bone
    ob["group"] = group
    ob["piece"] = key
    if key == "pupils":                              # they glow; they light nothing
        ob.visible_diffuse = False
        ob.visible_glossy = False
        ob.visible_transmission = False
    return ob


# ----------------------------------------------------------------------------- rig

def rig_bones():
    """(name, parent, head, tail, deform) in world metres, rest pose."""
    skull = hw(H3.BALL["c"])                       # V3's skull joint: the knuckle at the skull base
    out = [("Neck", None, B.joint("Neck"), skull, False),
           ("Head", "Neck", skull, hw((0.0, 0.020, 0.170)), True),
           ("Jaw", "Head", hw(H.HINGE), hw((0.0, H.LOA.yf - 0.010, H.GUM_LO_Z - 0.060)), True)]
    for i, c in enumerate(H.pupil_centres()):          # left first
        out.append(("LeftEye" if i == 0 else "RightEye", "Head", hw(c), hw(c + np.array([0.0, -0.05, 0.0])), True))
    return [(n, p, Vector(tuple(float(v) for v in h)), Vector(tuple(float(v) for v in t)), d) for n, p, h, t, d in out]


def build_rig(coll):
    arm = bpy.data.armatures.new(RIG + "_Skeleton")
    ao = bpy.data.objects.new(RIG, arm)
    bpy.data.collections[coll].objects.link(ao)
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ao.select_set(True)
    bpy.context.view_layer.objects.active = ao
    bpy.ops.object.mode_set(mode="EDIT")
    X, Z = Vector((1.0, 0.0, 0.0)), Vector((0.0, 0.0, 1.0))
    for name, parent, head, tail, deform in rig_bones():
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail = head, tail
        y = (tail - head).normalized()
        if abs(y.dot(X)) < 0.8:                    # the bone's X axis = world X (the hinge axis)
            x = (X - y * X.dot(y)).normalized()
            eb.align_roll(x.cross(y))
        else:
            eb.align_roll((Z - y * Z.dot(y)).normalized())
        eb.use_deform = deform
        if parent:
            eb.parent = arm.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.display_type = "OCTAHEDRAL"
    ao.show_in_front = True
    for pb in ao.pose.bones:
        pb.rotation_mode = "XYZ"
    return ao


def make_actions(ao):
    """One action per jaw position, and the three in a row with pose markers."""
    ao.animation_data_create()
    pb = ao.pose.bones["Jaw"]
    acts = {}
    for name, deg in H.JAW_POSES.items():
        act = bpy.data.actions.new("Jaw_" + name)
        act.use_fake_user = True
        ao.animation_data.action = act
        pb.rotation_euler = (math.radians(deg), 0.0, 0.0)
        pb.keyframe_insert("rotation_euler", frame=1, group="Jaw")
        acts[name] = act
    act = bpy.data.actions.new("Jaw_Positions")
    act.use_fake_user = True
    ao.animation_data.action = act
    for name, deg in H.JAW_POSES.items():
        f = POSITION_FRAMES[name]
        pb.rotation_euler = (math.radians(deg), 0.0, 0.0)
        pb.keyframe_insert("rotation_euler", frame=f, group="Jaw")
        m = act.pose_markers.new(name)
        m.frame = f
    pb.rotation_euler = (0.0, 0.0, 0.0)
    acts["Positions"] = act
    return acts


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


def check_positions(ao, objs, acts):
    sc = bpy.context.scene
    out = {}
    for name, deg in H.JAW_POSES.items():
        ao.animation_data.action = acts[name]
        sc.frame_set(1)
        errs = {ob.name: float(np.abs(posed(ob) - expected(ob, deg)).max()) for ob in objs.values()}
        out["action Jaw_" + name] = dict(degrees=deg, jaw_bone_rotation_x=round(math.degrees(ao.pose.bones["Jaw"].rotation_euler.x), 4),
                                         max_vertex_error_m=max(errs.values()), per_object=errs)
        log(f"Jaw_{name}: rig vs gs4_head max error {max(errs.values()) * 1000:.4f} mm")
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


def body_fingerprint():
    return dict(meshes={n: mesh_hash(bpy.data.objects[n + "_HD"]) for n in BODY},
                materials={m.name: material_hash(m) for m in bpy.data.materials if m.name.startswith("GS3_")})


# ----------------------------------------------------------------------------- main

def main():
    t0 = time.time()
    meshes = mesh_all()
    log(f"head meshed ({time.time() - t0:.0f} s)")
    bpy.ops.wm.open_mainfile(filepath=V3_HD)
    v3_print = body_fingerprint()
    for nm in V3_HEAD:
        ob = bpy.data.objects[nm]
        me = ob.data
        bpy.data.objects.remove(ob)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.collections["GreenStalkerV3_HighDetail"].name = COLL
    mats = {k: bpy.data.materials["GS3_" + k] for k in M.KEYS}
    ao = build_rig(COLL)
    objs = {}
    stats = dict(head_voxel_m=HH, keep=KEEP, jaw_positions_degrees=H.JAW_POSES, hinge_world_m=[round(float(v), 4) for v in hw(H.HINGE)],
                 bones={n: dict(parent=p, head=[round(v, 4) for v in h], tail=[round(v, 4) for v in t], deform=d) for n, p, h, t, d in rig_bones()},
                 pieces={})
    for key in H.PIECES:
        t = time.time()
        V, F, at = meshes[key]
        ob = add_piece(key, V, F, at, mats, COLL, ao)
        objs[key] = ob
        stats["pieces"][ob.name] = dict(piece=key, bone=ob["bone"], group=ob["group"], marching_cubes_triangles=len(F),
                                        triangles=len(ob.data.polygons))
        log(f"{ob.name}: {len(F):,} -> {len(ob.data.polygons):,} triangles ({time.time() - t:.0f} s)")
    acts = make_actions(ao)
    stats["checks"] = dict(jaw_positions=check_positions(ao, objs, acts))
    ao.animation_data.action = acts["Positions"]
    sc = bpy.context.scene
    sc.frame_start, sc.frame_end = 1, max(POSITION_FRAMES.values())
    sc.frame_set(1)
    obs = list(bpy.data.collections[COLL].all_objects)
    meshes_ = [o for o in obs if o.type == "MESH"]
    stats["triangles_total"] = int(sum(len(o.data.polygons) for o in meshes_))
    stats["head_triangles"] = int(sum(len(o.data.polygons) for o in objs.values()))
    zs = np.concatenate([coords(o.data)[:, 2] for o in meshes_])
    stats["height_m"] = round(float(zs.max() - zs.min()), 3)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    if os.path.exists(OUT + "1"):
        os.remove(OUT + "1")
    # the saved file, reopened: the body and the materials are V3's
    bpy.ops.wm.open_mainfile(filepath=OUT)
    v4_print = body_fingerprint()
    same = {n: v4_print["meshes"][n] == v3_print["meshes"][n] for n in BODY}
    same_m = {n: v4_print["materials"].get(n) == h for n, h in v3_print["materials"].items()}
    stats["checks"]["body_meshes_identical_to_v3"] = same
    stats["checks"]["materials_identical_to_v3"] = same_m
    stats["file_mb"] = round(os.path.getsize(OUT) / 1e6, 1)
    stats["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(STATS), exist_ok=True)
    json.dump(stats, open(STATS, "w"), indent=1)
    log(f"body identical to V3: {all(same.values())}, materials identical: {all(same_m.values())}")
    log(f"saved {OUT} ({stats['file_mb']} MB, {stats['triangles_total']:,} triangles, head {stats['head_triangles']:,}; {stats['seconds']} s)")


if __name__ == "__main__":
    main()
