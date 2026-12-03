"""Green Stalker v2 refinement - Blender helpers: meshes from numpy, shader-node builder, studio, cameras, renders.

Generic code copied from the ASTRA R08 project (experimental_02/src/scene.py and views.py, which are
not changed); the Green Stalker has its own materials (gsr_materials.py)."""
import math
import numpy as np
import bpy
from mathutils import Vector


# ----------------------------------------------------------------------------- scene / meshes


def new_scene():
    bpy.ops.wm.read_factory_settings(use_empty=True)
    sc = bpy.context.scene
    sc.unit_settings.system = "METRIC"
    return sc


def collection(name):
    c = bpy.data.collections.get(name)
    if c is None:
        c = bpy.data.collections.new(name)
        bpy.context.scene.collection.children.link(c)
    return c


def add_mesh(name, data, material=None, smooth=False, coll="GreenStalkerV2R"):
    """data: dict(V, Q, T, vattr, fattr) as produced by kernel.MeshOut.finish()."""
    V = np.asarray(data["V"], np.float32)
    Q = np.asarray(data.get("Q", np.zeros((0, 4))), np.int32).reshape(-1, 4)
    T = np.asarray(data.get("T", np.zeros((0, 3))), np.int32).reshape(-1, 3)
    me = bpy.data.meshes.new(name)
    nq, nt = len(Q), len(T)
    me.vertices.add(len(V))
    me.vertices.foreach_set("co", V.reshape(-1))
    me.loops.add(nq * 4 + nt * 3)
    me.loops.foreach_set("vertex_index", np.concatenate([Q.reshape(-1), T.reshape(-1)]))
    me.polygons.add(nq + nt)
    starts = np.concatenate([np.arange(nq) * 4, nq * 4 + np.arange(nt) * 3]).astype(np.int32)
    totals = np.concatenate([np.full(nq, 4), np.full(nt, 3)]).astype(np.int32)
    me.polygons.foreach_set("loop_start", starts)
    me.polygons.foreach_set("loop_total", totals)
    me.update(calc_edges=True)
    me.validate(verbose=False)
    if smooth:
        me.polygons.foreach_set("use_smooth", np.ones(nq + nt, bool))
    for k, a in (data.get("vattr") or {}).items():
        at = me.attributes.new(k, "FLOAT", "POINT")
        at.data.foreach_set("value", np.asarray(a, np.float32))
    for k, a in (data.get("fattr") or {}).items():
        at = me.attributes.new(k, "FLOAT", "FACE")
        at.data.foreach_set("value", np.asarray(a, np.float32))
    ob = bpy.data.objects.new(name, me)
    collection(coll).objects.link(ob)
    if material is not None:
        me.materials.append(material)
    return ob


# ----------------------------------------------------------------------------- node helpers


