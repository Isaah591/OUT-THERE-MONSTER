"""Green Stalker V12 - the gaze measured: where V10's, V11's and V12's pupils sit in their openings as
seen, where V12's are and which way they look against V10's, the eyeballs against the skull, and over
what angles each pupil can be seen.

    bvenv/bin/python green_stalker_v12/src/gs12_eye_check.py [openings,pupils,eyeballs,sight]
        (after gs12_build.py, and gs12_render.py face, eyes and player for the first)

1. The pupils in the openings, in V10's, V11's and V12's renders (green_stalker_v10/renders/<group>/
   V10_<view>.png, V11's, and renders/<group>/V12_<view>.png - the same cameras, lighting and
   settings, the jaw at rest) from the front close-up (CLOSE['front']), the eyes' front camera
   (EYES['front']), 14 degrees round (EYES['off_front']) and the player's place (PLAYER['player']: 3.2 m
   in front of the head, 8 degrees under its eyes).  Each opening is the dark round its pupil
   (gs12_concept.openings: luminance under 0.025, flooded out from the pupil); for each pupil, in cm at
   the face (each camera's width over its pixels): the share of the way down the dark at its column
   (and the dark over and under it), the share of the way in from the opening's outer edge toward the
   nose at its row (and the dark to either side); for the pair, how much higher the left one is, and
   how far their middle is from the face's centre line (+ = toward the creature's left).  V11's openings
   are narrowed by its plating (V11 kept V10's pupils); V12's are V10's.
2. The pupils' places (head and world frames): V12's against V10's - moved across (in toward the nose),
   up and back; how deep each sits behind the face's front at its height; the pair's middle against the
   face's centre line; the way each eye looks (V12: at the player's eye in the player's view; V10: 6
   degrees down in the head, straight ahead) and where the eye bones point, from the saved files.
3. The eyeballs against the skull (V10's, which V12 carries over): from the skull's field (gs12_head.
   skull_field) - the share of each eyeball's surface inside the bone - and from the saved meshes
   (Eyeballs_HD inside Skull_HD: vertices inside by ray parity, and the nearest distances), V10's file
   and V12's.
4. Sight: over what angles each pupil can be seen past the skull and the other head pieces (the share of
   its facing half not hidden, from 3 m) - going round it to either side at 2 degrees above, and from
   the front going below and above - V10's pupils and V12's, on V12's file (its skull, mouth and body are
   V10's).  A player 3.2 m off sees the eyes from about 10 degrees below, at 1.5 m from about 20.
Writes analysis/eye_check.json.
"""
import os, sys, json, math
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import gs12_head as H                                 # (puts V3's src on the path)
import gs12_concept as K
import gs3_body as B
import gs3_sdf as S
from PIL import Image

ROOT = os.path.dirname(HERE)
REPO = os.path.dirname(ROOT)
V10_HD = os.path.join(REPO, "green_stalker_v10", "model", "green_stalker_v10_highdetail.blend")
V12_HD = os.environ.get("GS12_OUT", os.path.join(ROOT, "model", "green_stalker_v12_highdetail.blend"))
RIGS = {"V10": "GreenStalkerV10_HeadRig", "V12": "GreenStalkerV12_HeadRig"}
RENDERS = {"V10": os.path.join(REPO, "green_stalker_v10", "renders"),
           "V11": os.path.join(REPO, "green_stalker_v11", "renders"),
           "V12": os.path.join(ROOT, "renders")}
VIEWS = {   # name: (render group, view, camera (as gs12_render's: azimuth, elevation, target, distance, width))
    "front close-up": ("face", "front", (0, 2, (0.0, -0.40, 2.04), 6.0, 0.72)),
    "eyes from the front": ("eyes", "front", (0, 2, (0.0, -0.46, 2.11), 6.0, 0.34)),
    "eyes 14 deg round": ("eyes", "off_front", (14, 2, (0.0, -0.46, 2.11), 6.0, 0.34)),
    "the player's view": ("player", "player", (0, -8, (0.0, -0.45, 2.02), 3.2, 0.80)),
}
PLAYER_EYE = np.array([0.0, -0.45 - 3.2 * math.cos(math.radians(8.0)), 2.02 - 3.2 * math.sin(math.radians(8.0))])
OUT = os.path.join(ROOT, "analysis", "eye_check.json")


