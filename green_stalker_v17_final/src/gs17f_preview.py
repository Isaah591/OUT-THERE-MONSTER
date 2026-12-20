"""Green Stalker V17 final - renders of the game model: neutral against posed, game against high detail, the joints
close up, and the skeleton.

    bvenv/bin/python green_stalker_v17_final/src/gs17f_preview.py [sheet ...]
        sheets: rest head arms legs torso joints rig  (default: all)

Reads model/green_stalker_v17_final_game.blend and, for the rest comparison, the final high-detail model (V17 C),
both read only.  Cycles on the CPU, one light set-up for every render.  Writes renders/gs17f_*.png:
    gs17f_rest_game_vs_highdetail.png   the game model at rest beside V17 C's high-detail model
    gs17f_poses_head.png                neutral beside the head, jaw and eye poses (head close-ups)
    gs17f_poses_arms.png                neutral beside each arm's poses (full body)
    gs17f_poses_legs.png                neutral beside each leg's poses
    gs17f_poses_torso_combined.png      neutral beside the torso poses and the three combined poses
    gs17f_joints_closeup.png            the left elbow and the left knee bending, close up (the knuckles)
    gs17f_rig_reference.png             the skeleton drawn on the model, front and side, every bone named
"""
import os, sys, math, json, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import numpy as np
import bpy
from mathutils import Vector, Matrix
from PIL import Image, ImageDraw, ImageFont
import gs17f_common as CM
import gs17f_rig as RIG
import gs17f_anim as GA

TAG = "gs17f_preview"
STUD = RIG.STUD
FONT = "/usr/share/fonts/truetype/dejavu/DejaVuSans.ttf"
FONT_B = "/usr/share/fonts/truetype/dejavu/DejaVuSans-Bold.ttf"
SAMPLES = int(os.environ.get("PREVIEW_SAMPLES", "32"))
BG = (0.20, 0.21, 0.23, 1.0)
HD_NAMES = ["Skull_HD", "GumUpper_HD", "TeethUpper_HD", "Eyeballs_HD", "Pupils_HD", "Mandible_HD", "GumLower_HD",
            "TeethLower_HD", "Tongue_HD", "CheekWalls_HD", "Torso_HD", "LeftArm_HD", "RightArm_HD", "LeftLeg_HD", "RightLeg_HD"]


def log(*a):
    CM.log(TAG, *a)


def font(size, bold=False):
    return ImageFont.truetype(FONT_B if bold else FONT, size)


class Scene:
    def __init__(self):
        bpy.ops.wm.open_mainfile(filepath=CM.GAME)
        self.sc = sc = bpy.context.scene
        self.ao = bpy.data.objects[RIG.ARMATURE]
        self.ao.scale = (STUD, STUD, STUD)           # the game model (studs) shown in metres, beside the high detail
        self.ao.hide_render = True
        self.g = GA.Rig(self.ao)
        self.meshes = [bpy.data.objects[RIG.MESHES[k]] for k in RIG.GROUPS]
        sc.render.engine = "CYCLES"
        sc.cycles.device = "CPU"
        sc.cycles.samples = SAMPLES
        sc.cycles.use_denoising = True
        sc.render.film_transparent = False
        sc.view_settings.view_transform = "Standard"
        w = bpy.data.worlds.new("PreviewWorld")
        sc.world = w
        w.use_nodes = True
        w.node_tree.nodes["Background"].inputs[0].default_value = BG
        w.node_tree.nodes["Background"].inputs[1].default_value = 0.9
        for nm, rot, e in (("Key", (52, -18, -32), 3.4), ("Fill", (70, 10, 40), 0.9), ("Rim", (62, 0, 165), 2.0)):
            s = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
            sc.collection.objects.link(s)
            s.data.energy = e
            s.data.angle = math.radians(4)
            s.rotation_euler = tuple(math.radians(a) for a in rot)
        self.cam = bpy.data.objects.new("Camera", bpy.data.cameras.new("Camera"))
        sc.collection.objects.link(self.cam)
        sc.camera = self.cam
        self.hd = []

    def load_hd(self, dx):
        with bpy.data.libraries.load(CM.HD, link=False) as (src, dst):
            dst.objects = HD_NAMES
        for o in dst.objects:
            mw = o.matrix_world.copy()
            o.parent = None
            o.matrix_world = mw
            o.modifiers.clear()
            self.sc.collection.objects.link(o)
            o.location.x += dx
            self.hd.append(o)

    def show_hd(self, on):
        for o in self.hd:
            o.hide_render = not on
        for o in self.meshes:
            o.hide_render = on

    def look(self, target, az, el, dist, lens=50, ortho=None, shift=(0, 0)):
        """Camera aimed at target (metres) from azimuth az (0 = in front of the creature, + toward its left) and
        elevation el (degrees)."""
        t = Vector(target)
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        self.cam.location = t + d * dist
        self.cam.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler()
        cd = self.cam.data
        if ortho:
            cd.type = "ORTHO"
            cd.ortho_scale = ortho
        else:
            cd.type = "PERSP"
            cd.lens = lens
        cd.shift_x, cd.shift_y = shift

    def render(self, path, w, h):
        self.sc.render.resolution_x, self.sc.render.resolution_y = w, h
        self.sc.render.resolution_percentage = 100
        self.sc.render.filepath = path
        bpy.ops.render.render(write_still=True)
        return Image.open(path).convert("RGB")

    def pose(self, name):
        GA.pose(self.g, name)
        bpy.context.view_layer.update()


