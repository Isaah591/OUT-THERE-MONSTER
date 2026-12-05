"""Green Stalker V3 - pictures of the game model.

    bvenv/bin/python green_stalker_v3/src/gs3_preview.py views   # game model beside the high-detail model
    bvenv/bin/python green_stalker_v3/src/gs3_preview.py poses   # clip frames and deep joint bends
    bvenv/bin/python green_stalker_v3/src/gs3_preview.py rig     # rig reference picture (docs/)
    bvenv/bin/python green_stalker_v3/src/gs3_preview.py clip    # every clip in sequence, body and head close-up (MP4)
    bvenv/bin/python green_stalker_v3/src/gs3_preview.py uv      # UV layouts, alone and over the colour maps
    env: SAMPLES, RES

Rendered from the game file itself (the Roblox meshes with their baked 1024 px maps, posed by the
skeleton) in the same studio and with the same cameras as the high-detail renders (gs3_render.py).
"""
import os, sys, json, math, time, shutil, subprocess
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
from mathutils import Quaternion, Vector
from PIL import Image, ImageDraw, ImageFont
import gs3_scene as SC
import gs3_anim as GA
import gs3_render as GR
import gs3_rig as RIG
import gs3_head as H

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
GAME = os.path.join(ROOT, "model", "green_stalker_v3_game.blend")
OUT = os.path.join(ROOT, "renders", "game")
STUD = 0.28
BG, FG, DIM = (13, 14, 15), (236, 236, 232), (160, 162, 160)
FB = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono-Bold.ttf"
FR = "/usr/share/fonts/truetype/dejavu/DejaVuSansMono.ttf"


def font(size, bold=True):
    return ImageFont.truetype(FB if bold else FR, size)


def label(d, xy, text, size, fill=FG, bold=True):
    f = font(size, bold)
    d.text((xy[0] + 2, xy[1] + 2), text, font=f, fill=(0, 0, 0))
    d.text(xy, text, font=f, fill=fill)


def open_game(samples=24):
    bpy.ops.wm.open_mainfile(filepath=GAME)
    sc = bpy.context.scene
    ao = bpy.data.objects[GA.ARMATURE]
    ao.scale = (STUD,) * 3                        # studs -> metres, so the metric cameras fit
    eyes = bpy.data.objects.get(RIG.MESHES["Eyes"])
    if eyes is not None:                          # like Neon in Roblox: the pupils glow but light nothing
        eyes.visible_diffuse = False
        eyes.visible_glossy = False
    SC.studio(sc)
    SC.setup_cycles(sc, samples=samples)
    sc.render.use_persistent_data = True
    return sc, ao


def shoot(sc, view, path, res, name="Cam"):
    az, el, tgt, dist, width, size = view
    v = SC.cam(az, el, tgt, dist, width, size)
    w, h = size
    k = res / max(w, h)
    SC.aim_studio(az)
    cam = SC.camera(sc, name, tuple(v["pos"]), tuple(v["target"]), lens=v["lens"])
    SC.render(sc, cam, path, res=(int(round(w * k)), int(round(h * k))))
    im = Image.open(path).convert("RGB")
    return im, cam


def views(samples=48, res=900):
    os.makedirs(OUT, exist_ok=True)
    sc, ao = open_game(samples)
    GA.set_clip(ao, None)
    names = ["front", "three_quarter", "side", "rear", "head", "mouth"]
    game = {}
    for n in names:
        p = os.path.join(OUT, f"GreenStalkerV3_game_{n}.png")
        game[n], _ = shoot(sc, GR.VIEWS[n], p, res)
    hd = {n: Image.open(os.path.join(ROOT, "renders", "highdetail", f"GreenStalkerV3_{n}.png")).convert("RGB") for n in names}
    th = 460

    def fit(im):
        return im.resize((int(im.width * th / im.height), th), Image.LANCZOS)
    tops = [fit(hd[n]) for n in names]
    bots = [fit(game[n]) for n in names]
    W = sum(t.width for t in tops)
    im = Image.new("RGB", (W, 2 * th + 90), BG)
    d = ImageDraw.Draw(im)
    tris = {n: len(bpy.data.objects[n].data.polygons) for n in RIG.MESHES.values()}
    hd_tri = json.load(open(os.path.join(ROOT, "analysis", "highdetail_stats.json")))["triangles_total"]
    label(d, (14, 10), "GREEN STALKER V3 - HIGH-DETAIL MODEL (top) AND GAME MODEL (bottom), same cameras", 20)
    label(d, (14, 38), f"high detail {hd_tri:,} triangles;  game model {sum(tris.values()):,} triangles in 8 MeshParts "
          f"(largest {max(tris.values()):,}) with baked 1024 px maps", 14, DIM, False)
    x = 0
    for t, b, n in zip(tops, bots, names):
        im.paste(t, (x, 70))
        im.paste(b, (x, 80 + th))
        label(d, (x + 8, 76), n.replace("_", " "), 14)
        x += t.width
    im.save(os.path.join(ROOT, "renders", "GreenStalkerV3_game_vs_highdetail.png"))
    print("[gs3_preview] views done", flush=True)


