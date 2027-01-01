"""ASTRA R08, feral rework, fourth round: black outlines of the game's model and the new one from the sheet's cameras.    python g_outline.py game|cur|new -> work/mask_WHO.npz"""
import math, os, sys
import numpy as np
HERE = os.path.dirname(os.path.abspath(__file__)); W = os.path.dirname(HERE) + '/work/'; sys.path.insert(0, HERE); sys.dont_write_bytecode = True
import g_view as A, bpy  # noqa: E401,E402
from mathutils import Vector  # noqa: E402
who = sys.argv[1]; r = A.load('game' if who == 'game' else W + 'astra_r08_feral_r4.blend' if who == 'new' else W + '../../astra_r08_feral_r3/work/astra_r08_feral_r3.blend'); sc = bpy.context.scene; L = {}
for v in ('front', 'q34', 'side', 'back'):
    az, el, at, size, _ = A.V[v]; a, e = math.radians(az), math.radians(el); at = Vector(at); eye = at + Vector((math.sin(a) * math.cos(e), -math.cos(a) * math.cos(e), math.sin(e))) * 14; c = bpy.data.cameras.new('c'); c.sensor_fit = 'VERTICAL'; c.angle = 2 * math.atan(size / 28); cam = bpy.data.objects.new('cam', c); sc.collection.objects.link(cam); cam.location = eye; cam.rotation_euler = (eye - at).to_track_quat('Z', 'Y').to_euler(); sc.camera = cam; sc.render.engine = 'CYCLES'; sc.cycles.samples = 4; sc.cycles.use_denoising = False; sc.cycles.max_bounces = 0; sc.render.threads_mode = 'FIXED'; sc.render.threads = 2; sc.render.film_transparent = True; sc.render.resolution_x = sc.render.resolution_y = 1000; sc.render.resolution_percentage = 100; sc.render.use_persistent_data = True; sc.render.image_settings.file_format = 'PNG'; sc.render.image_settings.color_mode = 'RGBA'; sc.render.filepath = f'{W}mask_{who}_{v}.png'; bpy.ops.render.render(write_still=True); im = bpy.data.images.load(sc.render.filepath); px = np.array(im.pixels[:], np.float32).reshape(1000, 1000, 4)[::-1, :, 3]; L[v] = px > .5; print(who, v, round(float(L[v].mean()), 4))
np.savez(f'{W}mask_{who}.npz', **L)
