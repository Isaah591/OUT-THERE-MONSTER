"""Adds the temporary reference objects (collection REFERENCE_ONLY) and renders the preview poses.

    python preview.py <poses.blend> <out dir> <views, e.g. player,ghost,side,inside> <poses> [WxH] [samples] [reference scene to save]

player   the camera asked for: 5 studs from the shutter, 4.5 studs up, turned to the gap where the monster is
ghost    the same camera, the shutter see-through, to judge the pose behind it
side     from the creature's right, wall cut away        inside   from the monster's side, three-quarter
"""
import json, math, os, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import scene as C
import poses as Q
import bpy
from mathutils import Vector


def mat(name, col, rough=.8, metal=0.0, alpha=1.0):
    m = bpy.data.materials.new(name)
    m.use_nodes = True
    b = m.node_tree.nodes["Principled BSDF"].inputs
    b["Base Color"].default_value, b["Roughness"].default_value, b["Metallic"].default_value, b["Alpha"].default_value = (*col, 1), rough, metal, alpha
    return m


def box(col, name, lo, hi, m):
    x0, y0, z0 = lo
    x1, y1, z1 = hi
    c = [(a + b) / 2 for a, b in zip(lo, hi)]
    me = bpy.data.meshes.new(name)
    me.from_pydata([(x - c[0], y - c[1], z - c[2]) for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)], [],
                   [(0, 1, 3, 2), (4, 6, 7, 5), (0, 4, 5, 1), (2, 3, 7, 6), (0, 2, 6, 4), (1, 5, 7, 3)])
    me.materials.append(m)
    o = bpy.data.objects.new(name, me)
    o.location = c
    col.objects.link(o)
    return o


def reference():
    """Everything in here is temporary and never goes into an FBX."""
    sc = bpy.context.scene
    col = bpy.data.collections.new("REFERENCE_ONLY")
    sc.collection.children.link(col)
    steel, dark, wall, floor = mat("REF_Steel", (.30, .31, .32), .8, .3), mat("REF_Groove", (.05, .05, .055), .7), mat("REF_Wall", (.23, .22, .20), .95), mat("REF_Floor", (.13, .13, .125), .9)
    y0, y1, w = -C.INNER, -C.OUTER, C.SHUTTER_W / 2
    sh = box(col, "REF_Shutter", (-w, y0, 0), (w, y1, C.SHUTTER_H), steel)
    for i in range(1, 15):                                               # slat lines, painted on: they do not change its size
        for y in (y0 - .004, y1 + .004):
            g = box(col, "REF_Slat", (-w, y - .003, i * .7 - .035), (w, y + .003, i * .7 + .035), dark)
            g.parent = sh
            g.matrix_parent_inverse = sh.matrix_world.inverted() if False else __import__("mathutils").Matrix.Translation(-sh.location)
    a, b = -C.SHUTTER_AHEAD - C.WALL_T / 2, -C.SHUTTER_AHEAD + C.WALL_T / 2
    for y, z, nm in ((a, y0 - .02, "Player"), (y1 + .02, b, "Monster")):    # the shutter runs up between the two halves of the block
        box(col, f"REF_Overhead_{nm}Side", (-14, y, C.OPENING), (14, z, 19), wall)
    for s in (-1, 1):
        x = sorted((s * (w + .02), s * 14))
        box(col, "REF_Wall_" + ("R" if s < 0 else "L"), (x[0], a, 0), (x[1], b, 19), wall)
    box(col, "REF_Floor", (-40, -40, -1), (40, 40, 0), floor)
    cam = bpy.data.objects.new("REF_PlayerCamera", bpy.data.cameras.new("REF_PlayerCamera"))
    col.objects.link(cam)
    cam.location = 0, -C.CAM_AHEAD, C.CAM_Z
    cam.data.sensor_fit, cam.data.angle, cam.data.clip_start = "VERTICAL", math.radians(C.CAM_FOV), .05
    return col, sh, cam


