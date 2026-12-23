"""Plays the exported clip on the character FBX and compares it with the .blend, every vertex on every frame.

    python verify.py <GreenStalkerV17.fbx> <clip.fbx> <file.blend> <out.json>
"""
import json, os, sys
import numpy as np
import bpy, addon_utils

addon_utils.enable("io_scene_fbx")
ARM, LAST = "GreenStalkerV17", 96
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
    act = bpy.data.actions["StalkWalk"]
    assign(ao, None)
    for p in ao.pose.bones:
        p.matrix_basis.identity(); p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)
    bpy.context.view_layer.update()
    rest = {n: verts(o) for n, o in meshes().items()}
    ref = frames(ao, act)
    W, U = {n: weights(o) for n, o in meshes().items()}, {n: uvs(o) for n, o in meshes().items()}
    bones = {b.name: (b.parent.name if b.parent else None, np.array(b.matrix_local)) for b in ao.data.bones}
    mv = lambda a, b: max(float(np.linalg.norm(a[n] - b[n], axis=1).max()) for n in rest) * STUD_MM
    MM, V = STUD_MM, 3.2 / LAST                       # the ground moves V studs per frame
    vg = lambda n, g: [x.index for x in bpy.data.objects[f"{ARM}_{n}"].data.vertices if bpy.data.objects[f"{ARM}_{n}"].vertex_groups[x.groups[0].group].name == g]
    world = np.array([[0, -V * f, 0] for f in range(LAST + 1)])
    N = LAST
    feet = {}
    for s in ("Left", "Right"):
        i = np.array(vg(s + "Leg", s + "Foot"))
        i = i[rest[f"{ARM}_{s}Leg"][i][:, 2] < 0.5]
        feet[s] = np.array([f[f"{ARM}_{s}Leg"][i] for f in ref]) + world[:, None]
    low = {s: feet[s][:, :, 2].min(1) * MM for s in feet}
    flat = {s: (feet[s][:, :, 2].mean(1) - rest_mean) * MM < 0.5 for s in feet for rest_mean in [min(feet[s][:, :, 2].mean(1))]}
    for s in feet:
        c = np.array([feet[s][f][np.argsort(feet[s][f][:, 2])[:12]].mean(0) for f in range(N + 1)]) * MM
        g = [f for f in range(N) if flat[s][f] and flat[s][f + 1]]
        slip = max(float(np.linalg.norm(feet[s][f + 1] - feet[s][f], axis=1).max()) for f in g) * MM
        air = low[s] > 1.0
        R[f"{s}: lifts cm"], R[f"{s}: frames in the air"], R[f"{s}: frames flat on the ground"] = round(float(low[s].max()) / 10, 1), int(air[:N].sum()), int(flat[s][:N].sum())
        R[f"{s}: planted foot slips mm per frame"] = slip
        ok[f"{s} foot clearly lifts (over 15 cm)"] = low[s].max() > 150
        ok[f"{s} foot is planted flat and does not slip (0.1 mm)"] = slip < 0.1 and len(g) > 30
        # over the whole loop the foot has gone forward by one stride
        m = feet[s].mean(1)
        R[f"{s}: carried forward cm"] = round(float(m[0, 1] - m[-1, 1]) * MM / 10, 1)
    ok["each foot is carried forward 89.6 cm (3.2 studs) per loop"] = all(abs(R[f"{s}: carried forward cm"] - 89.6) < 0.1 for s in feet)
    ok["nothing goes through the floor"] = min(f[n][:, 2].min() for f in ref for n in rest) * MM > -0.1
    ok["one foot is always on the ground"] = all(min(low["Left"][f], low["Right"][f]) < 0.1 for f in range(N))
    both = sum(1 for f in range(N) if max(low["Left"][f], low["Right"][f]) < 0.1)
    R["frames with both feet on the ground"] = both
    piv = []
    for f in range(LAST + 1):
        bpy.context.scene.frame_set(f)
        pb = ao.pose.bones
        ry = {b: ao.data.bones[b].matrix_local.to_quaternion() for b in ("Head", "LeftEye", "RightEye", "UpperTorso")}
        t = {b: (pb[b].matrix.to_quaternion() @ ry[b].inverted()).to_matrix() for b in ry}
        q = {b: pb[b].matrix.to_quaternion() @ ry[b].inverted() for b in ry}
        piv.append([pb["LowerTorso"].matrix.translation.x, -pb["LowerTorso"].matrix.translation.y + V * f, pb["LowerTorso"].matrix.translation.z,
                    np.degrees(np.arctan2(t["Head"][0][1], t["Head"][1][1])), np.degrees(np.arctan2(t["UpperTorso"][0][1], t["UpperTorso"][1][1])),
                    max(np.degrees(2 * np.arccos(min(1.0, abs(q[e].w)))) for e in ("LeftEye", "RightEye")),
                    pb["Head"].matrix.translation.x])
    piv = np.array(piv)
    x = piv[:, 0] * MM / 10
    R["hips over the right leg while the left foot is up cm"] = round(float(-x[np.argmax(low["Left"])]), 1)
    R["hips over the left leg while the right foot is up cm"] = round(float(x[np.argmax(low["Right"])]), 1)
    ok["hips shift over the leg that carries the weight"] = min(R["hips over the right leg while the left foot is up cm"], R["hips over the left leg while the right foot is up cm"]) > 5
    sp = np.diff(piv[:, 1]) * MM / 10 * 30
    R["body speed cm/s: slowest, fastest"] = [round(float(sp.min()), 1), round(float(sp.max()), 1)]
    R["body rises and drops cm"] = round(float(np.ptp(piv[:, 2])) * MM / 10, 1)
    ok["the body never moves backward"] = sp.min() > 0
    R["chest turns deg"] = [round(float(piv[:, 4].min()), 1), round(float(piv[:, 4].max()), 1)]
    R["face_turned_from_player_deg"], R["eyes_off_player_deg"] = float(np.abs(piv[:, 3]).max()), float(piv[:, 5].max())
    ok["face never turns from the player (2 degrees)"] = R["face_turned_from_player_deg"] < 2
    ok["eyes never leave the player"] = R["eyes_off_player_deg"] < 0.1
    R["last_frame_from_first_mm"] = mv(ref[-1], ref[0])
    ok["loops: the last frame is the first"] = R["last_frame_from_first_mm"] < 0.01
    jolt = {}
    for n in rest:
        A = np.array([ref[f % N][n] for f in range(N)])
        jolt[n] = np.linalg.norm(np.roll(A, -1, 0) - 2 * A + np.roll(A, 1, 0), axis=2).max(1) * MM
    R["largest change of speed mm/frame, by part"] = {n[len(ARM) + 1:]: [round(float(j.max()), 1), int(j.argmax())] for n, j in jolt.items()}
    R["change of speed at the loop's seam mm/frame"] = {n[len(ARM) + 1:]: round(float(j[0]), 1) for n, j in jolt.items()}
    ok["no jolt at the loop's seam"] = all(j[0] <= np.percentile(j, 90) + 1e-6 for j in jolt.values())
    # the file itself
    R["clip"] = c = curves(clip)
    ok["one animation, exactly 0.0 to 3.2 s"] = len(c["takes"]) == 1 and abs(c["start_s"]) < 1e-6 and abs(c["end_s"] - 3.2) < 1e-6
    ok["a key on every frame (97)"] = c["keys_per_curve"] == [97]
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
        ok[f"{which}: the clip on the character FBX matches the .blend on all 97 frames"] = max(e) < 0.5 and len(got) == 1
    R["checks"] = {k: bool(v) for k, v in ok.items()}
    json.dump(R, open(out, "w"), indent=1)
    for k, v in ok.items():
        print("PASS" if v else "FAIL", k)
    print(json.dumps({k: v for k, v in R.items() if k != "checks"}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
