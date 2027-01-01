"""python check.py <project .blend> <safe|fail> <out.json>      measures one ending on the real mesh, every frame, against the door of the Green Stalker's close call"""
import json, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import closecall as K
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from body import ARM, SIDES
blend, end, out = sys.argv[1:4]
S, sec = K.S, lambda f: round(f / 60, 3)
bpy.ops.wm.open_mainfile(filepath=blend)
sc, ao = bpy.context.scene, bpy.data.objects[ARM]
act = bpy.data.actions[{"safe": "ShutterA_PlayerWins", "fail": "ShutterB_MonsterWins"}[end]]
ao.animation_data.action, ao.animation_data.action_slot = act, act.slots[0]
ms = {o.name.split("_")[-1]: o for o in ao.children if o.type == "MESH"}
tri, dom = {}, {}
for k, o in ms.items():
    o.data.calc_loop_triangles()
    tri[k] = [tuple(t.vertices) for t in o.data.loop_triangles]
    dom[k] = np.array([o.vertex_groups[max(v.groups, key=lambda g: g.weight).group].name for v in o.data.vertices])
RAYS = [Vector(v).normalized() for v in ((1, .1, .2), (-1, .2, .1), (.1, 1, .2), (.2, -1, .1), (.1, .2, 1), (.2, .1, -1), (1, 1, 1))]


def deep(v, tree):
    worst = 0
    for p in v.tolist():
        q = tree.find_nearest(p, .8)
        if q[0] is None or (np.array(p) - q[0]) @ np.array(q[1]) >= 0 or q[3] <= worst:
            continue
        if sum(h[0] is not None and h[1].dot(r) > 0 for r in RAYS for h in [tree.ray_cast(p, r)]) >= 6:
            worst = q[3]
    return worst


V, X, hit = {k: [] for k in ms}, [], {}
names = [p.name for p in ao.pose.bones]
for f in range(K.LAST + 1):
    sc.frame_set(f)
    X.append([np.array(p.matrix) for p in ao.pose.bones])
    dg = bpy.context.evaluated_depsgraph_get()
    for k, o in ms.items():
        e = o.evaluated_get(dg); me = e.to_mesh(); co = np.zeros(len(me.vertices) * 3); me.vertices.foreach_get("co", co); e.to_mesh_clear(); V[k].append(co.reshape(-1, 3))
    if f % (1 if K.STRIKE <= f <= K.HIT else 2 if (K.SLIP < f < 152 if end == "safe" else K.REACH < f < 172) else 5) or (end == "fail" and f < K.SPLIT):      # closer together where the arms cross him
        continue
    for s in SIDES:
        o = "Right" if s == "Left" else "Left"
        for what, part, bones, against in (("forearm+claws", s + "Arm", ("LowerArm", "Hand", "Claw"), ("Torso", "Head", "Jaw", s + "Leg", o + "Arm", o + "Leg")), ("shin+foot", s + "Leg", ("LowerLeg", "Foot"), (o + "Leg",))):
            v = V[part][-1][np.isin(dom[part], [s + b for b in bones])][::7]
            for a in against:
                w = V[a][-1]
                if (v.max(0) < w.min(0)).any() or (v.min(0) > w.max(0)).any():
                    continue
                d = deep(v, BVHTree.FromPolygons(w.tolist(), tri[a]))
                if d > hit.get(f"{s} {what} in {a}", (0,))[0]:
                    hit[f"{s} {what} in {a}"] = (round(d, 3), f)
X, V = np.array(X), {k: np.array(v) * S for k, v in V.items()}           # from here on everything is in the game's studs
P = {n: X[:, i, :3, 3] * S for i, n in enumerate(names)}
E = K.HEIGHT[end]
back, front, w2 = -2.45, -3.55, 9.25 / 2
R, ok = {}, {}
inside, wall, low = 0, 0, 9
for f in range(K.LAST + 1):
    for k, v in ((k, v[f]) for k, v in V.items()):
        d = np.minimum(np.minimum(back - v[:, 1], v[:, 1] - front), v[:, 2] - E[f])[np.abs(v[:, 0]) < w2].max()
        inside = max(inside, d)
        q = np.minimum(np.minimum(-2 - v[:, 1], v[:, 1] + 4), np.maximum(v[:, 2] - 8.1, np.abs(v[:, 0]) - w2)).max()
        wall = max(wall, q)
        low = min(low, v[:, 2].min())