class NT:
    """Tiny helper for building shader node trees."""

    def __init__(self, name):
        self.mat = bpy.data.materials.new(name)
        self.mat.use_nodes = True
        self.nt = self.mat.node_tree
        for n in list(self.nt.nodes):
            self.nt.nodes.remove(n)
        self.out = self.nt.nodes.new("ShaderNodeOutputMaterial")
        self.x = 0

    def node(self, kind, **props):
        n = self.nt.nodes.new(kind)
        self.x -= 180
        n.location = (self.x, 0)
        for k, v in props.items():
            setattr(n, k, v)
        return n

    def link(self, a, b):
        self.nt.links.new(a, b)

    def val(self, v):
        n = self.node("ShaderNodeValue")
        n.outputs[0].default_value = v
        return n.outputs[0]

    def rgb(self, c):
        n = self.node("ShaderNodeRGB")
        n.outputs[0].default_value = (c[0], c[1], c[2], 1.0)
        return n.outputs[0]

    def attr(self, name, out="Fac"):
        n = self.node("ShaderNodeAttribute", attribute_name=name)
        return n.outputs[out]

    def _set(self, sock, v):
        if hasattr(v, "is_output") or isinstance(v, bpy.types.NodeSocket):
            self.link(v, sock)
        else:
            sock.default_value = v

    def math(self, op, a, b=None, c=None, clamp=False):
        n = self.node("ShaderNodeMath", operation=op)
        n.use_clamp = clamp
        self._set(n.inputs[0], a)
        if b is not None:
            self._set(n.inputs[1], b)
        if c is not None:
            self._set(n.inputs[2], c)
        return n.outputs[0]

    def sstep(self, e0, e1, x):
        """smoothstep(e0, e1, x); e0 > e1 gives the falling version."""
        n = self.node("ShaderNodeMapRange", interpolation_type="SMOOTHSTEP")
        lo, hi, a, b = (e0, e1, 0.0, 1.0) if e0 <= e1 else (e1, e0, 1.0, 0.0)
        self._set(n.inputs["Value"], x)
        n.inputs["From Min"].default_value = lo
        n.inputs["From Max"].default_value = hi
        n.inputs["To Min"].default_value = a
        n.inputs["To Max"].default_value = b
        return n.outputs["Result"]

    def mix(self, fac, a, b, blend="MIX"):
        n = self.node("ShaderNodeMix", data_type="RGBA", blend_type=blend)
        ins = {s.identifier: s for s in n.inputs}
        self._set(ins["Factor_Float"], fac)
        for key, v in (("A_Color", a), ("B_Color", b)):
            if isinstance(v, (tuple, list)):
                ins[key].default_value = (v[0], v[1], v[2], 1.0)
            else:
                self.link(v, ins[key])
        return {s.identifier: s for s in n.outputs}["Result_Color"]

    def mixf(self, fac, a, b):
        n = self.node("ShaderNodeMix", data_type="FLOAT")
        ins = {s.identifier: s for s in n.inputs}
        self._set(ins["Factor_Float"], fac)
        self._set(ins["A_Float"], a)
        self._set(ins["B_Float"], b)
        return {s.identifier: s for s in n.outputs}["Result_Float"]

    def ramp(self, fac, stops, interp="LINEAR"):
        n = self.node("ShaderNodeValToRGB")
        cr = n.color_ramp
        cr.interpolation = interp
        while len(cr.elements) < len(stops):
            cr.elements.new(0.5)
        for e, (p, c) in zip(cr.elements, stops):
            e.position = p
            e.color = (c[0], c[1], c[2], 1.0)
        self._set(n.inputs[0], fac)
        return n.outputs[0]

    def coords(self, scale=(1, 1, 1), obj=True):
        tc = self.node("ShaderNodeTexCoord")
        mp = self.node("ShaderNodeMapping")
        mp.inputs["Scale"].default_value = scale
        self.link(tc.outputs["Object" if obj else "Generated"], mp.inputs["Vector"])
        return mp.outputs["Vector"]

    def noise(self, vec, scale, detail=3.0, rough=0.55, out="Fac"):
        n = self.node("ShaderNodeTexNoise")
        n.inputs["Scale"].default_value = scale
        n.inputs["Detail"].default_value = detail
        n.inputs["Roughness"].default_value = rough
        if vec is not None:
            self.link(vec, n.inputs["Vector"])
        return n.outputs[out]

    def voronoi(self, vec, scale, feature="F1", out="Distance", rand=1.0):
        n = self.node("ShaderNodeTexVoronoi", feature=feature)
        n.inputs["Scale"].default_value = scale
        n.inputs["Randomness"].default_value = rand
        if vec is not None:
            self.link(vec, n.inputs["Vector"])
        return n.outputs[out]

    def bump(self, height, strength=0.3, dist=0.01, normal=None):
        n = self.node("ShaderNodeBump")
        n.inputs["Strength"].default_value = strength
        n.inputs["Distance"].default_value = dist
        self.link(height, n.inputs["Height"])
        if normal is not None:
            self.link(normal, n.inputs["Normal"])
        return n.outputs["Normal"]

    def principled(self, **kw):
        n = self.node("ShaderNodeBsdfPrincipled")
        for k, v in kw.items():
            self._set(n.inputs[k], v)
        self.link(n.outputs[0], self.out.inputs["Surface"])
        return n


