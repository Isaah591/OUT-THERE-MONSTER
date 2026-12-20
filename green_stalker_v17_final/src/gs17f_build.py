"""Green Stalker V17 final - stage 3: the game model - materials, skeleton, skin, units, test clips.

    bvenv/bin/python green_stalker_v17_final/src/gs17f_build.py

Reads model/work/gs17f_meshes.blend (stage 1), the maps in textures/ (stage 2) and analysis/hd_rig.json (V17
C's head rig, written by stage 1).  Writes model/green_stalker_v17_final_game.blend and
analysis/game_model.json.

  skeleton  20 bones (gs17f_rig.bones): V17 C's own Neck, Head and Jaw, the eyes pivoting on the eyeballs'
            centres, and the body's joints (see gs17f_rig.py).
  skin      the limbs' segments, the skull and its teeth, the lower jaw and its teeth, the tongue, the eyeballs
            and the pupils each follow one bone (weight 1); the cheek walls keep V17 C's own head-to-jaw
            blend; the torso is one smooth skin (gs17f_rig.torso_weights), with the throat under the lower
            jaw following the jaw part of the way where the opening jaw would otherwise sink into it
            (THROAT; measured below).  At most 4 influences per vertex, every vertex weighted, nothing on Root.
  checks    the jaw: the game Jaw bone turned as V17 C's own Jaw_Positions action turns V17 C's (partly and
            fully open) puts the game's lower jaw where V17 C's rig puts the high-detail one.  The throat:
            how deep the fully opened lower jaw reaches into the torso, without and with the throat share.
  units     studs (1 stud = 0.28 m) in the data, every object transform at identity; 30 fps.
  clips     gs17f_anim.make_actions (the pose tests and test clips).
"""
import os, sys, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scipy.spatial import cKDTree                 # (before bpy)
import numpy as np
import bpy
from mathutils import Matrix, Vector, Euler
from mathutils.bvhtree import BVHTree
import gs17f_common as CM
import gs17f_rig as RIG

TAG = "gs17f_build"
STUD = RIG.STUD
TEXTURED = [g for g in RIG.GROUPS if g != "Eyes"]
RIGID = {"Skull": "Head", "GumUpper": "Head", "TeethUpper": "Head", "LeftEyeball": "LeftEye", "RightEyeball": "RightEye",
         "Mandible": "Jaw", "GumLower": "Jaw", "TeethLower": "Jaw", "Tongue": "Jaw",
         "LeftPupil": "LeftEye", "RightPupil": "RightEye"}
# the throat: torso skin within REACH of the lower jaw (at rest), below the hinge and in front of the nape,
# takes up to TOP of its weight from the Jaw (fading with distance), so the opening jaw does not sink into it
THROAT = dict(top=0.6, reach=0.12, back=0.10)
EYE_RED = (1.0, 0.010, 0.004, 1.0)


def log(*a):
    CM.log(TAG, *a)


def arrays(me):
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    lv = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    return V.reshape(-1, 3), lv.reshape(-1, 3)


def pieces_of(ob):
    me = ob.data
    pc = np.zeros(len(me.vertices), np.int32)
    me.attributes["piece"].data.foreach_get("value", pc)
    return json.loads(ob["pieces"]), pc


# ----------------------------------------------------------------------------- materials

