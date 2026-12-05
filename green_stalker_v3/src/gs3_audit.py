"""Green Stalker V3 - deformation audit of the game rig (read-only: the model file is never saved).

    bvenv/bin/python green_stalker_v3/src/gs3_audit.py [game.blend]

The V3 game meshes are continuous and smoothly skinned (each arm and leg is one MeshPart blended
across its joints; the torso across pelvis, spine, chest and neck, its throat partly to the jaw; the cheek fibres from head to
jaw), so the audit measures how the skin deforms rather than whether rigid pieces stay interlocked:

  1. independence - each bone turned 25 degrees on its own: which MeshParts move (they must be ones
                    weighted to that bone or to a bone below it; nothing else may move);
  2. joint range  - every joint bent on its own through its range; on each MeshPart that moves:
                    the largest edge stretch and squash (edges of 1 cm or more, posed length over rest
                    length), the triangles whose normal turned over against their own bone's rotation
                    (count and the largest one's area; a limb swung past 90 degrees is not a fold)
                    and, for the closed limbs and torso, the enclosed volume against the rest pose
                    (a joint that collapses - the "candy wrapper" of a twisted or folded skin - loses
                    volume).  A bend is "clean" when stretch <= 1.6, squash >= 0.45, no triangle larger
                    than 4 cm^2 turned over and the volume stays within 8 % of rest.
  3. jaw clearance - the jaw opened past its rest gape and closed: the Jaw MeshPart's vertices that
                    were outside the Torso at rest and are inside it (deeper than 5 mm), and the
                    deepest - the throat follows the jaw part of the way so that it does not sink in;
  4. the clips    - every clip played through, every second frame: each MeshPart that moves is measured
                    as in 2 (all the joints at once, as the clips combine them), and the Jaw against
                    the Torso as in 3.  This is the deformation the animations actually produce.

Results: analysis/joint_audit.json.
"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Quaternion, Vector
from mathutils.bvhtree import BVHTree
import gs3_anim as GA
import gs3_rig as RIG
import gs3_head as H
GA_JAW = H.JAW_OPEN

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
           ("Jaw", "Jaw", "X", [-20, -10, 10, 15, 20]), ("Eyes", "LeftEye", "Z", [-15, 15])]


CLEAR_ANGLES = [-20, 10, 16, 20]                  # 16: the clips' widest gape (PsychAttack, with its tremor)
RAYS = [Vector(v).normalized() for v in ((0.13, 0.21, 1.0), (1.0, 0.17, -0.11), (-0.19, 1.0, 0.07))]


def log(*a):
    print("[gs3_audit]", *a, flush=True)


class Scene:
    def __init__(self, path):
        bpy.ops.wm.open_mainfile(filepath=path)
        self.ao = bpy.data.objects[GA.ARMATURE]
        GA.set_clip(self.ao, None)
        self.obs = {n: bpy.data.objects[n] for n in MESHES}
        self.F, self.E, self.bones, self.dom = {}, {}, {}, {}
        for n, ob in self.obs.items():
            me = ob.data
            self.F[n] = np.array([list(p.vertices) for p in me.polygons])
            e = np.zeros(len(me.edges) * 2, np.int32)
            me.edges.foreach_get("vertices", e)
            self.E[n] = e.reshape(-1, 2)
            names = [vg.name for vg in ob.vertex_groups]
            used = set()
            dom = []
            for v in me.vertices:
                used |= {names[g.group] for g in v.groups if g.weight > 1e-3}
                g = max(v.groups, key=lambda g: g.weight, default=None)
                dom.append(names[g.group] if g is not None else "Root")
            self.bones[n] = used
            self.dom[n] = np.array(dom, dtype=object)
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

    def rotations(self):
        """Each bone's rotation from rest to the current pose (armature space, 3x3)."""
        return {pb.name: np.array((pb.matrix @ pb.bone.matrix_local.inverted()).to_3x3()) for pb in self.ao.pose.bones}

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
    r = L1[ok] / L0[ok] if ok.any() else np.ones(1)       # the pupils have no edge of 1 cm
    n0 = np.cross(R[F[:, 1]] - R[F[:, 0]], R[F[:, 2]] - R[F[:, 0]])
    n1 = np.cross(P[F[:, 1]] - P[F[:, 0]], P[F[:, 2]] - P[F[:, 0]])
    a0 = np.linalg.norm(n0, axis=1)
    rot = S.rotations()
    n0 = np.einsum("tij,tj->ti", np.stack([rot[b] for b in S.dom[n][F[:, 0]]]), n0)   # carried by its bone
    fl = ((n0 * n1).sum(1) < 0) & (a0 > 1e-9)
    out = dict(stretch=round(float(r.max()), 3), squash=round(float(r.min()), 3), turned_over=int(fl.sum()),
               turned_over_largest_cm2=round(float((a0[fl] / 2).max()) * STUD * STUD * 1e4, 2) if fl.any() else 0.0)
    if n in CLOSED:
        out["volume_ratio"] = round(volume(P, F) / volume(R, F), 4)
    out["clean"] = bool(out["stretch"] <= LIMITS["stretch"] and out["squash"] >= LIMITS["squash"]
                        and out["turned_over_largest_cm2"] <= LIMITS["turned_over_cm2"]
                        and abs(out.get("volume_ratio", 1.0) - 1.0) <= LIMITS["volume"])
    return out


