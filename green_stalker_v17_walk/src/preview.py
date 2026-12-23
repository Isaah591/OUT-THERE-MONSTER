"""Renders frames of StalkWalk with Cycles on the CPU (the .blend is only read).

    python preview.py <file.blend> <out_dir> <view> <frames, e.g. 0-95 or 0,8,16> [WxH] [samples]

views   side, front   the whole body in plain light; the camera travels with it, so the marked floor slides under its feet at
                      exactly the speed the game must move it (floor lines every 0.8 studs)
        legs          the same, close on the legs, three-quarter
        approach      a dark scene seen by the player: the camera and flashlight stand still, the creature really travels
"""
import math, os, sys
import bpy
from mathutils import Vector

VIEWS = {  # target (studs), azimuth (0 = in front, + toward the creature's left), elevation, distance, lens
    "side": ((0, -0.3, 4.0), 90, 5, 26, 78), "front": ((0, 0, 4.0), 0, 7, 26, 78), "legs": ((0, -0.2, 1.9), 40, 9, 17, 90),
    "approach": ((0, -0.7, 5.0), 3, -1, 15, 50)}
V, LINE = 3.2 / 96, 0.8            # studs per frame; between floor lines


def sun(sc, nm, rot, e, col=(1, 1, 1)):
    s = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
    sc.collection.objects.link(s)
    s.data.energy, s.data.angle, s.data.color = e, math.radians(4), col
    s.rotation_euler = tuple(math.radians(a) for a in rot)


def plain(name, col):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"]
    b.inputs["Base Color"].default_value, b.inputs["Roughness"].default_value = (*col, 1), 0.9
    return m


def slab(sc, name, x0, x1, y0, y1, z, mat):
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x0, y0, z), (x1, y0, z), (x1, y1, z), (x0, y1, z)], [], [(0, 1, 2, 3)])
    me.materials.append(mat)
    o = bpy.data.objects.new(name, me)
    sc.collection.objects.link(o)
    return o


def main(blend, out, view, frames, size="480x640", samples="12"):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    ao = bpy.data.objects["GreenStalkerV17"]
    act = bpy.data.actions["StalkWalk"]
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
    t, az, el, dist, lens = VIEWS[view]
    a, e = math.radians(az), math.radians(el)
    d = Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    cam = sc.camera = bpy.data.objects.new("Cam", bpy.data.cameras.new("Cam"))
    sc.collection.objects.link(cam)
    cam.location, cam.rotation_euler, cam.data.lens = Vector(t) + d * dist, (-d).to_track_quat("-Z", "Y").to_euler(), lens
    lines = []
    if view != "approach":
        bg[0].default_value, bg[1].default_value = (0.24, 0.25, 0.27, 1), 1.0
        sun(sc, "Key", (52, -18, -32), 3.6); sun(sc, "Fill", (70, 10, 40), 1.3); sun(sc, "Rim", (62, 0, 165), 2.0)
        slab(sc, "Floor", -60, 60, -60, 60, -0.012, plain("Floor", (0.20, 0.21, 0.22)))
        pale, red = plain("Line", (0.62, 0.62, 0.60)), plain("LineRed", (0.55, 0.12, 0.08))
        for i in range(-24, 25):                       # a red line every 3.2 studs: one full loop of travel
            lines.append((slab(sc, f"L{i}", -3.4, 3.4, -0.035, 0.035, -0.006, red if i % 4 == 0 else pale), i * LINE))
    else:
        bg[0].default_value, bg[1].default_value = (0.004, 0.006, 0.009, 1), 1.0
        sun(sc, "Moon", (55, 0, 150), 0.35, (0.55, 0.7, 1.0))
        slab(sc, "Ground", -60, 60, -60, 60, 0.0, plain("Ground", (0.05, 0.055, 0.04)))
        o = bpy.data.objects.new("Torch", bpy.data.lights.new("Torch", "SPOT"))
        sc.collection.objects.link(o)
        o.location = (0.9, -16.5, 4.6)
        o.rotation_euler = (Vector((0, 0, 4.9)) - o.location).to_track_quat("-Z", "Y").to_euler()
        o.data.energy, o.data.spot_size, o.data.spot_blend, o.data.shadow_soft_size = 24000, math.radians(40), 0.6, 0.15
        o.data.color = (1.0, 0.95, 0.86)
        for m in bpy.data.materials:                   # the pupils are Neon in Studio
            if m.name.endswith("_Eyes") and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        n.inputs["Emission Color"].default_value = (1, 0.02, 0.01, 1)
                        n.inputs["Emission Strength"].default_value = 6
    fr = []
    for p in frames.split(","):
        a, _, b = p.partition("-")
        fr += range(int(a), int(b or a) + 1)
    os.makedirs(out, exist_ok=True)
    for f in fr:
        sc.frame_set(f % 96)
        for o, y in lines:
            o.location.y = y + V * f
        if view == "approach":
            ao.location.y = 3.0 - V * f
        sc.render.filepath = os.path.join(out, f"{view}_{f + 100:03d}.png")      # frame 0 = 100
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