def log(*a):
    print("[gs12_eye_check]", *a, flush=True)


def pupils_world(version):
    """World centres of a version's pupils (left, right) - V11's are V10's."""
    return B.head_to_world(np.array(H.pupil_centres(version)))


def sphere_dirs(n):
    i = np.arange(n) + 0.5
    phi = np.arccos(1 - 2 * i / n)
    th = math.pi * (1 + 5 ** 0.5) * i
    return np.stack([np.cos(th) * np.sin(phi), np.sin(th) * np.sin(phi), np.cos(phi)], 1)


# ----------------------------------------------------------------------------- 1. the pupils in the openings

def place(reg, pupil, cm_px, side):
    """A pupil's place in its opening's dark: side 'right' (the creature's right: the picture's left, its
    nose to the picture's right) or 'left'."""
    px, py = pupil
    c, r = int(round(px)), int(round(py))
    col = np.nonzero(reg[:, max(c - 1, 0):c + 2].any(1))[0]
    row = np.nonzero(reg[max(r - 1, 0):r + 2, :].any(0))[0]
    top, bottom = col.min(), col.max() + 1
    if side == "right":
        outer, inner = row.min(), row.max() + 1
    else:
        outer, inner = row.max() + 1, row.min()
    return dict(down_pct=round(float((py - top) / (bottom - top) * 100.0), 1),
                dark_over_cm=round(float((py - top) * cm_px), 2), dark_under_cm=round(float((bottom - py) * cm_px), 2),
                in_pct=round(float((px - outer) / (inner - outer) * 100.0), 1),
                dark_outward_cm=round(float(abs(px - outer) * cm_px), 2), dark_inward_cm=round(float(abs(inner - px) * cm_px), 2))


def openings_section():
    out = {}
    for name, (group, view, cam) in VIEWS.items():
        row = {}
        for v in ("V10", "V11", "V12"):
            im = Image.open(os.path.join(RENDERS[v], group, f"{v}_{view}.png")).convert("RGB")
            pw = pupils_world(v)
            pp = sorted(tuple(float(c) for c in p) for p in K.project(pw, cam, im.width))      # the picture's left first
            cm_px = cam[4] / im.width * 100.0
            regs = K.openings(im, pp, K.THR["render"])
            row[v] = {side: place(r, p, cm_px, side) for side, r, p in zip(("right", "left"), regs, pp)}
            mid = K.project(np.array([[0.0, float(pw[:, 1].mean()), float(pw[:, 2].mean())]]), cam, im.width)[0]
            row[v]["left_higher_cm"] = round((pp[0][1] - pp[1][1]) * cm_px, 2)
            row[v]["pair_middle_off_centre_line_cm"] = round(((pp[0][0] + pp[1][0]) / 2.0 - mid[0]) * cm_px, 2)
            row[v]["alike_pct_points"] = dict(down_pct_apart=round(abs(row[v]["right"]["down_pct"] - row[v]["left"]["down_pct"]), 1),
                                      in_pct_apart=round(abs(row[v]["right"]["in_pct"] - row[v]["left"]["in_pct"]), 1))
            row[v]["cm_per_px"] = round(cm_px, 4)
            log(f"{name}, {v}: right {row[v]['right']['down_pct']}% down {row[v]['right']['in_pct']}% in; "
                f"left {row[v]['left']['down_pct']}% down {row[v]['left']['in_pct']}% in; left higher {row[v]['left_higher_cm']} cm; "
                f"pair's middle {row[v]['pair_middle_off_centre_line_cm']} cm off the centre line")
        out[name] = row
    out["note"] = ("right = the creature's right (the picture's left).  down_pct: the share of the way down the dark at the pupil's "
                   "column; in_pct: the share of the way in from the opening's outer edge toward the nose at its row.  "
                   "pair_middle_off_centre_line_cm: + = toward the creature's left (the picture's right) - the centre line where the "
                   "pupils' depth and height cross it.  alike: how far apart the two pupils' places are (percentage points).")
    return out


