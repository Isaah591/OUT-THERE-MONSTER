"""Plays the exported clip on the character FBX and compares it with the .blend, every vertex on every frame.

    python verify.py <GreenStalkerV17.fbx> <clip.fbx> <file.blend> <out.json>
"""
import json, os, sys
import numpy as np
import bpy, addon_utils
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumpscare as J

addon_utils.enable("io_scene_fbx")
ARM, LAST = "GreenStalkerV17", 27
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
    act = bpy.data.actions["JumpscareV2"]
    assign(ao, None)
    for p in ao.pose.bones:
        p.matrix_basis.identity(); p.rotation_quaternion = (1, 0, 0, 0); p.location = (0, 0, 0)
    bpy.context.view_layer.update()
    rest = {n: verts(o) for n, o in meshes().items()}
    ref = frames(ao, act)
    W, U = {n: weights(o) for n, o in meshes().items()}, {n: uvs(o) for n, o in meshes().items()}
    bones = {b.name: (b.parent.name if b.parent else None, np.array(b.matrix_local)) for b in ao.data.bones}
    mv = lambda a, b: max(float(np.linalg.norm(a[n] - b[n], axis=1).max()) for n in rest) * STUD_MM
    MM, N = STUD_MM, LAST
    vg = lambda n, g: [x.index for x in bpy.data.objects[f"{ARM}_{n}"].data.vertices if bpy.data.objects[f"{ARM}_{n}"].vertex_groups[x.groups[0].group].name == g]
    go = np.array([[0, -J.travel(f), 0] for f in range(N + 1)])           # what the game adds
    low = {}
    for s in ("Left", "Right"):
        i = np.array(vg(s + "Leg", s + "Foot"))
        i = i[rest[f"{ARM}_{s}Leg"][i][:, 2] < 0.5]
        p = np.array([f[f"{ARM}_{s}Leg"][i] for f in ref]) + go[:, None]
        low[s] = p[:, :, 2].min(1) * MM
        still = [f for f in range(N) if (f + 1 <= J.LAUNCH - 1 or f >= 9)]
        R[f"{s} foot: slips on the ground before the launch and in the final hold, mm per frame"] = max(float(np.linalg.norm(p[f + 1] - p[f], axis=1).max()) for f in still) * MM
        R[f"{s} foot: carried forward studs"] = round(float(p[0, :, 1].mean() - p[-1, :, 1].mean()), 2)
    R["highest either foot gets off the ground, cm"] = round(float(max(low["Left"].max(), low["Right"].max())) / 10, 1)
    ok["no jump: the feet stay within 10 cm of the ground"] = R["highest either foot gets off the ground, cm"] < 10
    ok["the left foot lands exactly on the impact"] = low["Left"][J.IMPACT - 1] > 5 and low["Left"][J.IMPACT] < 0.1
    ok["nothing goes through the floor"] = min(f[n][:, 2].min() for f in ref for n in rest) * MM > -0.1
    face = np.array([f[f"{ARM}_Head"] for f in ref])
    cam = np.array([J.camera(f) for f in range(N + 1)])
    near = [float((face[f] - cam[f])[:, 1].min()) for f in range(N + 1)]              # nearest tooth or bone, studs in front of the camera
    R["nearest part of the face to the camera, studs: start, launch, impact, closest, end"] = [round(near[f], 2) for f in (0, J.LAUNCH, J.IMPACT)] + [round(min(near), 2), round(near[-1], 2)]
    ok["the face stops right in front of the camera and never passes through it"] = 0.25 < min(near) < 1.0
    every = np.concatenate([np.concatenate([f[n] for n in rest])[None] for f in ref])
    R["nearest surface to the camera point, studs"] = round(float(min(np.linalg.norm(every[f] - cam[f], axis=1).min() for f in range(N + 1))), 2)
    ok["nothing touches the camera"] = R["nearest surface to the camera point, studs"] > 0.25
    def at(f):
        bpy.context.scene.frame_set(f)
        return ao.pose.bones["Neck"].matrix.translation.copy(), ao.pose.bones["LowerTorso"].matrix.translation.copy()
    head = np.array([f[f"{ARM}_Head"].mean(0) for f in ref]) + go
    hip = []
    for f in range(N + 1):
        bpy.context.scene.frame_set(f)
        hip.append(ao.pose.bones["LowerTorso"].matrix.translation.z)
    R["hips sink below the standing height during the attack, cm"] = round((hip[0] - min(hip)) * MM / 10, 1)
    ok["no crouch: the hips stay within 5 cm of the standing height"] = R["hips sink below the standing height during the attack, cm"] < 5
    lean = [float(np.degrees(np.arctan2(-(p.y - q.y), p.z - q.z))) for f in (0, J.IMPACT, N) for p, q in [at(f)]]
    R["lean of the body from hips to neck, degrees: start, impact, end"] = [round(x) for x in lean]
    gap = near[0] - near[J.IMPACT]
    R["share of the approach made by the model's travel"] = round(J.TRAVEL / gap, 2)
    ok["the travel, not the bending, does most of the approach"] = J.TRAVEL / gap > 0.75
    ok["ends at its closest: never draws back"] = near[-1] <= min(near) + 1e-3
    sp = np.linalg.norm(np.diff(head, axis=0), axis=1) * MM / 1000 * 30
    R["head speed m/s: before the launch, fastest, two frames after the impact"] = [round(float(sp[:J.LAUNCH].max()), 2), round(float(sp.max()), 1), round(float(sp[J.IMPACT + 1]), 2)]
    ok["slow, then very fast, then stopped"] = sp.max() > 10 and sp[:J.LAUNCH].max() < 1.5 and sp[J.IMPACT + 1] < 3
    moved = {n[len(ARM) + 1:]: round(max(float(np.linalg.norm(ref[f][n] - ref[J.LAUNCH][n], axis=1).max()) for f in range(J.LAUNCH, J.IMPACT + 1)) * MM / 10) for n in rest}
    R["furthest any point of each part moves in the rush, without the travel, cm"] = moved
    ok["every part of the body takes part"] = min(moved.values()) > 20
    # the file itself
    R["clip"] = c = curves(clip)
    ok["one animation, exactly 0.0 to 0.9 s"] = len(c["takes"]) == 1 and abs(c["start_s"]) < 1e-6 and abs(c["end_s"] - 0.9) < 1e-6
    ok["a key on every frame (28)"] = c["keys_per_curve"] == [28]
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
        ok[f"{which}: the clip on the character FBX matches the .blend on all 28 frames"] = max(e) < 0.5 and len(got) == 1
    R["checks"] = {k: bool(v) for k, v in ok.items()}
    json.dump(R, open(out, "w"), indent=1)
    for k, v in ok.items():
        print("PASS" if v else "FAIL", k)
    print(json.dumps({k: v for k, v in R.items() if k != "checks"}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
