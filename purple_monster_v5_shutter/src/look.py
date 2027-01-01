"""Renders frames straight from closecall.py, in the same doorway and with the same player's camera as the Green Stalker's close call.

    python look.py <model .blend> <rig .pkl> <out folder> <safe|fail> <view> <frames a,b or a-b or a-b/step> <w> <h> [samples]

player  what the player sees: 5 studs from the shutter, eyes at 4.5            low     the same, eyes at 2.2 (for judging the claw)
ghost   the player's camera, the shutter see-through                          side    from his right, the wall cut away
Frames after 178 of ending B are the approved jumpscare, from the moment his face is where the close call left it (JUMP), as the game script plays it.

hook, claw  close to his right claw: along the door, and from the player's side (hook2, claw2: his left one)
inside  from his side of the door, three-quarter                              left    from his left, the wall cut away
"""
import math, os, pickle, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.path.append(os.path.join(os.path.dirname(os.path.abspath(__file__)), "../../purple_monster_v5_jumpscare/src"))
import closecall as K
import jumpscare as J                                                    # the approved one; only read, to show what follows ending B
import numpy as np, bpy
from mathutils import Matrix, Vector
from body import Body, ARM

JUMP = 14                                                                # 0.233 s into the jumpscare
OUTER, INNER, W, H, OPENING = 3 - .55, 3 + .55, 9.25, 10.3, 8.1


def mat(name, col, rough=.8, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED").inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Metallic"].default_value, b["Alpha"].default_value = (*col, 1), rough, metal, alpha
    return m


def box(col, name, lo, hi, m):
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x - c[0], y - c[1], z - c[2]) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location = c
    col.objects.link(o)
    return o


def light(col, kind, e, c=(1, 1, 1), loc=(0, 0, 0), at=None, rot=None, size=None):
    o = bpy.data.objects.new("REF_Light", bpy.data.lights.new("REF_Light", kind))
    col.objects.link(o)
    o.data.energy, o.data.color, o.location = e, c, loc
    if size:
        o.data.size = size
    if at:
        aim(o, at)
    if rot:
        o.rotation_euler = [math.radians(a) for a in rot]
    return o


def aim(o, at):
    o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()


def gaze(edge):
    return max(1.9, edge * .62)


def scene(view):
    """-> shutter, camera.  Everything in REFERENCE_ONLY is for looking at and never goes into an FBX."""
    sc = bpy.context.scene
    col = bpy.data.collections.new("REFERENCE_ONLY")
    sc.collection.children.link(col)
    see = {"ghost": .05, "inside": .25}.get(view, 1)
    steel, dark, wall, floor = mat("REF_Steel", (.30, .31, .32), .8, .3, see), mat("REF_Groove", (.05, .05, .055), .7, 0, see), mat("REF_Wall", (.23, .22, .20), .95), mat("REF_Floor", (.13, .13, .125), .9)
    y0, y1, w = -INNER, -OUTER, W / 2
    sh = box(col, "REF_Shutter", (-w, y0, 0), (w, y1, H), steel)
    sh.visible_shadow = view != "ghost"
    for i in range(1, 15):
        for y in (y0 - .004, y1 + .004):
            g = box(col, "REF_Slat", (-w, y - .003, i * .7 - .035), (w, y + .003, i * .7 + .035), dark)
            g.parent = sh
            g.matrix_parent_inverse = Matrix.Translation(-sh.location)
    cut = view in ("side", "left", "inside", "hook", "hook2")
    x1 = w if cut else 14
    for y, z in ((-4, y0 - .02), (y1 + .02, -2)):
        box(col, "REF_Overhead", (-x1, y, OPENING), (x1, z, 19), wall)
    if not cut:
        for s in (-1, 1):
            x = sorted((s * (w + .02), s * 14))
            box(col, "REF_Wall", (x[0], -4, 0), (x[1], -2, 19), wall)
    box(col, "REF_Floor", (-40, -40, -1), (40, 40, 0), floor)
    cam = bpy.data.objects.new("REF_PlayerCamera", bpy.data.cameras.new("REF_PlayerCamera"))
    col.objects.link(cam)
    cam.data.sensor_fit, cam.data.angle, cam.data.clip_start = "VERTICAL", math.radians(70), .05
    cam.location = 0, -8, 2.2 if view == "low" else 4.5
    sc.world = bpy.data.worlds.new("REF_W")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"].inputs
    if cut:
        bg[0].default_value, bg[1].default_value = (.45, .47, .5, 1), .8
        k = -1 if view == "left" else 1
        light(col, "SUN", 3.0, rot=(48, -30 * k, -40 * k)), light(col, "SUN", 1.6, rot=(65, 20 * k, 60 * k)), light(col, "SUN", 1.6, rot=(60, 0, 165))
        p, t, lens = {"side": ((-27, -1.2, 5.6), (0, .2, 4.9), 38), "left": ((27, -1.2, 5.6), (0, .2, 4.9), 38), "inside": ((-15, 17, 8.5), (0, -.6, 4.2), 42), "hook": ((9, -3, 2), (0, -3, 2), 70), "hook2": ((9, -3, 2), (0, -3, 2), 70)}[view]
        cam.location, cam.data.sensor_fit, cam.data.lens = p, "HORIZONTAL", lens
        aim(cam, t)
    else:
        bg[0].default_value, bg[1].default_value = (.012, .015, .02, 1), 1
        light(col, "AREA", 420, (1, .93, .82), (1.5, -10, 8), at=(0, -2, 1.5), size=2.5)
        light(col, "AREA", 1500, (.55, .72, 1), (5, 9, 9), at=(0, 0, 2.5), size=4)
        light(col, "AREA", 170, (1, .93, .82), (-2.5, -7.5, 1.2), at=(0, 0, 3), size=1.2)
        light(col, "AREA", 45, (1, .93, .82), (.8, -6.2, .7), at=(-.4, -2.6, 1.2), size=.8)
    return sh, cam