# ----------------------------------------------------------------------------- 2. the pupils' places

def bones_of(path, rig):
    import bpy
    bpy.ops.wm.open_mainfile(filepath=path)
    ao = bpy.data.objects[rig]
    out = {}
    for n in ("LeftEye", "RightEye"):
        b = ao.data.bones[n]
        d = (b.tail_local - b.head_local).normalized()
        out[n] = dict(head=[round(v, 4) for v in b.head_local], down_deg=round(math.degrees(math.asin(-d.z)), 2),
                      across_deg=round(math.degrees(math.atan2(d.x, -d.y)), 2))
        if path == V12_HD:                                   # where it points, at the player's distance
            h = np.array(b.head_local)
            t = (PLAYER_EYE[1] - h[1]) / d.y
            out[n]["at_the_players_distance_m"] = [round(float(v), 3) for v in h + t * np.array(d)]
    return out


def pupils_section():
    out = {}
    p10, p12 = H.pupil_centres("V10"), H.pupil_centres("V12")
    w10, w12 = pupils_world("V10"), pupils_world("V12")
    g12 = H.gaze_dirs()
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    for i, (side, sx) in enumerate((("left", 1), ("right", -1))):
        dw = w12[i] - w10[i]
        gw = R @ (np.array([B.HEAD_SX, 1.0, 1.0]) * g12[i])
        gw /= np.linalg.norm(gw)
        g10 = R @ np.array([0.0, -math.cos(math.radians(6.0)), -math.sin(math.radians(6.0))])
        out[side] = dict(
            world_v10_m=[round(float(v), 4) for v in w10[i]], world_v12_m=[round(float(v), 4) for v in w12[i]],
            moved_in_toward_the_nose_cm=round(float(-sx * dw[0]) * 100.0, 2), moved_up_cm=round(float(dw[2]) * 100.0, 2),
            moved_back_cm=round(float(dw[1]) * 100.0, 2),
            behind_the_face_front_v10_cm=round(float(p10[i][1] - H.face_y(p10[i][2], p10[i][0])) * 100.0, 2),
            behind_the_face_front_v12_cm=round(float(p12[i][1] - H.face_y(p12[i][2], p12[i][0])) * 100.0, 2),
            off_the_centre_line_v10_cm=round(float(abs(w10[i][0])) * 100.0, 2), off_the_centre_line_v12_cm=round(float(abs(w12[i][0])) * 100.0, 2),
            gaze_v10=dict(down_deg=round(math.degrees(math.asin(-g10[2])), 2), in_deg=0.0),
            gaze_v12=dict(down_deg=round(math.degrees(math.asin(-gw[2])), 2), in_deg=round(math.degrees(math.atan2(-sx * gw[0], -gw[1])), 2)))
    out["pair_middle_off_centre_line_cm"] = dict(V10=round(float(w10[:, 0].mean()) * 100.0, 2), V12=round(float(w12[:, 0].mean()) * 100.0, 2))
    out["left_higher_cm"] = dict(V10=round(float(w10[0][2] - w10[1][2]) * 100.0, 2), V12=round(float(w12[0][2] - w12[1][2]) * 100.0, 2))
    out["player_eye_world_m"] = [round(float(v), 4) for v in PLAYER_EYE]
    out["eye_bones"] = {"V10": bones_of(V10_HD, RIGS["V10"]), "V12": bones_of(V12_HD, RIGS["V12"])}
    out["note"] = ("world: x = the creature's left, y = back (its front is -y), z = up.  behind_the_face_front: the pupil's depth behind "
                   "the face's front at its own height and place across (gs12_head.face_y).  gaze: degrees down from level and in toward "
                   "the face's middle, in the world (the head is pitched 4 degrees down).  eye_bones: down_deg as gaze; across_deg + = "
                   "toward the creature's left.")
    for side in ("left", "right"):
        log(f"{side}: moved in {out[side]['moved_in_toward_the_nose_cm']} cm, up {out[side]['moved_up_cm']} cm, back "
            f"{out[side]['moved_back_cm']} cm; behind the face {out[side]['behind_the_face_front_v10_cm']} -> "
            f"{out[side]['behind_the_face_front_v12_cm']} cm; gaze {out[side]['gaze_v10']} -> {out[side]['gaze_v12']}")
    return out


