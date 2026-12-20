"""Green Stalker V17 final - stage 2: the game meshes' textures, baked from the high-detail model (V17 C).

    bvenv/bin/python green_stalker_v17_final/src/gs17f_bake.py
        env: BAKE_RES (2048); BAKE_ONLY=Head,Torso,... (re-bake those MeshParts only)

Reads model/work/gs17f_meshes.blend (stage 1) and the final high-detail model (V17 C, read only).  For every
textured MeshPart (all but the Eyes, which are Neon in Roblox) and each of its pieces in turn, the piece's
outer faces are baked against the piece's own high-detail object (selected to active):
  colour     the materials' diffuse colour (their own occlusion and crust shading included),
  roughness,
  normal     tangent space, OpenGL (+Y), relative to the game mesh's own (custom) normals,
  occlusion  ambient occlusion, 10 cm.
The whole high-detail creature stays in place and visible to the materials' occlusion nodes and to the
occlusion pass, so the sockets still darken round the eyeballs and the mouth round the teeth, exactly as in
V17 C's renders; every game mesh is hidden from render meanwhile.  Each piece's result is kept only inside its
own UV islands, so neighbouring pieces never bleed into one another.  Small pieces use a tight cage.

The limbs' hidden faces - the knuckles and caps at the cuts, seen only when a joint bends - take the colour,
roughness and occlusion of the nearest point of the limb's outer surface at rest, with a flat normal: a bent
joint shows the same crust, continuous with the surface beside it (as ASTRA R08's armoured joints).  Every
texel outside the islands is then filled from the nearest island texel, so mip levels show no dark seams.

Writes masters at BAKE_RES to textures/source/ and the Roblox maps at 1024 px to textures/:
GreenStalkerV17_<MeshPart>_Color (albedo with 15 % of the occlusion), _Normal, _Roughness, _Metalness (black),
and analysis/bake.json.
"""
import os, sys, json, math, time
HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
from scipy.ndimage import distance_transform_edt         # (before bpy)
import numpy as np
import bpy
from mathutils import Vector
from mathutils.bvhtree import BVHTree
from PIL import Image, ImageDraw
import gs17f_common as CM
import gs17f_rig as RIG

TAG = "gs17f_bake"
RES = int(os.environ.get("BAKE_RES", "2048"))
GAME_RES = 1024
AO_MIX = 0.15
AO_DISTANCE = 0.10
RAW = os.path.join(CM.WORK, "bake")
TEXTURED = [g for g in RIG.GROUPS if g != "Eyes"]
PASSES = ("albedo", "roughness", "normal", "ao")
# (cage extrusion, max ray distance) in metres; everything else (0.022, 0.06) as V3
CAGE = {"TeethUpper": (0.003, 0.012), "TeethLower": (0.003, 0.012), "LeftEyeball": (0.004, 0.012),
        "RightEyeball": (0.004, 0.012), "Tongue": (0.008, 0.025), "CheekWalls": (0.008, 0.025),
        "GumUpper": (0.010, 0.03), "GumLower": (0.010, 0.03)}
CAGE_DEFAULT = (0.022, 0.06)
HIDDEN_AO = 0.85            # the knuckles and caps sit in the joint's crease when they show
FLAT = np.array([128, 128, 255], np.uint8)


def log(*a):
    CM.log(TAG, *a)


def load_hd(names):
    """V17 C's high-detail pieces, in place and at rest: parents and modifiers dropped (the head pieces'
    armature modifiers are at the rest pose, which is the modelled shape the game meshes were made from)."""
    with bpy.data.libraries.load(CM.HD, link=False) as (src, dst):
        dst.objects = list(names)
    out = {}
    coll = bpy.data.collections.new("HighDetail")
    bpy.context.scene.collection.children.link(coll)
    for o in dst.objects:
        mw = o.matrix_world.copy()
        o.parent = None
        o.matrix_world = mw
        o.modifiers.clear()
        coll.objects.link(o)
        assert np.allclose(np.array(o.matrix_world), np.eye(4), atol=1e-6), o.name
        out[o.name[:-3]] = o
    return out


def loop_faces(me):
    lp = np.zeros(len(me.loops), np.int64)
    for p in me.polygons:
        lp[p.loop_start:p.loop_start + p.loop_total] = p.index
    return lp


def face_pieces(me):
    pc = np.zeros(len(me.vertices), np.int32)
    me.attributes["piece"].data.foreach_get("value", pc)
    lv = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    return pc[lv.reshape(-1, 3)[:, 0]]


def face_joint(me):
    jv = np.zeros(len(me.polygons), np.int32)
    me.attributes["joint"].data.foreach_get("value", jv)
    return jv


def uvs(me):
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    return uv.reshape(-1, 3, 2)


