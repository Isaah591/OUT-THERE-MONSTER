"""Green Stalker V3 - deformation audit of the game rig (read-only: the model file is never saved).

    bvenv/bin/python green_stalker_v3/src/gs3_audit.py [game.blend]

The V3 game meshes are continuous and smoothly skinned (each arm and leg is one MeshPart blended
across its joints; the torso across pelvis, spine, chest and neck, its throat partly to the jaw; the cheek fibres from head to
jaw), so the audit measures how the skin deforms rather than whether rigid pieces stay interlocked:

  1. independence - each bone turned 25 degrees on its own: which MeshParts move (they must be ones
                    weighted to that bone or to a bone below it; nothing else may move);
  2. joint range  - every joint bent on its own through its range; on each MeshPart that moves:
                    the largest edge stretch and squash (edges of 1 cm or more, posed length over rest
                    length), the triangles whose normal turned over (count and the largest one's area)
                    and, for the closed limbs and torso, the enclosed volume against the rest pose
                    (a joint that collapses - the "candy wrapper" of a twisted or folded skin - loses
                    volume).  A bend is "clean" when stretch <= 1.6, squash >= 0.45, no triangle larger
                    than 4 cm^2 turned over and the volume stays within 8 % of rest.

Results: analysis/joint_audit.json.
"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Quaternion, Vector
import gs3_anim as GA
import gs3_rig as RIG

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "model", "green_stalker_v3_game.blend")
STUD = 0.28
MESHES = [RIG.MESHES[k] for k in ("Head", "Jaw", "Eyes", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")]
CLOSED = {RIG.MESHES[k] for k in ("Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg")}
MOVED = 0.002 / STUD
LIMITS = dict(stretch=1.6, squash=0.45, turned_over_cm2=4.0, volume=0.08)
AX = {"X": Vector((1, 0, 0)), "Y": Vector((0, 1, 0)), "Z": Vector((0, 0, 1))}
RANGES = []
for S_ in ("Right", "Left"):
    sg = 1 if S_ == "Left" else -1
    RANGES += [(f"{S_[0]} shoulder - shrug", f"{S_}Shoulder", "Z", [sg * a for a in (-10, -5, 5, 10)]),
               (f"{S_[0]} shoulder - swing fore/aft", f"{S_}UpperArm", "X", [-90, -60, -30, 30, 45]),
               (f"{S_[0]} shoulder - swing out/in", f"{S_}UpperArm", "Z", [sg * a for a in (-45, -20, 10)]),
               (f"{S_[0]} elbow", f"{S_}LowerArm", "X", [-110, -90, -60, -30, 5]),
               (f"{S_[0]} wrist - fore/aft", f"{S_}Hand", "X", [-40, -20, 20, 40]),
               (f"{S_[0]} wrist - side", f"{S_}Hand", "Z", [-25, 25]),
               (f"{S_[0]} hip - swing fore/aft", f"{S_}UpperLeg", "X", [-90, -60, -30, 20, 35]),
               (f"{S_[0]} hip - swing out/in", f"{S_}UpperLeg", "Z", [sg * a for a in (-30, -15, 10)]),
               (f"{S_[0]} knee", f"{S_}LowerLeg", "X", [30, 60, 90, 110]),
               (f"{S_[0]} ankle", f"{S_}Foot", "X", [-30, -15, 15, 30])]
RANGES += [("Waist bend (spine)", "Spine", "X", [-12, -6, 6, 12, 20]), ("Chest bend", "Chest", "X", [-12, -6, 6, 12, 20]),
           ("Chest twist", "Chest", "Y", [-10, -5, 5, 10]), ("Chest side", "Chest", "Z", [-12, -6, 6, 12]),
           ("Neck nod", "Neck", "X", [-25, -12, 12, 25]), ("Neck turn", "Neck", "Y", [-45, -20, 20, 45]),
           ("Neck tilt", "Neck", "Z", [-15, 15]),
           ("Head nod", "Head", "X", [-25, -12, 12, 25]), ("Head turn", "Head", "Y", [-60, -30, 30, 60]),
           ("Head tilt", "Head", "Z", [-25, -12, 12, 25]),
           ("Jaw", "Jaw", "X", [-20, -10, 10, 20]), ("Eyes", "LeftEye", "Z", [-15, 15])]


def log(*a):
    print("[gs3_audit]", *a, flush=True)


class Scene:
    def __init__(self, path):
        bpy.ops.wm.open_mainfile(filepath=path)
        self.ao = bpy.data.objects[GA.ARMATURE]
        GA.set_clip(self.ao, None)
        self.obs = {n: bpy.data.objects[n] for n in MESHES}
        self.F, self.E, self.bones = {}, {}, {}
        for n, ob in self.obs.items():
            me = ob.data
            self.F[n] = np.array([list(p.vertices) for p in me.polygons])
            e = np.zeros(len(me.edges) * 2, np.int32)
            me.edges.foreach_get("vertices", e)
            self.E[n] = e.reshape(-1, 2)
            names = [vg.name for vg in ob.vertex_groups]
            used = set()
            for v in me.vertices:
                used |= {names[g.group] for g in v.groups if g.weight > 1e-3}
            self.bones[n] = used
        self.rest = self.verts()

    def verts(self):
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        out = {}
        for n, ob in self.obs.items():
            me = ob.evaluated_get(dg).to_mesh()
            v = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get("co", v)
            ob.evaluated_get(dg).to_mesh_clear()
            out[n] = v.reshape(-1, 3)
        return out

    def reset(self):
        for p in self.ao.pose.bones:
            p.rotation_mode = "QUATERNION"
            p.rotation_quaternion = Quaternion()
            p.location = (0, 0, 0)

    def pose(self, bone, axis, deg):
        self.reset()
        self.ao.pose.bones[bone].rotation_quaternion = Quaternion(AX[axis], math.radians(deg))
        return self.verts()

    def subtree(self, bone):
        b = self.ao.data.bones[bone]
        return {bone} | {c.name for c in b.children_recursive}


def volume(V, F):
    a, b, c = V[F[:, 0]], V[F[:, 1]], V[F[:, 2]]
    return float(np.einsum("ij,ij->i", a, np.cross(b, c)).sum() / 6.0)


def measure(S, n, V):
    R, P, E, F = S.rest[n], V[n], S.E[n], S.F[n]
    L0 = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1)
    L1 = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
    ok = L0 > 0.01 / STUD
    r = L1[ok] / L0[ok]
    n0 = np.cross(R[F[:, 1]] - R[F[:, 0]], R[F[:, 2]] - R[F[:, 0]])
    n1 = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    a0 = np.linalg.norm(n0, axis=1)
    fl = ((n0 * n1).sum(1) < 0) & (a0 > 1e-9)
    out = dict(stretch=round(float(r.max()), 3), squash=round(float(r.min()), 3), turned_over=int(fl.sum()),
               turned_over_largest_cm2=round(float((a0[fl] / 2).max()) * STUD * STUD * 1e4, 2) if fl.any() else 0.0)
    if n in CLOSED:
        out["volume_ratio"] = round(volume(P, F) / volume(R, F), 4)
    out["clean"] = bool(out["stretch"] <= LIMITS["stretch"] and out["squash"] >= LIMITS["squash"]
                        and out["turned_over_largest_cm2"] <= LIMITS["turned_over_cm2"]
                        and abs(out.get("volume_ratio", 1.0) - 1.0) <= LIMITS["volume"])
    return out


def main(path=GAME):
    t0 = time.time()
    S = Scene(path)
    log(f"{len(MESHES)} MeshParts; bones weighting each: " + "; ".join(f"{n.split('_')[-1]} {len(S.bones[n])}" for n in MESHES))
    # 1. independence
    ind = {}
    for b in [b.name for b in S.ao.data.bones if b.name != "Root"]:
        V = S.pose(b, "X", 25)
        moved = [n for n in MESHES if (np.linalg.norm(V[n] - S.rest[n], axis=1) > MOVED).any()]
        own = {n for n in MESHES if S.bones[n] & S.subtree(b)}
        ind[b] = dict(moves=moved, unrelated=sorted(set(moved) - own), own_not_moved=sorted(own - set(moved)))
    unrelated = {b: r["unrelated"] for b, r in ind.items() if r["unrelated"]}
    log(f"independence: {'every bone moves only its own MeshParts' if not unrelated else unrelated} ({time.time() - t0:.1f} s)")
    # 2. ranges
    res = []
    for (label, bone, axis, angles) in RANGES:
        rows = []
        for a in angles:
            V = S.pose(bone, axis, a)
            per = {}
            for n in MESHES:
                if (np.linalg.norm(V[n] - S.rest[n], axis=1) > MOVED).any() and (S.bones[n] & S.subtree(bone)):
                    per[n.split("_", 1)[1]] = measure(S, n, V)
            rows.append(dict(angle=a, meshparts=per, clean=all(p["clean"] for p in per.values())))
        ok = all(r["clean"] for r in rows)
        res.append(dict(test=label, bone=bone, axis=axis, angles=angles, results=rows, all_clean=ok))
        worst = max((p["stretch"] for r in rows for p in r["meshparts"].values()), default=1.0)
        least = min((p["squash"] for r in rows for p in r["meshparts"].values()), default=1.0)
        vol = [p["volume_ratio"] for r in rows for p in r["meshparts"].values() if "volume_ratio" in p]
        log(f"   {label:<30} {min(angles):+4d} .. {max(angles):+4d} deg: {'clean' if ok else 'NOT CLEAN'}  stretch {worst:.2f} "
            f"squash {least:.2f}" + (f"  volume {min(vol):.3f}..{max(vol):.3f}" if vol else ""))
    S.reset()
    n_clean = sum(r["all_clean"] for r in res)
    json.dump(dict(model=os.path.relpath(path, ROOT), saved=False, limits=LIMITS, independence=ind, ranges=res,
                   summary=dict(tests=len(res), clean=n_clean)),
              open(os.path.join(ROOT, "analysis", "joint_audit.json"), "w"), indent=1)
    log(f"{n_clean}/{len(res)} joint tests clean; done ({time.time() - t0:.1f} s); model file not modified")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])
