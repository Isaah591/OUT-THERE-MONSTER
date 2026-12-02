"""Green Stalker v2 - joint audit of the game rig (read-only: the model file is never saved).

    bvenv/bin/python green_stalker_v2/src/gsv2_audit.py

  1. independence - each bone turned 25 degrees on its own: which pieces move (they must be the
                    bone's own pieces and those below it in the hierarchy, nothing else);
  2. joint range  - every joint bent on its own through its range: the largest edge stretch on the
                    rigid pieces, folded triangles there, and whether the two pieces that meet at the
                    joint still interlock (a pair that came apart would be a gap you could see
                    through) - "clean" means all three hold; for the torso (skinned across pelvis,
                    spine and chest) and the cheek tendons (skinned from head to jaw), which are meant
                    to stretch, the largest stretch and squash and any triangle that turned over (with
                    the largest one's area) are reported alongside.
Results: analysis/joint_audit.json.
"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree
import gsv2_anim as GA

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "model", "green_stalker_v2_game.blend")
STUD = 0.28
MESHES = ["GreenStalker_Head", "GreenStalker_Jaw", "GreenStalker_Eyes", "GreenStalker_Torso", "GreenStalker_LeftArm",
          "GreenStalker_RightArm", "GreenStalker_LeftLeg", "GreenStalker_RightLeg"]
BLENDED = {"Torso", "CheekTendons"}
MOVED = 0.002 / STUD
AX = {"X": Vector((1, 0, 0)), "Y": Vector((0, 1, 0)), "Z": Vector((0, 0, 1))}
# (child piece, parent piece) that meet at a joint and interlock at rest
JOINTS = [("Neck", "Torso"), ("Skull", "Neck")]          # the jaw hangs from its hinge, tied to the skull by the cheek tendons
for S_ in ("Left", "Right"):
    JOINTS += [(f"{S_}Shoulder", "Torso"), (f"{S_}UpperArm", f"{S_}Shoulder"), (f"{S_}LowerArm", f"{S_}UpperArm"),
               (f"{S_}Hand", f"{S_}LowerArm"), (f"{S_}UpperLeg", "Torso"), (f"{S_}LowerLeg", f"{S_}UpperLeg"),
               (f"{S_}Foot", f"{S_}LowerLeg")]
RANGES = []
for S_ in ("Right", "Left"):
    sg = 1 if S_ == "Left" else -1
    RANGES += [(f"{S_[0]} shoulder - shrug", f"{S_}Shoulder", "Z", [sg * a for a in (-10, -5, 5, 10)]),
               (f"{S_[0]} shoulder - swing fore/aft", f"{S_}UpperArm", "X", [-90, -60, -30, 30, 45]),
               (f"{S_[0]} shoulder - swing out/in", f"{S_}UpperArm", "Z", [sg * a for a in (-45, -20, 10)]),
               (f"{S_[0]} elbow", f"{S_}LowerArm", "X", [-120, -90, -60, -30, 5]),
               (f"{S_[0]} wrist - fore/aft", f"{S_}Hand", "X", [-40, -20, 20, 40]),
               (f"{S_[0]} wrist - side", f"{S_}Hand", "Z", [-25, 25]),
               (f"{S_[0]} hip - swing fore/aft", f"{S_}UpperLeg", "X", [-90, -60, -30, 20, 35]),
               (f"{S_[0]} hip - swing out/in", f"{S_}UpperLeg", "Z", [sg * a for a in (-30, -15, 10)]),
               (f"{S_[0]} knee", f"{S_}LowerLeg", "X", [30, 60, 90, 120]),
               (f"{S_[0]} ankle", f"{S_}Foot", "X", [-30, -15, 15, 30])]
RANGES += [("Waist bend (spine)", "Spine", "X", [-12, -6, 6, 12, 20]), ("Chest bend", "Chest", "X", [-12, -6, 6, 12, 20]),
           ("Chest twist", "Chest", "Y", [-10, -5, 5, 10]), ("Chest side", "Chest", "Z", [-12, -6, 6, 12]),
           ("Neck nod", "Neck", "X", [-25, -12, 12, 25]), ("Neck turn", "Neck", "Y", [-45, -20, 20, 45]),
           ("Neck tilt", "Neck", "Z", [-15, 15]),
           ("Head nod", "Head", "X", [-25, -12, 12, 25]), ("Head turn", "Head", "Y", [-60, -30, 30, 60]),
           ("Head tilt", "Head", "Z", [-25, -12, 12, 25]),
           ("Jaw", "Jaw", "X", [-10, 10, 20, 28]), ("Eyes", "LeftEye", "Z", [-15, 15])]


def log(*a):
    print("[gsv2_audit]", *a, flush=True)


class Scene:
    def __init__(self, path):
        bpy.ops.wm.open_mainfile(filepath=path)
        self.ao = bpy.data.objects[GA.ARMATURE]
        GA.set_clip(self.ao, None)
        self.obs = {n: bpy.data.objects[n] for n in MESHES}
        self.piece, self.pname, self.F, self.E = {}, {}, {}, {}
        for n, ob in self.obs.items():
            me = ob.data
            pc = np.zeros(len(me.vertices), np.int32)
            me.attributes["piece"].data.foreach_get("value", pc)
            self.piece[n] = pc
            self.pname[n] = [p["name"] for p in json.loads(ob["pieces"])]
            self.F[n] = np.array([list(p.vertices) for p in me.polygons])
            e = np.zeros(len(me.edges) * 2, np.int32)
            me.edges.foreach_get("vertices", e)
            self.E[n] = e.reshape(-1, 2)
        self.bone_of = {}
        for n, ob in self.obs.items():
            names = [vg.name for vg in ob.vertex_groups]
            for i, pn in enumerate(self.pname[n]):
                idx = int(np.nonzero(self.piece[n] == i)[0][0])
                g = max(ob.data.vertices[idx].groups, key=lambda g: g.weight)
                self.bone_of[pn] = names[g.group]
        self.bones_of = {}                       # every bone that weights a piece (several for the skinned ones)
        for n, ob in self.obs.items():
            names = [vg.name for vg in ob.vertex_groups]
            for i, pn in enumerate(self.pname[n]):
                idx = np.nonzero(self.piece[n] == i)[0]
                bs = set()
                for k in idx[:: max(1, len(idx) // 400)]:
                    bs |= {names[g.group] for g in ob.data.vertices[int(k)].groups if g.weight > 1e-3}
                self.bones_of[pn] = bs
        self.where = {pn: (n, i) for n in MESHES for i, pn in enumerate(self.pname[n])}
        self.where["Pupils"] = self.where.get("LeftPupil")
        self.rest = self.verts()
        # closed shells of every joint piece (a piece = a box and its knuckle, overlapping)
        self.shells = {}
        for a, b in JOINTS:
            for pn in (a, b):
                if pn not in self.shells:
                    self.shells[pn] = self._shells(pn)
        self.joints = [(a, b) for (a, b) in JOINTS if self.interlocked(self.rest, a, b)]

    def _shells(self, pn):
        from scipy.sparse import coo_matrix
        from scipy.sparse.csgraph import connected_components
        n, i = self.where[pn]
        F = self.F[n][self.piece[n][self.F[n][:, 0]] == i]
        vids = np.unique(F)
        remap = {v: k for k, v in enumerate(vids)}
        e = np.array([[remap[f[0]], remap[f[1]]] for f in F] + [[remap[f[1]], remap[f[2]]] for f in F])
        k, lab = connected_components(coo_matrix((np.ones(len(e)), (e[:, 0], e[:, 1])), shape=(len(vids), len(vids))), directed=False)
        return [(n, F[lab[[remap[f[0]] for f in F]] == c]) for c in range(k)]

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

    def inside(self, V, shells, P):
        """Points P inside any of the closed shells (ray parity, majority of three directions)."""
        res = np.zeros(len(P), bool)
        for (n, F) in shells:
            tree = BVHTree.FromPolygons([tuple(p) for p in V[n]], [tuple(f) for f in F])
            lo, hi = V[n][F.ravel()].min(0), V[n][F.ravel()].max(0)
            cand = np.nonzero(~res & (P >= lo).all(1) & (P <= hi).all(1))[0]
            for i in cand:
                votes = 0
                for d in (Vector((0, 0, 1)), Vector((0, 0, -1)), Vector((0.577, 0.577, 0.577))):
                    o, hits = Vector(P[i]), 0
                    for _ in range(64):
                        h = tree.ray_cast(o, d)
                        if h[0] is None:
                            break
                        hits += 1
                        o = h[0] + d * 1e-5
                    votes += hits % 2
                res[i] = votes >= 2
        return res

    def interlocked(self, V, a, b):
        for x, y in ((a, b), (b, a)):
            n, i = self.where[x]
            P = V[n][self.piece[n] == i]
            if self.inside(V, self.shells[y], P).any():
                return True
        return False


def measure(S, V):
    """Largest edge stretch on the rigid pieces, folded triangles there, and the largest stretch and
    squash on the skinned ones (torso, cheek tendons)."""
    worst, fold, bl_hi, bl_lo, sfold, sarea = 1.0, 0, 1.0, 1.0, 0, 0.0
    for n in MESHES:
        R, P, E = S.rest[n], V[n], S.E[n]
        L0 = np.linalg.norm(R[E[:, 0]] - R[E[:, 1]], axis=1)
        L1 = np.linalg.norm(P[E[:, 0]] - P[E[:, 1]], axis=1)
        blended = np.isin(S.piece[n], [i for i, pn in enumerate(S.pname[n]) if pn in BLENDED])
        eb = blended[E[:, 0]]
        ok = (L0 > 0.01 / STUD)
        if (ok & ~eb).any():
            worst = max(worst, float((L1[ok & ~eb] / L0[ok & ~eb]).max()))
        if (ok & eb).any():
            r = L1[ok & eb] / L0[ok & eb]
            bl_hi, bl_lo = max(bl_hi, float(r.max())), min(bl_lo, float(r.min()))
        # rigid pieces: a folded triangle would be one whose winding flipped against its piece's turn
        F = S.F[n]
        rig = ~blended[F[:, 0]]
        n0 = np.cross(R[F[:, 1]] - R[F[:, 0]], R[F[:, 2]] - R[F[:, 0]])
        n1 = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
        a0 = np.linalg.norm(n0, axis=1)
        a1 = np.linalg.norm(n1, axis=1)
        fold += int(((np.abs(a1 - a0) > 0.05 * a0 + 1e-6) & (a0 > 1e-6) & rig).sum())
        # skinned pieces: a triangle that turned over (its normal now against its rest normal) - counted
        # separately, with its area, since the skinned torso and cheek tendons are meant to stretch
        if (~rig).any():
            fl = ((n0[~rig] * n1[~rig]).sum(1) < 0) & (a0[~rig] > 1e-6)
            sfold += int(fl.sum())
            sarea = max(sarea, float((a0[~rig][fl] / 2).max()) * STUD * STUD * 1e4 if fl.any() else 0.0)
    return round(worst, 3), fold, round(bl_hi, 3), round(bl_lo, 3), sfold, round(sarea, 2)


def main(path=GAME):
    t0 = time.time()
    S = Scene(path)
    log(f"{sum(len(v) for v in S.pname.values())} pieces, {len(S.joints)} interlocking joints of {len(JOINTS)} listed ({time.time() - t0:.1f} s)")
    # 1. independence
    ind = {}
    for b in [b.name for b in S.ao.data.bones if b.name != "Root"]:
        V = S.pose(b, "X", 25)
        moved = []
        for n in MESHES:
            mv = np.linalg.norm(V[n] - S.rest[n], axis=1) > MOVED
            for i, pn in enumerate(S.pname[n]):
                if mv[S.piece[n] == i].any():
                    moved.append(pn)
        own = {pn for pn, bo in S.bone_of.items() if bo in S.subtree(b)} | {pn for pn, bs in S.bones_of.items() if bs & S.subtree(b)}
        ind[b] = dict(moves=sorted(moved), unrelated=sorted(set(moved) - own), own_not_moved=sorted(own - set(moved)))
    unrelated = {b: r["unrelated"] for b, r in ind.items() if r["unrelated"]}
    log(f"independence: {'every bone moves only its own pieces' if not unrelated else unrelated} ({time.time() - t0:.1f} s)")
    # 2. ranges
    res = []
    for (label, bone, axis, angles) in RANGES:
        rows = []
        for a in angles:
            V = S.pose(bone, axis, a)
            st, fold, bhi, blo, sfold, sarea = measure(S, V)
            apart = []
            for (x, y) in S.joints:
                nx, ix = S.where[x]
                ny, iy = S.where[y]
                if (np.linalg.norm(V[nx] - S.rest[nx], axis=1)[S.piece[nx] == ix].max() > MOVED or
                        np.linalg.norm(V[ny] - S.rest[ny], axis=1)[S.piece[ny] == iy].max() > MOVED):
                    if not S.interlocked(V, x, y):
                        apart.append(f"{x}/{y}")
            rows.append(dict(angle=a, stretch=st, folded=fold, skinned_stretch=bhi, skinned_squash=blo,
                             skinned_turned_over=sfold, skinned_turned_over_largest_cm2=sarea, joints_apart=apart,
                             clean=st <= 1.01 and fold == 0 and not apart))
        ok = all(r["clean"] for r in rows)
        res.append(dict(test=label, bone=bone, axis=axis, angles=angles, results=rows, all_clean=ok))
        log(f"   {label:<30} {min(angles):+4d} .. {max(angles):+4d} deg: {'clean' if ok else 'NOT CLEAN'}"
            + ("" if ok else f"  {[r for r in rows if not r['clean']]}"))
    S.reset()
    json.dump(dict(model=os.path.relpath(path, ROOT), saved=False, interlocking_joints=[f"{a}/{b}" for a, b in S.joints],
                   independence=ind, ranges=res), open(os.path.join(ROOT, "analysis", "joint_audit.json"), "w"), indent=1)
    log(f"done ({time.time() - t0:.1f} s); model file not modified")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])