def depth_inside(V, F, P):
    """How deep each point of P lies inside the closed mesh (V, F), 0 outside: ray parity in three
    directions (majority) decides, for every point within 10 cm of the surface or on its inner side
    (the nearest face's normal alone misleads near creases, so it only rules out points far outside)."""
    bvh = BVHTree.FromPolygons([Vector(v) for v in V], [tuple(f) for f in F], all_triangles=True)
    out = np.zeros(len(P))
    for i, p in enumerate(P):
        q = Vector(p)
        loc, nrm, _, dist = bvh.find_nearest(q)
        if loc is None or ((q - loc).dot(nrm) >= 0 and dist > 0.10 / STUD):
            continue
        hits = 0
        for d in RAYS:
            n, o = 0, q.copy()
            for _ in range(80):
                h = bvh.ray_cast(o, d)[0]
                if h is None:
                    break
                n, o = n + 1, h + d * 1e-5
            hits += n % 2
        if hits >= 2:
            out[i] = dist
    return out


def jaw_clearance(S):
    torso, jaw = RIG.MESHES["Torso"], RIG.MESHES["Jaw"]
    S.reset()
    base = depth_inside(S.rest[torso], S.F[torso], S.rest[jaw]) > 0.0          # inside at rest, at any depth
    rows = []
    for a in CLEAR_ANGLES:
        V = S.pose("Jaw", "X", a)
        d = depth_inside(V[torso], S.F[torso], V[jaw])
        new = (d > 0.005 / STUD) & ~base
        rows.append(dict(angle=a, gape=round(GA_JAW + a, 1), vertices=int(new.sum()), of=len(d),
                         deepest_cm=round(float(d[new].max()) * STUD * 100, 1) if new.any() else 0.0))
    S.reset()
    return dict(at_rest_inside=int(base.sum()), rows=rows)


def clean_span(rows):
    """The tested angles either side of rest that stay clean, stopping at the first that does not."""
    lo = hi = 0
    for r in sorted((r for r in rows if r["angle"] < 0), key=lambda r: -r["angle"]):
        if not r["clean"]:
            break
        lo = r["angle"]
    for r in sorted((r for r in rows if r["angle"] > 0), key=lambda r: r["angle"]):
        if not r["clean"]:
            break
        hi = r["angle"]
    return lo, hi


