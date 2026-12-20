"""Green Stalker V17 final - the rig audit: every test pose and a sweep of every joint, measured.

    bvenv/bin/python green_stalker_v17_final/src/gs17f_audit.py

Reads model/green_stalker_v17_final_game.blend and, for the cheek walls' reference, the final high-detail model
(V17 C) - both read only, neither saved.  For each test pose of gs17f_anim.POSES, and for each joint swept through
its range, the deformed game meshes are measured (metres):

  rigid       the largest change of any edge length in the pieces that follow one bone - the skull, the jaw and
              teeth, the eyes, every limb segment (0 means none stretches);
  torso       the torso skin (with the neck and throat): the most any edge stretches and squashes (ratio to its
              rest length) and the area of triangles turned over - V3's limits (LIMITS);
  cheeks      the cheek walls - the soft wall between the upper and lower jaw, which V17 C itself stretches as
              the mouth opens: their 99th-percentile edge stretch, against V17 C's own cheek walls posed by
              V17 C's own rig at the same jaw angle (CHEEKS);
  showing     at each elbow, wrist, knee and ankle: how much of the hidden surface can be seen - the rounded
              knuckles (crust-textured, there to fill the outside of a bend) and any flat cut face (none should
              show).  "Seen" is measured, not assumed: from each hidden triangle, rays go out over its side
              (about 22 directions) against the whole posed model, and its area counts by the share that reach
              open air - a face at the bottom of a crevice or under an overhanging plate counts little;
  inside      on the inside of a bend, how deep one segment's surface sinks into its neighbour (cm, and as a
              share of the joint's section radius) - for information: rigid segments overlap in the crease of
              a bend, as Roblox's own R15 characters do;
  roots       each arm's and leg's surface round the shoulder or hip still inside the torso (cm2): above zero,
              the limb stays attached to the body;
  contact     how much deeper than at rest each limb's surface, away from its shoulder or hip, reaches into the
              body, the head or another limb (cm);
  jaw         how deep the lower jaw reaches into the torso (cm).

Clean range of a joint: the widest angle, each way, with the torso, the cheek walls, the flat faces and the
attachment within their limits - where the mesh itself holds up.  Rigid limb segments never stretch, so for the
limbs that range is wide; the suggested range is the part of it that also looks natural (NATURAL, for the limbs)
with no limb sinking more than CONTACT cm deeper than at rest into the body or another limb.

Writes analysis/rig_audit.json and docs/RIG_AUDIT.md.
"""
import os, sys, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
from mathutils import Vector, Euler
from mathutils.bvhtree import BVHTree
import gs17f_common as CM
import gs17f_rig as RIG
import gs17f_anim as GA

TAG = "gs17f_audit"
STUD = RIG.STUD
LIMITS = dict(stretch=1.6, squash=0.45, turned_over_cm2=4.0)   # the torso skin (V3's audit limits)
CHEEKS = (1.15, 0.10)        # the cheek walls' 99th-percentile stretch may reach 1.15 x V17 C's own at the same angle + 0.10
FLAT_SHOWING = 2.0           # cm2 of flat cut face that may show at a joint (weighted by how open it is)
KNUCKLE_AT_REST = 2.0        # cm2 of knuckle that may show at a joint at rest
ROOT_RADIUS = 0.20           # m: the limb surface round the shoulder / hip joint tested for attachment
INSIDE_REACH = 0.30          # m: the outer surface round each cut tested for sinking into the neighbour
CONTACT_REACH = 0.30         # m: a limb's surface farther than this from its shoulder / hip joint is tested for contact
CONTACT = 3.0                # cm: how much deeper than at rest a limb may sink into the body or another limb in a natural range
LIMBS = ("LeftArm", "RightArm", "LeftLeg", "RightLeg")
ARMS, LEGS = ["LeftArm", "RightArm"], ["LeftLeg", "RightLeg"]
BODY = ("Torso", "Head", "Jaw")
AGAINST = {"LeftArm": ["Torso", "Head", "Jaw", "LeftLeg", "RightLeg", "RightArm"],
           "RightArm": ["Torso", "Head", "Jaw", "LeftLeg", "RightLeg", "LeftArm"],
           "LeftLeg": ["Torso", "RightLeg", "LeftArm", "RightArm"], "RightLeg": ["Torso", "LeftLeg", "LeftArm", "RightArm"]}
NATURAL = {                  # a natural-looking range for each limb joint (degrees, the sweep's own signs), before contact
    "Shoulder fore/aft": (-150, 60), "Shoulder out/in": (-30, 120), "Shoulder twist": (-90, 90), "Elbow": (-140, 10),
    "Wrist": (-70, 70), "Hip fore/aft": (-120, 30), "Hip out/in": (-20, 60), "Knee": (-10, 140), "Ankle": (-30, 50)}