def raster_mask(U, faces, size):
    """Pixels covered by the UV triangles U[faces] (PIL raster, image rows top-down)."""
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    T = U[faces] * size
    T[..., 1] = size - T[..., 1]
    for t in T:
        d.polygon([tuple(p) for p in t], fill=255)
    return np.asarray(m) > 127


class only_render:
    """Only the listed objects render while baking (the game meshes would otherwise shade the high-detail
    surface they lie on as occluders)."""
    def __init__(self, keep):
        self.keep = {o.name for o in keep}

    def __enter__(self):
        self.hidden = [o for o in bpy.data.objects if o.name not in self.keep and not o.hide_render]
        for o in self.hidden:
            o.hide_render = True
        return self

    def __exit__(self, *exc):
        for o in self.hidden:
            o.hide_render = False
        return False


def bake_pass(sc, ps, kw):
    if ps == "albedo":
        sc.cycles.samples = 8
        bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, **kw)
    elif ps == "roughness":
        sc.cycles.samples = 2
        bpy.ops.object.bake(type="ROUGHNESS", **kw)
    elif ps == "normal":
        sc.cycles.samples = 8
        bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y", normal_b="POS_Z", **kw)
    else:
        sc.cycles.samples = 16
        sc.world.light_settings.distance = AO_DISTANCE
        bpy.ops.object.bake(type="AO", **kw)


def image_array(img):
    a = np.zeros(img.size[0] * img.size[1] * 4, np.float32)
    img.pixels.foreach_get(a)
    return np.flipud(a.reshape(img.size[1], img.size[0], 4))          # rows top-down


