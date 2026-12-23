"""python pm2_clay.py IN.npz OUT.png HEIGHT view,view [--dark]: grey clay pictures side by side (the eyes shown as pale balls)"""
import argparse, math, os, sys, tempfile
import numpy as np, scipy.spatial  # noqa
import bpy
from mathutils import Vector
from PIL import Image
ap = argparse.ArgumentParser(); ap.add_argument('npz'); ap.add_argument('out'); ap.add_argument('height', type=int); ap.add_argument('views')
ap.add_argument('--dark', action='store_true'); ap.add_argument('--samples', type=int, default=16); a = ap.parse_args()
VIEWS = dict(front=(0, 4), q34=(38, 6), side=(90, 3), back=(180, 6), q34b=(145, 8), low=(20, -6), face=(0, -3), face34=(35, 0), faces=(90, 0), fist=(30, 14), foot=(25, 12))      # angle round the body, camera height angle
d = np.load(a.npz); v, f = d['v'], d['f']
bpy.ops.wm.read_factory_settings(use_empty=True); sc = bpy.context.scene
sc.render.engine = 'CYCLES'; sc.cycles.samples = a.samples; sc.cycles.use_denoising = True; sc.cycles.max_bounces = 3; sc.view_settings.view_transform = 'Standard'
sc.render.use_persistent_data = True


def mat(n, col, rough):
    m = bpy.data.materials.new(n); m.use_nodes = True; b = m.node_tree.nodes['Principled BSDF']
    b.inputs['Base Color'].default_value = (*col, 1); b.inputs['Roughness'].default_value = rough; return m


me = bpy.data.meshes.new('m'); me.from_pydata(v.tolist(), [], f.tolist()) if len(f) < 4e5 else None
if len(f) >= 4e5:
    me.vertices.add(len(v)); me.vertices.foreach_set('co', v.astype(np.float32).ravel()); me.loops.add(f.size); me.loops.foreach_set('vertex_index', f.astype(np.int32).ravel())
    me.polygons.add(len(f)); me.polygons.foreach_set('loop_start', np.arange(0, f.size, 3, dtype=np.int32)); me.update(calc_edges=True)
me.polygons.foreach_set('use_smooth', np.ones(len(f), bool)); ob = bpy.data.objects.new('m', me); sc.collection.objects.link(ob); me.materials.append(mat('clay', (.30, .30, .31), .6))
for x, y, z, r in d['eyes'] if 'eyes' in d.files else []:
    bpy.ops.mesh.primitive_uv_sphere_add(radius=float(r), location=(float(x), float(y), float(z)), segments=48, ring_count=24); o = bpy.context.object
    o.data.polygons.foreach_set('use_smooth', np.ones(len(o.data.polygons), bool)); o.data.materials.append(mat('eye', (.72, .70, .66), .15))
bpy.ops.mesh.primitive_plane_add(size=30); bpy.context.object.data.materials.append(mat('floor', (.05, .05, .055), .9))
w = bpy.data.worlds.new('w'); sc.world = w; w.use_nodes = True; w.node_tree.nodes['Background'].inputs[0].default_value = (*((.004,) * 3 if a.dark else (.055, .055, .06)), 1)
lo, hi = v.min(0), v.max(0); C = Vector(((lo + hi) / 2).tolist()); C.x = 0; H = float(hi[2] - 0) * 1.12
CLOSE = dict(face=((0, -.72, 1.06), .80, .85), face34=((0, -.70, 1.06), .84, .9), faces=((0, -.64, 1.10), .95, 1.0), fist=((-.53, -.12, .24), .62, 1.0), foot=((0, .82, .30), .9, 1.1))   # aim, height, width/height
ims = []
for n in a.views.split(','):
    for o in list(bpy.data.objects):
        if o.type in ('LIGHT', 'CAMERA'): bpy.data.objects.remove(o)
    t, e = [math.radians(q) for q in VIEWS[n]]; fw = Vector((math.sin(t), math.cos(t), 0)); r = fw.cross(Vector((0, 0, 1)))   # from the creature's right side (image left faces -X)
    T = Vector((C.x, C.y, H / 2 * .93)); wd = max(1.5, abs(r.y) * float(hi[1] - lo[1]) + abs(r.x) * float(hi[0] - lo[0])) * 1.14
    if n in CLOSE: q, H1, ar = CLOSE[n]; T = Vector(q); wd = H1 * ar
    else: H1 = H
    p = T - fw * 7.5 * math.cos(e) + Vector((0, 0, 7.5 * math.sin(e)))
    c = bpy.data.cameras.new('c'); o = bpy.data.objects.new('c', c); sc.collection.objects.link(o); o.location = p; o.rotation_euler = (T - p).to_track_quat('-Z', 'Y').to_euler()
    c.sensor_fit = 'VERTICAL'; c.sensor_height = 24; c.lens = 24 * 7.5 / H1; sc.camera = o; sc.render.resolution_y = a.height; sc.render.resolution_x = int(a.height * wd / H1)
    K = .55 if n in CLOSE else 1
    for loc, size, pw in (((T + K * (-fw * 3 - r * 2.4 + Vector((0, 0, 2.6)))), 1.6, 0 if a.dark else 330), ((T + K * (fw * 2.8 + r * 1.8 + Vector((0, 0, 2.4)))), 1.4, 60 if a.dark else 160), ((T - fw * 5 + Vector((0, 0, .4))), .3, 9 if a.dark else 40)):
        l = bpy.data.lights.new('l', 'AREA'); l.size = size; l.energy = pw * K * K; q = bpy.data.objects.new('l', l); sc.collection.objects.link(q); q.location = loc; q.rotation_euler = (T - loc).to_track_quat('-Z', 'Y').to_euler()
    sc.render.filepath = os.path.join(tempfile.gettempdir(), f'pm2_{os.getpid()}_{n}.png'); bpy.ops.render.render(write_still=True); ims.append(Image.open(sc.render.filepath).convert('RGB').copy()); os.remove(sc.render.filepath)
S = Image.new('RGB', (sum(i.width for i in ims) + 8 * (len(ims) - 1), a.height), (18, 18, 19)); x = 0
for i in ims: S.paste(i, (x, 0)); x += i.width + 8
S.save(a.out)