SWEEPS = [  # (joint label, bones, axis, "out" flag, angles, the cuts measured, the roots measured, the limbs tested for contact)
    ("Neck turn", ["Neck"], "y", None, list(range(-45, 46, 5)), None, None, None),
    ("Neck nod", ["Neck"], "x", None, list(range(-40, 41, 5)), None, None, None),
    ("Head turn", ["Head"], "y", None, list(range(-45, 46, 5)), None, None, None),
    ("Head nod", ["Head"], "x", None, list(range(-40, 41, 5)), None, None, None),
    ("Head tilt", ["Head"], "z", None, list(range(-40, 41, 5)), None, None, None),
    ("Jaw open", ["Jaw"], "x", None, list(range(-5, 61, 5)), None, None, None),
    ("Waist bend", ["UpperTorso"], "x", None, list(range(-30, 46, 5)), None, LIMBS, LIMBS),
    ("Waist turn", ["UpperTorso"], "y", None, list(range(-45, 46, 5)), None, LIMBS, LIMBS),
    ("Waist side", ["UpperTorso"], "z", None, list(range(-30, 31, 5)), None, LIMBS, LIMBS),
    ("Pelvis bend", ["LowerTorso"], "x", None, list(range(-20, 31, 5)), None, LIMBS, LIMBS),
    ("Shoulder fore/aft", ["LeftUpperArm", "RightUpperArm"], "x", None, list(range(-150, 91, 10)), None, ARMS, ARMS),
    ("Shoulder out/in", ["LeftUpperArm", "RightUpperArm"], "z", "out", list(range(-40, 121, 10)), None, ARMS, ARMS),
    ("Shoulder twist", ["LeftUpperArm", "RightUpperArm"], "y", None, list(range(-90, 91, 10)), None, ARMS, ARMS),
    ("Elbow", ["LeftLowerArm", "RightLowerArm"], "x", None, list(range(-160, 31, 10)), "elbow", None, ARMS),
    ("Wrist", ["LeftHand", "RightHand"], "x", None, list(range(-90, 91, 10)), "wrist", None, ARMS),
    ("Hip fore/aft", ["LeftUpperLeg", "RightUpperLeg"], "x", None, list(range(-120, 61, 10)), None, LEGS, LEGS),
    ("Hip out/in", ["LeftUpperLeg", "RightUpperLeg"], "z", "out", list(range(-30, 81, 10)), None, LEGS, LEGS),
    ("Knee", ["LeftLowerLeg", "RightLowerLeg"], "x", None, list(range(-30, 161, 10)), "knee", None, LEGS),
    ("Ankle", ["LeftFoot", "RightFoot"], "x", None, list(range(-60, 61, 10)), "ankle", None, LEGS),
]


def log(*a):
    CM.log(TAG, *a)


def fibonacci(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)


DIRS = fibonacci(48)
PARITY = [Vector(v).normalized() for v in ((0.31, 0.53, 0.79), (-0.62, 0.17, -0.76), (0.71, -0.66, 0.24))]


def edges_of(T):
    return np.unique(np.sort(np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]]), 1), axis=0)


def tri_geom(V, T):
    P = V[T]
    cr = np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0])
    a = np.linalg.norm(cr, axis=1)
    return P.mean(1), cr / np.maximum(a, 1e-12)[:, None], 0.5 * a


def inside(bvh, P):
    """Inside a closed mesh: an odd number of crossings along a ray - the majority of three rays."""
    out = np.zeros(len(P), bool)
    for i, p in enumerate(P):
        votes = 0
        for d in PARITY:
            o, n = Vector(p), 0
            for _ in range(64):
                hit = bvh.ray_cast(o, d)
                if hit[0] is None:
                    break
                n += 1
                o = hit[0] + d * 1e-5
            votes += n % 2
        out[i] = votes >= 2
    return out


def openness(bvh, C, N):
    """For each face: the share of the directions over its side (of 48 round the sphere) that reach open air."""
    out = np.zeros(len(C))
    for i, (c, n) in enumerate(zip(C, N)):
        ds = DIRS[DIRS @ n > 0.1]
        if not len(ds):
            continue
        o = Vector(c + n * 2e-5)          # just off the face: a face close under the surface must not start outside it
        out[i] = sum(1 for d in ds if bvh.ray_cast(o, Vector(d))[0] is None) / len(ds)
    return out