TMP = os.path.join(CM.WORK, "preview")


def wrap(d, text, fnt, width):
    """Split text into lines no wider than width pixels (a single over-long word keeps its own line)."""
    lines, cur = [], ""
    for w in text.split():
        t = f"{cur} {w}".strip()
        if not cur or d.textlength(t, font=fnt) <= width:
            cur = t
        else:
            lines.append(cur)
            cur = w
    return lines + ([cur] if cur else [])


def panel_grid(rows, title, subtitle, cell_w, cell_h, out):
    """rows: [[(image, label, sub), ...], ...] -> one sheet.  Captions wrap to their cell; the subtitle to the sheet."""
    pad = 14
    ncol = max(len(r) for r in rows)
    W = pad + ncol * (cell_w + pad)
    m = ImageDraw.Draw(Image.new("RGB", (1, 1)))
    sub_lines = wrap(m, subtitle, font(15), W - 2 * pad)
    cap_lines = [[wrap(m, sub, font(13), cell_w - 4) for (_, _, sub) in r] for r in rows]
    head_h = 56 + 20 * len(sub_lines)
    lab_h = 33 + 17 * max(len(c) for r in cap_lines for c in r)
    H = head_h + len(rows) * (cell_h + lab_h + pad) + pad
    sheet = Image.new("RGB", (W, H), (24, 25, 28))
    d = ImageDraw.Draw(sheet)
    d.text((pad, 12), title, font=font(24, True), fill=(235, 235, 235))
    for i, ln in enumerate(sub_lines):
        d.text((pad, 44 + 20 * i), ln, font=font(15), fill=(185, 185, 190))
    y = head_h
    for r, caps in zip(rows, cap_lines):
        x = pad
        for (im, lab, sub), lines in zip(r, caps):
            sheet.paste(im.resize((cell_w, cell_h), Image.LANCZOS), (x, y))
            d.text((x + 2, y + cell_h + 5), lab, font=font(16, True), fill=(240, 240, 240))
            for i, ln in enumerate(lines):
                d.text((x + 2, y + cell_h + 27 + 17 * i), ln, font=font(13), fill=(175, 175, 180))
            x += cell_w + pad
        y += cell_h + lab_h + pad
    sheet.save(out, optimize=True)
    log("sheet", out)


CENTRE = (0.0, 0.0, 1.12)        # the body's middle, metres


