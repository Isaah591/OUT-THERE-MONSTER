"""Renders the scene of play.py frame by frame:
    python film.py <blend> <out folder> <view side|door|front|q> <flash s> <length s> <start in the walk> <w> <h> <part/of> [fps]
"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import moves as Mv, play
import bpy
from mathutils import Matrix, Vector
from body import Body, ARM
blend, out, view, flash, length, start, w, h, part = sys.argv[1:10]
fps = float(sys.argv[10]) if len(sys.argv) > 10 else 30
flash, length, start, w, h = float(flash), float(length), float(start), int(w), int(h)
pi, pn = (int(v) for v in part.split("/"))
bpy.ops.wm.open_mainfile(filepath=blend)
sc, ao = bpy.context.scene, bpy.data.objects[ARM]
ao.animation_data_clear()
B = Body(ao)
for p in ao.pose.bones:
    p.rotation_mode = "QUATERNION"
GAP = 7.0                                                                # he ends this far from the door, studs (FBX size)
total = play.scene(B, length, flash, start)[1]
DOOR = -(total + GAP)                                                    # he walks towards -y


def mat(name, c, rough=.9):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = rough
    return m


def box(name, lo, hi, m):
    v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    me = bpy.data.meshes.new(name); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); me.update()
    o = bpy.data.objects.new(name, me); sc.collection.objects.link(o); return o


def light(kind, e, at, to, c=(1, 1, 1), size=1.0):
    d = bpy.data.lights.new("L", kind); d.energy, d.color = e, c
    if kind == "AREA":
        d.size = size
    elif kind == "SPOT":
        d.spot_size, d.spot_blend, d.shadow_soft_size = math.radians(size), .6, .2
    else:
        d.shadow_soft_size = size
    o = bpy.data.objects.new("L", d); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o


floor, line, wall, frame = mat("floor", (.16, .16, .17)), mat("line", (.34, .34, .36)), mat("wall", (.20, .20, .22)), mat("frame", (.10, .10, .11))
far = 14.0
box("Floor", (-9, DOOR - 20, -.2), (9, far, 0), floor)
for i in range(int((far - DOOR) / 2) + 1):                               # a line every 2 studs: a foot that slid would show
    box("Line", (-9, DOOR + 2 * i - .03, 0), (9, DOOR + 2 * i + .03, .006), line)
W = bpy.data.worlds.new("W"); sc.world = W; W.use_nodes = True
bg = W.node_tree.nodes["Background"].inputs
c = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(c); sc.camera = c
flashlight = None
if view == "door":
    box("WallL", (5.5, DOOR, 0), (6, far, 12), wall); box("WallR", (-6, DOOR, 0), (-5.5, far, 12), wall); box("Ceiling", (-6, DOOR, 11.6), (6, far, 12), wall)
    box("DoorL", (3.7, DOOR - .8, 0), (9, DOOR, 12), frame); box("DoorR", (-9, DOOR - .8, 0), (-3.7, DOOR, 12), frame); box("DoorT", (-9, DOOR - .8, 9.4), (9, DOOR, 12), frame)
    bg[0].default_value, bg[1].default_value = (.20, .22, .32, 1), .22
    for y in np.arange(DOOR + 9, far, 13):
        light("AREA", 420, (0, y, 11.3), (0, y, 0), (.72, .78, 1), 3)
    box("End", (-6, far - .5, 0), (6, far, 12), wall)
    light("AREA", 260, (0, DOOR - 3, 8.5), (0, DOOR + 12, 3), (1, .82, .62), 3)      # the player's own room
    c.location, c.data.lens_unit, c.data.angle = (.4, DOOR - 6.5, 4.6), "FOV", math.radians(62)
    c.rotation_euler = (Vector((0, DOOR + 20, 4.4)) - c.location).to_track_quat("-Z", "Y").to_euler()
    flashlight = light("SPOT", 0, (.9, DOOR - 5.5, 4.2), (0, DOOR + 25, 4.4), (1, .97, .9), 70)
else:
    bg[0].default_value, bg[1].default_value = (.42, .45, .52, 1), .8
    for rot, e in (((50, 0, -35), 2.6), ((60, 0, 60), 1.4), ((65, 0, 170), 1.3)):
        l = light("SUN", e, (0, 0, 9), (0, 0, 0), size=.05); l.rotation_euler = [math.radians(a) for a in rot]
    c.data.lens_unit, c.data.angle = "FOV", math.radians(30)
sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform = "CYCLES", 3, True, "Standard"
sc.cycles.max_bounces, sc.cycles.diffuse_bounces, sc.cycles.glossy_bounces, sc.cycles.use_light_tree = 1, 1, 1, False
sc.render.resolution_x, sc.render.resolution_y, sc.render.resolution_percentage = w, h, 100
sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("THREADS", "1"))
sc.render.image_settings.file_format = "PNG"
sc.render.use_persistent_data = True
os.makedirs(out, exist_ok=True)
n = round(length * fps)
came_at = np.array([play.scene(B, i / fps, flash, start)[1] for i in range(n + 1)])
for i in range(n + 1):
    f = os.path.abspath(f"{out}/{view}{i:04d}.png")
    if i % pn != pi or os.path.exists(f):
        continue
    t = i / fps
    b, came = play.scene(B, t, flash, start)
    for k, m in b.items():
        q = Matrix(m.tolist()); ao.pose.bones[k].rotation_quaternion = q.to_quaternion()
        if k == "LowerTorso":
            ao.pose.bones[k].location = q.translation
    ao.location = (0, -came, 0)
    if view == "door":
        u = t - flash                                                    # the player's flash: one hard burst
        flashlight.data.energy = 0 if u < 0 else 42000 * math.exp(-u / .10) + 5000 * math.exp(-u / .7)
    else:
        a = np.convolve(np.pad(came_at, 6, mode="edge"), np.ones(13) / 13, "valid")[i] if view != "fixed" else 0
        at = Vector((0, -a - 1.2, 3.9))
        c.location = at + {"side": Vector((-24, 0, .8)), "q": Vector((-13, -19, 2.5)), "front": Vector((0, -24, 1))}[view]
        c.rotation_euler = (at - c.location).to_track_quat("-Z", "Y").to_euler()
    sc.render.filepath = f
    bpy.ops.render.render(write_still=True)