def clip_audit(S):
    """Each clip, every second frame: the worst of each measure over all moving MeshParts and frames."""
    torso, jaw = RIG.MESHES["Torso"], RIG.MESHES["Jaw"]
    S.reset()
    base = depth_inside(S.rest[torso], S.F[torso], S.rest[jaw]) > 0.0
    sc = bpy.context.scene
    out = []
    for name in [c[0] for c in GA.CLIPS]:
        if name not in bpy.data.actions:
            continue
        GA.set_clip(S.ao, name)
        f0, f1 = sc.frame_start, sc.frame_end
        row = dict(clip=name, frames=0, bad_frames=0, stretch=1.0, squash=1.0, turned_over_largest_cm2=0.0,
                   volume_min=1.0, volume_max=1.0, worst=None, jaw_inside_vertices=0, jaw_inside_deepest_cm=0.0)
        for f in range(f0, f1 + 1, 2):
            sc.frame_set(f)
            V = S.verts()
            row["frames"] += 1
            bad = []
            for n in MESHES:
                if not (np.linalg.norm(V[n] - S.rest[n], axis=1) > MOVED).any():
                    continue
                m = measure(S, n, V)
                short = n.split("_", 1)[1]
                if m["stretch"] > row["stretch"]:
                    row["stretch"] = m["stretch"]
                if m["squash"] < row["squash"]:
                    row["squash"] = m["squash"]
                row["turned_over_largest_cm2"] = max(row["turned_over_largest_cm2"], m["turned_over_largest_cm2"])
                if "volume_ratio" in m:
                    row["volume_min"] = min(row["volume_min"], m["volume_ratio"])
                    row["volume_max"] = max(row["volume_max"], m["volume_ratio"])
                if not m["clean"]:
                    bad.append(short)
            if bad:
                row["bad_frames"] += 1
                if row["worst"] is None:
                    row["worst"] = dict(first_frame=f, meshparts=bad)
            if (np.linalg.norm(V[jaw] - S.rest[jaw], axis=1) > MOVED).any():
                d = depth_inside(V[torso], S.F[torso], V[jaw])
                new = (d > 0.005 / STUD) & ~base
                if new.sum() > row["jaw_inside_vertices"]:
                    row["jaw_inside_vertices"] = int(new.sum())
                if new.any():
                    row["jaw_inside_deepest_cm"] = max(row["jaw_inside_deepest_cm"], round(float(d[new].max()) * STUD * 100, 1))
        row["clean"] = row["bad_frames"] == 0
        out.append(row)
    GA.set_clip(S.ao, None)
    S.reset()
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
        lo, hi = clean_span(rows)
        res.append(dict(test=label, bone=bone, axis=axis, angles=angles, results=rows, all_clean=ok, clean_from=lo, clean_to=hi))
        worst = max((p["stretch"] for r in rows for p in r["meshparts"].values()), default=1.0)
        least = min((p["squash"] for r in rows for p in r["meshparts"].values()), default=1.0)
        vol = [p["volume_ratio"] for r in rows for p in r["meshparts"].values() if "volume_ratio" in p]
        log(f"   {label:<30} {min(angles):+4d} .. {max(angles):+4d} deg: {'clean' if ok else f'clean {lo:+d} .. {hi:+d} only'}  stretch {worst:.2f} "
            f"squash {least:.2f}" + (f"  volume {min(vol):.3f}..{max(vol):.3f}" if vol else ""))
    S.reset()
    # 3. jaw clearance
    clear = jaw_clearance(S)
    log("jaw clearance (Jaw vertices newly inside the Torso): " + "; ".join(
        f"{r['angle']:+d} deg {r['vertices']} (deepest {r['deepest_cm']} cm)" for r in clear["rows"]) + f" ({time.time() - t0:.1f} s)")
    # 4. the clips
    clips = clip_audit(S)
    for c in clips:
        log(f"   clip {c['clip']:<12} {c['frames']:3d} frames: {'clean' if c['clean'] else str(c['bad_frames']) + ' NOT CLEAN'}"
            f"  stretch {c['stretch']:.2f} squash {c['squash']:.2f} volume {c['volume_min']:.3f}..{c['volume_max']:.3f}"
            f"  jaw inside torso {c['jaw_inside_vertices']} ({c['jaw_inside_deepest_cm']} cm)"
            + (f"  first bad frame {c['worst']['first_frame']} {c['worst']['meshparts']}" if c["worst"] else ""))
    n_clean = sum(r["all_clean"] for r in res)
    json.dump(dict(model=os.path.relpath(path, ROOT), saved=False, limits=LIMITS, independence=ind, ranges=res,
                   jaw_clearance=clear, clips=clips,
                   summary=dict(tests=len(res), clean=n_clean, clips=len(clips), clips_clean=sum(c["clean"] for c in clips))),
              open(os.path.join(ROOT, "analysis", "joint_audit.json"), "w"), indent=1)
    log(f"{n_clean}/{len(res)} joint tests clean; {sum(c['clean'] for c in clips)}/{len(clips)} clips clean on every frame; "
        f"done ({time.time() - t0:.1f} s); model file not modified")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])
