"""Green Stalker V9 - the high-detail model: V7's model with the mouth and the lower jaw rebuilt to V9's
gs9_head (V8's rebuild, reworked: the mouth's proportions, the teeth, the cheek walls and the lower
jaw).  No game export (that waits for the head's approval in Blender).

    bvenv/bin/python green_stalker_v9/src/gs9_build.py
        env: HD_HEAD_H (voxel size, m, default 0.0014, as V4 to V8), HD_KEEP (share of the triangles
             the clean-up decimation keeps on the skull, the mandible and the cheek walls, default
             0.24, as V4 to V8), GS9_OUT, GS9_WORK, GS9_STATS (where the .blend, the meshing work
             files and the build report go - for test builds), GS9_REUSE (e.g. "skull": load that
             piece's mesh from an earlier build's work files instead of meshing it again - only
             when its code has not changed since)

As V8 did, it opens V7's saved model (green_stalker_v7/model/green_stalker_v7_highdetail.blend, which
it does not change) and replaces the mouth's eight objects with ones meshed from gs9_head: both rows
of teeth (TeethUpper_HD, TeethLower_HD), both gums (GumUpper_HD, GumLower_HD), the lower jaw
(Mandible_HD), the tongue (Tongue_HD), the cheek walls and throat (CheekWalls_HD), and the skull
(Skull_HD - its upper jaw, the plating over the upper teeth and the palate follow V9's upper arch; the
rest of it, the eye region and the forehead included, is V7's code, unchanged).  Everything else is
carried over from V7's file exactly as it is: the body, the eyeballs (Eyeballs_HD) and the pupils
(Pupils_HD), the rig's bones - Neck, Head, Jaw, LeftEye and RightEye - the hinge and the jaw actions
(Jaw_Neutral, Jaw_PartlyOpen, Jaw_FullyOpen, Jaw_Positions), and the materials: the shared GS3_*
ones, V5's two eye materials and V7's two skull materials (GS7_socket, GS7_skull_crust), which the new
skull uses as V7's did (and the lower jaw uses GS7_skull_crust too, for its black inside).  Four
materials are on the mouth only (gs9_materials): GS9_gum, GS9_mouth, GS9_tooth and GS9_sinew - V8's
four, the sinew darker and duller.  The rig and the collection are renamed for V9
(GreenStalkerV9_HeadRig, GreenStalkerV9_HighDetail).

The jaw's rest - its Neutral position - is gs9_head.REST_OPEN degrees open: the lower jaw's pieces are
modelled closed and turned that far about the hinge before they are skinned, so the Jaw bone, its
hinge and the actions stay V7's while the mouth at rest is slightly parted.

Checks, written to analysis/v9_build.json:
  * in each jaw position, posed through the rig's actions, every vertex of every head piece is where
    gs9_head's own jaw transform puts it;
  * every object carried over from V7 - the body, the eyeballs and the pupils - is identical to V7's
    (vertex positions, faces, material slots, vertex groups and weights, transform, parent,
    modifiers), and so are the GS3_*, GS5_* and GS7_* materials;
  * all the bones and the four jaw actions (their keyframes and pose markers) are V7's.
"""
import os, sys, json, time, math, hashlib, subprocess
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
import gs9_head as H
import gs9_materials as M8
import gs3_body as B
import gs3_sdf as S
import gs3_scene as SC
import gs3_materials as M

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V7_HD = os.path.join(REPO, "green_stalker_v7", "model", "green_stalker_v7_highdetail.blend")
OUT = os.environ.get("GS9_OUT", os.path.join(ROOT, "model", "green_stalker_v9_highdetail.blend"))
WORK = os.environ.get("GS9_WORK", os.path.join(ROOT, "model", "work"))
STATS = os.environ.get("GS9_STATS", os.path.join(ROOT, "analysis", "v9_build.json"))
COLL_V7, COLL = "GreenStalkerV7_HighDetail", "GreenStalkerV9_HighDetail"
RIG_V7, RIG = "GreenStalkerV7_HeadRig", "GreenStalkerV9_HeadRig"
EYE_MATS = {"eyes": "GS5_eyeball", "pupils": "GS5_pupil"}    # V5's, carried over in V7's file
HH = float(os.environ.get("HD_HEAD_H", "0.0014"))
KEEP = float(os.environ.get("HD_KEEP", "0.24"))
REUSE = [k for k in os.environ.get("GS9_REUSE", "").split(",") if k]   # e.g. "skull": load model/work's mesh
BODY = ("Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")
# gs9_head piece -> (object name, share of triangles kept, game mesh group); V8 and V9 mesh all but the eyes
PIECES = {"skull": ("Skull", KEEP, "Head"), "eyes": ("Eyeballs", 1.0, "Eyes"), "pupils": ("Pupils", 1.0, "Eyes"),
          "gum_upper": ("GumUpper", 0.5, "Head"), "teeth_upper": ("TeethUpper", 1.0, "Head"),
          "mandible": ("Mandible", KEEP, "Jaw"), "gum_lower": ("GumLower", 0.5, "Jaw"),
          "teeth_lower": ("TeethLower", 1.0, "Jaw"), "tongue": ("Tongue", 0.5, "Jaw"),
          "cheeks": ("CheekWalls", KEEP, "Jaw")}
