"""Renders frames of JumpscareV4 with Cycles on the CPU (the .blend is only read).

    python preview.py <file.blend> <out_dir> <view> <frames, e.g. 0-42 or 0,8,16> [WxH] [samples]

The model is carried forward exactly as the game has to do it (jumpscare.travel).

views   player   what the player sees: a camera at CAM in jumpscare.py, field of view CAM_FOV, flashlight
        side     the whole attack from the side (turned a little to the front, so that the near arm does not hide the face), with a plain figure standing where the player is; the small dark box is the camera
        front34  the whole body, three-quarter from the front
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumpscare as J
import bpy
from mathutils import Vector

GLOW = 1.0
CAM = Vector((0, -(J.CAM_DIST + J.TRAVEL), J.CAM_Z))          # world; the model starts at the origin


def light(sc, nm, kind, e, col=(1, 1, 1), rot=None, loc=None, at=None, **kw):
    s = bpy.data.objects.new(nm, bpy.data.lights.new(nm, kind))
    sc.collection.objects.link(s)
    s.data.energy, s.data.color = e, col
    if rot:
        s.rotation_euler = tuple(math.radians(a) for a in rot)
    if loc:
        s.location = loc
    if at:
        s.rotation_euler = (Vector(at) - s.location).to_track_quat("-Z", "Y").to_euler()
    for k, v in kw.items():
        setattr(s.data, k, v)


def plain(name, col, rough=0.95):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*col, 1), rough
    return m


def box(sc, name, lo, hi, mat):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x, y, z) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def woods(sc):
    """A plain dark stand-in for the game's map, so that the speed of the approach can be read."""
    import random
    r = random.Random(4)
    bark, soil = plain("Bark", (0.05, 0.042, 0.034)), plain("Soil", (0.045, 0.05, 0.035))
    box(sc, "Ground", (-90, -40, -1), (90, 120, 0), soil)
    for i in range(46):
        x, y, w = r.uniform(-34, 34), r.uniform(7, 60), r.uniform(0.7, 1.5)
        if abs(x) < 3.5 and y < 14:
            continue
        bpy.ops.mesh.primitive_cylinder_add(vertices=14, radius=w / 2, depth=44, location=(x, y, 20), rotation=(r.uniform(-.05, .05), r.uniform(-.05, .05), 0))
        bpy.context.object.data.materials.append(bark)


def main(blend, out, view, frames, size="640x360", samples="8", wide="1"):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    ao = bpy.data.objects[J.ARMATURE]
    act = bpy.data.actions[J.NAME]
    ao.animation_data.action = act
    if ao.animation_data.action_slot is None:
        ao.animation_data.action_slot = act.slots[0]
    ao.hide_render = True
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = int(samples), True, 2
    sc.render.use_persistent_data = True
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in size.split("x"))
    sc.render.resolution_percentage = 100
    w = sc.world = bpy.data.worlds.new("W")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"].inputs
    cam = sc.camera = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    cam.data.clip_start = 0.02
    for m in bpy.data.materials:                               # the pupils are Neon in Studio
        if m.name.endswith("_Eyes") and m.use_nodes:
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Color"].default_value, n.inputs["Emission Strength"].default_value = (1, 0.02, 0.01, 1), 8
    if view == "player":
        bg[0].default_value, bg[1].default_value = (0.006, 0.009, 0.013, 1), 1.0
        woods(sc)
        cam.location, cam.rotation_euler = CAM, (math.radians(90), 0, 0)
        cam.data.sensor_fit = "VERTICAL"
        light(sc, "Moon", "SUN", 0.5, (0.55, 0.7, 1.0), rot=(50, 0, 165))
        light(sc, "Fill", "SUN", 0.35, (0.9, 0.95, 1.0), rot=(80, 0, 8))
        light(sc, "Torch", "SPOT", 15000, (1.0, 0.95, 0.86), loc=CAM + Vector((1.6, -6.5, 0.9)), at=(0, 0, 5.2), spot_size=math.radians(46), spot_blend=0.6, shadow_soft_size=0.12)
    else:
        bg[0].default_value, bg[1].default_value = (0.24, 0.25, 0.27, 1), 1.0
        light(sc, "Key", "SUN", 3.6, rot=(52, -18, -32)); light(sc, "Fill", "SUN", 1.3, rot=(70, 10, 40)); light(sc, "Rim", "SUN", 2.0, rot=(62, 0, 165))
        box(sc, "Floor", (-900, -900, -1), (900, 900, -0.01), plain("Floor", (0.2, 0.21, 0.22)))
        pale, body = plain("Line", (0.6, 0.6, 0.58)), plain("Player", (0.20, 0.32, 0.50))
        for i in range(-14, 5):
            box(sc, f"L{i}", (-3, i - 0.02, -0.01), (3, i + 0.02, 0.002), pale)
        y = CAM.y - 0.2                                        # a plain player-sized figure, eyes at the camera
        for lo, hi in (((-0.5, -0.5, 4.5), (0.5, 0.5, 5.6)), ((-1, -0.5, 2.5), (1, 0.5, 4.45)), ((-1, -0.5, 0), (-0.05, 0.5, 2.45)), ((0.05, -0.5, 0), (1, 0.5, 2.45)),
                       ((-1.95, -0.5, 2.5), (-1.05, 0.5, 4.45)), ((1.05, -0.5, 2.5), (1.95, 0.5, 4.45))):
            if view == "side" and hi[2] == 5.6:                # the camera is where the eyes are; show it
                box(sc, "Lens", (-0.55, CAM.y - 0.02, CAM.z - 0.12), (0.55, CAM.y + 0.36, CAM.z + 0.12), plain("Lens", (0.02, 0.02, 0.02)))
            box(sc, "Player", (lo[0], lo[1] + y, lo[2]), (hi[0], hi[1] + y, hi[2]), body)
        t, az, el, dist, lens = {"side": ((0, -4.5, 3.9), 58, 9, 30, 57), "front34": ((0, -3.0, 3.8), 38, 8, 26, 62)}[view]
        a, e = math.radians(az), math.radians(el)
        d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
        cam.location, cam.rotation_euler, cam.data.lens = Vector(t) + d * dist, (-d).to_track_quat("-Z", "Y").to_euler(), lens
    glow = {}                                                  # the red light in each socket (docs/ROBLOX_IMPORT.md of the V17 package), faint: the sockets stay dark
    for s in ("LeftEye", "RightEye"):
        light(sc, s + "Glow", "POINT", GLOW, (1, 0.02, 0.01), loc=(0, 0, 0), shadow_soft_size=0.03, use_shadow=False)
        glow[s] = bpy.data.objects[s + "Glow"]
    fr = []
    for p in frames.split(","):
        a, _, b = p.partition("-")
        fr += range(int(a), int(b or a) + 1)
    os.makedirs(out, exist_ok=True)
    for f in fr:
        sc.frame_set(f)
        ao.location.y = -J.travel(f)
        if view == "player":
            a, b = J.CAM_PITCH
            cam.rotation_euler = (math.radians(90 + a + (b - a) * J.share(f)), 0, 0)
            a, b = J.CAM_FOV
            cam.data.angle = 2 * math.atan(float(wide) * math.tan(math.radians(a + (b - a) * J.share(f)) / 2))
        bpy.context.view_layer.update()
        for s, l in glow.items():
            m = ao.matrix_world @ ao.pose.bones[s].matrix
            l.location = m.translation + (cam.location - m.translation if view == 'player' else CAM - m.translation).normalized() * 0.12
        sc.render.filepath = os.path.join(out, f"{view}_{f + 100:03d}.png")
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