def sheet_rest(S):
    S.load_hd(0.0)
    with open(os.path.join(CM.ANALYSIS, "game_model.json")) as f:     # written by gs17f_build.py
        game_tris = f"{json.load(f)['triangles_total'] / 1000:.0f}k triangles, 1024 px maps"
    cells = []
    for (az, el, lab) in ((0, 4, "front"), (35, 8, "three-quarter (creature's left)"), (-35, 8, "three-quarter (creature's right)")):
        S.look(CENTRE, az, el, 7.2, lens=55)
        row = []
        for hd in (False, True):
            S.show_hd(hd)
            im = S.render(os.path.join(TMP, f"rest_{az}_{int(hd)}.png"), 620, 900)
            row.append((im, "V17 C high detail" if hd else "Game model (rigged)", f"{lab}; {'2.9 M triangles, procedural' if hd else game_tris}"))
        cells.append(row)
    S.show_hd(False)
    rows = [[cells[0][0], cells[0][1], cells[1][0], cells[1][1], cells[2][0], cells[2][1]]]
    panel_grid(rows, "Green Stalker V17 final - game model against V17 C's high-detail model, at rest",
               "Same lighting and camera in each pair.  The game model: eight MeshParts on one 20-bone skeleton, maps baked from V17 C.",
               400, 580, os.path.join(CM.RENDERS, "gs17f_rest_game_vs_highdetail.png"))
    # head close-up pair
    cells = []
    for (az, el) in ((0, 2), (30, 6)):
        S.look((0.0, -0.36, 2.10), az, el, 2.2, lens=70)
        for hd in (False, True):
            S.show_hd(hd)
            im = S.render(os.path.join(TMP, f"resthead_{az}_{int(hd)}.png"), 700, 640)
            cells.append((im, "V17 C high detail" if hd else "Game model", "front" if az == 0 else "three-quarter"))
    S.show_hd(False)
    panel_grid([cells], "Green Stalker V17 final - the face: game model against V17 C (option C, L4 + L1)",
               "The chosen asymmetrical eyes, V10's mouth, jaw and teeth: the game head is V17 C's own head, simplified, with V17 C's surface baked on.",
               560, 512, os.path.join(CM.RENDERS, "gs17f_rest_face_game_vs_highdetail.png"))


def render_poses(S, names, view, w, h, prefix):
    out = []
    for nm in names:
        S.pose(nm)
        S.look(*view)
        im = S.render(os.path.join(TMP, f"{prefix}_{nm}.png"), w, h)
        shows = "rest pose" if nm == "Neutral" else GA.POSE[nm][1]
        out.append((im, nm, shows))
    S.pose("Neutral")
    return out


def sheet_head(S):
    v_front = ((0.0, -0.33, 2.08), 0, 3, 2.6, 62)
    v_three = ((0.0, -0.42, 1.98), 35, 4, 1.7, 62)      # close enough to see the jaw drop on the sheet
    r1 = render_poses(S, ["Neutral", "HeadTurnLeft", "HeadTurnRight", "HeadNodDown", "HeadRaise", "HeadTilt"], v_front, 560, 560, "head")
    r2 = render_poses(S, ["Neutral", "JawPartlyOpen", "JawFullyOpen"], v_three, 560, 560, "jaw")
    r3 = render_poses(S, ["Neutral", "EyesLook"], ((0.0, -0.45, 2.15), 0, 0, 1.2, 80), 560, 560, "eyes")
    panel_grid([r1, r2 + r3], "Green Stalker V17 final - head, jaw and eyes: neutral against posed",
               "Row 1: head and neck (front).  Row 2: the jaw at V17 C's own partly- and fully-open positions (three-quarter close-up), and the eyes turning "
               "on their eyeballs' centres (close-up).", 360, 360, os.path.join(CM.RENDERS, "gs17f_poses_head.png"))


def sheet_arms(S):
    vl = (CENTRE, 40, 6, 6.0, 50)        # 6.0: room for the arm raised out to the side
    vr = (CENTRE, -40, 6, 6.0, 50)
    r1 = render_poses(S, ["Neutral", "LeftArmForward", "LeftArmBack", "LeftArmOut", "LeftElbowBend", "LeftWristBend"], vl, 520, 700, "larm")
    r2 = render_poses(S, ["Neutral", "RightArmForward", "RightArmBack", "RightArmOut", "RightElbowBend", "RightWristBend"], vr, 520, 700, "rarm")
    panel_grid([r1, r2], "Green Stalker V17 final - arms: neutral against posed, each arm on its own",
               "Row 1: the creature's left arm, seen from its front-left.  Row 2: its right arm, from its front-right.  Shoulder, elbow and wrist "
               "(the hand is the blunt stump).", 340, 458, os.path.join(CM.RENDERS, "gs17f_poses_arms.png"))


