"""Rough look:  python show.py <base.blend> <walk|sprint|launchL|launchR> <out.png> <t0,t1,...> [views side,front] [w h]"""
import math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import moves as Mv
import bpy
from mathutils import Matrix, Vector
from body import Body, ARM
from PIL import Image, ImageDraw
base, what, out, ts = sys.argv[1:5]
views = (sys.argv[5] if len(sys.argv) > 5 else "side,front").split(",")
w, h = (int(v) for v in sys.argv[6:8]) if len(sys.argv) > 7 else (300, 300)
ts = [float(v) for v in ts.split(",")]
bpy.ops.wm.open_mainfile(filepath=base)
sc, ao = bpy.context.scene, bpy.data.objects[ARM]
B = Body(ao)
for p in ao.pose.bones:
    p.rotation_mode = "QUATERNION"
for rot, e in (((50, 0, -35), 3.2), ((60, 0, 60), 1.8), ((65, 0, 170), 1.6)):
    l = bpy.data.objects.new("L", bpy.data.lights.new("L", "SUN")); l.data.energy = e; l.rotation_euler = [math.radians(a) for a in rot]; sc.collection.objects.link(l)
W = bpy.data.worlds.new("W"); sc.world = W; W.use_nodes = True; W.node_tree.nodes["Background"].inputs[0].default_value = (.5, .52, .56, 1); W.node_tree.nodes["Background"].inputs[1].default_value = .7
me = bpy.data.meshes.new("F"); me.from_pydata([(-20, -20, 0), (20, -20, 0), (20, 20, 0), (-20, 20, 0)], [], [(0, 1, 2, 3)]); sc.collection.objects.link(bpy.data.objects.new("F", me))
c = bpy.data.objects.new("C", bpy.data.cameras.new("C")); sc.collection.objects.link(c); sc.camera = c
sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.view_settings.view_transform = "CYCLES", 4, True, "Standard"
sc.render.resolution_x, sc.render.resolution_y = w, h
sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ.get("THREADS", "4"))
V = {"side": ((-30, -1.2, 5), (0, -1.2, 4.1), 11.5), "front": ((0, -30, 5), (0, 0, 4.1), 10.5), "q": ((-17, -22, 7), (0, -1, 4), 11), "left": ((30, -1.2, 5), (0, -1.2, 4.1), 11.5), "low": ((-5, -16, 1.5), (0, 0, 4), 11), "door": ((3, -24, 5.2), (0, 0, 3.9), 9.5), "face": ((-9, -20, 6), (0, -2.2, 5.6), 5.5), "neck": ((-14, 12, 12), (0, -1, 6), 5.5)}
I = Image.new("RGB", (w * len(ts), (h + 16) * len(views)))
d = ImageDraw.Draw(I)
for i, t in enumerate(ts):
    M, st = B.pose(getattr(Mv, what)(t, B))
    for n, m in B.basis(M).items():
        q = Matrix(m.tolist()); ao.pose.bones[n].rotation_quaternion = q.to_quaternion(); ao.pose.bones[n].location = q.translation if n == "LowerTorso" else (0, 0, 0)
    for j, v in enumerate(views):
        c.location, at, c.data.ortho_scale = V[v]; c.data.type = "ORTHO"; c.rotation_euler = (Vector(at) - c.location).to_track_quat("-Z", "Y").to_euler()
        f = f"{os.path.abspath(out)}.{i}.{j}.png"; sc.render.filepath = f; bpy.ops.render.render(write_still=True)
        I.paste(Image.open(f).convert("RGB"), (i * w, j * (h + 16) + 16)); os.remove(f)
        d.text((i * w + 4, j * (h + 16) + 2), f"{what} {t:.2f} L{st['Left']:.2f} R{st['Right']:.2f}", fill=(255, 220, 120))
I.save(out)
