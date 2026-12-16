"""Green Stalker V13 - the high-detail model: V10's model with the inside of the eye sockets rebuilt
(gs13_sockets: the walls eroded, and the skull's bone sinking into the dark going in, round a pitch-black
core with the red eye in it).  No game export (that waits for the head's approval in Blender).

    bvenv/bin/python green_stalker_v13/src/gs13_build.py
        env: GS13_OUT, GS13_STATS (where the .blend and the build report go - for test builds)

It opens V10's saved model (green_stalker_v10/model/green_stalker_v10_highdetail.blend, which it does not
change) and changes one object, the skull (Skull_HD), and that only inside its two eye cavities
(gs13_sockets.apply): the walls there split finer and eroded, their 'shade', 'depth' and 'wall' set anew,
and their faces in GS13_socket_bone (GS7_skull_crust with its grime's reach shortened - gs13_sockets.WALL)
or, where fully black, V10's lining (GS7_socket).  Everything else is carried over from V10's file exactly
as it is: the rest of the skull - its rims, its openings' outlines, the plates over them, the face - the
eyeballs and the pupils (V10's: the same size, place, red and strength), the body, the whole mouth (both
rows of teeth, both gums, the lower jaw, the tongue, the cheek walls), the rig (every bone), the hinge and
the jaw actions, and every material.  The rig and the collection are renamed for V13
(GreenStalkerV13_HeadRig, GreenStalkerV13_HighDetail).

Checks, written to analysis/v13_build.json:
  * every object but the skull is identical to V10's (vertex positions, faces, material slots, vertex
    groups and weights, attributes, transform, parent, modifiers), and so are V10's materials, its bones
    and its jaw actions (their keyframes and pose markers);
  * the skull: every one of V10's vertices is where V10 has it, except those gs13_sockets eroded - all of
    them inside the cavities, more than RIM_KEEP below the worn surface; every one of V10's faces away from
    them is there, on the same vertices; outside the cavities every face keeps its material and every
    vertex its 'shade', 'depth' and 'wall'; every vertex (the new ones too) wholly on the head bone;
  * GS13_socket_bone is GS7_skull_crust node for node but for its ambient occlusion's reach;
  * the eyeballs: no closer to the skull than in V10;
  * in each jaw position, posed through the rig's actions, the skull is where it rests (it follows the head).
"""
import os, sys, json, time, math, hashlib
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
import gs13_sockets as K                 # (puts V10's src - and V3's - on the path)
import gs10_head as H

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
OUT = os.environ.get("GS13_OUT", os.path.join(ROOT, "model", "green_stalker_v13_highdetail.blend"))
STATS = os.environ.get("GS13_STATS", os.path.join(ROOT, "analysis", "v13_build.json"))
COLL_V10, COLL = "GreenStalkerV10_HighDetail", "GreenStalkerV13_HighDetail"
RIG_V10, RIG = "GreenStalkerV10_HeadRig", "GreenStalkerV13_HeadRig"
SKULL = "Skull_HD"
POSITION_FRAMES = {"Neutral": 1, "PartlyOpen": 30, "FullyOpen": 60}


def log(*a):
    print("[gs13_build]", *a, flush=True)


# ----------------------------------------------------------------------------- fingerprints (V12's)

def coords(me, dtype=np.float64):
    co = np.zeros(len(me.vertices) * 3, dtype)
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


def material_hash(m, skip=None):
    """The material's node graph: node types, names and every unlinked input value (skip: (node type,
    input name) left out)."""
    h = hashlib.sha256()
    if m.node_tree is None:
        return h.hexdigest()
    for n in sorted(m.node_tree.nodes, key=lambda n: n.name):
        h.update((n.bl_idname + n.name).encode())
        for s in n.inputs:
            if skip and (n.type, s.name) == skip:
                continue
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


def fingerprint(coll, rig):
    """Every object in the collection, V10's materials (GS3_, GS5_, GS7_, GS9_), the jaw actions, the bones."""
    ao = bpy.data.objects[rig]
    return dict(objects={o.name: object_hash(o) for o in bpy.data.collections[coll].all_objects if o.type == "MESH"},
                materials={m.name: material_hash(m) for m in bpy.data.materials if m.name.startswith(("GS3_", "GS5_", "GS7_", "GS9_"))},
                actions={a.name: action_print(a) for a in bpy.data.actions if a.name.startswith("Jaw_")},
                bones=bone_print(ao))


# ----------------------------------------------------------------------------- the skull

def skull_data(ob):
    """Positions (float32, as stored), faces (vertex triples), slots, the three attributes, group weights."""
    me = ob.data
    lv = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lv)
    lt = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("loop_total", lt)
    assert (lt == 3).all(), "the skull is all triangles"
    mi = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mi)
    at = {}
    for k in ("shade", "depth", "wall"):
        v = np.zeros(len(me.vertices), np.float32)
        me.attributes[k].data.foreach_get("value", v)
        at[k] = v
    return dict(co=coords(me, np.float32), tris=lv.reshape(-1, 3), mat=mi, at=at,
                groups=[g.name for g in ob.vertex_groups], head=group_weights(ob, "Head"))