def sheet_legs(S):
    vl = (CENTRE, 55, 5, 5.2, 50)
    vr = (CENTRE, -55, 5, 5.2, 50)
    r1 = render_poses(S, ["Neutral", "LeftLegForward", "LeftLegBack", "LeftLegOut", "LeftKneeBend", "LeftAnkleBend"], vl, 520, 700, "lleg")
    r2 = render_poses(S, ["Neutral", "RightLegForward", "RightLegBack", "RightLegOut", "RightKneeBend", "RightAnkleBend"], vr, 520, 700, "rleg")
    panel_grid([r1, r2], "Green Stalker V17 final - legs: neutral against posed, each leg on its own",
               "Row 1: the creature's left leg, seen from its front-left.  Row 2: its right leg, from its front-right.  Hip, knee and ankle "
               "(the foot is the plinth).", 340, 458, os.path.join(CM.RENDERS, "gs17f_poses_legs.png"))


def sheet_torso(S):
    v1 = (CENTRE, 35, 6, 5.2, 50)
    v2 = (CENTRE, -60, 8, 5.2, 50)
    r1 = render_poses(S, ["Neutral", "TorsoBend", "TorsoTwist", "LungeReach", "CrouchMenace", "StalkingStride"], v1, 520, 700, "comb1")
    r2 = render_poses(S, ["Neutral", "TorsoBend", "TorsoTwist", "LungeReach", "CrouchMenace", "StalkingStride"], v2, 520, 700, "comb2")
    panel_grid([r1, r2], "Green Stalker V17 final - torso and combined poses: neutral against posed",
               "Row 1: from the creature's front-left.  Row 2: from its right side.  Combined poses move the head, jaw, torso, both arms and both legs "
               "together.", 340, 458, os.path.join(CM.RENDERS, "gs17f_poses_torso_combined.png"))


def sheet_joints(S):
    cells = []
    el = RIG.joint("LowerArm", 1)
    kn = RIG.joint("LowerLeg", 1)
    def cap(a, limit):
        if a == 0:
            return "at rest: each knuckle hidden inside the other segment"
        return "the knuckles fill the bend" + (f" (the suggested limit is {limit})" if a >= limit - 10 else "")

    for a in (0, 45, 90, 130):
        S.g.reset()
        S.g.rot("LeftLowerArm", x=-a)
        bpy.context.view_layer.update()
        S.look(tuple(el + np.array([0.0, -0.08, -0.05])), 90, 8, 2.3, lens=60)
        cells.append((S.render(os.path.join(TMP, f"elbow_{a}.png"), 560, 560), f"Left elbow {a} deg", cap(a, 140)))
    row2 = []
    for a in (0, 45, 90, 120):          # 120 = the audit's suggested knee limit (at 130 the foot meets the seat)
        S.g.reset()
        S.g.rot("LeftLowerLeg", x=a)
        bpy.context.view_layer.update()
        S.look(tuple(kn + np.array([0.0, 0.05, 0.0])), 90, 6, 2.6, lens=60)
        row2.append((S.render(os.path.join(TMP, f"knee_{a}.png"), 560, 560), f"Left knee {a} deg", cap(a, 120)))
    S.pose("Neutral")
    panel_grid([cells, row2], "Green Stalker V17 final - the limb joints close up (seen from the creature's left side)",
               "Each segment is rigid; at each cut both segments end in a rounded, crust-covered knuckle hidden inside the other at rest; "
               "as the joint bends the knuckles fill the outside of the bend - no stretching, no gap.", 400, 400,
               os.path.join(CM.RENDERS, "gs17f_joints_closeup.png"))


