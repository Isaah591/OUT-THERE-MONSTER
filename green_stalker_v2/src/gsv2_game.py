"""Green Stalker v2 - the game-ready model: meshes, UV maps, baked textures, skeleton and skin.

    bvenv/bin/python green_stalker_v2/src/gsv2_game.py
        env: BAKE_RES (2048); SKIP_BAKE=1, or BAKE_ONLY=Head,Torso,... (re-bake those groups only)

  1. meshes   every piece's own field again, with the fine surface detail turned down (the cords
              become a smooth bed), meshed at 4-7 mm and decimated to its share of the budget; the
              teeth and pupils as simple tubes and spheres.  Joined into eight Roblox MeshParts:
              GreenStalker_Head (skull, upper teeth), _Jaw (mandible, lower teeth, cheek tendons),
              _Eyes (pupils), _Torso (torso, neck), _LeftArm / _RightArm (shoulder block, upper arm,
              forearm, hand), _LeftLeg / _RightLeg (thigh, shin, foot).  One UV map each.
  2. textures colour, tangent-space normal (OpenGL), roughness and ambient occlusion baked from the
              high-detail model at 2048 px per MeshPart (textures/source/), reduced to 1024 px for
              Roblox (textures/); metalness is zero (a black map).  Each piece is baked against its
              own high-detail piece, moved apart from the rest, so neighbours never bleed together.
  3. skeleton 23 bones (gsv2_rig.bones()).
  4. skin     each piece follows its bone rigidly, except the torso's plating, blended across the
              pelvis, spine and chest in wide bands (small bends, no visible seams), and the cheek
              tendons, blended from the head (top) to the jaw (bottom) so they stretch as it opens.
  5. units    studs (1 stud = 0.28 m) in the data, every object transform at identity.

Writes model/green_stalker_v2_game.blend and analysis/game_model.json.
"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image

import gsv2_sdf as S
import gsv2_crust as C
import gsv2_body as B
import gsv2_head as H
import gsv2_rig as RIG
import gsv2_scene as SC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HD = os.path.join(ROOT, "model", "green_stalker_v2_highdetail.blend")
OUT = os.path.join(ROOT, "model", "green_stalker_v2_game.blend")
TEX = os.path.join(ROOT, "textures")
SRC = os.path.join(TEX, "source")
RAW = os.path.join(ROOT, "model", "work", "bake")
RES = int(os.environ.get("BAKE_RES", "2048"))
GAME_RES = 1024
AO_MIX = 0.15
# small pieces baked again with a tight cage (the body's 2.2 cm cage would land rays on their neighbours)
SMALL_CAGE = {"TeethUpper": (0.003, 0.012), "TeethLower": (0.003, 0.012)}
STUD = RIG.STUD
ARMATURE = RIG.ARMATURE
EXPLODE = 3.0
GROUPS = ["Head", "Jaw", "Eyes", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg"]
TEXTURED = [g for g in GROUPS if g != "Eyes"]

# piece -> (voxel size m, triangle budget)
BUDGET = {"Torso": (0.0075, 7800), "Neck": (0.0060, 1700),
          "Shoulder": (0.0060, 1500), "UpperArm": (0.0060, 1900), "LowerArm": (0.0060, 1800), "Hand": (0.0050, 1800),
          "UpperLeg": (0.0065, 2100), "LowerLeg": (0.0065, 1900), "Foot": (0.0065, 2400),
          "Skull": (0.0042, 7600), "Mandible": (0.0040, 3400), "CheekTendons": (0.0030, 2400)}
GAME_DETAIL = 0.35


def log(*a):
    print("[gsv2_game]", *a, flush=True)


def activate(ob):
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def budget(name):
    for k, v in BUDGET.items():
        if name.endswith(k) or name == k:
            return v
    raise KeyError(name)


def decimate_to(ob, target):
    n = len(ob.data.polygons)
    if n <= target:
        return
    m = ob.modifiers.new("dec", "DECIMATE")
    m.decimate_type = "COLLAPSE"
    m.ratio = target / n
    m.use_collapse_triangulate = True
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    ob.modifiers.clear()
    old = ob.data
    ob.data = me
    bpy.data.meshes.remove(old)


# ------------------------------------------------------------------------------- 1. meshes

def body_game_pieces(coll):
    """Low-poly pieces of the body: (object, bone, group)."""
    out = []
    C.SMOOTH_CORDS = True
    for name, bone, pc in B.pieces():
        h, tgt = budget(name)
        lo, hi = pc.bbox()
        V, F = S.mesh_field(lambda P: pc.field(P, GAME_DETAIL), lo, hi, h, verbose=False)
        V, F = S.clean(V, F)
        ob = SC.add_mesh(name + "_game", dict(V=V, T=F), coll=coll.name)
        decimate_to(ob, tgt)
        out.append((ob, bone, RIG.group_of(name), name))
        log(f"  {name}: {len(F):,} -> {len(ob.data.polygons):,} triangles")
    C.SMOOTH_CORDS = False
    return out


def head_game_pieces(coll):
    out = []
    C.SMOOTH_CORDS = True
    specs = [("Skull", lambda P: H.skull_field(P, GAME_DETAIL), H.SKULL_BOX, "Head", "Head", False),
             ("Mandible", lambda P: H.mandible_field(P, GAME_DETAIL), H.MANDIBLE_BOX, "Jaw", "Jaw", True),
             ("CheekTendons", H.cheek_field, H.CHEEK_BOX, "Jaw", "Jaw", False)]
    for name, fn, box, bone, group, opened in specs:
        h, tgt = budget(name)
        V, F = S.mesh_field(fn, *box, h, verbose=False)
        V, F = S.clean(V, F)
        if opened:
            V = H.to_open(V)
        Vh = V.copy()
        ob = SC.add_mesh(name + "_game", dict(V=B.head_to_world(V), T=F), coll=coll.name)
        decimate_to(ob, tgt)
        out.append((ob, bone, group, name))
        log(f"  {name}: {len(F):,} -> {len(ob.data.polygons):,} triangles")
    C.SMOOTH_CORDS = False
    for which, bone, group in (("upper", "Head", "Head"), ("lower", "Jaw", "Jaw")):
        V, F, a = H.teeth(which, rings=7, segs=6)
        if which == "lower":
            V = H.to_open(V)
        nm = "TeethUpper" if which == "upper" else "TeethLower"
        ob = SC.add_mesh(nm + "_game", dict(V=B.head_to_world(V), T=F), coll=coll.name)
        out.append((ob, bone, group, nm))
        log(f"  {nm}: {len(F):,} triangles")
    for i, c in enumerate(H.pupil_centres()):
        V, F = H.sphere_mesh(c, H.PUPIL_R, nu=8, nv=6)
        nm = "LeftPupil" if i == 0 else "RightPupil"
        ob = SC.add_mesh(nm + "_game", dict(V=B.head_to_world(V), T=F), coll=coll.name)
        out.append((ob, "LeftEye" if i == 0 else "RightEye", "Eyes", "Pupils"))
    return out


def join_group(name, pieces, coll):
    """Join one MeshPart's pieces; vertex attribute 'piece' = index into the list stored on the object."""
    bm = bmesh.new()
    order = []
    for i, (ob, bone, group, src) in enumerate(pieces):
        tmp = ob.data.copy()
        tmp.materials.clear()
        a = tmp.attributes.new("piece", "INT", "POINT")
        a.data.foreach_set("value", np.full(len(tmp.vertices), i, np.int32))
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        order.append(dict(name=ob.name.replace("_game", ""), bone=bone, hd=src))
    me = bpy.data.meshes.new(name)
    bm.to_mesh(me)
    bm.free()
    ob = bpy.data.objects.new(name, me)
    coll.objects.link(ob)
    ob["pieces"] = json.dumps(order)
    return ob