R["deepest anything goes into the shutter / the wall, block and sides (taken as 2 studs thick) / the floor, studs in the game"] = [round(float(x), 3) for x in (inside, wall, -low)]
ok["every frame: nothing goes into the shutter, the wall, the block above or the floor (within 0.04 studs)"] = inside < .04 and wall < .04 and low > -.04
R["arm or leg inside another part of him, studs at size 1, frame"] = hit
ok["no arm or leg goes into another part of him (within 0.06 studs)"] = max([d for d, _ in hit.values()] + [0]) < .06


def gap(s, f):
    v = V[s + "Arm"][f]
    u = v[(v[:, 1] < back) & (v[:, 1] > front)]
    return E[f] - u[:, 2].max() if len(u) else 9.0


off = K.SLIP if end == "safe" else K.RELEASE
g = [abs(gap("Right", f)) for f in range(K.HIT, off + 1)]
R["right claw to the edge at worst, from the hit until it lets go, studs"] = round(float(max(g)), 3)
ok["the right claw carries the edge on every frame from the hit until it lets go (within 0.05 studs)"] = max(g) < .05
moved = max(np.linalg.norm(p[K.STRIKE] - p[0], axis=-1) for p in P.values())
ok["he does not move at all before 0.467 s, and his claw is not under the shutter before the hit at 0.517 s"] = moved < 1e-3 and all(gap("Right", f) == 9 or gap("Right", f) > .1 for f in range(K.HIT))
tip = np.array([v[np.argmin(v[:, 1]), 0] for v in V["RightArm"]])
reach = V["RightArm"]
claw = P["RightClaw"][:, 0]
mid = np.array([v[v[:, 1] < front, 0].mean() if (v[:, 1] < front).any() else np.nan for v in reach])
stop = off if end == "safe" else K.GRIP
R["the claw on the player's side of the door: from .. to, studs from the middle (+ = his left = the player's right)"] = [round(float(mid[K.HIT]), 2), round(float(mid[stop]), 2)]
slide = -np.diff(mid[K.LOW + 4:stop + 1]) * 60
R["sliding speed, studs/s: slowest, typical, fastest"] = [round(float(x), 2) for x in (slide.min(), np.median(slide), slide.max())]
ok["it hooks on at HIS LEFT (the player's right) and only ever slides to his right, never stopping and never going back"] = mid[K.HIT] > 2.9 and mid[stop] < (-2.9 if end == "safe" else -2) and slide.min() > 0
R["at the hit: the wrist of the right arm is this far on his left side, from the middle of his hips, studs"] = round(float(P["RightHand"][K.HIT, 0] - P["LowerTorso"][K.HIT, 0]), 2)
ok["his right arm crosses his body: at the hit the right hand is on the left side of his own hips"] = P["RightHand"][K.HIT, 0] > P["LowerTorso"][K.HIT, 0] + .3
over = [float(v[(v[:, 1] < front), 2].max() - E[f]) if (v[:, 1] < front).any() else 0 for f, v in enumerate(reach)]
R["how far the claw stands up in front of the door, studs, at 0.52 / 0.8 / 1 / 1.33 / 1.67 / 2 s"] = [round(over[f], 2) for f in (31, 48, 60, 80, 100, 120)]


def held(s, a, b):
    """the claw and nothing else holds the door: wrist behind it, no forearm under it, the point up in front of it, the short claw up behind it"""
    v, n = V[s + "Arm"], dom[s + "Arm"]
    wrist = min(P[s + "Hand"][f, 1] - back for f in range(a, b))
    arm = min(v[f][n == s + "LowerArm", 1].min() - back for f in range(a, b))
    up = [min((lambda u: u[:, 2].max() - E[f] if len(u) else -9)(w[c]) for f in range(a, b) for w in [v[f]] for c in [m(w)]) for m in (lambda w: w[:, 1] < front, lambda w: (w[:, 1] > back) & (n == s + "Claw"))]
    touch = max(float((front - v[f][(v[f][:, 1] < front) & (v[f][:, 2] > E[f]), 1].max())) for f in range(a, b))
    R[f"{s} grip at worst, studs: wrist behind the door, forearm behind the door, claw point above the edge in front, short claw above the edge behind, room between claw and the door's front"] = [round(float(x), 2) for x in (wrist, arm, *up, touch)]
    return wrist > .8 and arm > 0 and up[0] > .3 and up[1] > 0 and touch < .1


