"""Renders frames of Stalk with Cycles on the CPU (the .blend is only read).

    python preview.py <file.blend> <out_dir> <view> <frames, e.g. 0-30 or 0,3,6> [WxH] [samples] [studio|flash]

views: see VIEWS; player = the player's own eyes, body = the whole creature from its left
flash: a dark scene, the player's flashlight coming on at frame 0 (frames below 0 show the dark, still creature)
"""
import math, os, sys
import bpy
from mathutils import Vector

VIEWS = {  # target (studs), azimuth (0 = in front, + toward the creature's left), elevation, distance, lens
    "front": ((0, 0, 4.4), 0, 3, 24, 70), "side": ((0, -0.4, 4.4), 90, 3, 24, 70), "three": ((0, -0.2, 5.2), 33, 5, 21, 80),
    "head": ((0, -0.8, 6.9), 38, 5, 13, 85), "headfront": ((0, -0.8, 6.6), 6, 0, 14, 80),
    "player": ((0, -0.7, 6.1), 3, -4, 12, 50), "body": ((0, -0.9, 4.3), 62, 3, 24, 78),
    "face": ((0, -1.3, 7.45), 4, 0, 9, 110), "headside": ((0, -0.7, 6.9), 90, 2, 13, 80)}


def sun(sc, nm, rot, e, col=(1, 1, 1)):
    s = bpy.data.objects.new(nm, bpy.data.lights.new(nm, "SUN"))
    sc.collection.objects.link(s)
    s.data.energy, s.data.angle, s.data.color = e, math.radians(4), col
    s.rotation_euler = tuple(math.radians(a) for a in rot)


def main(blend, out, view, frames, size="480x640", samples="16", light="studio"):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc = bpy.context.scene
    ao = bpy.data.objects["GreenStalkerV17"]
    act = bpy.data.actions["Stalk"]
    ao.animation_data.action = act
    if ao.animation_data.action_slot is None:
        ao.animation_data.action_slot = act.slots[0]
    ao.hide_render = True
    sc.render.engine, sc.cycles.device = "CYCLES", "CPU"
    sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = int(samples), True, 3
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
    torch = None
    if light == "studio":
        bg[0].default_value, bg[1].default_value = (0.20, 0.21, 0.23, 1), 0.9
        sun(sc, "Key", (52, -18, -32), 3.4); sun(sc, "Fill", (70, 10, 40), 0.9); sun(sc, "Rim", (62, 0, 165), 2.0)
    else:
        bg[0].default_value, bg[1].default_value = (0.004, 0.006, 0.009, 1), 1.0
        sun(sc, "Moon", (55, 0, 150), 0.35, (0.55, 0.7, 1.0)); sun(sc, "Ambient", (60, 0, -30), 0.12, (0.55, 0.7, 1.0))
        torch = bpy.data.objects.new("Torch", bpy.data.lights.new("Torch", "SPOT"))
        sc.collection.objects.link(torch)
        torch.location = (0.9, -13, 4.6)
        torch.rotation_euler = (Vector((0, -0.8, 5.9)) - torch.location).to_track_quat("-Z", "Y").to_euler()
        torch.data.spot_size, torch.data.spot_blend, torch.data.shadow_soft_size = math.radians(42), 0.6, 0.15
        torch.data.color = (1.0, 0.95, 0.86)
        for m in bpy.data.materials:                      # the pupils are Neon in Studio
            if m.name.endswith("_Eyes") and m.use_nodes:
                for n in m.node_tree.nodes:
                    if n.type == "BSDF_PRINCIPLED":
                        n.inputs["Emission Color"].default_value = (1, 0.02, 0.01, 1)
                        n.inputs["Emission Strength"].default_value = 6
    fr = []
    for p in frames.split(","):
        if "-" in p[1:]:
            i = p.index("-", 1)
            fr += range(int(p[:i]), int(p[i + 1:]) + 1)
        else:
            fr.append(int(p))
    os.makedirs(out, exist_ok=True)
    for f in fr:
        if torch:
            torch.data.energy = 0.0 if f < 0 else 16000.0
        sc.frame_set(max(f, 0))
        sc.render.filepath = os.path.join(out, f"{view}_{f + 100:03d}.png")      # frame 0 = 100
        bpy.ops.render.render(write_still=True)


if __name__ == "__main__":
    main(*sys.argv[1:])