def check_skull(v10, v13, rep):
    """V13's skull against V10's (see the module's notes)."""
    n0 = len(v10["co"])
    ero, cav = rep["_ero_v10"], rep["_cav_v10"]
    same = (v13["co"][:n0] == v10["co"]).all(1)
    moved = ~same
    out = dict(v10_vertices=n0, v13_vertices=len(v13["co"]), new_vertices=len(v13["co"]) - n0,
               v10_faces=len(v10["tris"]), v13_faces=len(v13["tris"]))
    out["vertices_moved"] = int(moved.sum())
    out["vertices_moved_outside_the_eroded_walls"] = int((moved & ~ero).sum())
    d = np.linalg.norm(v13["co"][:n0].astype(float) - v10["co"].astype(float), axis=1)
    out["most_moved_mm"] = round(float(d.max()) * 1000, 3)
    # V10's faces away from the eroded walls: all there, on the same vertices
    keep = ~ero[v10["tris"]].any(1)
    s13 = {tuple(sorted(t)): i for i, t in enumerate(v13["tris"].tolist())}
    idx = [s13.get(tuple(sorted(t))) for t in v10["tris"][keep].tolist()]
    out["v10_faces_away_from_the_erosion"] = int(keep.sum())
    out["of_them_missing"] = int(sum(i is None for i in idx))
    # their slots: the same, but inside the cavities (every vertex in it), where lining and GS3_dark may
    # become bone, and V10's bone on the walls GS13_socket_bone
    m10 = v10["mat"][keep]
    m13 = np.array([v13["mat"][i] if i is not None else -1 for i in idx])
    incav = cav[v10["tris"][keep]].all(1)
    ch = m10 != m13
    out["slot_changes_outside_the_cavities"] = int((ch & ~incav).sum())
    pairs = {}
    for a, b in zip(m10[ch & incav], m13[ch & incav]):
        pairs[f"{a}->{b}"] = pairs.get(f"{a}->{b}", 0) + 1
    out["slot_changes_inside_the_cavities (kept faces)"] = pairs
    # the attributes outside the cavities
    for k in ("shade", "depth", "wall"):
        out[f"'{k}' changed outside the cavities"] = int((v13["at"][k][:n0] != v10["at"][k])[~cav].sum())
    out["groups"] = v13["groups"]
    out["head_weight_min_max"] = [float(v13["head"].min()), float(v13["head"].max())]
    out["ok"] = (out["vertices_moved_outside_the_eroded_walls"] == 0 and out["of_them_missing"] == 0
                 and out["slot_changes_outside_the_cavities"] == 0
                 and all(out[f"'{k}' changed outside the cavities"] == 0 for k in ("shade", "depth", "wall"))
                 and out["groups"] == ["Head"] and out["head_weight_min_max"] == [1.0, 1.0])
    return out


def eye_clearance(skull, eyes):
    """How close the skull's vertices come to each eyeball's surface (mm), world."""
    co = coords(skull.data) @ np.asarray(skull.matrix_world)[:3, :3].T + np.asarray(skull.matrix_world)[:3, 3]
    eco = coords(eyes.data) @ np.asarray(eyes.matrix_world)[:3, :3].T + np.asarray(eyes.matrix_world)[:3, 3]
    out = {}
    for side, m in (("left", eco[:, 0] > 0.0), ("right", eco[:, 0] <= 0.0)):
        c = eco[m].mean(0)
        r = float(np.linalg.norm(eco[m] - c, axis=1).mean())
        near = co[np.linalg.norm(co - c, axis=1) < r + 0.05]
        out[side] = round(float((np.linalg.norm(near - c, axis=1) - r).min()) * 1000, 2)
    return out


def check_rest(ao, skull):
    """In each jaw position (the actions, and Jaw_Positions' frames), the skull where it rests."""
    sc = bpy.context.scene
    rest = coords(skull.data)
    out = {}
    for name in H.JAW_POSES:
        ao.animation_data.action = bpy.data.actions["Jaw_" + name]
        sc.frame_set(1)
        out["Jaw_" + name] = float(np.abs(posed(skull) - rest).max())
    ao.animation_data.action = bpy.data.actions["Jaw_Positions"]
    for name, fr in POSITION_FRAMES.items():
        sc.frame_set(fr)
        out[f"Jaw_Positions frame {fr} ({name})"] = float(np.abs(posed(skull) - rest).max())
    sc.frame_set(1)
    return out


# ----------------------------------------------------------------------------- main