ok["the door sits in the RIGHT CLAW from the hit until it lets go: claw in front, short claw behind, hand and wrist on his side"] = held("Right", K.HIT, off)
if end == "fail":
    ok["the door sits in the LEFT CLAW in the same way until the throw"] = held("Left", K.GRIP, K.RELEASE)
seen = []
for f in range(K.LAST + 1):
    v = np.concatenate([V["Head"][f], V["Jaw"][f]])
    c = np.array([0, -8, 4.5])
    d = v - c
    zs = [c[2] + d[:, 2] * ((y - c[1]) / d[:, 1]) for y in (front, back)]
    zs = [np.where(v[:, 1] > y, z, -9) for y, z in zip((front, back), zs)]
    seen.append(float(((zs[0] < E[f]) & (zs[1] < E[f])).mean()))
shown = [f for f in range(K.HIT, K.LAST + 1) if seen[f] > 0]
if end == "safe":
    ok["the player never sees his head from the hit on"] = not shown
    ok["the left hand never comes near the shutter"] = V["LeftArm"][K.HIT:, :, 1].min() > back
else:
    R["first moment anything of his head can be seen after the hit, seconds"] = sec(shown[0])
    ok["the player sees nothing of his head from the hit until the shutter leaves his hands"] = shown[0] >= K.RELEASE
    g = [abs(gap("Left", f)) for f in range(K.GRIP, K.RELEASE + 1)]
    R["left claw to the edge at worst, from its grip until it lets go, studs"] = round(float(max(g)), 3)
    ok["the left claw arrives exactly at 2.167 s, not before, and carries the edge until the shutter leaves (within 0.05 studs)"] = max(g) < .05 and min(gap("Left", f) for f in range(K.HIT, K.GRIP)) > .0
    R["free height he needs, studs"] = round(float(max(v[:, :, 2].max() for v in V.values())), 2)
H = P["LowerTorso"][:, 2]
R["hips, studs: standing, lowest (frame), share"] = [round(float(H[0]), 2), round(float(H.min()), 2), int(H.argmin()), round(float(H.min() / 4.54 / S), 2)]
ok["no squat: the hips stay above 70 % of their standing height (the approved Green Stalker: 72 %)"] = H.min() / (4.54 * S) > .70
b = np.linalg.norm(np.diff(P["UpperTorso"], axis=0), axis=1) * 60
R["chest speed in the struggle, studs/s: calmest 1/10 s, fastest frame"] = [round(float(min(b[f:f + 6].mean() for f in range(K.LOW + 6, stop - 6))), 2), round(float(b[K.LOW + 6:stop - 1].max()), 2)]
U = X[:, :, :3, :3]
ang = np.degrees(np.arccos(np.clip((np.einsum("fbii->fb", np.einsum("fbji,fbjk->fbik", U[:-1], U[1:])) - 1) / 2, -1, 1)))
far = ang.copy(); far[K.STRIKE:K.HIT + 1] = 0
R["biggest turn in one frame outside the strike, degrees, bone, frame"] = [[round(float(far[a, b]), 1), names[b], int(a) + 1] for a, b in np.dstack(np.unravel_index(np.argsort(-far, axis=None)[:3], far.shape))[0]]
ok["no joint flips (no more than 45 degrees in one frame outside the strike)"] = far.max() < 45
R["floor he needs behind Root, studs"] = round(float(max(v[:, :, 1].max() for v in V.values())), 2)
for k, v in ok.items():
    print("PASS" if v else "FAIL", k)
for k, v in R.items():
    print("R", k, json.dumps(v))
json.dump({"checks": {k: bool(v) for k, v in ok.items()}, "measured": R}, open(out, "w"), indent=1)