class Model:
    def __init__(self):
        bpy.ops.wm.open_mainfile(filepath=CM.GAME)
        self.ao = bpy.data.objects[RIG.ARMATURE]
        self.g = GA.Rig(self.ao)
        self.obs = {k: bpy.data.objects[RIG.MESHES[k]] for k in RIG.GROUPS}
        self.T, self.piece, self.joint, self.names = {}, {}, {}, {}
        for k, ob in self.obs.items():
            me = ob.data
            lv = np.zeros(len(me.loops), np.int64)
            me.loops.foreach_get("vertex_index", lv)
            self.T[k] = lv.reshape(-1, 3)
            pc = np.zeros(len(me.vertices), np.int32)
            me.attributes["piece"].data.foreach_get("value", pc)
            self.piece[k] = pc
            jv = np.zeros(len(me.polygons), np.int32)
            me.attributes["joint"].data.foreach_get("value", jv)
            self.joint[k] = jv
            self.names[k] = [p["name"] for p in json.loads(ob["pieces"])]
        self.g.reset()
        self.rest = self.evaluate()
        off = np.cumsum([0] + [len(self.rest[k]) for k in RIG.GROUPS])
        self.allT = np.concatenate([self.T[k] + off[i] for i, k in enumerate(RIG.GROUPS)]).tolist()
        self.hd = None
        self.prep()

    def evaluate(self):
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        out = {}
        for k, ob in self.obs.items():
            e = ob.evaluated_get(dg)
            me = e.to_mesh()
            V = np.zeros(len(me.vertices) * 3)
            me.vertices.foreach_get("co", V)
            e.to_mesh_clear()
            out[k] = V.reshape(-1, 3) * STUD
        return out

    def seg_tris(self, k, name):
        T = self.T[k]
        return T[self.piece[k][T[:, 0]] == self.names[k].index(name)]

    def prep(self):
        # the two smooth skins, measured apart: the torso and the cheek walls
        self.smooth = {}
        for k, nm in (("Torso", "Torso"), ("Jaw", "CheekWalls")):
            T = self.seg_tris(k, nm)
            E = edges_of(T)
            L0 = np.linalg.norm(self.rest[k][E[:, 0]] - self.rest[k][E[:, 1]], axis=1)
            ok = L0 > 1e-5
            self.smooth[nm] = dict(mesh=k, E=E[ok], L0=L0[ok], T=T)
        # every other piece is rigid
        self.rigid = {}
        for k in RIG.GROUPS:
            E = edges_of(self.T[k])
            soft = [i for i, n in enumerate(self.names[k]) if n in ("Torso", "CheekWalls")]
            E = E[~np.isin(self.piece[k][E[:, 0]], soft)]
            L0 = np.linalg.norm(self.rest[k][E[:, 0]] - self.rest[k][E[:, 1]], axis=1)
            self.rigid[k] = (E[L0 > 1e-5], L0[L0 > 1e-5])
        # the cuts: their hidden faces (knuckles and flat faces), the outer surface round them, the section radius
        self.cuts = []
        for k in LIMBS:
            side = 1 if k.startswith("Left") else -1
            T, V = self.T[k], self.rest[k]
            C, _, _ = tri_geom(V, T)
            fseg = self.piece[k][T[:, 0]]
            cl = RIG.cuts(side)["Arm" if k.endswith("Arm") else "Leg"]
            dist = np.stack([np.linalg.norm(C - c["point"], axis=1) for c in cl], 1)
            nearest = dist.argmin(1)
            for ci, c in enumerate(cl):
                up, lo = self.names[k].index(c["upper"]), self.names[k].index(c["lower"])
                mine = np.isin(fseg, [up, lo]) & (nearest == ci)
                hidden = np.nonzero(mine & (self.joint[k] != 0))[0]
                loop = np.unique(T[(fseg == up) & (self.joint[k] == 0)])
                loop = V[loop][np.abs((V[loop] - c["point"]) @ c["normal"]) < 2e-4]
                r = float(np.linalg.norm(loop - loop.mean(0), axis=1).mean()) if len(loop) > 8 else 0.15
                near = dist[:, ci] < INSIDE_REACH
                self.cuts.append(dict(
                    mesh=k, cut=c["name"], name=f"{'left' if side > 0 else 'right'} {c['name']}", upper=c["upper"], lower=c["lower"],
                    hidden=hidden, flat=self.joint[k][hidden] == 1, radius=r,
                    outer_up=np.nonzero((fseg == up) & (self.joint[k] == 0) & near)[0][::2],
                    outer_lo=np.nonzero((fseg == lo) & (self.joint[k] == 0) & near)[0][::2],
                    T_up=self.seg_tris(k, c["upper"]).tolist(), T_lo=self.seg_tris(k, c["lower"]).tolist()))
        # limb roots: the upper arm's / thigh's outer surface round the shoulder / hip joint
        self.roots = {}
        self.T_torso = self.T["Torso"].tolist()
        for k in LIMBS:
            side = 1 if k.startswith("Left") else -1
            seg = "UpperArm" if k.endswith("Arm") else "UpperLeg"
            T = self.T[k]
            f = np.nonzero((self.piece[k][T[:, 0]] == self.names[k].index(("Left" if side > 0 else "Right") + seg)) & (self.joint[k] == 0))[0]
            C = self.rest[k][T[f]].mean(1)
            self.roots[k] = f[np.linalg.norm(C - RIG.joint(seg, side), axis=1) < ROOT_RADIUS]
        # contact: each limb's outer surface away from its shoulder / hip, against the body and the other limbs
        self.Tl = {k: self.T[k].tolist() for k in RIG.GROUPS}
        self.far = {}
        for k in LIMBS:
            side = 1 if k.startswith("Left") else -1
            seg = "UpperArm" if k.endswith("Arm") else "UpperLeg"
            f = np.nonzero(self.joint[k] == 0)[0]
            C = self.rest[k][self.T[k][f]].mean(1)
            self.far[k] = f[np.linalg.norm(C - RIG.joint(seg, side), axis=1) > CONTACT_REACH][::3]
        self.rest_contact = None
        log("faces tested: attachment", {k: len(v) for k, v in self.roots.items()}, "contact", {k: len(v) for k, v in self.far.items()},
            "hidden at the cuts", {c["name"]: (int((~c["flat"]).sum()), int(c["flat"].sum())) for c in self.cuts})

    # ------------------------------------------------------------------ the cheek walls' reference: V17 C's own
    def hd_cheeks(self, deg):
        if self.hd is None:
            before = set(bpy.data.objects)
            with bpy.data.libraries.load(CM.HD, link=False) as (src, dst):
                dst.objects = ["CheekWalls_HD", CM.HD_RIG]
            obs = [o for o in bpy.data.objects if o not in before]
            for o in obs:
                bpy.context.scene.collection.objects.link(o)
            rig = [o for o in obs if o.type == "ARMATURE"][0]
            cw = [o for o in obs if o.type == "MESH" and o.name.startswith("CheekWalls_HD")][0]
            if rig.animation_data:
                rig.animation_data.action = None
            for p in rig.pose.bones:
                p.rotation_mode = "QUATERNION"
                p.rotation_quaternion = (1, 0, 0, 0)
            cw.data.calc_loop_triangles()
            T = np.array([tuple(t.vertices) for t in cw.data.loop_triangles])
            self.hd = dict(rig=rig, cw=cw, E=edges_of(T), cache={})
            V0 = self._hd_eval(0.0)
            E = self.hd["E"]
            L0 = np.linalg.norm(V0[E[:, 0]] - V0[E[:, 1]], axis=1)
            self.hd.update(ok=L0 > 1e-6, L0=L0)
        key = round(float(deg), 2)
        if key not in self.hd["cache"]:
            V = self._hd_eval(deg)
            E, ok = self.hd["E"], self.hd["ok"]
            r = np.linalg.norm(V[E[ok, 0]] - V[E[ok, 1]], axis=1) / self.hd["L0"][ok]
            self.hd["cache"][key] = dict(p99=float(np.percentile(r, 99)), max=float(r.max()))
        return self.hd["cache"][key]

    def _hd_eval(self, deg):
        self.hd["rig"].pose.bones["Jaw"].rotation_quaternion = Euler((math.radians(deg), 0, 0), "XYZ").to_quaternion()
        bpy.context.view_layer.update()
        dg = bpy.context.evaluated_depsgraph_get()
        e = self.hd["cw"].evaluated_get(dg)
        me = e.to_mesh()
        V = np.zeros(len(me.vertices) * 3)
        me.vertices.foreach_get("co", V)
        e.to_mesh_clear()
        M = np.array(self.hd["cw"].matrix_world)
        return V.reshape(-1, 3) @ M[:3, :3].T + M[:3, 3]

    # ------------------------------------------------------------------ measures
    def contact(self, D, limbs):
        """{limb: {other: cm}}: how deep the limb's surface (away from its shoulder / hip) reaches into each other piece."""
        out, bvhs = {}, {}
        for k in limbs:
            P = D[k][self.T[k][self.far[k]]].mean(1)
            res = {}
            for o in AGAINST[k]:
                lo, hi = D[o].min(0), D[o].max(0)
                cand = P[np.all((P > lo) & (P < hi), axis=1)]
                deepest = 0.0
                if len(cand):
                    if o not in bvhs:
                        bvhs[o] = BVHTree.FromPolygons(D[o].tolist(), self.Tl[o])
                    ins = cand[inside(bvhs[o], cand)]
                    if len(ins):
                        deepest = max(bvhs[o].find_nearest(Vector(p))[3] for p in ins)
                res[o] = round(deepest * 100, 1)
            out[k] = res
        return out

    def measure(self, D, cuts="all", roots=LIMBS, jaw_deg=0.0, contact=LIMBS):
        """cuts: "all", None or a cut's name ("elbow" ...); roots: the limbs whose attachment is measured; contact: the
        limbs tested for contact with the body and the other limbs (compared with their contact at rest)."""
        out = dict(rigid_max_change_mm=0.0, cuts={}, roots={}, contact={})
        if contact:
            c = self.contact(D, contact)
            for k, res in c.items():
                ex = {o: round(v - self.rest_contact[k][o], 1) for o, v in res.items()} if self.rest_contact else res
                o = max(ex, key=ex.get)
                ob = max([b for b in ex if b in BODY], key=ex.get)
                ol = max([b for b in ex if b not in BODY], key=ex.get)
                out["contact"][k] = dict(depth_cm=res, deeper_than_rest_cm=ex[o], into=o, body=dict(into=ob, cm=ex[ob]),
                                         limbs=dict(into=ol, cm=ex[ol]))
        for k, (E, L0) in self.rigid.items():
            if len(E):
                L = np.linalg.norm(D[k][E[:, 0]] - D[k][E[:, 1]], axis=1)
                out["rigid_max_change_mm"] = max(out["rigid_max_change_mm"], float(np.abs(L - L0).max() * 1000))
        s = self.smooth["Torso"]
        V = D["Torso"]
        r = np.linalg.norm(V[s["E"][:, 0]] - V[s["E"][:, 1]], axis=1) / s["L0"]
        P0, P1 = self.rest["Torso"][s["T"]], V[s["T"]]
        n0 = np.cross(P0[:, 1] - P0[:, 0], P0[:, 2] - P0[:, 0])
        n1 = np.cross(P1[:, 1] - P1[:, 0], P1[:, 2] - P1[:, 0])
        flip = np.einsum('ij,ij->i', n0, n1) < 0
        out.update(stretch=float(r.max()), squash=float(r.min()), turned_over_cm2=float(0.5 * np.linalg.norm(n1[flip], axis=1).sum() * 1e4))
        s = self.smooth["CheekWalls"]
        V = D["Jaw"]
        r = np.linalg.norm(V[s["E"][:, 0]] - V[s["E"][:, 1]], axis=1) / s["L0"]
        ref = self.hd_cheeks(jaw_deg)
        out.update(cheeks_p99=float(np.percentile(r, 99)), cheeks_max=float(r.max()), cheeks_v17c_p99=ref["p99"], cheeks_v17c_max=ref["max"])
        todo = [c for c in self.cuts if cuts == "all" or c["cut"] == cuts]
        if todo:
            bvh_all = BVHTree.FromPolygons(np.concatenate([D[k] for k in RIG.GROUPS]).tolist(), self.allT)
        for c in todo:
            k = c["mesh"]
            C, N, A = tri_geom(D[k], self.T[k][c["hidden"]])
            vis = A * openness(bvh_all, C, N) * 1e4
            res = dict(flat_showing_cm2=round(float(vis[c["flat"]].sum()), 2), knuckle_showing_cm2=round(float(vis[~c["flat"]].sum()), 2))
            deepest = 0.0
            for mine, other in ((c["outer_lo"], c["T_up"]), (c["outer_up"], c["T_lo"])):
                bvh = BVHTree.FromPolygons(D[k].tolist(), other)
                P = D[k][self.T[k][mine]].mean(1)
                ins = inside(bvh, P)
                if ins.any():
                    deepest = max(deepest, max(bvh.find_nearest(Vector(p))[3] for p in P[ins]))
            res.update(inside_cm=round(deepest * 100, 1), inside_share=round(deepest / c["radius"], 2))
            out["cuts"][c["name"]] = res
        if roots:
            bvh_t = BVHTree.FromPolygons(D["Torso"].tolist(), self.T_torso)
            for k in roots:
                P = D[k][self.T[k][self.roots[k]]]
                area = 0.5 * np.linalg.norm(np.cross(P[:, 1] - P[:, 0], P[:, 2] - P[:, 0]), axis=1)
                out["roots"][k] = round(float(area[inside(bvh_t, P.mean(1))].sum() * 1e4), 1)
        return out

    def jaw_depth(self, D):
        rig = np.isin(self.piece["Jaw"], [i for i, n in enumerate(self.names["Jaw"]) if n != "CheekWalls"])
        P = D["Jaw"][rig]
        Vt = D["Torso"]
        lo, hi = Vt.min(0), Vt.max(0)
        cand = P[np.all((P > lo) & (P < hi), axis=1)]
        if not len(cand):
            return 0.0
        bvh = BVHTree.FromPolygons(Vt.tolist(), self.T_torso)
        ins = cand[inside(bvh, cand)]
        if not len(ins):
            return 0.0
        return float(max(bvh.find_nearest(Vector(p))[3] for p in ins) * 100)