def sheet_rig(S):
    """The skeleton drawn over orthographic front and side renders, every bone named."""
    S.pose("Neutral")
    bones = [(b.name, b.parent.name if b.parent else None, np.array(b.head_local) * STUD, np.array(b.tail_local) * STUD)
             for b in S.ao.data.bones]
    out = []
    H = 1500
    for view, az in (("front", 0), ("side (creature's left)", 90)):
        ortho = 2.75
        S.look((0.0, 0.0, 1.17), az, 0, 8.0, ortho=ortho)
        W = int(H * 0.62)
        im = S.render(os.path.join(TMP, f"rig_{az}.png"), W, H)
        im = Image.blend(im, Image.new("RGB", im.size, (20, 20, 22)), 0.45)
        d = ImageDraw.Draw(im)
        scale = H / ortho                         # pixels per metre (ortho_scale spans the larger side, the height)

        def px(p):
            # front: the image's right is +x (the creature's left); side, seen from its left: the image's right is +y (its back)
            u = p[0] if az == 0 else p[1]
            return (W / 2 + u * scale, H / 2 - (p[2] - 1.17) * scale)
        cols = {"Root": (200, 200, 200), "LowerTorso": (255, 210, 80), "UpperTorso": (255, 210, 80), "Neck": (120, 220, 255),
                "Head": (120, 220, 255), "Jaw": (255, 120, 120), "LeftEye": (255, 80, 80), "RightEye": (255, 80, 80)}
        # the side view shows the centre line and the creature's left side only (its right limbs sit exactly behind)
        shown = [b for b in bones if az == 0 or "Right" not in b[0]]
        for nm, par, h, t in shown:
            c = cols.get(nm, (130, 255, 140) if "Left" in nm else (190, 140, 255))
            d.line([px(h), px(t)], fill=c, width=5)
            r = 7
            x, y = px(h)
            d.ellipse([x - r, y - r, x + r, y + r], outline=c, width=3)
        # labels: beside each bone's middle, moved to the first free spot so that no two overlap
        f = font(17, True)
        placed = []
        for nm, par, h, t in shown:
            if nm == "Root":
                continue
            x, y = px((h + t) / 2)
            c = cols.get(nm, (130, 255, 140) if "Left" in nm else (190, 140, 255))
            tw = int(f.getlength(nm))
            right, left = 14, -14 - tw
            sides = (left, right) if (az == 0 and h[0] < -0.01) else (right, left)   # the creature's right: image left
            spots = [(dx, dy) for dy in (-9, -31, 13, -53, 35, -75, 57) for dx in sides]
            for dx, dy in spots:
                box = (x + dx - 3, y + dy - 3, x + dx + tw + 3, y + dy + 23)
                inside = box[0] >= 0 and box[2] <= W and box[1] >= 0 and box[3] <= H
                if inside and not any(box[0] < b[2] and b[0] < box[2] and box[1] < b[3] and b[1] < box[3] for b in placed):
                    break
            placed.append(box)
            d.text((x + dx, y + dy), nm, font=f, fill=c, stroke_width=3, stroke_fill=(16, 16, 18))
        out.append((im, f"Skeleton - {view}", "20 bones; joints drawn as circles at each bone's head" if az == 0 else
                    "the centre line and the creature's left side (its right limbs sit directly behind them)"))
    panel_grid([out], "Green Stalker V17 final - skeleton (20 bones)",
               "Root > LowerTorso > UpperTorso > Neck > Head > Jaw, LeftEye, RightEye; arms on UpperTorso (UpperArm > LowerArm > Hand); "
               "legs on LowerTorso (UpperLeg > LowerLeg > Foot).", 560, 900, os.path.join(CM.RENDERS, "gs17f_rig_reference.png"))


SHEETS = dict(rest=sheet_rest, head=sheet_head, arms=sheet_arms, legs=sheet_legs, torso=sheet_torso, joints=sheet_joints, rig=sheet_rig)


def main(which):
    t0 = time.time()
    os.makedirs(TMP, exist_ok=True)
    os.makedirs(CM.RENDERS, exist_ok=True)
    for nm in which:
        S = Scene()
        SHEETS[nm](S)
        log(f"{nm} done ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    args = [a for a in sys.argv[sys.argv.index("--") + 1:]] if "--" in sys.argv else [a for a in sys.argv[1:] if not a.startswith("-")]
    main(args or list(SHEETS))