def mat_floor(name="Studio_Floor", dark=False):
    m = NT(name)
    c = (0.030, 0.031, 0.033, 1.0) if dark else (0.058, 0.062, 0.066, 1.0)
    p = m.principled(**{"Base Color": c, "Roughness": 0.66})
    p.inputs["Specular IOR Level"].default_value = 0.25
    return m.mat



# ----------------------------------------------------------------------------- studio


RIG_PIVOT = (0.0, -0.55, 0.0)


def studio(sc, k=1.0, mood=False):
    """Dark charcoal studio: seamless floor / backdrop, soft key from the upper front-left of the
    camera, cool fill from the right, warm rim.  Everything hangs from one empty (StudioRig);
    aim_studio() turns it with the camera, so each view is lit the same way."""
    co = collection("Studio")
    rig = bpy.data.objects.new("StudioRig", None)
    rig.location = RIG_PIVOT
    co.objects.link(rig)
    V, Q = [], []
    S = 40.0
    y0, R, n = 7.5, 5.0, 12
    prof = [(-S, 0.0), (y0, 0.0)]
    for i in range(1, n + 1):
        a = (math.pi / 2) * i / n
        prof.append((y0 + R * math.sin(a), R - R * math.cos(a)))
    prof.append((y0 + R, 30.0))
    for (y, z) in prof:
        V.append((-S, y, z))
        V.append((S, y, z))
    for i in range(len(prof) - 1):
        Q.append((2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2))
    ob = add_mesh("Studio_Backdrop", dict(V=np.array(V), Q=np.array(Q)), mat_floor(dark=mood), smooth=True, coll="Studio")
    ob.parent = rig
    sc.world = bpy.data.worlds.new("StudioWorld")
    sc.world.use_nodes = True
    bg = sc.world.node_tree.nodes["Background"]
    bg.inputs[0].default_value = (0.016 if mood else 0.026, 0.017 if mood else 0.028, 0.019 if mood else 0.031, 1.0)
    bg.inputs[1].default_value = 1.0

    def area(name, loc, target, size, energy, color=(1, 1, 1)):
        L = bpy.data.lights.new(name, "AREA")
        L.shape = "RECTANGLE"
        L.size, L.size_y = size
        L.energy = energy * k
        L.color = color
        o = bpy.data.objects.new(name, L)
        o.location = Vector(loc)
        d = Vector(target) - Vector(loc)
        o.rotation_euler = d.to_track_quat("-Z", "Y").to_euler()
        co.objects.link(o)
        o.parent = rig
        return o

    # positions are relative to the pivot; the camera sits on -Y of the rig
    if mood:      # darker and more directional: a soft key from above-left, little fill, rims
        area("Key", (-4.2, -5.0, 7.0), (0, 0.0, 1.6), (3.5, 3.5), 700, (1.0, 0.96, 0.88))
        area("Fill", (5.2, -6.0, 2.0), (0, 0.0, 1.4), (6, 5), 55, (0.84, 0.92, 1.0))
        area("Front", (0.0, -8.0, 1.0), (0, 0.0, 1.4), (5, 4), 35, (1.0, 0.97, 0.94))
        area("Rim", (3.6, 5.4, 5.0), (0, 0.0, 1.6), (3, 3), 380, (0.92, 0.98, 0.86))
        area("Rim2", (-3.8, 5.0, 4.2), (0, 0.0, 1.5), (3, 3), 260, (0.90, 0.95, 1.0))
        area("Top", (0.0, -0.5, 8.5), (0, 0.0, 1.2), (7, 7), 70, (0.95, 0.97, 1.0))
        area("Back", (0.0, 3.0, 2.6), (0, 12.0, 3.2), (9, 4), 30, (0.80, 0.88, 1.0))
        return rig
    area("Key", (-4.6, -5.6, 6.2), (0, 0.0, 1.5), (4.0, 4.0), 600, (1.0, 0.965, 0.92))
    area("Fill", (5.2, -6.0, 2.0), (0, 0.0, 1.4), (6, 5), 240, (0.86, 0.92, 1.0))
    area("Front", (0.0, -8.0, 1.2), (0, 0.0, 1.4), (5, 4), 190, (1.0, 0.97, 0.94))
    area("Rim", (3.4, 5.6, 5.4), (0, 0.0, 1.6), (3, 3), 260, (1.0, 0.90, 0.78))
    area("Top", (0.0, -0.5, 8.5), (0, 0.0, 1.2), (7, 7), 100, (0.95, 0.97, 1.0))
    area("Back", (0.0, 3.0, 2.6), (0, 12.0, 3.2), (9, 4), 80, (0.80, 0.88, 1.0))
    return rig