def verdict(m):
    bad = []
    if m["stretch"] > LIMITS["stretch"]:
        bad.append("torso stretch")
    if m["squash"] < LIMITS["squash"]:
        bad.append("torso squash")
    if m["turned_over_cm2"] > LIMITS["turned_over_cm2"]:
        bad.append("torso turned over")
    if m["cheeks_p99"] > CHEEKS[0] * m["cheeks_v17c_p99"] + CHEEKS[1]:
        bad.append("cheek walls beyond V17 C's")
    for nm, c in m["cuts"].items():
        if c["flat_showing_cm2"] > FLAT_SHOWING:
            bad.append(f"flat face showing ({nm})")
    for k, a in m["roots"].items():
        if a <= 0.0:
            bad.append(f"{k} detached")
    return bad


def contact_problems(m, which=("body", "limbs")):
    """Contact deeper than CONTACT beyond rest: with the body (torso, head, jaw) and / or with the other limbs."""
    return [f"{k} into {c[w]['into']} ({c[w]['cm']:.1f} cm)" for k, c in m["contact"].items() for w in which if c[w]["cm"] > CONTACT]


def summary(m):
    cuts = m["cuts"].values()
    return dict(rigid_max_change_mm=round(m["rigid_max_change_mm"], 4), stretch=round(m["stretch"], 3), squash=round(m["squash"], 3),
                turned_over_cm2=round(m["turned_over_cm2"], 2), cheeks_p99=round(m["cheeks_p99"], 3), cheeks_max=round(m["cheeks_max"], 3),
                cheeks_v17c_p99=round(m["cheeks_v17c_p99"], 3), cheeks_v17c_max=round(m["cheeks_v17c_max"], 3),
                flat_showing_cm2=max([c["flat_showing_cm2"] for c in cuts] or [0.0]),
                knuckle_showing_cm2=round(sum(c["knuckle_showing_cm2"] for c in cuts), 1),
                inside_share=max([c["inside_share"] for c in cuts] or [0.0]),
                contact_cm=max([c["deeper_than_rest_cm"] for c in m["contact"].values()] or [0.0]),
                roots_cm2=m["roots"], jaw_in_torso_cm=m.get("jaw_in_torso_cm"), cuts=m["cuts"], contact=m["contact"])