def light(col, nm, kind, e, c=(1, 1, 1), loc=(0, 0, 0), at=None, rot=None, **kw):
    s = bpy.data.objects.new("REF_" + nm, bpy.data.lights.new("REF_" + nm, kind))
    col.objects.link(s)
    s.data.energy, s.data.color, s.location = e, c, loc
    if at:
        s.rotation_euler = (Vector(at) - s.location).to_track_quat("-Z", "Y").to_euler()
    if rot:
        s.rotation_euler = [math.radians(a) for a in rot]
    for k, v in kw.items():
        setattr(s.data, k, v)
    return s


def aim(o, at):
    o.rotation_euler = (Vector(at) - o.location).to_track_quat("-Z", "Y").to_euler()


def main(blend, out, views, names, size="640x360", samples="6", save=None):
    bpy.ops.wm.open_mainfile(filepath=blend)
    sc, ao = bpy.context.scene, bpy.data.objects[Q.ARM]
    col, sh, cam = reference()
    shots = {int(k): v for k, v in json.loads(sc.get("shots", "{}")).items()}      # only the rough motion has these (blocking.py)
    if shots:
        order = {}
        for x in names.split(","):                                       # 0-40 or 0-40/2 (every second one) or 17
            x, n = (x.split("/") + ["1"])[:2]
            a, b = (x.split("-") * 2)[:2]
            order.update({f"{f:03d}": f for f in range(int(a), int(b) + 1, int(n))})
    else:
        order = {n: Q.POSES[n]["frame"] for n in Q.POSES if n in names.split(",")}
    for f, z in shots.items():
        sh.location.z = z["edge"] + C.SHUTTER_H / 2
        sh.keyframe_insert("location", index=2, frame=f)
        cam.location.y, cam.location.z, cam.data.angle = -C.CAM_AHEAD, C.CAM_Z, math.radians(C.CAM_FOV)
        aim(cam, (0, -C.SHUTTER_AHEAD, gaze(z["edge"])))
        if "jump" in z:                                                  # the jumpscare script's own camera
            t = z["jump"]
            cam.location.y = -C.CAM_AHEAD - C.JUMP_BACK
            cam.location.z, cam.data.angle, cam.rotation_euler = 6.1 * C.SCALE, math.radians(70 - 10 * t), (math.radians(90 + 2 - 3.5 * t), 0, 0)
        for o, k in ((cam, "location"), (cam, "rotation_euler"), (cam.data, "lens")):
            o.keyframe_insert(k, frame=f)
    for n in Q.MAIN if not shots else ():
        f = Q.POSES[n]["frame"]
        sh.location.z = Q.POSES[n]["edge"] + C.SHUTTER_H / 2
        sh.keyframe_insert("location", index=2, frame=f)
        aim(cam, (0, -C.SHUTTER_AHEAD, gaze(Q.POSES[n]["edge"])))
        cam.keyframe_insert("rotation_euler", frame=f)
        sc.timeline_markers.new(n, frame=f)
    for a in (sh, cam, *([cam.data] if shots else [])):
        for l in a.animation_data.action.layers:
            for st in l.strips:
                for cb in st.channelbags:
                    for fc in cb.fcurves:
                        for k in fc.keyframe_points:
                            k.interpolation = "CONSTANT"
    sc.frame_start, sc.frame_end, sc.camera = 0, max(shots or [len(Q.MAIN)]), cam
    if save:
        for i in bpy.data.images:
            if i.source == "FILE" and not i.packed_file:
                i.pack()
        bpy.context.preferences.filepaths.save_version = 0
        sc.frame_set(1)
        bpy.ops.wm.save_as_mainfile(filepath=os.path.abspath(save), compress=True)
        if not out or not views:
            return
    ao.hide_render = True
    if os.environ.get("RENDER_THREADS"):                                 # several of these side by side
        sc.render.threads_mode, sc.render.threads = "FIXED", int(os.environ["RENDER_THREADS"])
    sc.render.engine, sc.cycles.samples, sc.cycles.use_denoising, sc.cycles.max_bounces = "CYCLES", int(samples), True, 4
    sc.cycles.transparent_max_bounces = 40
    sc.view_settings.view_transform = "Standard"
    sc.render.resolution_x, sc.render.resolution_y = (int(v) for v in size.split("x"))
    sc.render.resolution_percentage = 100
    w = sc.world = bpy.data.worlds.new("REF_W")
    w.use_nodes = True
    bg = w.node_tree.nodes["Background"].inputs
    for m in bpy.data.materials:
        if m.name.endswith("_Eyes"):
            for n in m.node_tree.nodes:
                if n.type == "BSDF_PRINCIPLED":
                    n.inputs["Emission Color"].default_value, n.inputs["Emission Strength"].default_value = (1, .02, .01, 1), 8
    free = bpy.data.objects.new("REF_ViewCam", bpy.data.cameras.new("REF_ViewCam"))
    col.objects.link(free)
    room = [light(col, "Lamp", "AREA", 420, (1, .93, .82), (1.5, -10, 8), at=(0, -2, 1.5), size=2.5),
            light(col, "Back", "AREA", 1500, (.55, .72, 1), (5, 9, 9), at=(0, 0, 2.5), size=4),
            light(col, "Low", "AREA", 170, (1, .93, .82), (-2.5, -7.5, 1.2), at=(0, 0, 3), size=1.2),
            light(col, "Floor", "AREA", 45, (1, .93, .82), (.8, -6.2, .7), at=(-.4, -2.6, 1.2), size=.8)]
    plain = [light(col, "Key", "SUN", 3.0, rot=(48, -30, -40)), light(col, "Fill", "SUN", 1.6, rot=(65, 20, 60)), light(col, "Rim", "SUN", 1.6, rot=(60, 0, 165))]
    glow = [light(col, s + "Glow", "POINT", 1.0, (1, .02, .01), shadow_soft_size=.03, use_shadow=False) for s in ("LeftEye", "RightEye")]
    os.makedirs(out, exist_ok=True)
    ghost = {m: m.node_tree.nodes["Principled BSDF"].inputs["Alpha"] for m in bpy.data.materials if m.name in ("REF_Steel", "REF_Groove")}
    for v in views.split(","):
        inside = v in ("side", "inside")
        for l in room:
            l.hide_render = inside
        for l in plain:
            l.hide_render = not inside
        bg[0].default_value, bg[1].default_value = ((.45, .47, .5, 1), .8) if inside else ((.012, .015, .02, 1), 1)
        for m, a in ghost.items():
            a.default_value = {"ghost": .05, "inside": .35}.get(v, 1)
        sh.visible_shadow = v != "ghost"
        for o in col.objects:
            if o.name.startswith("REF_Wall_"):
                o.hide_render = inside
            if o.name.startswith("REF_Overhead") and inside:
                o.scale.x = 4.625 / 14
            elif o.name.startswith("REF_Overhead"):
                o.scale.x = 1
        for n in order:
            sc.frame_set(order[n])
            sc.camera = cam
            if inside:
                sc.camera = free
                p, t, lens = {"side": ((-26, -1.2, 6.2), (0, -.9, 5.75), 36.5), "inside": ((-15, 17, 8.5), (0.2, -1.4, 4.7), 44)}[v]
                free.location, free.data.lens = p, lens
                aim(free, t)
            bpy.context.view_layer.update()
            for s, l in zip(("LeftEye", "RightEye"), glow):
                p = (ao.matrix_world @ ao.pose.bones[s].matrix).translation
                l.location = p + (cam.location - p).normalized() * .15
            sc.render.filepath = os.path.join(out, f"{v}_{n}.png")
            bpy.ops.render.render(write_still=True)


def gaze(edge):
    """Height the player looks at, at the shutter: into the gap, higher as it opens."""
    return max(1.9, edge * .62)


if __name__ == "__main__":
    main(*sys.argv[1:])