# ----------------------------------------------------------------------------- 3. the eyeballs against the skull

def field_contact(c, r, n=6000):
    P = c + r * sphere_dirs(n)
    D = np.asarray(H.skull_field(P, parts=True)["D"])
    return dict(surface_in_bone_pct=round(float(np.mean(D < 0)) * 100.0, 3))


def mesh_contact(path):
    """The saved eyeballs against the saved skull: vertices inside it (ray parity, two directions agreeing)
    and the nearest distances (mm) of the eyeballs' vertices to it."""
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.open_mainfile(filepath=path)

    def world_mesh(name):
        ob = bpy.data.objects[name]
        me = ob.data
        me.calc_loop_triangles()
        M = ob.matrix_world
        return [tuple(M @ v.co) for v in me.vertices], [tuple(t.vertices) for t in me.loop_triangles]
    V, T = world_mesh("Skull_HD")
    tree = BVHTree.FromPolygons(V, T)
    E, _ = world_mesh("Eyeballs_HD")
    E = np.array(E)

    def crossings(p, d):
        n, o = 0, Vector(p)
        for _ in range(200):
            hit = tree.ray_cast(o, d, 10.0)
            if hit[0] is None:
                return n
            n += 1
            o = hit[0] + d * 1e-6
        return n
    out = {}
    for side, m in (("left", E[:, 0] > 0.0), ("right", E[:, 0] <= 0.0)):
        P = E[m]
        inside = 0
        for p in P:
            a = crossings(tuple(p), Vector((0.31, 0.12, 0.94)).normalized()) % 2
            b = crossings(tuple(p), Vector((-0.27, 0.91, -0.31)).normalized()) % 2
            inside += int(a and b)
        near = np.array([(tree.find_nearest(Vector(tuple(p)))[3]) for p in P])
        out[side] = dict(vertices=int(len(P)), inside_the_skull=int(inside), nearest_to_the_skull_mm=round(float(near.min()) * 1000.0, 2))
    return out


def eyeballs_section():
    out = {"field": {}, "meshes": {}}
    for v in ("V10", "V12"):
        if v == "V10":
            cs, r = H.eye_centres("V10"), H.EYE["r"]
        else:
            cs, r = H.eye_centres("V12"), H.EYE_R
        out["field"][v] = {side: dict(radius_mm=round(r * 1000.0, 1), **field_contact(c, r)) for side, c in zip(("left", "right"), cs)}
    out["meshes"]["V10"] = mesh_contact(V10_HD)
    out["meshes"]["V12"] = mesh_contact(V12_HD)
    out["note"] = ("field: the share of each eyeball's surface (6000 points, head frame) inside the skull's field.  meshes: the saved "
                   "Eyeballs_HD's vertices inside the saved Skull_HD (both of two rays cross it an odd number of times), and the "
                   "nearest of them to it.  Both are matte black (GS5_eyeball, the sockets' GS7_socket) and out of sight in the sockets.")
    log("eyeballs:", json.dumps(out["field"]), json.dumps(out["meshes"]))
    return out


# ----------------------------------------------------------------------------- 4. sight

AZ = list(range(0, 61, 5))
EL = [10, 5, 0, -5, -10, -15, -20, -25, -30, -35, -40]