POSES = [("Idle", 0.5, "idle - almost still"), ("SlowWalk", 0.12, "slow walk - left foot planted"),
         ("SlowWalk", 0.62, "slow walk - right foot planted"), ("HeadTrack", 0.30, "head track - pupils, then head"),
         ("HeadTrack", 0.68, "head track - the other way"), ("Stare", 0.5, "stare - leaning in"),
         ("HeadTilt", 0.55, "head tilt - held"), ("PsychAttack", 0.40, "psych attack 4 s - lean, tilt"),
         ("PsychAttack", 0.70, "psych attack 7 s - jaw falls open"), ("PsychAttack", 0.88, "psych attack 8.8 s - snapped upright"),
         ("PsychAttack", 0.995, "psych attack 10 s - the gape"), (None, 0, "rest (bind pose)")]
# each joint at the edge of its clean range in the audit (analysis/joint_audit.json), as the clips use them
BENDS = [("R elbow -30", [("RightLowerArm", "X", -30)]), ("L knee +30", [("LeftLowerLeg", "X", 30)]),
         ("R shoulder fwd 30", [("RightUpperArm", "X", -30)]), ("L hip fwd 60", [("LeftUpperLeg", "X", -60)]),
         ("Spine + chest bend 12+12", [("Spine", "X", 12), ("Chest", "X", 12)]), ("Head turn 30", [("Head", "Y", 30)]),
         ("Neck + head turn 12+22 (HeadTrack)", [("Neck", "Y", 12), ("Head", "Y", 22)]), ("Head tilt 25", [("Head", "Z", 25)]),
         (f"Jaw open +15 ({H.JAW_OPEN + 15:.0f} total)", [("Jaw", "X", 15)]),
         (f"Jaw closing -10 ({H.JAW_OPEN - 10:.0f} total)", [("Jaw", "X", -10)]),
         ("Shoulder out 40", [("LeftUpperArm", "Z", -40)]), ("Ankles 15", [("LeftFoot", "X", -15), ("RightFoot", "X", 15)])]