def put(ao, body, M):
    for n, m in body.basis(M).items():
        q = Matrix(np.asarray(m).tolist())
        ao.pose.bones[n].rotation_quaternion = q.to_quaternion()
        if n == "LowerTorso":
            ao.pose.bones[n].location = q.translation


if __name__ == "__main__":
    blend, rig, out, end, view, frames, w, h = sys.argv[1:9]
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc, ao = bpy.context.scene, bpy.data.objects[ARM]
    ao.animation_data_clear()
    ao.scale = (K.S,) * 3
    for p in ao.pose.bones:
        p.rotation_mode = "QUATERNION"
    B = Body(ao)
    hooks = K.make_hooks(B, pickle.load(open(rig, "rb"))[1])
    sh, cam = scene(view)
    sc.camera = cam
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform = "CYCLES", int(sys.argv[9]) if len(sys.argv) > 9 else 4, True, "Standard"
    sc.cycles.max_bounces, sc.cycles.transparent_max_bounces, sc.cycles.use_light_tree = 2, 40, False
    sc.render.resolution_x, sc.render.resolution_y = int(w), int(h)
    sc.render.threads_mode, sc.render.threads, sc.render.use_persistent_data = "FIXED", int(os.environ.get("THREADS", "1")), True
    os.makedirs(out, exist_ok=True)
    fr = []
    for p in frames.split(","):
        p, _, n = p.partition("/")
        a, _, b = p.partition("-")
        fr += range(int(a), int(b or a) + 1, int(n or 1))
    face = bpy.data.objects.new("REF_Face", bpy.data.lights.new("REF_Face", "SPOT"))      # the game script's light on his face
    face.data.energy, face.data.spot_size, face.data.spot_blend, face.data.shadow_soft_size = 1500, math.radians(110), .7, .25
    face.location, face.rotation_euler = (.6, -9.5, 4.6 * K.S + 1.0), (math.radians(84), 0, 0)
    bpy.data.collections["REFERENCE_ONLY"].objects.link(face)
    for f in fr:
        jump, z = f > K.LAST, K.HEIGHT[end][min(f, K.LAST)]
        face.hide_render = not (jump and view == "player")
        if jump:
            t = (JUMP + f - K.LAST - 1) / J.FPS
            put(ao, B, J.pose(t, B)[0])
            ao.location.y = -8 + (J.START - J.travel(t)) * K.S
        else:
            put(ao, B, K.pose(f, end, B, hooks)[0])
            ao.location.y = 0
        sh.location.z = z + H / 2
        if view[:4] in ("hook", "claw"):                                       # close to the right claw: along the door, or from the player's side
            x, z = K.pose(min(f, K.LAST), end, B, hooks)[0]["LeftHand" if view[4:] else "RightHand"][0, 3] * K.S, K.HEIGHT[end][min(f, K.LAST)]
            cam.location = (x + 9, -3.6, z + .6) if view[:4] == "hook" else (x - 1.5, -8.6, z + 1.6)
            cam.data.sensor_fit, cam.data.lens = "HORIZONTAL", 60 if view[:4] == "hook" else 45
            aim(cam, (x, -3, z - .1))
        elif jump and view == "player":
            up, side, roll = (math.radians(a) for a in J.jolt(t))
            cam.location.z, cam.data.angle = J.CAM_Z * K.S, math.radians(J.FOV[0] + (J.FOV[1] - J.FOV[0]) * J.share(t))
            cam.rotation_euler = (Matrix.Rotation(math.radians(90) + up, 3, "X") @ Matrix.Rotation(side, 3, "Y") @ Matrix.Rotation(roll, 3, "Z")).to_euler()
            cam.data.clip_start = .5
        elif view in ("player", "ghost", "low"):
            aim(cam, (0, -3, gaze(z)))
        sc.render.filepath = os.path.abspath(f"{out}/{end}_{view}_{f:03d}.png")
        bpy.ops.render.render(write_still=True)