def unwrap(ob, margin=0.003):
    me = ob.data
    if not me.uv_layers:
        me.uv_layers.new(name="UVMap")
    activate(ob)
    bpy.ops.object.mode_set(mode="EDIT")
    bpy.ops.mesh.select_all(action="SELECT")
    bpy.ops.uv.smart_project(angle_limit=math.radians(66), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
    bpy.ops.uv.select_all(action="SELECT")
    bpy.ops.uv.average_islands_scale()
    bpy.ops.uv.pack_islands(margin=margin, rotate=True)
    bpy.ops.object.mode_set(mode="OBJECT")


def triangulate(ob):
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    bmesh.ops.triangulate(bm, faces=bm.faces[:], quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()


def clean_degenerate(ob):
    """Dissolve zero-area triangles left by the decimation (FBX readers drop them); every other face
    keeps its vertices and UVs, so baked maps stay valid."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n0 = len(bm.faces)
    bmesh.ops.dissolve_degenerate(bm, dist=1e-6, edges=bm.edges[:])
    bmesh.ops.triangulate(bm, faces=[f for f in bm.faces if len(f.verts) > 3])
    # zero-volume flaps: two triangles on the same three vertices, back to back, touching the rest of
    # the surface only at their corners (readers merge them); both go, the surface stays closed
    seen = {}
    for f in bm.faces:
        seen.setdefault(tuple(sorted(v.index for v in f.verts)), []).append(f)
    flaps = [f for fs in seen.values() if len(fs) > 1 for f in fs]
    if flaps:
        bmesh.ops.delete(bm, geom=flaps, context="FACES_ONLY")
    loose = [v for v in bm.verts if not v.link_faces]
    if loose:
        bmesh.ops.delete(bm, geom=loose, context="VERTS")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return n0 - len(ob.data.polygons)


def open_edges(me):
    """Directed edges without a reverse twin (holes) and directed edges used twice (bad winding)."""
    lt = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lt)
    T = lt.reshape(-1, 3)
    E = np.concatenate([T[:, [0, 1]], T[:, [1, 2]], T[:, [2, 0]]])
    key = E[:, 0].astype(np.int64) * (len(me.vertices) + 1) + E[:, 1]
    rkey = E[:, 1].astype(np.int64) * (len(me.vertices) + 1) + E[:, 0]
    u, c = np.unique(key, return_counts=True)
    open_ = int((~np.isin(rkey, key)).sum())
    return open_, int((c > 1).sum())


def uv_stats(me):
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2)
    a = 0.5 * np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
    flat = uv.reshape(-1, 2)
    return dict(coverage=round(float(a.sum()), 3), outside_0_1=int(((flat < 0) | (flat > 1)).any(1).sum()))


# ------------------------------------------------------------------------------- 2. textures

def bake_group(key, low, hd_by_name, coll):
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    order = json.loads(low["pieces"])
    tgt = low.copy()
    tgt.data = low.data.copy()
    tgt.name = f"bake_{key}"
    coll.objects.link(tgt)
    me = tgt.data
    pc = np.zeros(len(me.vertices), np.int32)
    me.attributes["piece"].data.foreach_get("value", pc)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    co[:, 0] += pc * EXPLODE
    me.vertices.foreach_set("co", co.reshape(-1))
    me.update()
    highs = []
    for i, p in enumerate(order):
        src = hd_by_name[p["hd"]]
        h = src.copy()
        h.name = f"bakehd_{p['name']}"
        h.location = (i * EXPLODE, 0, 0)
        h.hide_render = False
        coll.objects.link(h)
        highs.append(h)
    mat = bpy.data.materials.new(f"bake_{key}")
    mat.use_nodes = True
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    nt.nodes.active = tex
    me.materials.clear()
    me.materials.append(mat)
    out = {}
    for ps in ("albedo", "roughness", "normal", "ao"):
        t = time.time()
        img = bpy.data.images.new(f"{key}_{ps}", RES, RES, alpha=False, is_data=(ps != "albedo"))
        tex.image = img
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for h in highs:
            h.select_set(True)
        tgt.select_set(True)
        bpy.context.view_layer.objects.active = tgt
        kw = dict(use_selected_to_active=True, cage_extrusion=0.022, max_ray_distance=0.06, margin=max(4, RES // 128),
                  margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
        if ps == "albedo":
            sc.cycles.samples = 8
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, **kw)
        elif ps == "roughness":
            sc.cycles.samples = 2
            bpy.ops.object.bake(type="ROUGHNESS", **kw)
        elif ps == "normal":
            sc.cycles.samples = 8
            bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y", normal_b="POS_Z", **kw)
        elif ps == "ao":
            sc.cycles.samples = 16
            if sc.world is None:
                sc.world = bpy.data.worlds.new("BakeWorld")
            sc.world.light_settings.distance = 0.10
            bpy.ops.object.bake(type="AO", **kw)
        path = os.path.join(RAW, f"GreenStalkerV2_{key}_{ps}_{RES}.png")
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        out[ps] = path
        log(f"   {key} {ps}: {time.time() - t:.1f} s")
    small = [i for i, p in enumerate(order) if p["name"] in SMALL_CAGE]
    if small:
        bake_small(key, tgt, highs, small, order, tex, out)
    for h in highs:
        bpy.data.objects.remove(h)
    bpy.data.objects.remove(tgt)
    return out


def uv_mask(me, faces_keep, size, grow=3):
    """Raster mask (size x size) of the UV islands of the given faces, grown by `grow` pixels."""
    from PIL import ImageDraw, ImageFilter
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    T = uv.reshape(-1, 3, 2) * size
    T[..., 1] = size - T[..., 1]
    m = Image.new("L", (size, size), 0)
    d = ImageDraw.Draw(m)
    for f in faces_keep:
        d.polygon([tuple(p) for p in T[f]], fill=255)
    return m.filter(ImageFilter.MaxFilter(2 * grow + 1))


def bake_small(key, tgt, highs, small, order, tex, out):
    """Re-bake the small pieces (teeth) alone with a tight cage, and paste them into the group's maps."""
    sc = bpy.context.scene
    sub = tgt.copy()
    sub.data = tgt.data.copy()
    sub.name = f"bake_{key}_small"
    tgt.users_collection[0].objects.link(sub)
    me = sub.data
    pc = np.zeros(len(me.vertices), np.int32)
    me.attributes["piece"].data.foreach_get("value", pc)
    lt = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lt)
    fp = pc[lt.reshape(-1, 3)[:, 0]]
    keep = np.nonzero(np.isin(fp, small))[0]
    mask = uv_mask(me, keep, RES)
    bm = bmesh.new()
    bm.from_mesh(me)
    lay = bm.verts.layers.int.get("piece")
    bmesh.ops.delete(bm, geom=[f for f in bm.faces if f.verts[0][lay] not in small], context="FACES")
    bm.to_mesh(me)
    bm.free()
    cage, ray = min(SMALL_CAGE[order[i]["name"]] for i in small)
    for ps in ("albedo", "roughness", "normal", "ao"):
        t = time.time()
        img = bpy.data.images.new(f"{key}_{ps}_small", RES, RES, alpha=False, is_data=(ps != "albedo"))
        tex.image = img
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for i in small:
            highs[i].select_set(True)
        sub.select_set(True)
        bpy.context.view_layer.objects.active = sub
        kw = dict(use_selected_to_active=True, cage_extrusion=cage, max_ray_distance=ray, margin=8,
                  margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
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
            bpy.ops.object.bake(type="AO", **kw)
        tmp = os.path.join(RAW, f"GreenStalkerV2_{key}_{ps}_small_{RES}.png")
        img.filepath_raw = tmp
        img.file_format = "PNG"
        img.save()
        base = Image.open(out[ps])
        small_im = Image.open(tmp).convert(base.mode)
        Image.composite(small_im, base, mask).save(out[ps])
        log(f"   {key} {ps} (small pieces, tight cage): {time.time() - t:.1f} s")
    bpy.data.objects.remove(sub)


def compose(key):
    def load(ps, mode):
        return Image.open(os.path.join(RAW, f"GreenStalkerV2_{key}_{ps}_{RES}.png")).convert(mode)
    alb = np.asarray(load("albedo", "RGB"), np.float32) / 255.0
    ao = np.asarray(load("ao", "L"), np.float32) / 255.0
    col = alb * (1.0 - AO_MIX + AO_MIX * ao)[..., None]
    sets = {"Color": Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB"),
            "Normal": load("normal", "RGB"), "Roughness": load("roughness", "L"),
            "Metalness": Image.new("L", (RES, RES), 0)}
    Image.fromarray((alb * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(SRC, f"GreenStalkerV2_{key}_Albedo_{RES}.png"))
    Image.fromarray((ao * 255 + 0.5).astype(np.uint8), "L").save(os.path.join(SRC, f"GreenStalkerV2_{key}_AO_{RES}.png"))
    files = {}
    for name, im in sets.items():
        if name != "Metalness":
            im.save(os.path.join(SRC, f"GreenStalkerV2_{key}_{name}_{RES}.png"))
        small = im.resize((GAME_RES, GAME_RES), Image.LANCZOS)
        if name == "Normal":
            a = np.asarray(small, np.float32) / 127.5 - 1.0
            a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6)
            small = Image.fromarray(((a + 1.0) * 127.5 + 0.5).clip(0, 255).astype(np.uint8), "RGB")
        p = os.path.join(TEX, f"GreenStalkerV2_{key}_{name}.png")
        small.save(p, optimize=True)
        files[name] = p
    return files


def game_material(key, files):
    mat = bpy.data.materials.new(f"GreenStalkerV2_{key}")
    mat.use_nodes = True
    nt = mat.node_tree
    nt.nodes.clear()
    out = nt.nodes.new("ShaderNodeOutputMaterial")
    b = nt.nodes.new("ShaderNodeBsdfPrincipled")
    nt.links.new(b.outputs[0], out.inputs[0])

    def tex(name, data):
        n = nt.nodes.new("ShaderNodeTexImage")
        n.image = bpy.data.images.load(files[name], check_existing=True)
        n.image.name = os.path.basename(files[name])
        n.image.colorspace_settings.name = "Non-Color" if data else "sRGB"
        n.label = name
        return n
    nt.links.new(tex("Color", False).outputs["Color"], b.inputs["Base Color"])
    nt.links.new(tex("Metalness", True).outputs["Color"], b.inputs["Metallic"])
    nt.links.new(tex("Roughness", True).outputs["Color"], b.inputs["Roughness"])
    nm = nt.nodes.new("ShaderNodeNormalMap")
    nt.links.new(tex("Normal", True).outputs["Color"], nm.inputs["Color"])
    nt.links.new(nm.outputs["Normal"], b.inputs["Normal"])
    b.inputs["Specular IOR Level"].default_value = 0.35
    return mat


def eyes_material():
    mat = bpy.data.materials.new("GreenStalkerV2_Eyes")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    red = (1.0, 0.010, 0.004, 1.0)
    b.inputs["Base Color"].default_value = red
    b.inputs["Emission Color"].default_value = red
    b.inputs["Emission Strength"].default_value = 6.0
    mat.diffuse_color = red
    return mat


# ------------------------------------------------------------------------------- 4. skin

def torso_weights(z):
    wp = 1.0 - S.sstep(1.17, 1.36, z)
    wc = S.sstep(1.42, 1.64, z)
    ws = np.clip(1.0 - wp - wc, 0.0, 1.0)
    return {"Pelvis": wp, "Spine": ws, "Chest": wc}


def cheek_weights(Vworld):
    """Head at the top of the cheek tendons, Jaw at the bottom (from the head-frame height)."""
    R = S.rot_x(math.radians(B.HEAD_PITCH))
    Vh = (Vworld - B.HEAD_T) @ R
    anchors = H.cheek_anchors()
    zt = np.mean([a[2][2] for a in anchors])
    zb = np.mean([a[3][2] for a in anchors])
    wj = np.clip((zt - Vh[:, 2]) / (zt - zb), 0, 1)              # linear along the tendons: the stretch is shared evenly
    return {"Head": 1.0 - wj, "Jaw": wj}


def skin(ob, ao):
    me = ob.data
    pc = np.zeros(len(me.vertices), np.int32)
    me.attributes["piece"].data.foreach_get("value", pc)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    order = json.loads(ob["pieces"])
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    groups = {}

    def add(bone, idx, w):
        if bone not in groups:
            groups[bone] = ob.vertex_groups.new(name=bone)
        for i, wi in zip(idx, w):
            if wi > 1e-4:
                groups[bone].add([int(i)], float(wi), "REPLACE")
    for i, p in enumerate(order):
        idx = np.nonzero(pc == i)[0]
        if p["name"] == "Torso":
            for bone, w in torso_weights(co[idx, 2]).items():
                add(bone, idx, w)
        elif p["name"] == "CheekTendons":
            for bone, w in cheek_weights(co[idx]).items():
                add(bone, idx, w)
        else:
            if p["bone"] not in groups:
                groups[p["bone"]] = ob.vertex_groups.new(name=p["bone"])
            groups[p["bone"]].add(idx.tolist(), 1.0, "REPLACE")
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = ao
    ob.parent = ao
    ob.matrix_parent_inverse = Matrix.Identity(4)
    return sorted(groups)


# ------------------------------------------------------------------------------- main

def main(out=OUT):
    t0 = time.time()
    for d in (TEX, SRC, RAW):
        os.makedirs(d, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HD)
    sc = bpy.context.scene
    hd = {o.name[:-3]: o for o in bpy.data.collections["GreenStalkerV2_HighDetail"].objects if o.name.endswith("_HD")}
    for o in hd.values():
        o.hide_render = True                  # only the moved-apart copies take part in each bake
    work = bpy.data.collections.new("GameWork")
    sc.collection.children.link(work)
    log("game meshes")
    pieces = body_game_pieces(work) + head_game_pieces(work)
    low = {}
    for key in GROUPS:
        pp = [p for p in pieces if p[2] == key]
        ob = join_group(RIG.MESHES[key], pp, work)
        for p in pp:
            bpy.data.objects.remove(p[0])
        unwrap(ob, margin=0.003 if key != "Eyes" else 0.02)
        triangulate(ob)
        nd = clean_degenerate(ob)
        oe, de = open_edges(ob.data)
        if nd:
            log(f"  {ob.name}: {nd} degenerate triangles removed")
        log(f"  {ob.name}: {len(ob.data.polygons):,} triangles, open edges {oe}, doubled edges {de}")
        low[key] = ob
    log("MeshParts: " + ", ".join(f"{k} {len(o.data.polygons):,}" for k, o in low.items()) + f" ({time.time() - t0:.0f} s)")
    files = {}
    only = os.environ.get("BAKE_ONLY")
    for key in TEXTURED:
        if not os.environ.get("SKIP_BAKE") and (not only or key in only.split(",")):
            bake_group(key, low[key], hd, work)
        files[key] = compose(key)
    log(f"textures ({time.time() - t0:.0f} s)")
    keep = [ob.name for ob in low.values()]
    for o in list(bpy.data.objects):
        if o.name not in keep:
            bpy.data.objects.remove(o)
    for c in list(bpy.data.collections):
        if c.name != "GameWork":
            bpy.data.collections.remove(c)
    for m in list(bpy.data.materials):
        bpy.data.materials.remove(m)
    for mb in list(bpy.data.meshes):
        if mb.users == 0:
            bpy.data.meshes.remove(mb)
    for im in list(bpy.data.images):
        bpy.data.images.remove(im)
    for w in list(bpy.data.worlds):
        bpy.data.worlds.remove(w)
    model = bpy.data.collections.new("GreenStalkerV2")
    sc.collection.children.link(model)
    for ob in low.values():
        work.objects.unlink(ob)
        model.objects.link(ob)
    bpy.data.collections.remove(work)
    for key in TEXTURED:
        low[key].data.materials.append(game_material(key, files[key]))
        low[key].data.polygons.foreach_set("use_smooth", np.ones(len(low[key].data.polygons), bool))
    low["Eyes"].data.materials.append(eyes_material())
    low["Eyes"].data.polygons.foreach_set("use_smooth", np.ones(len(low["Eyes"].data.polygons), bool))
    # ---- skeleton and skin
    ao = RIG.build_armature()
    model.objects.link(ao)
    if ao.name in sc.collection.objects:
        sc.collection.objects.unlink(ao)
    report = dict(meshparts={})
    for key, ob in low.items():
        bones = skin(ob, ao)
        me = ob.data
        report["meshparts"][ob.name] = dict(triangles=len(me.polygons), vertices=len(me.vertices),
                                            pieces=[p["name"] for p in json.loads(ob["pieces"])], bones=bones, uv=uv_stats(me))
    report["triangles_total"] = int(sum(v["triangles"] for v in report["meshparts"].values()))
    # ---- metres -> studs in the data; transforms at identity
    Sm = Matrix.Scale(1.0 / STUD, 4)
    for ob in low.values():
        ob.data.transform(Sm)
        ob.data.update()
    ao.data.transform(Sm)
    sc.unit_settings.system = "NONE"
    sc.unit_settings.scale_length = 1.0
    sc.render.fps = 30
    ao["stud_m"] = STUD
    ao["note"] = "Green Stalker v2 game rig. Units: studs (1 stud = 0.28 m). Rest pose: standing, hunched, arms hanging, mouth open 22 degrees."
    zs = np.concatenate([np.array([v.co.z for v in ob.data.vertices]) for ob in low.values()])
    report["height_studs"] = round(float(zs.max() - zs.min()), 3)
    report["height_m"] = round(float(zs.max() - zs.min()) * STUD, 3)
    report["bones"] = [dict(name=b.name, parent=b.parent.name if b.parent else None, head_studs=[round(v, 4) for v in b.head_local],
                            tail_studs=[round(v, 4) for v in b.tail_local], length_studs=round(b.length, 4),
                            x_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[0]],
                            y_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[1]],
                            z_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[2]]) for b in ao.data.bones]
    report["textures"] = {k: {n: os.path.relpath(p, ROOT) for n, p in v.items()} for k, v in files.items()}
    report["bake"] = dict(master_px=RES, game_px=GAME_RES, ao_mix=AO_MIX, game_detail=GAME_DETAIL)
    json.dump(report, open(os.path.join(ROOT, "analysis", "game_model.json"), "w"), indent=1)
    for im in bpy.data.images:
        if im.filepath:
            im.filepath = bpy.path.relpath(bpy.path.abspath(im.filepath))
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
    log(f"saved {out}: {report['triangles_total']:,} triangles, height {report['height_studs']} studs "
        f"({report['height_m']} m), {len(ao.data.bones)} bones ({time.time() - t0:.0f} s)")