def poses(samples=16, res=420):
    os.makedirs(OUT, exist_ok=True)
    sc, ao = open_game(samples)
    view = (32, 6, (0, -0.02, 1.17), 12.0, 2.75, (420, 480))
    tiles = []
    for (clip, u, text) in POSES:
        GA.set_clip(ao, clip)
        if clip:
            n = int(bpy.data.actions[clip].frame_range[1])
            sc.frame_set(int(round(u * n)))
        im, _ = shoot(sc, view, os.path.join(OUT, "_p.png"), res)
        label(ImageDraw.Draw(im), (8, 6), text, 13)
        tiles.append(im)
    AXES = {"X": (1, 0, 0), "Y": (0, 1, 0), "Z": (0, 0, 1)}
    for (text, rot) in BENDS:
        GA.set_clip(ao, None)
        for bone, axis, deg in rot:
            ao.pose.bones[bone].rotation_quaternion = Quaternion(AXES[axis], math.radians(deg))
        bpy.context.view_layer.update()
        v = view if not text.startswith(("Jaw", "Head", "Neck")) else (25, 4, (0, -0.25, 1.95), 6.0, 0.95, (420, 480))
        im, _ = shoot(sc, v, os.path.join(OUT, "_p.png"), res)
        label(ImageDraw.Draw(im), (8, 6), text, 13)
        tiles.append(im)
    GA.set_clip(ao, None)
    os.remove(os.path.join(OUT, "_p.png"))
    per = 6
    tw, th = tiles[0].size
    rows = math.ceil(len(tiles) / per)
    sheet = Image.new("RGB", (per * tw, rows * th + 90), BG)
    d = ImageDraw.Draw(sheet)
    label(d, (14, 10), "GREEN STALKER V3 - GAME MODEL: CLIP FRAMES (rows 1-2) AND JOINTS BENT TO THE EDGE OF THEIR CLEAN RANGE (rows 3-4)", 20)
    label(d, (14, 40), "continuous limbs, smoothly skinned across shoulder, elbow, wrist, knee and ankle (each leg swings whole at the hip); the torso across pelvis, "
          "spine, chest and neck; the cheek fibres stretch from head to jaw", 13, DIM, False)
    for i, t in enumerate(tiles):
        sheet.paste(t, ((i % per) * tw, 70 + (i // per) * th))
    sheet.save(os.path.join(ROOT, "renders", "GreenStalkerV3_game_poses.png"))
    print("[gs3_preview] poses done", flush=True)


def rig(samples=24, res=1000):
    from bpy_extras.object_utils import world_to_camera_view
    sc, ao = open_game(samples)
    GA.set_clip(ao, None)
    clay = SC.NT("RigClay")
    clay.principled(**{"Base Color": (0.30, 0.29, 0.28, 1.0), "Roughness": 0.8})
    for ob in ao.children:
        if ob.type == "MESH":
            ob.data.materials.clear()
            ob.data.materials.append(clay.mat)
    cols = {"core": (240, 220, 90), "Left": (255, 120, 90), "Right": (90, 190, 255), "Jaw": (250, 250, 250)}

    def colour(n):
        if n in ("Jaw", "LeftEye", "RightEye"):
            return cols["Jaw"]
        return cols["Left"] if n.startswith("Left") else cols["Right"] if n.startswith("Right") else cols["core"]
    panels = []
    for (text, view) in (("FRONT", (0, 2, (0, -0.02, 1.17), 12.0, 2.65, (620, 760))), ("SIDE (creature's left)", (90, 2, (0, -0.05, 1.17), 12.0, 2.65, (620, 760)))):
        im, cam = shoot(sc, view, os.path.join(OUT, "_rig.png"), res)
        d = ImageDraw.Draw(im, "RGBA")
        W, H = im.size
        M = ao.matrix_world
        for b in ao.data.bones:
            hw, tw = M @ b.head_local, M @ b.tail_local
            a, c = world_to_camera_view(sc, cam, hw), world_to_camera_view(sc, cam, tw)
            pa, pc = (a.x * W, (1 - a.y) * H), (c.x * W, (1 - c.y) * H)
            col = colour(b.name)
            d.line([pa, pc], fill=col + (255,), width=4)
            d.ellipse([pa[0] - 5, pa[1] - 5, pa[0] + 5, pa[1] + 5], fill=col + (255,), outline=(0, 0, 0, 255))
        label(d, (12, 8), text, 18)
        panels.append(im)
    os.remove(os.path.join(OUT, "_rig.png"))
    # hierarchy panel
    tree, kids = [], {}
    for b in ao.data.bones:
        kids.setdefault(b.parent.name if b.parent else None, []).append(b)

    def walk(p, dep):
        for b in kids.get(p, []):
            tree.append(("    " * dep + b.name, b))
            walk(b.name, dep + 1)
    walk(None, 0)
    TW = 470
    H = panels[0].height
    tp = Image.new("RGB", (TW, H), BG)
    d = ImageDraw.Draw(tp)
    label(d, (14, 10), f"HIERARCHY ({len(ao.data.bones)} bones)", 18)
    fs = 12 if len(tree) > 40 else 13
    y = 44
    for (txt, b) in tree:
        d.text((14, y), txt, font=font(fs, False), fill=colour(b.name))
        d.text((330, y), f"{b.length:.2f} studs", font=font(fs, False), fill=DIM)
        y += fs + 5
    for t in ("Root: at the origin, on the floor; no skin weight", "Jaw: hinged under the cheekbones",
              "LeftEye / RightEye: the pupils (glow-light anchors)", "Limbs, torso, cheek fibres: smooth skin",
              "Units: studs (1 stud = 0.28 m)", "Bone X axis = the creature's left"):
        d.text((14, y + 8), t, font=font(12, False), fill=DIM)
        y += 18
    im = Image.new("RGB", (sum(p.width for p in panels) + TW, H + 50), BG)
    d = ImageDraw.Draw(im)
    label(d, (14, 10), "GREEN STALKER V3 - GAME RIG REFERENCE (yellow: core, red: creature's left, blue: right, white: jaw and eyes)", 20)
    x = 0
    for p in panels:
        im.paste(p, (x, 50))
        x += p.width
    im.paste(tp, (x, 50))
    os.makedirs(os.path.join(ROOT, "docs"), exist_ok=True)
    im.save(os.path.join(ROOT, "docs", "GreenStalkerV3_rig_reference.png"))
    print("[gs3_preview] rig done", flush=True)


SEQUENCE = [("Idle", 1), ("SlowWalk", 2), ("HeadTrack", 1), ("Stare", 1), ("HeadTilt", 1), ("JawOpen", 1), ("PsychAttack", 1)]
CLIP_VIEWS = [("ClipCam", (28, 6, (0, -0.05, 1.20), 12.0, 2.8, (480, 520))),          # the whole creature
              ("ClipHeadCam", (10, 2, (0, -0.30, 2.01), 6.0, 1.05, (400, 480)))]      # the head, close
CLIP_OUT = os.path.join(ROOT, "renders", "GreenStalkerV3_clips.mp4")


def clip(samples=8, res=480, step=2, out=CLIP_OUT, gap=3):
    """Every clip in SEQUENCE, the whole creature beside a close view of the head (one fixed camera
    each, the lights turned to each camera), every step-th frame -> out (H.264)."""
    sc, ao = open_game(samples)
    shots = []
    for nm, (az, el, tgt, dist, width, size) in CLIP_VIEWS:
        v = SC.cam(az, el, tgt, dist, width, size)
        k = res / max(size)
        cam = SC.camera(sc, nm, tuple(v["pos"]), tuple(v["target"]), lens=v["lens"])
        shots.append((az, cam, (int(size[0] * k), int(size[1] * k))))
    tmp = os.path.join(OUT, "_clip")
    shutil.rmtree(tmp, ignore_errors=True)
    os.makedirs(tmp)
    k = 0
    for (name, reps) in SEQUENCE:
        GA.set_clip(ao, name)
        n = int(bpy.data.actions[name].frame_range[1])
        for r in range(reps):
            for f in range(0, n + (0 if r < reps - 1 else 1), step):
                sc.frame_set(f)
                ims = []
                for j, (az, cam, rs) in enumerate(shots):
                    SC.aim_studio(az)
                    p = os.path.join(tmp, f"_view{j}.png")
                    SC.render(sc, cam, p, res=rs)
                    ims.append(Image.open(p).convert("RGB"))
                im = Image.new("RGB", (sum(i.width for i in ims) + gap * (len(ims) - 1), max(i.height for i in ims)), BG)
                x = 0
                for i in ims:
                    im.paste(i, (x, 0))
                    x += i.width + gap
                d = ImageDraw.Draw(im)
                label(d, (12, 10), name, 18)
                label(d, (ims[0].width + gap + 12, 13), "head", 13, DIM, False)
                label(d, (12, im.height - 24), "Green Stalker V3 game model - rig test clips (in place, 30 fps; shown at 15 fps)", 11, DIM, False)
                im.save(os.path.join(tmp, f"f{k:04d}.png"))
                k += 1
    GA.set_clip(ao, None)
    for j in range(len(shots)):
        os.remove(os.path.join(tmp, f"_view{j}.png"))
    subprocess.run(["ffmpeg", "-y", "-loglevel", "error", "-framerate", str(30 // step), "-i", os.path.join(tmp, "f%04d.png"),
                    "-vf", "scale=trunc(iw/2)*2:trunc(ih/2)*2",            # x264 needs even sizes
                    "-c:v", "libx264", "-pix_fmt", "yuv420p", "-crf", "20", out], check=True)
    shutil.rmtree(tmp)
    print(f"[gs3_preview] wrote {out} ({k} frames)", flush=True)


def uv(**_):
    """textures/uv/GreenStalkerV3_<MeshPart>_UV_layout.png and _UV_over_color.png (1024 px)."""
    bpy.ops.wm.open_mainfile(filepath=GAME)
    out = os.path.join(ROOT, "textures", "uv")
    os.makedirs(out, exist_ok=True)
    for key in [k for k in RIG.MESHES if k != "Eyes"]:
        me = bpy.data.objects[RIG.MESHES[key]].data
        uvs = np.zeros(len(me.loops) * 2)
        me.uv_layers[0].data.foreach_get("uv", uvs)
        T = uvs.reshape(-1, 3, 2) * 1024
        T[..., 1] = 1024 - T[..., 1]
        lay = Image.new("RGB", (1024, 1024), (16, 17, 18))
        col = Image.open(os.path.join(ROOT, "textures", f"GreenStalkerV3_{key}_Color.png")).convert("RGB")
        for im, c in ((lay, (120, 220, 140)), (col, (90, 255, 120))):
            d = ImageDraw.Draw(im)
            for t in T:
                d.line([tuple(t[0]), tuple(t[1]), tuple(t[2]), tuple(t[0])], fill=c, width=1)
        lay.save(os.path.join(out, f"GreenStalkerV3_{key}_UV_layout.png"))
        col.save(os.path.join(out, f"GreenStalkerV3_{key}_UV_over_color.png"))
    print("[gs3_preview] uv layouts written", flush=True)


if __name__ == "__main__":
    what = sys.argv[1] if len(sys.argv) > 1 else "views"
    kw = {}
    if os.environ.get("SAMPLES"):
        kw["samples"] = int(os.environ["SAMPLES"])
    if os.environ.get("RES"):
        kw["res"] = int(os.environ["RES"])
    dict(views=views, poses=poses, rig=rig, clip=clip, uv=uv)[what](**kw)