def sight_section():
    import bpy
    from mathutils import Vector
    from mathutils.bvhtree import BVHTree
    bpy.ops.wm.open_mainfile(filepath=V12_HD)
    ao = bpy.data.objects[RIGS["V12"]]
    ao.animation_data.action = bpy.data.actions["Jaw_Neutral"]
    bpy.context.scene.frame_set(1)
    dg = bpy.context.evaluated_depsgraph_get()
    V, T = [], []
    for n in ("Skull_HD", "Mandible_HD", "CheekWalls_HD", "TeethUpper_HD", "GumUpper_HD", "Torso_HD"):
        ob = bpy.data.objects[n].evaluated_get(dg)
        me = ob.to_mesh()
        me.calc_loop_triangles()
        M = ob.matrix_world
        base = len(V)
        V.extend([tuple(M @ v.co) for v in me.vertices])
        T.extend([tuple(base + i for i in t.vertices) for t in me.loop_triangles])
        ob.to_mesh_clear()
    tree = BVHTree.FromPolygons(V, T)
    S_ = sphere_dirs(400)

    def seen(p, d):
        pts = S_[S_ @ d > 0.15]
        vis = sum(tree.ray_cast(Vector(tuple(p + s * (H.PUPIL_R + 1e-4))), Vector(tuple(d)), 3.0)[0] is None for s in pts)
        return vis / len(pts)

    def direction(az, el):
        a, e = math.radians(az), math.radians(el)
        return np.array([math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)])

    def extent(vals, keys):
        """The furthest key, going out from the first, up to which the pupil is at least half in sight."""
        last = None
        for k, v in zip(keys, vals):
            if v < 0.5:
                break
            last = k
        return last
    out = {}
    for ver in ("V10", "V12"):
        pw = pupils_world(ver)
        row = {}
        for side, p in (("left", pw[0]), ("right", pw[1])):
            to_left = [seen(p, direction(a, 2)) for a in AZ]
            to_right = [seen(p, direction(-a, 2)) for a in AZ]
            ups = [seen(p, direction(0, e)) for e in EL]
            i0 = EL.index(0)
            below = extent(ups[i0:], EL[i0:])
            above = extent(ups[i0::-1], EL[i0::-1])
            row[side] = dict(round_to_its_left_deg=extent(to_left, AZ), round_to_its_right_deg=extent(to_right, AZ),
                             from_below_deg=below, from_above_deg=above,
                             seen_pct_round_to_its_left={a: round(v * 100) for a, v in zip(AZ, to_left)},
                             seen_pct_round_to_its_right={a: round(v * 100) for a, v in zip(AZ, to_right)},
                             seen_pct_from_the_front_by_elevation={e: round(v * 100) for e, v in zip(EL, ups)})
        both = dict(round_to_its_left_deg=min(row["left"]["round_to_its_left_deg"], row["right"]["round_to_its_left_deg"]),
                    round_to_its_right_deg=min(row["left"]["round_to_its_right_deg"], row["right"]["round_to_its_right_deg"]),
                    from_below_deg=max(row["left"]["from_below_deg"], row["right"]["from_below_deg"]))
        row["both_in_sight"] = both
        out[ver] = row
        log(f"sight {ver}: left {[row['left'][k] for k in ('round_to_its_left_deg', 'round_to_its_right_deg', 'from_below_deg')]}, "
            f"right {[row['right'][k] for k in ('round_to_its_left_deg', 'round_to_its_right_deg', 'from_below_deg')]}, both {both}")
    out["note"] = ("Each pupil's facing half (400 points) seen from 3 m past the skull, lower jaw, cheek walls, upper teeth and gum, and "
                   "torso (V12's file, at rest; V10's are the same).  round_to_its_left/right_deg: the furthest angle round, at 2 degrees "
                   "above, up to which at least half of it is in sight; from_below_deg / from_above_deg: the same going down (- degrees) "
                   "or up from the front.  both_in_sight: the range over which both are.")
    return out


SECTIONS = {"openings": "pupils_in_the_openings", "pupils": "pupils", "eyeballs": "eyeballs_against_the_skull", "sight": "sight"}


def main(parts=tuple(SECTIONS)):
    res = dict(about=__doc__.strip().split("\n\n", 1)[1])
    if os.path.exists(OUT):
        old = json.load(open(OUT))
        res.update({k: v for k, v in old.items() if k in SECTIONS.values()})
    fns = {"openings": openings_section, "pupils": pupils_section, "eyeballs": eyeballs_section, "sight": sight_section}
    for k in parts:
        res[SECTIONS[k]] = fns[k]()
        os.makedirs(os.path.dirname(OUT), exist_ok=True)
        json.dump(res, open(OUT, "w"), indent=1)
    log("wrote", OUT)


if __name__ == "__main__":
    main(tuple(sys.argv[1].split(",")) if len(sys.argv) > 1 else tuple(SECTIONS))