REBUILT = ("skull", "gum_upper", "teeth_upper", "mandible", "gum_lower", "teeth_lower", "tongue", "cheeks")
CARRIED = [k for k in PIECES if k not in REBUILT]
TASKS = [("skull", HH), ("cheeks,mandible", HH), ("gum_upper,gum_lower,tongue,teeth_upper,teeth_lower", HH)]
POSITION_FRAMES = {"Neutral": 1, "PartlyOpen": 30, "FullyOpen": 60}


def log(*a):
    print("[gs9_build]", *a, flush=True)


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
    job = os.path.join(HERE, "gs9_meshjob.py")
    running, out = [], {}
    for name, h in tasks:
        path = os.path.join(WORK, "mesh_%s.npz" % name.split(",")[0])
        if name.split(",")[0] in REUSE and os.path.exists(path):
            running.append((name, path, None))                  # (GS9_REUSE: meshed by an earlier build)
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
    """A rebuilt piece, set up as V4's to V7's were: skinned to its bone (the cheek walls to the head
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
        if "shade" in vat:                          # V8: the lower jaw's crust shaded to black, as the skull's
            ob["crust"] = M8.use_skull_crust(ob)

    if "mat" in ob.data.attributes:                 # now in the face material indices
        ob.data.attributes.remove(ob.data.attributes["mat"])
    if key in EYE_MATS:                             # V5's eye materials, on every face
        ob.data.materials.clear()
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
    mod.use_deform_preserve_volume = False          # linear blending, as gs9_head.blend_open
    ob["bone"] = bone
    ob["group"] = group
    ob["piece"] = key
    if key == "pupils":                              # they glow; they light nothing
        ob.visible_diffuse = False
        ob.visible_glossy = False
        ob.visible_transmission = False
    return ob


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
        log(f"Jaw_{name}: rig vs gs9_head max error {max(errs.values()) * 1000:.4f} mm")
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
    """Every carried-over object, the GS3_, GS5_ and GS7_ materials, the jaw actions and the bones."""
    ao = bpy.data.objects[rig]
    objs = [n + "_HD" for n in BODY] + [PIECES[k][0] + "_HD" for k in CARRIED]
    return dict(objects={n: object_hash(bpy.data.objects[n]) for n in objs},
                materials={m.name: material_hash(m) for m in bpy.data.materials if m.name.startswith(("GS3_", "GS5_", "GS7_"))},
                actions={a.name: action_print(a) for a in bpy.data.actions if a.name.startswith("Jaw_")},
                bones=bone_print(ao))


# ----------------------------------------------------------------------------- main

def main():
    t0 = time.time()
    meshes = mesh_all()
    log(f"skull and mouth meshed ({time.time() - t0:.0f} s)")
    bpy.ops.wm.open_mainfile(filepath=V7_HD)
    v7 = fingerprint(RIG_V7)
    for k in REBUILT:
        ob = bpy.data.objects[PIECES[k][0] + "_HD"]
        me = ob.data
        bpy.data.objects.remove(ob)
        if me.users == 0:
            bpy.data.meshes.remove(me)
    bpy.data.collections[COLL_V7].name = COLL
    ao = bpy.data.objects[RIG_V7]
    ao.name = RIG
    ao.data.name = RIG + "_Skeleton"
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]
    bpy.context.scene.frame_set(1)
    stats = dict(head_voxel_m=HH, keep=KEEP, from_v7=os.path.relpath(V7_HD, REPO), rest_open_degrees=H.REST_OPEN,
                 rebuilt={}, carried_from_v7=[PIECES[k][0] + "_HD" for k in CARRIED])
    mats = {k: bpy.data.materials["GS3_" + k] for k in M.KEYS}
    for key in REBUILT:
        t = time.time()
        V, F, at = meshes[key]
        ob = add_piece(key, V, F, at, mats, COLL, ao)
        stats["rebuilt"][ob.name] = dict(piece=key, bone=ob["bone"], group=ob["group"], marching_cubes_triangles=len(F),
                                         triangles=len(ob.data.polygons), materials=[m.name for m in ob.data.materials])
        log(f"{ob.name}: {len(F):,} -> {len(ob.data.polygons):,} triangles ({time.time() - t:.0f} s)")
    # objects in the order V4's to V7's files listed them in the collection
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
    # the saved file, reopened: everything carried over is V7's
    bpy.ops.wm.open_mainfile(filepath=OUT)
    v8 = fingerprint(RIG)
    same_o = {n: v8["objects"].get(n) == h for n, h in v7["objects"].items()}
    same_m = {n: v8["materials"].get(n) == h for n, h in v7["materials"].items()}
    same_a = {n: v8["actions"].get(n) == a for n, a in v7["actions"].items()}
    same_b = {n: v8["bones"].get(n) == b for n, b in v7["bones"].items()}
    stats["checks"]["objects_identical_to_v7"] = same_o
    stats["checks"]["materials_identical_to_v7"] = same_m
    stats["checks"]["jaw_actions_identical_to_v7"] = same_a
    stats["checks"]["bones_identical_to_v7"] = same_b
    stats["skull_materials"] = [m.name for m in bpy.data.objects["Skull_HD"].data.materials]
    stats["mouth_materials"] = {PIECES[k][0] + "_HD": [m.name for m in bpy.data.objects[PIECES[k][0] + "_HD"].data.materials]
                                for k in REBUILT if k != "skull"}
    stats["new_materials"] = sorted(m.name for m in bpy.data.materials if m.name.startswith("GS9_"))
    stats["file_mb"] = round(os.path.getsize(OUT) / 1e6, 1)
    stats["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(STATS), exist_ok=True)
    json.dump(stats, open(STATS, "w"), indent=1)
    ok = all(same_o.values()) and all(same_m.values()) and all(same_a.values()) and all(same_b.values())
    log(f"carried over from V7 unchanged: objects {all(same_o.values())}, materials {all(same_m.values())}, "
        f"jaw actions {all(same_a.values())}, bones {all(same_b.values())}")
    log(f"saved {OUT} ({stats['file_mb']} MB, {stats['triangles_total']:,} triangles, head {stats['head_triangles']:,}; {stats['seconds']} s)")
    if not ok:
        raise SystemExit("[gs9_build] something carried over from V7 changed - see " + STATS)


if __name__ == "__main__":
    main()
