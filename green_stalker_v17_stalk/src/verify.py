"""Plays the exported clip on the character FBX and compares it with the .blend, every vertex on every frame.

    python verify.py <GreenStalkerV17.fbx> <clip.fbx> <file.blend> <out.json>
"""
import json, os, sys
import numpy as np
import bpy, addon_utils

addon_utils.enable("io_scene_fbx")
ARM, LAST = "GreenStalkerV17", 60
STUD_MM = 280.0


def verts(ob):
    e = ob.evaluated_get(bpy.context.evaluated_depsgraph_get())
    me = e.to_mesh()
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    M = np.array(e.matrix_world)
    e.to_mesh_clear()
    return co.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]


def assign(ao, act):
    if ao.animation_data is None:
        ao.animation_data_create()
    ao.animation_data.action = act
    if act is not None and ao.animation_data.action_slot is None:
        ao.animation_data.action_slot = act.slots[0]


def meshes():
    return {o.name: o for o in bpy.data.objects if o.type == "MESH"}


def frames(ao, act):
    sc, out = bpy.context.scene, []
    assign(ao, act)
    for f in range(LAST + 1):
        sc.frame_set(f)
        out.append({n: verts(o) for n, o in meshes().items()})
    return out


def weights(ob):
    return {(v.index, ob.vertex_groups[g.group].name): g.weight for v in ob.data.vertices for g in v.groups if g.weight > 0}


def uvs(ob):
    a = np.zeros(len(ob.data.loops) * 2)
    ob.data.uv_layers.active.data.foreach_get("uv", a)
    return a


def imp(which, path):
    before = set(bpy.data.objects)
    if which == "python importer":
        bpy.ops.import_scene.fbx(filepath=path, anim_offset=0.0)
    else:
        bpy.ops.wm.fbx_import(filepath=path, anim_offset=0.0) if "anim_offset" in bpy.ops.wm.fbx_import.get_rna_type().properties else bpy.ops.wm.fbx_import(filepath=path)
    return [o for o in bpy.data.objects if o not in before]


def curves(path):
    from io_scene_fbx import parse_fbx
    root, ver = parse_fbx.parse(path)
    objs = next(e for e in root.elems if e.id == b"Objects")
    con = [(c.props[1], c.props[2]) for c in next(e for e in root.elems if e.id == b"Connections").elems if c.props[0] in (b"OO", b"OP")]
    up = {}
    for c, p in con:
        up.setdefault(c, []).append(p)
    nm = {e.props[0]: (e.id, e.props[1].split(b"\x00")[0].decode()) for e in objs.elems}
    T = 46186158000
    bones, tmin, tmax, keys = set(), 1e9, -1e9, set()
    for e in objs.elems:
        if e.id == b"AnimationCurve":
            t = np.asarray(next(x for x in e.elems if x.id == b"KeyTime").props[0]) / T
            tmin, tmax = min(tmin, t[0]), max(tmax, t[-1]); keys.add(len(t))
            for node in up[e.props[0]]:
                bones |= {nm[m][1] for m in up[node] if m in nm and nm[m][0] == b"Model"}
    return dict(version=ver, takes=[n for i, n in nm.values() if i == b"AnimationStack"], start_s=float(tmin), end_s=float(tmax),
                keys_per_curve=sorted(keys), bones=sorted(bones), meshes=sum(1 for i, _ in nm.values() if i == b"Geometry"))