def jaw_angle(g):
    return math.degrees(g.pb["Jaw"].rotation_quaternion.to_euler("XYZ").x)


def sweep(M):
    rows = []
    for label, bones, axis, out_flag, angles, cuts, roots, contact in SWEEPS:
        t0 = time.time()
        res = []
        for a in angles:
            M.g.reset()
            for b in bones:
                M.g.rot(b, **{axis: (-a if out_flag and b.startswith("Left") else a)})   # "out" is -z for the left limbs
            D = M.evaluate()
            m = M.measure(D, cuts=cuts, roots=roots, jaw_deg=a if label == "Jaw open" else 0.0, contact=contact)
            if label == "Jaw open":
                m["jaw_in_torso_cm"] = round(M.jaw_depth(D), 2)
            res.append((a, m, verdict(m)))
        clean_lo, clean_hi, clean_by = span(angles, {a: bad for a, m, bad in res})
        nat = NATURAL.get(label, (angles[0], angles[-1]))
        why, touch = {}, {}
        for a, m, bad in res:
            why[a] = list(bad) + contact_problems(m, ("body",)) + (["beyond a natural range"] if not nat[0] <= a <= nat[1] else [])
            touch[a] = contact_problems(m, ("limbs",))
        sug_lo, sug_hi, sug_by = span(angles, why)
        t_lo, t_hi, t_by = span(angles, touch)       # where a limb first meets another limb left at rest
        rows.append(dict(joint=label, bones=bones, axis=axis, tested=[angles[0], angles[-1]], clean=[clean_lo, clean_hi],
                         limited_by=clean_by, natural=list(nat) if label in NATURAL else None, suggested=[sug_lo, sug_hi],
                         suggested_limited_by=sug_by, other_limbs_free=[t_lo, t_hi], other_limbs_met=t_by,
                         samples=[dict(angle=a, problems=bad, contact_problems=contact_problems(m), **summary(m)) for a, m, bad in res]))
        log(f"  {label:18s} clean {clean_lo:+4d} .. {clean_hi:+4d}  suggested {sug_lo:+4d} .. {sug_hi:+4d}  other limbs free {t_lo:+4d} .. {t_hi:+4d}  "
            f"limited by {clean_by or '-'} / {sug_by or '-'} / {t_by or '-'}  ({time.time() - t0:.0f} s)")
    M.g.reset()
    return rows


