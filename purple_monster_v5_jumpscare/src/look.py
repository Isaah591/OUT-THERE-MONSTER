"""python look.py <model .blend> <out folder> <player|shake|lead|side|front34> <frames a,b or a-b> <w> <h> [samples]      renders frames straight from jumpscare.py"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import jumpscare as J
import moves as Mv
import numpy as np, bpy
from mathutils import Matrix, Vector
from body import Body, ARM
blend, out, view, frames, w, h = sys.argv[1:7]
samples = int(sys.argv[7]) if len(sys.argv) > 7 else 4
bpy.ops.wm.open_mainfile(filepath=blend)
sc, ao = bpy.context.scene, bpy.data.objects[ARM]
ao.animation_data_clear()
B = Body(ao)
for p in ao.pose.bones:
    p.rotation_mode = "QUATERNION"


def mat(name, c):
    m = bpy.data.materials.new(name); m.use_nodes = True
    b = next(n for n in m.node_tree.nodes if n.type == "BSDF_PRINCIPLED"); b.inputs["Base Color"].default_value = (*c, 1); b.inputs["Roughness"].default_value = .9
    return m


def box(lo, hi, m):
    v = [(x, y, z) for x in (lo[0], hi[0]) for y in (lo[1], hi[1]) for z in (lo[2], hi[2])]
    me = bpy.data.meshes.new("B"); me.from_pydata(v, [], [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)]); me.materials.append(m); me.update()
    o = bpy.data.objects.new("B", me); sc.collection.objects.link(o); return o


def light(kind, e, at, to, c=(1, 1, 1), size=1.0):
    d = bpy.data.lights.new("L", kind); d.energy, d.color = e, c
    if kind == "AREA":
        d.size = size
    elif kind == "SPOT":
        d.spot_size, d.spot_blend, d.shadow_soft_size = math.radians(size), .7, .25
    o = bpy.data.objects.new("L", d); o.location = at; o.rotation_euler = (Vector(to) - Vector(at)).to_track_quat("-Z", "Y").to_euler(); sc.collection.objects.link(o); return o


cam0 = J.START                                                           # the world: he starts at 0 and comes towards -y
W = bpy.data.worlds.new("W"); sc.world = W; W.use_nodes = True; bg = W.node_tree.nodes["Background"].inputs
C = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(C); sc.camera = C; C.data.clip_start = .5 / 1.271      # Roblox cuts off what is nearer
C.data.sensor_fit = "VERTICAL"
LEAD = view == "lead"                                                   # the end of the charge before it: frame 1 is 1/60 s before the jumpscare starts
SHAKE = view == "shake"                                                 # the player's view with the camera jolt of the game script
if SHAKE or LEAD:
    view = "player"
if view == "player":
    floor, line, wall, frame = mat("floor", (.16, .16, .17)), mat("line", (.3, .3, .32)), mat("wall", (.20, .20, .22)), mat("frame", (.10, .10, .11))
    door = -cam0 + 6.5
    box((-9, -cam0 - 9, -.2), (9, 34, 0), floor)
    for i in range(12):
        box((-5.5, door + 1 + 2.8 * i, 0), (5.5, door + 1.06 + 2.8 * i, .006), line)
    box((5.5, door, 0), (6, 34, 12), wall); box((-6, door, 0), (-5.5, 34, 12), wall); box((-6, door, 11.6), (6, 34, 12), wall); box((-6, 33.5, 0), (6, 34, 12), wall)
    box((3.9, door - .8, 0), (11, door, 12), frame); box((-11, door - .8, 0), (-3.9, door, 12), frame); box((-11, door - .8, 9.4), (11, door, 12), frame)
    bg[0].default_value, bg[1].default_value = (.20, .22, .32, 1), .16
    for y in np.arange(door + 9, 34, 11):
        light("AREA", 300, (0, y, 11.3), (0, y, 0), (.72, .78, 1), 3)
    light("SPOT", 1300, (.9, -cam0 - 2.2, J.CAM_Z + 1.3), (0, -cam0 + 8, J.CAM_Z), (1, .95, .88), 110)
    light("SPOT", 2600, (-5, -cam0 - 4.5, J.CAM_Z + 5), (0, -cam0 + 5, J.CAM_Z - .5), (1, .9, .78), 75)
    C.location = (0, -cam0, J.CAM_Z); C.rotation_euler = (math.radians(90), 0, 0)
else:
    bg[0].default_value, bg[1].default_value = (.42, .45, .52, 1), .8
    for rot, e in (((50, 0, -35), 2.6), ((60, 0, 60), 1.4), ((65, 0, 170), 1.3)):
        light("SUN", e, (0, 0, 9), (0, 0, 0)).rotation_euler = [math.radians(a) for a in rot]
    g, pale, blue, dark = mat("g", (.22, .23, .24)), mat("p", (.5, .5, .5)), mat("b", (.2, .32, .5)), mat("d", (.02, .02, .02))
    box((-200, -200, -1), (200, 200, -.005), g)
    for i in range(-16, 6):
        box((-4, i - .02, -.005), (4, i + .02, .004), pale)
    k, y = .82, -cam0 - .1                                               # a Roblox player beside his in-game size, eyes at the camera
    for lo, hi in (((-.5, -.5, 4.5), (.5, .5, 5.6)), ((-1, -.5, 2.5), (1, .5, 4.45)), ((-1, -.5, 0), (-.05, .5, 2.45)), ((.05, -.5, 0), (1, .5, 2.45)), ((-1.95, -.5, 2.5), (-1.05, .5, 4.45)), ((1.05, -.5, 2.5), (1.95, .5, 4.45))):
        box([lo[0] * k, lo[1] * k + y, lo[2] * k + .35], [hi[0] * k, hi[1] * k + y, hi[2] * k + .35], blue)
    box((-.35, -cam0, J.CAM_Z - .1), (.35, -cam0 + .33, J.CAM_Z + .1), dark)
    at, az, el, dist = {"side": ((0, -6.2, 3.6), 78, 5, 27), "front34": ((0, -6.5, 3.6), 35, 10, 25)}[view]
    a, e = math.radians(az), math.radians(el)
    d = Vector((-math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e)))
    C.location = Vector(at) + d * dist; C.rotation_euler = (-d).to_track_quat("-Z", "Y").to_euler(); C.data.angle = math.radians(25)
sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform = "CYCLES", samples, True, "Standard"
sc.cycles.max_bounces = 1; sc.cycles.use_light_tree = False
sc.render.resolution_x, sc.render.resolution_y = int(w), int(h)
sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("THREADS", "1"))
sc.render.use_persistent_data = True
os.makedirs(out, exist_ok=True)
fr = []
for p in frames.split(","):
    a, _, b = p.partition("-"); fr += range(int(a), int(b or a) + 1)
for f in fr:
    t = f / J.FPS
    M = B.pose(Mv.sprint(J.CLOCK - t, B))[0] if LEAD else J.pose(t, B)[0]
    for n, m in B.basis(M).items():
        q = Matrix(m.tolist()); ao.pose.bones[n].rotation_quaternion = q.to_quaternion()
        if n == "LowerTorso":
            ao.pose.bones[n].location = q.translation
    ao.location = (0, Mv.RUN_V * t if LEAD else -J.travel(t), 0)
    if view == "player":
        if SHAKE:
            C.rotation_euler = (Matrix.Rotation(math.radians(90), 3, "X") @ Matrix.Rotation(math.radians(J.jolt(t)[0]), 3, "X") @ Matrix.Rotation(math.radians(J.jolt(t)[1]), 3, "Y") @ Matrix.Rotation(math.radians(J.jolt(t)[2]), 3, "Z")).to_euler()
        C.data.angle = math.radians(J.FOV[0] + (J.FOV[1] - J.FOV[0]) * (0 if LEAD else J.share(t)))
    sc.render.filepath = os.path.abspath(f"{out}/{'shake' if SHAKE else 'lead' if LEAD else view}_{f:03d}.png")
    bpy.ops.render.render(write_still=True)