def main():
    t0 = time.time()
    bpy.ops.wm.open_mainfile(filepath=V10_HD)
    v10 = fingerprint(COLL_V10, RIG_V10)
    skull = bpy.data.objects[SKULL]
    s10 = skull_data(skull)
    clear10 = eye_clearance(skull, bpy.data.objects["Eyeballs_HD"])
    log(f"V10 opened; skull {len(s10['co']):,} vertices, {len(s10['tris']):,} faces")
    rep = K.apply(skull, log=lambda *a: log(*a))
    bpy.data.collections[COLL_V10].name = COLL
    ao = bpy.data.objects[RIG_V10]
    ao.name = RIG
    ao.data.name = RIG + "_Skeleton"
    ao.animation_data.action = bpy.data.actions["Jaw_Positions"]
    bpy.context.scene.frame_set(1)
    os.makedirs(os.path.dirname(OUT), exist_ok=True)
    bpy.ops.wm.save_as_mainfile(filepath=OUT, compress=True)
    if os.path.exists(OUT + "1"):
        os.remove(OUT + "1")
    log(f"saved {OUT} ({time.time() - t0:.0f} s)")

    # the saved file, reopened
    bpy.ops.wm.open_mainfile(filepath=OUT)
    v13 = fingerprint(COLL, RIG)
    skull = bpy.data.objects[SKULL]
    s13 = skull_data(skull)
    stats = dict(from_v10=os.path.relpath(V10_HD, REPO), changed_object=SKULL,
                 parameters=dict(RIM_KEEP=K.RIM_KEEP, SPLIT=K.SPLIT, ERODE=K.ERODE, DARK=K.DARK,
                                 TONE=K.TONE, WALL=K.WALL),
                 sockets={k: v for k, v in rep.items() if not k.startswith("_")})
    same_o = {n: v13["objects"].get(n) == h for n, h in v10["objects"].items() if n != SKULL}
    same_m = {n: v13["materials"].get(n) == h for n, h in v10["materials"].items()}
    same_a = {n: v13["actions"].get(n) == a for n, a in v10["actions"].items()}
    same_b = {n: v13["bones"].get(n) == b for n, b in v10["bones"].items()}
    wall = bpy.data.materials.get(K.WALL["name"]) if K.WALL else None
    crust = bpy.data.materials["GS7_skull_crust"]
    wall_ok = wall is None or material_hash(wall, ("AMBIENT_OCCLUSION", "Distance")) == material_hash(crust, ("AMBIENT_OCCLUSION", "Distance"))
    sk = check_skull(s10, s13, rep)
    clear13 = eye_clearance(skull, bpy.data.objects["Eyeballs_HD"])
    rest = check_rest(bpy.data.objects[RIG], skull)
    stats["checks"] = dict(objects_but_the_skull_identical_to_v10=same_o, materials_identical_to_v10=same_m,
                           jaw_actions_identical_to_v10=same_a, bones_identical_to_v10=same_b,
                           wall_material=dict(name=wall.name if wall else None,
                                              ao_reach_m=(next(n for n in wall.node_tree.nodes if n.type == "AMBIENT_OCCLUSION").inputs["Distance"].default_value if wall else None),
                                              otherwise_GS7_skull_crust=wall_ok),
                           skull=sk, eyeball_clearance_mm=dict(v10=clear10, v13=clear13),
                           skull_in_each_jaw_position_max_error_m=rest)
    clear_ok = all(clear13[s] >= clear10[s] - 0.05 for s in clear10)
    stats["skull_materials"] = [m.name for m in skull.data.materials]
    obs = [o for o in bpy.data.collections[COLL].all_objects if o.type == "MESH"]
    stats["triangles_total"] = int(sum(len(o.data.polygons) for o in obs))
    stats["file_mb"] = round(os.path.getsize(OUT) / 1e6, 1)
    stats["seconds"] = round(time.time() - t0)
    os.makedirs(os.path.dirname(STATS), exist_ok=True)
    json.dump(stats, open(STATS, "w"), indent=1)
    ok = (all(same_o.values()) and all(same_m.values()) and all(same_a.values()) and all(same_b.values())
          and wall_ok and sk["ok"] and clear_ok and max(rest.values()) < 1e-6)
    log(f"carried over from V10 unchanged: objects but the skull {all(same_o.values())}, materials {all(same_m.values())}, "
        f"jaw actions {all(same_a.values())}, bones {all(same_b.values())}; wall material = GS7_skull_crust but its "
        f"grime's reach {wall_ok}; skull outside the eroded walls as V10's {sk['ok']}; eyeballs' clearance "
        f"{clear10} -> {clear13} mm; skull at rest in every jaw position {max(rest.values()) < 1e-6}")
    log(f"saved {OUT} ({stats['file_mb']} MB, {stats['triangles_total']:,} triangles; {stats['seconds']} s)")
    if not ok:
        raise SystemExit("[gs13_build] a check failed - see " + STATS)


if __name__ == "__main__":
    main()