def span(angles, why):
    """The widest run of angles through 0 with nothing in why[angle], and the first reason beyond it each way."""
    lo = hi = 0
    for a in sorted([a for a in angles if a <= 0], reverse=True):
        if why[a]:
            break
        lo = a
    for a in sorted([a for a in angles if a >= 0]):
        if why[a]:
            break
        hi = a
    by = {}
    neg = [a for a in angles if a < lo]
    pos = [a for a in angles if a > hi]
    if neg:
        by["neg"] = dict(angle=max(neg), by=why[max(neg)])
    if pos:
        by["pos"] = dict(angle=min(pos), by=why[min(pos)])
    return lo, hi, by


def poses(M):
    out = []
    for name, shows, fn, part in GA.POSES:
        GA.pose(M.g, name)
        D = M.evaluate()
        m = M.measure(D, jaw_deg=jaw_angle(M.g))
        m["jaw_in_torso_cm"] = round(M.jaw_depth(D), 2)
        bad = verdict(m) + contact_problems(m)
        out.append(dict(name=name, shows=shows, part=part, problems=bad, **summary(m)))
        s = out[-1]
        log(f"  {name:16s} torso {s['stretch']:.2f}/{s['squash']:.2f}  cheeks {s['cheeks_p99']:.2f} (V17 C {s['cheeks_v17c_p99']:.2f})  "
            f"flat {s['flat_showing_cm2']:.1f}  knuckles {s['knuckle_showing_cm2']:.0f} cm2  inside {s['inside_share']:.2f}  "
            f"contact {s['contact_cm']:+.1f} cm  jaw-in-torso {s['jaw_in_torso_cm']:.1f} cm  rigid {s['rigid_max_change_mm']:.3f} mm  {bad or 'clean'}")
    M.g.reset()
    return out