def aim_studio(az_deg):
    """Turn the light rig and backdrop to face a camera at azimuth az (turntable lighting)."""
    rig = bpy.data.objects.get("StudioRig")
    if rig is not None:
        rig.rotation_euler = (0.0, 0.0, math.radians(az_deg))


def setup_cycles(sc, samples=64, res=(1000, 1000)):
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.samples = samples
    sc.cycles.use_adaptive_sampling = True
    sc.cycles.adaptive_threshold = 0.02
    sc.cycles.use_denoising = True
    try:
        sc.cycles.denoiser = "OPENIMAGEDENOISE"
    except Exception:
        pass
    sc.cycles.max_bounces = 6
    sc.cycles.diffuse_bounces = 3
    sc.cycles.glossy_bounces = 3
    sc.render.resolution_x, sc.render.resolution_y = res
    sc.render.resolution_percentage = 100
    sc.render.film_transparent = False
    sc.view_settings.view_transform = "Standard"
    try:
        sc.view_settings.look = "Medium High Contrast"
    except Exception:
        pass
    sc.render.image_settings.file_format = "PNG"
    sc.render.threads_mode = "AUTO"


def camera(sc, name, pos, target, lens=110.0, sensor=36.0, roll=0.0):
    cam = bpy.data.cameras.new(name)
    cam.lens = lens
    cam.sensor_width = sensor
    cam.sensor_fit = "HORIZONTAL"
    cam.clip_start = 0.05
    cam.clip_end = 200
    o = bpy.data.objects.get(name)
    if o is not None:
        bpy.data.objects.remove(o)
    o = bpy.data.objects.new(name, cam)
    o.location = pos
    d = Vector(target) - Vector(pos)
    q = d.to_track_quat("-Z", "Y")
    o.rotation_euler = q.to_euler()
    if roll:
        o.rotation_euler.rotate_axis("Z", roll)
    collection("Cameras").objects.link(o)
    return o


def render(sc, cam_obj, path, res=None, samples=None):
    sc.camera = cam_obj
    if res is not None:
        sc.render.resolution_x, sc.render.resolution_y = res
    if samples is not None:
        sc.cycles.samples = samples
    sc.render.filepath = path
    bpy.ops.render.render(write_still=True)


# ----------------------------------------------------------------------------- views

SENSOR = 36.0


def cam(az_deg, elev_deg, target, dist, width, size, roll=0.0):
    """az = 0: front (camera on -Y); 90: exact side from the creature's left (+X).
    width = metres of scene across the picture at the target."""
    a, e = np.radians(az_deg), np.radians(elev_deg)
    t = np.asarray(target, float)
    pos = t + dist * np.array([np.sin(a) * np.cos(e), -np.cos(a) * np.cos(e), np.sin(e)])
    lens = SENSOR * dist / width
    w, h = size
    fov_v = 2 * np.arctan((width * h / w) / 2 / dist)
    return dict(pos=pos, target=t, lens=lens, fov=float(np.degrees(fov_v)), size=size, roll=roll, az=az_deg, elev=elev_deg,
                dist=dist, width=width)