def bake_meshpart(key, low, hd, report):
    """Bake one MeshPart piece by piece; returns {pass: float array RES x RES x 4 (rows top-down)}, the mask of
    the outer texels and the per-piece timings."""
    sc = bpy.context.scene
    me = low.data
    order = json.loads(low["pieces"])
    fp = face_pieces(me)
    fj = face_joint(me)
    U = uvs(me)
    lp = loop_faces(me)
    final = {ps: np.zeros((RES, RES, 4), np.float32) for ps in PASSES}
    valid = np.zeros((RES, RES), bool)
    tgt = low.copy()
    tgt.data = me.copy()
    tgt.name = f"bake_{key}"
    bpy.context.scene.collection.objects.link(tgt)
    mat = bpy.data.materials.new(f"bake_{key}")
    mat.use_nodes = True
    node = mat.node_tree.nodes.new("ShaderNodeTexImage")
    mat.node_tree.nodes.active = node
    tgt.data.materials.clear()
    tgt.data.materials.append(mat)
    groups = {}
    for i, p in enumerate(order):
        groups.setdefault(p["hd"], []).append(i)
    timing = {}
    for hdname, idx in groups.items():
        t0 = time.time()
        keep = np.isin(fp, idx) & (fj == 0)
        names = [order[i]["name"] for i in idx]
        # this piece's outer faces only: every other face's UVs moved out of the image (not baked)
        uv = U.copy().reshape(-1, 2)
        uv[~keep[lp]] += 5.0
        tgt.data.uv_layers[0].data.foreach_set("uv", uv.reshape(-1))
        mask = raster_mask(U, np.nonzero(keep)[0], RES)
        cage, ray = min(CAGE.get(n, CAGE_DEFAULT) for n in names)
        high = hd[hdname]
        for ps in PASSES:
            img = bpy.data.images.new(f"{key}_{hdname}_{ps}", RES, RES, alpha=False, float_buffer=False, is_data=(ps != "albedo"))
            node.image = img
            for o in bpy.context.view_layer.objects:
                o.select_set(False)
            high.select_set(True)
            tgt.select_set(True)
            bpy.context.view_layer.objects.active = tgt
            kw = dict(use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=ray, margin=max(4, RES // 256),
                      margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
            with only_render([tgt] + list(hd.values())):
                bake_pass(sc, ps, kw)
            a = image_array(img)
            final[ps][mask] = a[mask]
            bpy.data.images.remove(img)
        valid |= mask
        timing[hdname] = round(time.time() - t0, 1)
        log(f"   {key} / {hdname} ({', '.join(names)}): {mask.sum():,} texels, cage {cage} ray {ray} ({timing[hdname]} s)")
    bpy.data.objects.remove(tgt)
    bpy.data.materials.remove(mat)
    report["meshparts"][key] = dict(pieces=timing, outer_texels=int(valid.sum()))
    return final, valid


def fill_outside(arr, valid):
    """Every texel outside `valid` takes the value of the nearest valid texel."""
    idx = distance_transform_edt(~valid, return_distances=False, return_indices=True)
    return arr[idx[0], idx[1]]


def bilinear(arr, uv):
    """Sample arr (rows top-down, RES x RES x C) at UV points."""
    x = uv[:, 0] * RES - 0.5
    y = (1.0 - uv[:, 1]) * RES - 0.5
    x0 = np.clip(np.floor(x).astype(int), 0, RES - 2)
    y0 = np.clip(np.floor(y).astype(int), 0, RES - 2)
    fx = np.clip(x - x0, 0, 1)[:, None]
    fy = np.clip(y - y0, 0, 1)[:, None]
    return ((arr[y0, x0] * (1 - fx) + arr[y0, x0 + 1] * fx) * (1 - fy)
            + (arr[y0 + 1, x0] * (1 - fx) + arr[y0 + 1, x0 + 1] * fx) * fy)


def hidden_texels(me, U, faces):
    """Texel centres inside the UV triangles of `faces`: (rows, cols, 3D points at rest)."""
    V = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", V)
    V = V.reshape(-1, 3)
    lv = np.zeros(len(me.loops), np.int64)
    me.loops.foreach_get("vertex_index", lv)
    F = lv.reshape(-1, 3)
    R, C, P = [], [], []
    for f in faces:
        t = U[f] * RES - 0.5                       # pixel-centre coordinates (x right, y up)
        lo = np.floor(t.min(0)).astype(int)
        hi = np.ceil(t.max(0)).astype(int)
        xs, ys = np.meshgrid(np.arange(lo[0], hi[0] + 1), np.arange(lo[1], hi[1] + 1))
        q = np.stack([xs.ravel(), ys.ravel()], 1).astype(float)
        a, b, c = t
        den = (b[1] - c[1]) * (a[0] - c[0]) + (c[0] - b[0]) * (a[1] - c[1])
        if abs(den) < 1e-12:
            continue
        w0 = ((b[1] - c[1]) * (q[:, 0] - c[0]) + (c[0] - b[0]) * (q[:, 1] - c[1])) / den
        w1 = ((c[1] - a[1]) * (q[:, 0] - c[0]) + (a[0] - c[0]) * (q[:, 1] - c[1])) / den
        w2 = 1 - w0 - w1
        ins = (w0 >= -0.02) & (w1 >= -0.02) & (w2 >= -0.02)
        ins &= (q[:, 0] >= 0) & (q[:, 0] < RES) & (q[:, 1] >= 0) & (q[:, 1] < RES)
        if not ins.any():
            continue
        W = np.stack([w0[ins], w1[ins], w2[ins]], 1).clip(0, 1)
        W /= W.sum(1, keepdims=True)
        P.append(W @ V[F[f]])
        C.append(q[ins, 0].astype(int))
        R.append(RES - 1 - q[ins, 1].astype(int))
    return np.concatenate(R), np.concatenate(C), np.vstack(P), V, F


def refill_hidden(key, low, final, valid, report):
    """The limb's knuckles and caps: colour, roughness and occlusion of the nearest outer-surface point at rest;
    a flat normal."""
    me = low.data
    fj = face_joint(me)
    hid = np.nonzero(fj > 0)[0]
    if not len(hid):
        return valid
    U = uvs(me)
    R, C, P, V, F = hidden_texels(me, U, hid)
    outer = np.nonzero(fj == 0)[0]
    bvh = BVHTree.FromPolygons([Vector(p) for p in V], [tuple(int(i) for i in F[f]) for f in outer])
    src_uv = np.zeros((len(P), 2))
    dist = np.zeros(len(P))
    for k, p in enumerate(P):
        loc, nrm, fi, d = bvh.find_nearest(Vector(p))
        f = outer[fi]
        tri = V[F[f]]
        # barycentric of loc in the triangle -> its UV
        v0, v1, v2 = tri[1] - tri[0], tri[2] - tri[0], np.array(loc) - tri[0]
        d00, d01, d11, d20, d21 = v0 @ v0, v0 @ v1, v1 @ v1, v2 @ v0, v2 @ v1
        den = d00 * d11 - d01 * d01
        b1 = (d11 * d20 - d01 * d21) / den
        b2 = (d00 * d21 - d01 * d20) / den
        w = np.clip([1 - b1 - b2, b1, b2], 0, 1)
        w /= w.sum()
        src_uv[k] = w @ U[f]
        dist[k] = d
    for ps in PASSES:
        if ps == "normal":
            final[ps][R, C, :3] = FLAT / 255.0
            final[ps][R, C, 3] = 1.0
        else:
            s = bilinear(final[ps], src_uv)
            if ps == "ao":
                s[:, :3] *= HIDDEN_AO
            final[ps][R, C] = s
    hv = np.zeros_like(valid)
    hv[R, C] = True
    report["meshparts"][key]["hidden_texels"] = int(hv.sum())
    report["meshparts"][key]["hidden_source_distance_cm"] = dict(median=round(float(np.median(dist)) * 100, 2),
                                                                 p95=round(float(np.percentile(dist, 95)) * 100, 2),
                                                                 max=round(float(dist.max()) * 100, 2))
    log(f"   {key}: {hv.sum():,} hidden texels (knuckles, caps) from the nearest outer surface "
        f"(median {np.median(dist) * 100:.1f} cm, max {dist.max() * 100:.1f} cm away)")
    return valid | hv


def to8(a, ch):
    return (np.clip(a[..., :ch], 0, 1) * 255 + 0.5).astype(np.uint8)


def compose(key, final):
    """Masters (RES) and the Roblox maps (1024 px)."""
    pre = RIG.PREFIX
    alb = final["albedo"][..., :3]
    ao = final["ao"][..., 0]
    col = alb * (1.0 - AO_MIX + AO_MIX * ao)[..., None]
    sets = {"Color": Image.fromarray(to8(col, 3), "RGB"), "Normal": Image.fromarray(to8(final["normal"], 3), "RGB"),
            "Roughness": Image.fromarray(to8(final["roughness"][..., :1], 1)[..., 0], "L"),
            "Metalness": Image.new("L", (RES, RES), 0)}
    Image.fromarray(to8(alb, 3), "RGB").save(os.path.join(CM.SRC_TEX, f"{pre}_{key}_Albedo_{RES}.png"))
    Image.fromarray(to8(final["ao"][..., :1], 1)[..., 0], "L").save(os.path.join(CM.SRC_TEX, f"{pre}_{key}_AO_{RES}.png"))
    files = {}
    for name, im in sets.items():
        if name != "Metalness":
            im.save(os.path.join(CM.SRC_TEX, f"{pre}_{key}_{name}_{RES}.png"))
        small = im.resize((GAME_RES, GAME_RES), Image.LANCZOS) if RES != GAME_RES else im
        if name == "Normal":
            a = np.asarray(small, np.float32) / 127.5 - 1.0
            a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6)
            small = Image.fromarray(((a + 1.0) * 127.5 + 0.5).clip(0, 255).astype(np.uint8), "RGB")
        p = os.path.join(CM.TEX, f"{pre}_{key}_{name}.png")
        small.save(p, optimize=True)
        files[name] = os.path.relpath(p, CM.ROOT)
    return files


def main():
    t0 = time.time()
    assert CM.md5(CM.HD) == CM.HD_MD5, "the final high-detail model is not V17 C's file"
    for d in (CM.TEX, CM.SRC_TEX, RAW):
        os.makedirs(d, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=CM.MESHES_BLEND)
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    sc.render.bake.use_cage = False
    if sc.world is None:
        sc.world = bpy.data.worlds.new("BakeWorld")
    lows = {g: bpy.data.objects[RIG.MESHES[g]] for g in RIG.GROUPS}
    hd_names = sorted({p["hd"] + "_HD" for g in TEXTURED for p in json.loads(lows[g]["pieces"])})
    hd = load_hd(hd_names)
    log(f"high-detail pieces in place: {', '.join(sorted(hd))}; bake {RES} px")
    only = os.environ.get("BAKE_ONLY")
    report = dict(res=RES, game_res=GAME_RES, ao_mix=AO_MIX, ao_distance_m=AO_DISTANCE, cage=CAGE, cage_default=CAGE_DEFAULT,
                  hidden_ao=HIDDEN_AO, meshparts={}, files={})
    path = os.path.join(CM.ANALYSIS, "bake.json")
    if only and os.path.exists(path):               # a partial re-bake adds to a report made at the same settings
        old = json.load(open(path))
        if all(old.get(k) == report[k] for k in ("res", "game_res", "ao_mix", "ao_distance_m", "hidden_ao")):
            report["meshparts"], report["files"] = old["meshparts"], old["files"]
    for key in TEXTURED:
        if only and key not in only.split(","):
            continue
        t = time.time()
        final, valid = bake_meshpart(key, lows[key], hd, report)
        for ps in PASSES:
            final[ps] = fill_outside(final[ps], valid)
        valid = refill_hidden(key, lows[key], final, valid, report)
        for ps in PASSES:
            final[ps] = fill_outside(final[ps], valid)
        report["files"][key] = compose(key, final)
        report["meshparts"][key]["seconds"] = round(time.time() - t, 1)
        CM.save_json("bake.json", report)           # after every MeshPart, so an interrupted run keeps what it baked
        log(f"  {key}: done ({time.time() - t:.0f} s)")
    report["complete"] = all(k in report["files"] for k in TEXTURED)
    CM.save_json("bake.json", report)
    assert CM.md5(CM.HD) == CM.HD_MD5
    log(f"textures written ({time.time() - t0:.0f} s)")


if __name__ == "__main__":
    main()