def game_material(key):
    pre = RIG.PREFIX
    mat = bpy.data.materials.new(f"{pre}_{key}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])

    def tex(name, data):
        n = nt.nodes.new("ShaderNodeTexImage")
        path = os.path.join(CM.TEX, f"{pre}_{key}_{name}.png")
        n.image = bpy.data.images.load(path, check_existing=True)
        n.image.name = os.path.basename(path)
        n.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        n.label = name
        return n
    nt.links.new(tex("Color", False).outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex("Metalness", True).outputs["Color"], b.inputs["Metallic"])
    nt.links.new(tex("Roughness", True).outputs["Color"], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normal", True).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return mat


def eyes_material():
    """The pupils glow: Neon in Roblox (Color 255, 3, 1), emission here."""
    mat = bpy.data.materials.new(f"{RIG.PREFIX}_Eyes")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value = EYE_RED
    b.inputs["Emission Color"].default_value = EYE_RED
    b.inputs["Emission Strength"].default_value = 6.0
    mat.diffuse_color = EYE_RED
    return mat


# ----------------------------------------------------------------------------- skin

def throat_share(Vt, jaw_V, hinge):
    """(share) of each torso vertex that follows the Jaw: TOP on the lower jaw's surface, fading to 0 at REACH,
    only below the hinge and in front of the nape (BACK metres behind the hinge)."""
    d, _ = cKDTree(jaw_V).query(Vt)
    below = RIG.sstep(hinge[2], hinge[2] - 0.05, Vt[:, 2])
    front = RIG.sstep(hinge[1] + THROAT["back"], hinge[1], Vt[:, 1])
    return THROAT["top"] * RIG.sstep(THROAT["reach"], 0.0, d) * below * front


def weights(ob, rig_facts, jaw_V=None):
    """{bone: per-vertex weights} for a MeshPart (metres, bind pose)."""
    me = ob.data
    V, _ = arrays(me)
    order, pc = pieces_of(ob)
    W = {}

    def put(bone, idx, w):
        W.setdefault(bone, np.zeros(len(V)))[idx] = w
    for i, p in enumerate(order):
        idx = np.nonzero(pc == i)[0]
        nm = p["name"]
        if nm in RIGID:
            put(RIGID[nm], idx, 1.0)
        elif nm == "CheekWalls":
            jw = np.zeros(len(V), np.float32)
            me.attributes["jaww"].data.foreach_get("value", jw)
            put("Head", idx, 1.0 - jw[idx])
            put("Jaw", idx, jw[idx])
        elif nm == "Torso":
            neck_axis = (rig_facts["Neck"][0], rig_facts["Head"][0])
            tw = RIG.torso_weights(V[idx], neck_axis)
            if jaw_V is not None:
                share = throat_share(V[idx], jaw_V, np.array(rig_facts["Jaw"][0]))
                tw = RIG.add_jaw_share(tw, share)
            tw = RIG.limit(tw)
            for b, w in tw.items():
                put(b, idx, w)
        else:
            put(p["bone"], idx, 1.0)            # a limb's rigid segment
    return W


def apply_skin(ob, ao, W):
    for md in [m for m in ob.modifiers if m.type == "ARMATURE"]:
        ob.modifiers.remove(md)
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    names = sorted(W)
    M = np.stack([W[b] for b in names], 1)
    M[M <= 1e-3] = 0.0
    M = M / M.sum(1, keepdims=True)
    M = np.round(M, 3)
    M[np.arange(len(M)), M.argmax(1)] += 1.0 - M.sum(1)         # the rounding residual onto the largest
    M = np.round(M, 3)
    for b, w in zip(names, M.T):
        keep = w > 0.0
        if not keep.any():
            continue
        vg = ob.vertex_groups.new(name=b)
        for wv in np.unique(w[keep]):
            vg.add(np.nonzero(keep & (w == wv))[0].tolist(), float(wv), "REPLACE")
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = ao
    ob.parent = ao
    ob.matrix_parent_inverse = Matrix.Identity(4)
    return [b for b in names if (W[b] > 1e-3).any()]


def weight_stats(ob):
    me = ob.data
    n = np.zeros(len(me.vertices), np.int32)
    tot = np.zeros(len(me.vertices))
    for v in me.vertices:
        for g in v.groups:
            if g.weight > 1e-4:
                n[v.index] += 1
                tot[v.index] += g.weight
    return dict(max_influences=int(n.max()), unweighted=int((n == 0).sum()),
                weight_sum_min=round(float(tot.min()), 4), weight_sum_max=round(float(tot.max()), 4))


# ----------------------------------------------------------------------------- checks

def evaluated(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    e = ob.evaluated_get(dg)
    me = e.to_mesh()
    V = np.array([v.co[:] for v in me.vertices])
    M = np.array(ob.matrix_world)
    V = V @ M[:3, :3].T + M[:3, 3]
    e.to_mesh_clear()
    return V


def pose_jaw(ao, deg):
    pb = ao.pose.bones["Jaw"]
    pb.rotation_mode = "QUATERNION"
    pb.rotation_quaternion = Euler((math.radians(deg), 0, 0), "XYZ").to_quaternion()
    bpy.context.view_layer.update()


def jaw_check(ao, jaw_ob, facts):
    """The game lower jaw at V17 C's jaw positions against V17 C's own rig posing the high-detail lower jaw."""
    kinds = ("objects", "meshes", "armatures", "actions", "materials", "images", "node_groups", "textures")
    before = {k: set(getattr(bpy.data, k)) for k in kinds}
    with bpy.data.libraries.load(CM.HD, link=False) as (src, dst):
        dst.objects = ["Mandible_HD", CM.HD_RIG]
    sc = bpy.context.scene
    hd = {o.name: o for o in dst.objects}
    for o in hd.values():
        sc.collection.objects.link(o)
    hrig = hd[CM.HD_RIG]
    order, pc = pieces_of(jaw_ob)
    mi = [i for i, p in enumerate(order) if p["name"] == "Mandible"][0]
    sel = pc == mi
    out = {}
    for nm, d in facts["jaw_actions_about_local_x"].items():
        sc.frame_set(d["frame"])
        bpy.context.view_layer.update()
        Vh = evaluated(hd["Mandible_HD"])
        me = hd["Mandible_HD"].data
        me.calc_loop_triangles()
        T = [tuple(t.vertices) for t in me.loop_triangles]
        bvh = BVHTree.FromPolygons([Vector(p) for p in Vh], T)
        pose_jaw(ao, d["degrees"])
        Vg = evaluated(jaw_ob)[sel]
        dist = np.array([bvh.find_nearest(Vector(p))[3] for p in Vg[::3]])
        # and with the opposite sign, to show the sign is the right one
        pose_jaw(ao, -d["degrees"])
        Vw = evaluated(jaw_ob)[sel]
        dw = np.array([bvh.find_nearest(Vector(p))[3] for p in Vw[::3]])
        out[nm] = dict(degrees=d["degrees"], median_mm=round(float(np.median(dist)) * 1000, 2), p95_mm=round(float(np.percentile(dist, 95)) * 1000, 2),
                       opposite_sign_median_mm=round(float(np.median(dw)) * 1000, 2))
    pose_jaw(ao, 0.0)
    sc.frame_set(1)
    for k in kinds:                                 # nothing of V17 C's file stays in the game model
        coll = getattr(bpy.data, k)
        for d in [d for d in coll if d not in before[k]]:
            coll.remove(d)
    return out


def winding(Vm, Tm, P, chunk=64):
    A0, B0, C0 = Vm[Tm[:, 0]], Vm[Tm[:, 1]], Vm[Tm[:, 2]]
    out = np.zeros(len(P))
    for s in range(0, len(P), chunk):
        p = np.asarray(P[s:s + chunk])[:, None, :]
        A, B, C = A0[None] - p, B0[None] - p, C0[None] - p
        a, b, c = np.linalg.norm(A, axis=2), np.linalg.norm(B, axis=2), np.linalg.norm(C, axis=2)
        num = np.einsum('kij,kij->ki', A, np.cross(B, C))
        den = a * b * c + np.einsum('kij,kij->ki', A, B) * c + np.einsum('kij,kij->ki', B, C) * a + np.einsum('kij,kij->ki', C, A) * b
        out[s:s + chunk] = 2 * np.arctan2(num, den).sum(1) / (4 * np.pi)
    return out


def jaw_into_torso(ao, jaw_ob, torso_ob, deg):
    """How deep (cm) the lower jaw's vertices reach inside the torso with the jaw open `deg`, and how many."""
    order, pc = pieces_of(jaw_ob)
    rigid = np.isin(pc, [i for i, p in enumerate(order) if p["name"] != "CheekWalls"])
    pose_jaw(ao, deg)
    Vj = evaluated(jaw_ob)[rigid]
    Vt = evaluated(torso_ob)
    _, Tt = arrays(torso_ob.data)
    pose_jaw(ao, 0.0)
    lo, hi = Vt.min(0) - 0.01, Vt.max(0) + 0.01
    cand = np.nonzero(np.all((Vj > lo) & (Vj < hi), axis=1))[0]
    if not len(cand):
        return dict(vertices_inside=0, deepest_cm=0.0)
    ins = cand[winding(Vt, Tt, Vj[cand]) > 0.5]
    if not len(ins):
        return dict(vertices_inside=0, deepest_cm=0.0)
    bvh = BVHTree.FromPolygons([Vector(p) for p in Vt], [tuple(int(i) for i in t) for t in Tt])
    depth = np.array([bvh.find_nearest(Vector(p))[3] for p in Vj[ins]])
    return dict(vertices_inside=int(len(ins)), deepest_cm=round(float(depth.max()) * 100, 2))


# ----------------------------------------------------------------------------- main

def main():
    t0 = time.time()
    facts = json.load(open(os.path.join(CM.ANALYSIS, "hd_rig.json")))
    bpy.ops.wm.open_mainfile(filepath=CM.MESHES_BLEND)
    sc = bpy.context.scene
    coll = bpy.data.collections["GreenStalkerV17_Game"]
    low = {g: bpy.data.objects[RIG.MESHES[g]] for g in RIG.GROUPS}
    # ---- materials
    for g in TEXTURED:
        low[g].data.materials.clear()
        low[g].data.materials.append(game_material(g))
    low["Eyes"].data.materials.clear()
    low["Eyes"].data.materials.append(eyes_material())
    # ---- skeleton (metres while building)
    head_rig = {k: facts[k] for k in ("Neck", "Head", "Jaw", "LeftEye", "RightEye")}
    blist = RIG.bones(head_rig)
    ao = RIG.build_armature(blist)
    for c in ao.users_collection:
        c.objects.unlink(ao)
    coll.objects.link(ao)
    ao.data.pose_position = "POSE"
    report = dict(meshparts={}, bones=[], checks={})
    # ---- skin: everything but the torso first (the throat share needs the lower jaw)
    jaw_order, jaw_pc = pieces_of(low["Jaw"])
    Vj, _ = arrays(low["Jaw"].data)
    jaw_V = Vj[np.isin(jaw_pc, [i for i, p in enumerate(jaw_order) if p["name"] in ("Mandible", "GumLower")])]
    for g in RIG.GROUPS:
        if g == "Torso":
            continue
        apply_skin(low[g], ao, weights(low[g], facts))
    # the throat: the fully opened jaw against the torso, without and with the share
    apply_skin(low["Torso"], ao, weights(low["Torso"], facts))
    full = max(d["degrees"] for d in facts["jaw_actions_about_local_x"].values())
    report["checks"]["jaw_into_torso_without_throat_share"] = jaw_into_torso(ao, low["Jaw"], low["Torso"], full)
    apply_skin(low["Torso"], ao, weights(low["Torso"], facts, jaw_V=jaw_V))
    report["checks"]["jaw_into_torso_with_throat_share"] = jaw_into_torso(ao, low["Jaw"], low["Torso"], full)
    report["checks"]["throat"] = THROAT
    log("jaw into torso at", full, "degrees:", report["checks"]["jaw_into_torso_without_throat_share"], "->",
        report["checks"]["jaw_into_torso_with_throat_share"])
    report["checks"]["jaw_positions_vs_v17c_rig"] = jaw_check(ao, low["Jaw"], facts)
    log("jaw positions against V17 C's rig:", report["checks"]["jaw_positions_vs_v17c_rig"])
    for g in RIG.GROUPS:
        ob = low[g]
        me = ob.data
        V, _ = arrays(me)
        bones = sorted({vg.name for vg in ob.vertex_groups})
        report["meshparts"][ob.name] = dict(triangles=len(me.polygons), vertices=len(me.vertices),
                                            pieces=[p["name"] for p in json.loads(ob["pieces"])], bones=bones,
                                            weights=weight_stats(ob), uv=CM.uv_stats(me),
                                            lowest_z_m=round(float(V[:, 2].min()), 4))
        log(f"  {ob.name}: {len(me.polygons):,} triangles, bones {bones}, {report['meshparts'][ob.name]['weights']}")
    # ---- studs, transforms at identity
    Sm = Matrix.Scale(1.0 / STUD, 4)
    for ob in low.values():
        ob.data.transform(Sm)
        ob.data.update()
    ao.data.transform(Sm)
    sc.unit_settings.system = "NONE"
    sc.unit_settings.scale_length = 1.0
    sc.render.fps = 30
    ao["stud_m"] = STUD
    ao["note"] = (f"Green Stalker V17 final game rig (V17 option C, L4 + L1). Units: studs (1 stud = {STUD} m). Rest pose: "
                  "standing, hunched, head thrust forward, arms hanging, mouth slightly parted (V17 C's own rest).")
    for ob in list(low.values()) + [ao]:
        assert np.allclose(np.array(ob.matrix_world), np.eye(4)), ob.name
    zs = np.concatenate([arrays(ob.data)[0][:, 2] for ob in low.values()])
    report["height_studs"] = round(float(zs.max() - zs.min()), 3)
    report["height_m"] = round(float(zs.max() - zs.min()) * STUD, 3)
    report["lowest_z_studs"] = round(float(zs.min()), 4)
    report["bones"] = [dict(name=b.name, parent=b.parent.name if b.parent else None, head_studs=[round(v, 4) for v in b.head_local],
                            tail_studs=[round(v, 4) for v in b.tail_local], length_studs=round(b.length, 4),
                            x_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[0]],
                            y_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[1]],
                            z_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[2]]) for b in ao.data.bones]
    report["triangles_total"] = int(sum(v["triangles"] for v in report["meshparts"].values()))
    # ---- clips
    import gs17f_anim as GA
    report["clips"] = GA.make_actions(ao)
    for o in list(bpy.data.objects):
        if o.name not in {ob.name for ob in low.values()} | {ao.name}:
            bpy.data.objects.remove(o)
    CM.save_json("game_model.json", report)
    bpy.ops.wm.save_as_mainfile(filepath=CM.GAME, compress=True)
    bpy.ops.file.make_paths_relative()            # the maps as ../textures/..., from the saved file's own folder
    bpy.ops.wm.save_mainfile(compress=True)
    report["texture_paths"] = sorted({im.filepath for im in bpy.data.images if im.filepath})
    CM.save_json("game_model.json", report)
    log(f"saved {CM.GAME}: {report['triangles_total']:,} triangles, height {report['height_studs']} studs ({report['height_m']} m), "
        f"{len(ao.data.bones)} bones ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