def write_md(R):
    L = ["# Green Stalker V17 final - rig audit", "",
         "Measured by `src/gs17f_audit.py` on `model/green_stalker_v17_final_game.blend` (every number: `analysis/rig_audit.json`).", "",
         "## What is measured", "",
         "* **Rigid pieces** - the skull, jaw, teeth, eyes and every limb segment - follow one bone each and must not stretch at all.",
         f"* **Torso skin** (with the neck and throat): no edge longer than {LIMITS['stretch']} x or shorter than {LIMITS['squash']} x "
         f"its rest length, and at most {LIMITS['turned_over_cm2']} cm2 of triangles turned over (V3's limits).",
         f"* **Cheek walls** - the soft wall between the jaws, which V17 C itself stretches as the mouth opens: their 99th-percentile "
         f"stretch may reach {CHEEKS[0]} x V17 C's own + {CHEEKS[1]}, V17 C's cheek walls being posed by V17 C's own rig at the same jaw angle.",
         f"* **Limb joints**: no flat cut face may show - at most {FLAT_SHOWING} cm2, weighted by how open each face is to view (rays cast "
         f"from every hidden triangle against the whole posed model).  The rounded knuckles may show in a bend - that is what they are "
         f"for - but not at rest (at most {KNUCKLE_AT_REST} cm2 per joint).",
         "* **Inside of a bend** (information): how deep one segment's surface sinks into its neighbour, as a share of the joint's "
         "section radius - rigid segments overlap in the crease, as Roblox's own R15 characters do.",
         "* **Attachment**: each arm and leg keeps part of its shoulder / hip surface inside the torso.",
         f"* **Contact**: how much deeper than at rest a limb's surface, away from its shoulder / hip, reaches into the body (the "
         f"torso, the head, the jaw) or another limb - at most {CONTACT:.0f} cm in the test poses (every contact) and in a suggested "
         f"range (contact with the body).  In a sweep only the swept joint moves (on both sides at once, for the limbs), so where a "
         f"limb meets another limb is listed apart: the hands hang close beside the thighs, so a leg swung out, or an arm swung "
         f"in, meets the other within a few degrees unless that one moves too (as in the LeftLegOut and RightLegOut poses).", "",
         "## At rest", "",
         f"Largest change of any rigid edge length over every pose and sweep: **{R['rigid_max_change_mm']:.4f} mm**.", "",
         "| Joint | Section radius | Knuckle showing | Flat face showing |", "|---|---|---|---|"]
    for nm, c in R["rest"]["cuts"].items():
        L.append(f"| {nm} | {R['section_radius_cm'][nm]:.1f} cm | {c['knuckle_showing_cm2']:.2f} cm2 | {c['flat_showing_cm2']:.2f} cm2 |")
    L += ["", "Limb surface round the shoulder / hip inside the torso: " + ", ".join(f"{k} {v:.0f} cm2" for k, v in R["rest"]["roots_cm2"].items())
          + f".  At rest: {'; '.join(R['rest_problems']) or 'no problems'}.", "",
          "## Test poses", "",
          "| Pose | Shows | Torso stretch / squash | Cheek walls p99 (V17 C) | Knuckles showing cm2 | Flat face showing cm2 | Deepest overlap | Contact cm | Jaw in torso cm | Result |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for p in R["poses"]:
        L.append(f"| {p['name']} | {p['shows']} | {p['stretch']:.2f} / {p['squash']:.2f} | {p['cheeks_p99']:.2f} ({p['cheeks_v17c_p99']:.2f}) | "
                 f"{p['knuckle_showing_cm2']:.0f} | {p['flat_showing_cm2']:.1f} | {p['inside_share']:.0%} | {p['contact_cm']:+.1f} | "
                 f"{p['jaw_in_torso_cm']:.1f} | {', '.join(p['problems']) or 'clean'} |")
    L += ["", "## Range of each joint", "",
          "Each joint swept on its own (both sides together for the limbs).  **Clean**: the widest angles each way with the mesh "
          "itself sound - no flat face showing, the torso and the cheek walls within their limits, every limb attached.  "
          "**Suggested**: within the clean range, also a natural-looking angle (the natural range below, for the limbs) with no "
          f"limb sinking more than {CONTACT:.0f} cm deeper than at rest into the body or another limb.  Signs as in "
          "`docs/RIG_HIERARCHY.md`: for the limbs negative x swings forward and \"out\" raises the limb sideways; the elbow bends "
          "with negative x, the knee with positive x, the foot tips toe-down with positive x.", "",
          "| Joint | Bone(s) | Axis | Tested | Clean range | Limited by | Natural range | Suggested range | Limited by | Clear of the other limbs (at rest) |",
          "|---|---|---|---|---|---|---|---|---|---|"]
    for r in R["sweeps"]:
        lim = "; ".join(f"{v['angle']:+d}: {', '.join(v['by'])}" for v in r["limited_by"].values()) or "-"
        slim = "; ".join(f"{v['angle']:+d}: {', '.join(v['by'])}" for v in r["suggested_limited_by"].values()) or "-"
        nat = f"{r['natural'][0]:+d} .. {r['natural'][1]:+d}" if r["natural"] else "-"
        met = "; ".join(f"{v['angle']:+d}: {', '.join(v['by'])}" for v in r["other_limbs_met"].values())
        L.append(f"| {r['joint']} | {', '.join(r['bones'])} | {r['axis']} | {r['tested'][0]:+d} .. {r['tested'][1]:+d} | "
                 f"**{r['clean'][0]:+d} .. {r['clean'][1]:+d}** | {lim} | {nat} | **{r['suggested'][0]:+d} .. {r['suggested'][1]:+d}** | {slim} | "
                 f"{r['other_limbs_free'][0]:+d} .. {r['other_limbs_free'][1]:+d}{' (beyond: ' + met + ')' if met else ''} |")
    os.makedirs(os.path.join(CM.ROOT, "docs"), exist_ok=True)
    open(os.path.join(CM.ROOT, "docs", "RIG_AUDIT.md"), "w").write("\n".join(L) + "\n")


def main():
    t0 = time.time()
    M = Model()
    M.rest_contact = M.contact(M.rest, LIMBS)
    log("contact at rest (cm):", M.rest_contact)
    rest = M.measure(M.rest)
    R = dict(limits=LIMITS, cheeks=CHEEKS, flat_showing_cm2_allowed=FLAT_SHOWING, knuckle_at_rest_cm2_allowed=KNUCKLE_AT_REST,
             contact_allowed_cm=CONTACT, natural=NATURAL, rest_contact_cm=M.rest_contact,
             section_radius_cm={c["name"]: round(c["radius"] * 100, 1) for c in M.cuts}, rest=summary(rest))
    R["rest_problems"] = verdict(rest) + [f"knuckle showing ({nm})" for nm, c in rest["cuts"].items() if c["knuckle_showing_cm2"] > KNUCKLE_AT_REST]
    log("rest:", {nm: (c["knuckle_showing_cm2"], c["flat_showing_cm2"]) for nm, c in rest["cuts"].items()}, "roots", rest["roots"],
        "problems", R["rest_problems"] or "none", f"({time.time() - t0:.0f} s)")
    R["poses"] = poses(M)
    log(f"poses done ({time.time() - t0:.0f} s)")
    R["sweeps"] = sweep(M)
    R["rigid_max_change_mm"] = max([R["rest"]["rigid_max_change_mm"]] + [p["rigid_max_change_mm"] for p in R["poses"]]
                                   + [s["rigid_max_change_mm"] for r in R["sweeps"] for s in r["samples"]])
    CM.save_json("rig_audit.json", R)
    write_md(R)
    log(f"done ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