def main(char, clip, blend, out):
    R, ok = {}, {}
    # the .blend
    bpy.ops.wm.open_mainfile(filepath=blend)
    ao = bpy.data.objects[ARM]
    act = bpy.data.actions["Stalk"]
    assign(ao, None)
    for p in ao.pose.bones:
        p.matrix_basis.identity(); p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)
    bpy.context.view_layer.update()
    rest = {n: verts(o) for n, o in meshes().items()}
    ref = frames(ao, act)
    W, U = {n: weights(o) for n, o in meshes().items()}, {n: uvs(o) for n, o in meshes().items()}
    bones = {b.name: (b.parent.name if b.parent else None, np.array(b.matrix_local)) for b in ao.data.bones}
    mv = lambda a, b: max(float(np.linalg.norm(a[n] - b[n], axis=1).max()) for n in rest) * STUD_MM
    MM = STUD_MM
    grp = lambda n, g: [v.index for v in bpy.data.objects[f"{ARM}_{n}"].data.vertices if any(bpy.data.objects[f"{ARM}_{n}"].vertex_groups[x.group].name == g for x in v.groups)]
    R["first_frame_from_rest_mm"] = mv(ref[0], rest)
    ok["starts exactly at the stationary pose"] = R["first_frame_from_rest_mm"] < 0.01
    lf, rf = grp("LeftLeg", "LeftFoot"), grp("RightLeg", "RightFoot")
    L = np.array([f[f"{ARM}_LeftLeg"][lf] for f in ref]); Q = np.array([f[f"{ARM}_RightLeg"][rf] for f in ref])
    R["planted_foot_moves_mm"] = float(np.linalg.norm(L - L[0], axis=2).max()) * MM
    ok["planted foot never slides"] = R["planted_foot_moves_mm"] < 0.1
    low = Q[:, :, 2].min(1) * MM
    R["dragged_foot_lowest_mm_by_frame"] = [round(float(v), 1) for v in low]
    ok["dragged foot never sinks into the floor (1 mm)"] = low.min() > -1.0
    ok["dragged foot ends flat on the floor"] = abs(low[-1]) < 0.1 and abs(np.ptp(Q[-1][:, 2] - Q[0][:, 2])) * MM < 0.1
    step = -(Q[:, :, 1].mean(1))
    ok["dragged foot never goes back"] = float(np.diff(step).min()) * MM > -1.0
    R["step_cm"] = float(step[-1] - step[0]) * MM / 10
    H = np.array([f[f"{ARM}_Head"][grp("Head", "Head")].mean(0) for f in ref]) * MM / 10          # cm
    d = np.diff(H, axis=0)
    R["face_forward_cm_by_frame"] = [round(float(H[0, 1] - h[1]), 2) for h in H]
    R["face_down_cm"], R["face_side_cm"] = float(H[0, 2] - H[-1, 2]), float(np.abs(H[:, 0] - H[0, 0]).max())
    sp = np.linalg.norm(d, axis=1) * 30
    R["head_top_speed_cm_s"], R["head_largest_speed_change_cm_s_per_frame"] = float(sp.max()), float(np.abs(np.diff(sp)).max())
    ok["head never moves back"] = float((-d[:, 1]).min()) > -1e-3
    turn = np.sign(np.diff(sp)) * (np.abs(np.diff(sp)) > 0.6)
    turn = turn[turn != 0]
    R["head_speed_reversals"] = int((np.diff(turn) != 0).sum())
    ok["head: one smooth rise and fall of speed, no twitch"] = R["head_speed_reversals"] <= 1
    ok["ends settled (under 1 mm in the last two frames)"] = mv(ref[-1], ref[-3]) < 1.0
    ok["ends leaning forward, face at least 30 cm closer"] = R["face_forward_cm_by_frame"][-1] > 30
    for p in (0,):
        ry, face, eyes = {b.name: b.matrix_local.to_quaternion() for b in ao.data.bones}, [], []
        for f in range(LAST + 1):
            bpy.context.scene.frame_set(f)
            t = {b: ao.pose.bones[b].matrix.to_quaternion() @ ry[b].inverted() for b in ("Head", "LeftEye", "RightEye")}
            n = t["Head"].to_matrix()
            face.append(abs(np.degrees(np.arctan2(n[0][1], n[1][1]))))
            eyes.append(max(np.degrees(2 * np.arccos(min(1.0, abs(t[e].w)))) for e in ("LeftEye", "RightEye")))
    R["face_turned_from_player_deg"], R["eyes_off_player_deg"] = float(max(face)), float(max(eyes))
    ok["face never turns from the player (2 degrees)"] = max(face) < 2
    ok["eyes never leave the player"] = max(eyes) < 0.1
    # the file itself
    R["clip"] = c = curves(clip)
    ok["one animation, exactly 0.0 to 2.0 s"] = len(c["takes"]) == 1 and abs(c["start_s"]) < 1e-6 and abs(c["end_s"] - 2) < 1e-6
    ok["a key on every frame (61)"] = c["keys_per_curve"] == [61]
    ok["Root carries no curves (the game moves the monster)"] = "Root" not in c["bones"]
    # played on the character FBX, by two independent readers
    for which in ("python importer", "ufbx importer"):
        bpy.ops.wm.read_factory_settings(use_empty=True)
        bpy.context.scene.render.fps = 30
        ch = [o for o in imp(which, char) if o.type == "ARMATURE"][0]
        ms = meshes()
        if which == "python importer":
            ok["character FBX and .blend: same 20 bones"] = {b.name: b.parent.name if b.parent else None for b in ch.data.bones} == {k: v[0] for k, v in bones.items()}
            ok["character FBX and .blend: same rest mesh"] = mv({n: verts(o) for n, o in ms.items()}, rest) < 0.01
            ok["character FBX and .blend: same skin weights"] = all(set(weights(ms[n])) == set(W[n]) and max(abs(v - W[n][k]) for k, v in weights(ms[n]).items()) < 1e-5 for n in W)
            ok["character FBX and .blend: same UVs"] = all(np.abs(uvs(ms[n]) - U[n]).max() < 1e-5 for n in U)
        old = set(bpy.data.actions)
        an = [o for o in imp(which, clip) if o.type == "ARMATURE"][0]
        got = [a for a in bpy.data.actions if a not in old]
        assign(an, None)
        fr = frames(ch, got[0])
        e = [mv(a, b) for a, b in zip(fr, ref)]
        R[f"{which}: largest vertex error mm"] = max(e)
        R[f"{which}: actions"] = len(got)
        ok[f"{which}: the clip on the character FBX matches the .blend on all 61 frames"] = max(e) < 0.5 and len(got) == 1
    R["checks"] = {k: bool(v) for k, v in ok.items()}
    json.dump(R, open(out, "w"), indent=1)
    for k, v in ok.items():
        print("PASS" if v else "FAIL", k)
    print(json.dumps({k: v for k, v in R.items() if k != "checks"}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
