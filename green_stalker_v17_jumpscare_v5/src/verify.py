"""Plays the exported clip on the character FBX and compares it with the .blend, every vertex on every frame.

    python verify.py <GreenStalkerV17.fbx> <clip.fbx> <file.blend> <out.json>
"""
import json, math, os, sys
import numpy as np
import bpy, addon_utils
from mathutils import Vector
from mathutils.bvhtree import BVHTree
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumpscare as J

addon_utils.enable("io_scene_fbx")
ARM, LAST = "GreenStalkerV17", 42
STUD_MM = 280.0
THRUST = 32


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


def ref_part(n):
    return n, None


def main(char, clip, blend, out):
    R, ok = {}, {}
    # the .blend
    bpy.ops.wm.open_mainfile(filepath=blend)
    ao = bpy.data.objects[ARM]
    act = bpy.data.actions["JumpscareV5"]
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
        moving = lambda f: any(J.val(s + "Foot", c, f) != J.val(s + "Foot", c, f + 1) for c in ("ahead", "up", "out", "pitch"))
        R[f"{s} foot: slips while it is planted, mm per frame"] = round(max(float(np.linalg.norm(p[f + 1] - p[f], axis=1).max()) for f in range(N) if not moving(f)) * MM, 3)
        ok[f"the {s.lower()} foot does not slide while it is planted"] = R[f"{s} foot: slips while it is planted, mm per frame"] < 1
    ok["the left foot lands exactly on the impact"] = low["Left"][J.IMPACT - 1] > 5 and low["Left"][J.IMPACT] < 0.1
    ok["the right foot stamps down exactly on the final slam"] = low["Right"][THRUST - 1] > 5 and low["Right"][THRUST] < 0.1
    ok["no jump: one foot is always within 3 cm of the ground"] = max(min(low["Left"][f], low["Right"][f]) for f in range(N + 1)) < 30
    R["both feet at once: highest the lower one gets, cm"] = round(float(max(min(low["Left"][f], low["Right"][f]) for f in range(N + 1))) / 10, 1)
    ok["nothing goes through the floor"] = min(f[n][:, 2].min() for f in ref for n in rest) * MM > -0.1
    # the camera
    cam = np.array([J.camera(f) for f in range(N + 1)])
    face = [np.concatenate([ref[f][f"{ARM}_Head"], ref[f][f"{ARM}_Jaw"]]) - cam[f] for f in range(N + 1)]
    every = [np.concatenate([ref[f][n] for n in rest]) - cam[f] for f in range(N + 1)]
    lens = lambda f: (math.radians(J.CAM_PITCH[0] + (J.CAM_PITCH[1] - J.CAM_PITCH[0]) * J.share(f)), math.tan(math.radians(J.CAM_FOV[0] + (J.CAM_FOV[1] - J.CAM_FOV[0]) * J.share(f)) / 2))
    # the eyes: rays from the camera to every vertex of both pupils, against the whole monster
    names = [n for n in rest if n != f"{ARM}_Eyes"]
    tri, k = [], 0
    for n in names:
        me = bpy.data.objects[n].data
        me.calc_loop_triangles()
        tri += [tuple(v + k for v in x.vertices) for x in me.loop_triangles]
        k += len(me.vertices)
    pupil = {s: vg("Eyes", s + "Eye") for s in ("Left", "Right")}
    part, place, fill, off = [], [], [], []
    for f in range(N + 1):
        tree, c, (a, t) = BVHTree.FromPolygons([Vector(v) for n in names for v in ref[f][n]], tri), Vector(cam[f]), lens(f)
        flat = lambda q: np.stack([q[:, 0] / t, (q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)) / t], 1) / (q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a))[:, None]      # -1..1 is the height of the picture
        see = {}
        for s, i in pupil.items():
            v = ref[f][f"{ARM}_Eyes"][i]
            see[s] = np.mean([tree.ray_cast(c, (Vector(x) - c).normalized(), (Vector(x) - c).length - 0.004)[0] is None for x in v])
        part.append(list(see.values()))
        place.append([flat(ref[f][f"{ARM}_Eyes"][i] - cam[f]).mean(0) for i in pupil.values()])
        fill.append(np.ptp(flat(face[f])[:, 1]) / 2)
        off.append(math.hypot(J.val("gaze", "up", f), J.val("gaze", "side", f)))
    part, place = np.array(part), np.array(place)
    R["pupils: share of each that the camera sees, smallest on any frame (0.78 is all of it: the rest is its far side)"] = part.min(0).round(2).tolist()
    ok["both pupils are in plain view on every frame"] = part.min() >= 0.75
    R["pupils: where they are in the picture after the impact, left/right and down/up (-1..1 = its height)"] = [[round(float(g(place[J.IMPACT:, :, k])), 2) for g in (np.min, np.max)] for k in (0, 1)]
    ok["both pupils stay inside the picture"] = abs(place[J.IMPACT:, :, 0]).max() < 0.9 and abs(place[J.IMPACT:, :, 1]).max() < 0.95
    R["the face: height in picture heights after the impact, smallest and largest"] = [round(min(fill[J.IMPACT:]), 2), round(max(fill[J.IMPACT:]), 2)]
    gap = [float(np.mean([ref[f][f"{ARM}_Eyes"][:, 1].mean() - cam[f][1]])) for f in range(N + 1)]
    hits = [f for f in range(J.IMPACT, N + 1) if gap[f] < 1.1 and gap[f] <= gap[f - 1] and (f == N or gap[f] < gap[f + 1])]
    back = [max(gap[a:b]) for a, b in zip(hits, hits[1:])]
    R["the hits, on frames"], R["the eyes from the camera at each hit, studs"], R["and the furthest back between them"] = hits, [round(gap[f], 2) for f in hits], [round(b, 2) for b in back]
    R["face height at each hit, picture heights"] = [round(fill[f], 2) for f in hits]
    ok["at least six separate hits, and the face is taller than the picture at each"] = len(hits) >= 6 and min(fill[f] for f in hits) > 1
    ok["it really draws back between them (by at least 0.3 studs, three times by more than 1)"] = min(b - gap[f] for b, f in zip(back, hits)) > 0.3 and sum(b - gap[f] > 1 for b, f in zip(back, hits)) >= 3
    ok["uneven rhythm: the times between the hits are not all alike"] = len(set(np.diff(hits).tolist())) >= 3
    run = max(next((n for n in range(1, N + 1 - f) if abs(gap[f + n] - gap[f]) > 0.15), N - f) for f in range(J.IMPACT, N + 1))
    R["longest the face stays at one distance (within 0.15 studs) after the impact, frames"] = run
    ok["it does not pose: never at one distance for more than 3 frames"] = run <= 3
    R["the face: furthest it points away from the camera, degrees"] = round(max(off), 1)
    ok["the face never turns away from the camera (within 20 degrees)"] = max(off) < 20
    roll = np.array([J.val("skull", "roll", f) for f in range(J.IMPACT, N + 1)])
    R["head tilt after the impact, degrees"] = [float(roll.min().round(1)), float(roll.max().round(1))]
    ok["the head tilts with the body, 15 degrees at most"] = abs(roll).max() <= 15
    seen, teeth = [], []
    for f in range(N + 1):                                                            # depth of the nearest surface inside the picture
        a, t = lens(f)
        q = every[f]
        d, up = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)
        k = (d > 0) & (abs(q[:, 0]) < d * t * 16 / 9) & (abs(up) < d * t)
        seen.append(float(d[k].min()) if k.any() else 9.0)
        q = face[f]
        d, up = q[:, 1] * math.cos(a) + q[:, 2] * math.sin(a), q[:, 2] * math.cos(a) - q[:, 1] * math.sin(a)
        k = (d > 0) & (abs(q[:, 0]) < d * t * 16 / 9) & (abs(up) < d * t)
        teeth.append(float(d[k].min()))
    near = [float(x[:, 1].min()) for x in face]
    R["nearest part of the face to the camera, studs: start, impact, thrust, closest, end"] = [round(x, 2) for x in (near[0], near[J.IMPACT], near[THRUST], min(near), near[-1])]
    R["furthest the nearest part of the face ever is from the camera after the impact, studs"] = round(max(near[J.IMPACT:]), 2)
    R["nearest thing in the picture, studs deep: smallest, on frame"] = [round(min(seen), 2), int(np.argmin(seen))]
    R["nearest surface to the camera point, studs: smallest, on frame"] = min((round(float(np.linalg.norm(x, axis=1).min()), 2), f) for f, x in enumerate(every))
    R["nearest part of the face in the picture, studs deep: smallest, on frame"] = [round(min(teeth), 2), int(np.argmin(teeth))]
    ok["no part of the face in the picture is closer than 0.5 studs (Roblox may not draw nearer things)"] = min(teeth) >= 0.5
    ok["nothing touches the camera"] = R["nearest surface to the camera point, studs: smallest, on frame"][0] > 0.25
    ok["the face never passes the camera"] = min(near) > 0.25
    ok["ends with the face at its closest"] = near[-1] <= min(near) + 0.05
    ok["ends with the mouth wide open"] = J.val("Jaw", "x", N) == 60
    # the attack
    sets = {"skull": ref_part("Head"), "chest": ("Torso", rest[f"{ARM}_Torso"][:, 2] > 5.2), "left arm": ref_part("LeftArm"), "right arm": ref_part("RightArm"), "hips": ("Torso", rest[f"{ARM}_Torso"][:, 2] < 4.4)}
    track = {k: np.array([f[f"{ARM}_{o}"][m if m is not None else slice(None)] for f in ref]) + go[:, None] for k, (o, m) in sets.items()}
    speed = {k: np.linalg.norm(np.diff(t, axis=0), axis=2).mean(1) * MM / 1000 * 30 for k, t in track.items()}      # m/s, mean over the part
    ends = [b for b, _ in J.BEATS[1:]] + [N]
    beat = {n: {k: round(float(s[a:b].mean()), 1) for k, s in speed.items()} for (a, n), b in zip(J.BEATS, ends)}
    R["mean speed of each part in each beat, m/s"] = beat
    R["length of each beat, s"] = {n: round((b - a) / 30, 2) for (a, n), b in zip(J.BEATS, ends)}
    att = {n: v for n, v in beat.items() if n != "Standing"}
    ok["the whole upper body attacks: skull, chest and both arms above 1.2 m/s in every beat"] = min(v[k] for v in att.values() for k in ("skull", "chest", "left arm", "right arm")) > 1.2
    way = {k: t.mean(1)[J.IMPACT:] for k, t in track.items()}
    R["head, chest and hips after the impact, studs from side to side / up and down / to and fro"] = {k: [round(float(np.ptp(way[k][:, i])), 2) for i in (0, 2, 1)] for k in ("skull", "chest", "hips")}
    a, b = np.diff(way["skull"][:, 1]), np.diff(way["chest"][:, 1])
    R["head and chest go to and fro together (1 = exactly)"] = round(float(np.corrcoef(a, b)[0, 1]), 2)
    ok["head and chest lunge together"] = np.corrcoef(a, b)[0, 1] > 0.85 and np.ptp(way["chest"][:, 1]) > 0.5 * np.ptp(way["skull"][:, 1])
    ok["it lunges, it does not shake its head: to and fro is more than twice side to side"] = np.ptp(way["skull"][:, 1]) > 2 * np.ptp(way["skull"][:, 0])
    jaw = abs(np.diff([J.val("Jaw", "x", f) for f in range(J.IMPACT, N + 1)]))
    dead = "".join("s" if a < 0.25 and b < 0.8 else " " for a, b in zip(speed["skull"][J.IMPACT:], jaw))
    R["longest with neither the head (0.25 m/s) nor the jaw (0.8 degrees a frame) moving after the impact, frames"] = run = max(len(x) for x in dead.split(" "))
    ok["never holds a pose for more than 1 frame after the impact"] = run <= 1
    rush = speed["skull"][J.LAUNCH:J.IMPACT]
    R["skull speed at the end of the rush, m/s"] = round(float(rush.max()), 1)
    ok["still before the rush, then very fast"] = speed["skull"][:J.LAUNCH].max() < 0.01 and rush.max() > 12
    # the file itself
    R["clip"] = c = curves(clip)
    ok["one animation, exactly 0.0 to 1.4 s"] = len(c["takes"]) == 1 and abs(c["start_s"]) < 1e-6 and abs(c["end_s"] - 1.4) < 1e-6
    ok["a key on every frame (43)"] = c["keys_per_curve"] == [43]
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
        ok[f"{which}: the clip on the character FBX matches the .blend on all 43 frames"] = max(e) < 0.5 and len(got) == 1
    R["checks"] = {k: bool(v) for k, v in ok.items()}
    json.dump(R, open(out, "w"), indent=1)
    for k, v in ok.items():
        print("PASS" if v else "FAIL", k)
    print(json.dumps({k: v for k, v in R.items() if k != "checks"}))


if __name__ == "__main__":
    main(*sys.argv[1:5])