def fix(path=OUT):
    """Apply the degenerate-triangle clean-up and the skin weights to a saved game file (no rebake)."""
    bpy.ops.wm.open_mainfile(filepath=path)
    ao = bpy.data.objects[ARMATURE]
    for key, name in RIG.MESHES.items():
        ob = bpy.data.objects[name]
        nd = clean_degenerate(ob)
        # skin() works in metres
        ob.data.transform(Matrix.Scale(STUD, 4))
        for m in list(ob.modifiers):
            ob.modifiers.remove(m)
        skin(ob, ao)
        ob.data.transform(Matrix.Scale(1.0 / STUD, 4))
        ob.data.update()
        oe, de = open_edges(ob.data)
        log(f"  {name}: {nd} degenerate triangles removed; {len(ob.data.polygons):,} triangles, open edges {oe}, doubled {de}")
    rep = os.path.join(ROOT, "analysis", "game_model.json")
    R = json.load(open(rep))
    for key, name in RIG.MESHES.items():
        me = bpy.data.objects[name].data
        R["meshparts"][name]["triangles"] = len(me.polygons)
        R["meshparts"][name]["vertices"] = len(me.vertices)
        R["meshparts"][name]["uv"] = uv_stats(me)
    R["triangles_total"] = int(sum(v["triangles"] for v in R["meshparts"].values()))
    json.dump(R, open(rep, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
    log(f"fixed {path}: {R['triangles_total']:,} triangles")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args and args[0] == "fix":
        fix()
    else:
        main(*args[:1])
