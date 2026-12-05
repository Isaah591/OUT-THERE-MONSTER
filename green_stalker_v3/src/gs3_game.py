"""Green Stalker V3 - the game-ready Roblox model: meshes, UV maps, baked textures, skeleton and skin.
Built from the same fields as the high-detail model, but kept entirely separate from it.

    bvenv/bin/python green_stalker_v3/src/gs3_game.py
        env: BAKE_RES (2048); SKIP_BAKE=1, or BAKE_ONLY=Head,Torso,... (re-bake those MeshParts only)
    bvenv/bin/python green_stalker_v3/src/gs3_game.py reskin    (recompute the skin of the saved model)

  1. meshes   every piece's own field again with the fine surface detail turned down (the fibrous
              ropes become a smooth bed), meshed at 3-7 mm and decimated to its share of the budget;
              the teeth and pupils as simple tubes and spheres.  Joined into eight Roblox MeshParts:
              GreenStalkerV3_Head (skull, upper teeth), _Jaw (mandible, lower teeth, cheek fibres),
              _Eyes (pupils), _Torso (torso and neck), _LeftArm / _RightArm (shoulder to hand, one
              continuous piece), _LeftLeg / _RightLeg (hip to foot).  One UV map each.
  2. textures colour, tangent-space normal (OpenGL), roughness and ambient occlusion baked from the
              high-detail model at 2048 px per MeshPart (textures/source/), reduced to 1024 px for
              Roblox (textures/); metalness is zero (a black map).  Each piece is baked against its
              own high-detail piece, moved apart from the rest, so neighbours never bleed together;
              everything else is hidden from render meanwhile (a game mesh lying on the high-detail
              surface would shade it as an occluder).
  3. skeleton 23 bones (gs3_rig.bones()).
  4. skin     smooth weights (gs3_rig.weights_for): the limbs blend along their length across the
              elbow, wrist, knee and ankle; the torso blends pelvis - spine - chest and, up the neck,
              chest - neck - head, and the throat under the mandible follows the jaw part of the way;
              the cheek fibres blend head (top) to jaw (bottom).  At most four
              influences per vertex.  The skull, teeth, mandible and pupils are rigid.
  5. units    studs (1 stud = 0.28 m) in the data, every object transform at identity.

Writes model/green_stalker_v3_game.blend and analysis/game_model.json.
"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import bmesh
from mathutils import Matrix
from PIL import Image

import gs3_sdf as S
import gs3_crust as C
import gs3_body as B
import gs3_head as H
import gs3_rig as RIG
import gs3_scene as SC

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HD = os.path.join(ROOT, "model", "green_stalker_v3_highdetail.blend")
HD_COLL = "GreenStalkerV3_HighDetail"
OUT = os.path.join(ROOT, "model", "green_stalker_v3_game.blend")
TEX = os.path.join(ROOT, "textures")
SRC = os.path.join(TEX, "source")
RAW = os.path.join(ROOT, "model", "work", "bake")
RES = int(os.environ.get("BAKE_RES", "2048"))
GAME_RES = 1024
AO_MIX = 0.15
PREFIX = "GreenStalkerV3"
# small pieces baked again with a tight cage (the body's 2.2 cm cage would land rays on their neighbours)
SMALL_CAGE = {"TeethUpper": (0.003, 0.012), "TeethLower": (0.003, 0.012)}
STUD = RIG.STUD
ARMATURE = RIG.ARMATURE
EXPLODE = 3.0
GROUPS = ["Head", "Jaw", "Eyes", "Torso", "LeftArm", "RightArm", "LeftLeg", "RightLeg"]
TEXTURED = [g for g in GROUPS if g != "Eyes"]

# piece -> (voxel size m, triangle budget); every MeshPart stays under 10,000 triangles
BUDGET = {"Torso": (0.0070, 9600),
          "LeftArm": (0.0060, 7400), "RightArm": (0.0060, 7400),
          "LeftLeg": (0.0065, 7000), "RightLeg": (0.0065, 7000),
          "Skull": (0.0040, 7200), "Mandible": (0.0038, 3000), "CheekFibres": (0.0030, 2600)}
GAME_DETAIL = 0.35
GROUP_OF = {"Torso": "Torso", "LeftArm": "LeftArm", "RightArm": "RightArm", "LeftLeg": "LeftLeg", "RightLeg": "RightLeg",
            "Skull": "Head", "TeethUpper": "Head", "Mandible": "Jaw", "TeethLower": "Jaw", "CheekFibres": "Jaw",
            "LeftPupil": "Eyes", "RightPupil": "Eyes"}
BONE_OF = {"Torso": "Chest", "LeftArm": "LeftUpperArm", "RightArm": "RightUpperArm", "LeftLeg": "LeftUpperLeg",
           "RightLeg": "RightUpperLeg", "Skull": "Head", "TeethUpper": "Head", "Mandible": "Jaw", "TeethLower": "Jaw",
           "CheekFibres": "Jaw", "LeftPupil": "LeftEye", "RightPupil": "RightEye"}
HD_OF = {"LeftPupil": "Pupils", "RightPupil": "Pupils"}


def log(*a):
    print("[gs3_game]", *a, flush=True)


def activate(ob):
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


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
    """Low-poly body pieces: (object, bone, group, source piece name)."""
    out = []
    C.SMOOTH_CORDS = True
    for name, bone, pc in B.pieces():
        h, tgt = BUDGET[name]
        lo, hi = pc.bbox()
        V, F = S.mesh_field(lambda P: pc.field(P, GAME_DETAIL), lo, hi, h, verbose=False)
        V, F = S.clean(V, F)
        ob = SC.add_mesh(name + "_game", dict(V=V, T=F), coll=coll.name)
        decimate_to(ob, tgt)
        out.append((ob, BONE_OF[name], GROUP_OF[name], name))
        log(f"  {name}: {len(F):,} -> {len(ob.data.polygons):,} triangles")
    C.SMOOTH_CORDS = False
    return out


def head_game_pieces(coll):
    out = []
    C.SMOOTH_CORDS = True
    specs = [("Skull", lambda P: H.skull_field(P, GAME_DETAIL), H.SKULL_BOX, False),
             ("Mandible", lambda P: H.mandible_field(P, GAME_DETAIL), H.MANDIBLE_BOX, True),
             ("CheekFibres", H.cheek_field, H.CHEEK_BOX, False)]
    for name, fn, box, opened in specs:
        h, tgt = BUDGET[name]
        V, F = S.mesh_field(fn, *box, h, verbose=False)
        V, F = S.clean(V, F)
        if opened:
            V = H.to_open(V)
        ob = SC.add_mesh(name + "_game", dict(V=B.head_to_world(V), T=F), coll=coll.name)
        decimate_to(ob, tgt)
        out.append((ob, BONE_OF[name], GROUP_OF[name], name))
        log(f"  {name}: {len(F):,} -> {len(ob.data.polygons):,} triangles")
    C.SMOOTH_CORDS = False
    for which, nm in (("upper", "TeethUpper"), ("lower", "TeethLower")):
        V, F, a = H.teeth(which, rings=7, segs=6)
        if which == "lower":
            V = H.to_open(V)
        ob = SC.add_mesh(nm + "_game", dict(V=B.head_to_world(V), T=F), coll=coll.name)
        out.append((ob, BONE_OF[nm], GROUP_OF[nm], nm))
        log(f"  {nm}: {len(F):,} triangles")
    for i, c in enumerate(H.pupil_centres()):
        V, F = H.sphere_mesh(c, H.PUPIL_R, nu=8, nv=6)
        nm = "LeftPupil" if i == 0 else "RightPupil"
        ob = SC.add_mesh(nm + "_game", dict(V=B.head_to_world(V), T=F), coll=coll.name)
        out.append((ob, BONE_OF[nm], GROUP_OF[nm], nm))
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
        order.append(dict(name=src, bone=bone, hd=HD_OF.get(src, src)))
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
    # zero-volume flaps: two triangles on the same three vertices, back to back (readers merge them)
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


def fill_holes(ob):
    """Close the slits the flap removal can open (they sit on flat caps, so a planar fill is exact);
    returns the number of triangles added. The caller re-unwraps, since the new faces have no UV space."""
    bm = bmesh.new()
    bm.from_mesh(ob.data)
    n0 = len(bm.faces)
    res = bmesh.ops.holes_fill(bm, edges=[e for e in bm.edges if e.is_boundary], sides=0)
    new = [f for f in res["faces"] if f.is_valid]
    # wind each fill face against its neighbours before splitting it, so its triangles agree with each other too
    for f in new:
        same = opp = 0
        for lp in f.loops:
            for l in lp.edge.link_loops:
                if l.face is not f:
                    same += l.vert is lp.vert
                    opp += l.vert is not lp.vert
        if same > opp:
            f.normal_flip()
    bmesh.ops.triangulate(bm, faces=new, quad_method="BEAUTY", ngon_method="BEAUTY")
    bm.to_mesh(ob.data)
    bm.free()
    ob.data.update()
    return len(ob.data.polygons) - n0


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

class only_render:
    """Hide every other object from render while baking. A game mesh lying on the high-detail
    surface (the MeshPart being baked, or its copy) is an occluder for the material's AO node and
    for the AO pass, and turns the maps nearly black; the bake target itself is not."""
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


def _bake_pass(sc, ps, kw):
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
        if sc.world is None:
            sc.world = bpy.data.worlds.new("BakeWorld")
        sc.world.light_settings.distance = 0.10
        bpy.ops.object.bake(type="AO", **kw)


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
    with only_render([tgt] + highs):
        _bake_main(key, sc, tgt, highs, tex, out)
    small = [i for i, p in enumerate(order) if p["name"] in SMALL_CAGE]
    if small:
        bake_small(key, tgt, highs, small, order, tex, out)
    for h in highs:
        bpy.data.objects.remove(h)
    bpy.data.objects.remove(tgt)
    return out


def _bake_main(key, sc, tgt, highs, tex, out):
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
        _bake_pass(sc, ps, kw)
        path = os.path.join(RAW, f"{PREFIX}_{key}_{ps}_{RES}.png")
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        out[ps] = path
        log(f"   {key} {ps}: {time.time() - t:.1f} s")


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
    with only_render([sub] + [highs[i] for i in small]):
        _bake_small_passes(key, sc, sub, highs, small, tex, out, mask, cage, ray)
    bpy.data.objects.remove(sub)


def _bake_small_passes(key, sc, sub, highs, small, tex, out, mask, cage, ray):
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
        _bake_pass(sc, ps, kw)
        tmp = os.path.join(RAW, f"{PREFIX}_{key}_{ps}_small_{RES}.png")
        img.filepath_raw = tmp
        img.file_format = "PNG"
        img.save()
        base = Image.open(out[ps])
        small_im = Image.open(tmp).convert(base.mode)
        Image.composite(small_im, base, mask).save(out[ps])
        log(f"   {key} {ps} (small pieces, tight cage): {time.time() - t:.1f} s")


def compose(key):
    def load(ps, mode):
        return Image.open(os.path.join(RAW, f"{PREFIX}_{key}_{ps}_{RES}.png")).convert(mode)
    alb = np.asarray(load("albedo", "RGB"), np.float32) / 255.0
    ao = np.asarray(load("ao", "L"), np.float32) / 255.0
    col = alb * (1.0 - AO_MIX + AO_MIX * ao)[..., None]
    sets = {"Color": Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB"),
            "Normal": load("normal", "RGB"), "Roughness": load("roughness", "L"),
            "Metalness": Image.new("L", (RES, RES), 0)}
    Image.fromarray((alb * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(SRC, f"{PREFIX}_{key}_Albedo_{RES}.png"))
    Image.fromarray((ao * 255 + 0.5).astype(np.uint8), "L").save(os.path.join(SRC, f"{PREFIX}_{key}_AO_{RES}.png"))
    files = {}
    for name, im in sets.items():
        if name != "Metalness":
            im.save(os.path.join(SRC, f"{PREFIX}_{key}_{name}_{RES}.png"))
        small = im.resize((GAME_RES, GAME_RES), Image.LANCZOS)
        if name == "Normal":
            a = np.asarray(small, np.float32) / 127.5 - 1.0
            a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6)
            small = Image.fromarray(((a + 1.0) * 127.5 + 0.5).clip(0, 255).astype(np.uint8), "RGB")
        p = os.path.join(TEX, f"{PREFIX}_{key}_{name}.png")
        small.save(p, optimize=True)
        files[name] = p
    return files


def game_material(key, files):
    mat = bpy.data.materials.new(f"{PREFIX}_{key}")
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
    mat = bpy.data.materials.new(f"{PREFIX}_Eyes")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    red = (1.0, 0.010, 0.004, 1.0)
    b.inputs["Base Color"].default_value = red
    b.inputs["Emission Color"].default_value = red
    b.inputs["Emission Strength"].default_value = 6.0
    mat.diffuse_color = red
    return mat


# ------------------------------------------------------------------------------- 4. skin

def skin(ob, ao, to_m=1.0):
    """Vertex groups from gs3_rig.weights_for (metres, bind pose) and the armature modifier; to_m
    converts the mesh's units to metres (STUD once the model is in studs)."""
    me = ob.data
    pc = np.zeros(len(me.vertices), np.int32)
    me.attributes["piece"].data.foreach_get("value", pc)
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3) * to_m
    for md in [m for m in ob.modifiers if m.type == "ARMATURE"]:
        ob.modifiers.remove(md)
    order = json.loads(ob["pieces"])
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    groups = {}
    for i, p in enumerate(order):
        idx = np.nonzero(pc == i)[0]
        if not len(idx):
            continue
        W = RIG.weights_for(p["name"], co[idx])
        names = list(W)
        M = np.stack([W[bn] for bn in names], 1)
        M[M <= 1e-3] = 0.0
        M = np.round(M / M.sum(1, keepdims=True), 3)
        M[np.arange(len(M)), M.argmax(1)] += 1.0 - M.sum(1)    # the rounding residual onto the largest: sums exactly 1
        M = np.round(M, 3)
        for bone, w in zip(names, M.T):
            keep = w > 0.0
            if not keep.any():
                continue
            if bone not in groups:
                groups[bone] = ob.vertex_groups.new(name=bone)
            vg = groups[bone]
            for wv in np.unique(np.round(w[keep], 3)):
                sel = idx[keep][np.round(w[keep], 3) == wv]
                vg.add(sel.tolist(), float(wv), "REPLACE")
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = ao
    ob.parent = ao
    ob.matrix_parent_inverse = Matrix.Identity(4)
    return sorted(groups)


def ground(ob, floor=0.0):
    """The soles rest on the floor: the few vertices of the plinths' eroded bottoms that dip below it
    (up to a centimetre) are lifted onto it.  The faces there all face down, so none collapses; the
    smallest area among the triangles touched is returned with the count."""
    me = ob.data
    co = np.zeros(len(me.vertices) * 3)
    me.vertices.foreach_get("co", co)
    co = co.reshape(-1, 3)
    low = co[:, 2] < floor
    if low.any():
        co[low, 2] = floor
        me.vertices.foreach_set("co", co.reshape(-1))
        me.update()
    if not low.any():
        return 0, 0.0
    lt = np.zeros(len(me.loops), np.int32)
    me.loops.foreach_get("vertex_index", lt)
    lt = lt.reshape(-1, 3)
    T = co[lt[low[lt].any(1)]]
    area = 0.5 * np.linalg.norm(np.cross(T[:, 1] - T[:, 0], T[:, 2] - T[:, 0]), axis=1)
    return int(low.sum()), float(area.min())


def weight_stats(ob):
    """Influences per vertex and the weight sums (should be 1)."""
    me = ob.data
    n = np.zeros(len(me.vertices), np.int32)
    tot = np.zeros(len(me.vertices))
    for v in me.vertices:
        for g in v.groups:
            if g.weight > 1e-4:
                n[v.index] += 1
                tot[v.index] += g.weight
    return dict(max_influences=int(n.max()), unweighted=int((n == 0).sum()),
                weight_sum_min=round(float(tot.min()), 4), weight_sum_max=round(float(tot.max()), 4))


# ------------------------------------------------------------------------------- main

def main(out=OUT):
    t0 = time.time()
    for d in (TEX, SRC, RAW):
        os.makedirs(d, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HD)
    sc = bpy.context.scene
    hd = {o.name[:-3]: o for o in bpy.data.collections[HD_COLL].objects if o.name.endswith("_HD")}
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
        if oe:
            nf = fill_holes(ob)
            clean_degenerate(ob)
            unwrap(ob, margin=0.003)
            oe1, de = open_edges(ob.data)
            log(f"  {ob.name}: {oe} open edges closed with {nf} fill triangles ({oe1} left); UVs redone")
            oe = oe1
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
    model = bpy.data.collections.new(PREFIX)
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
        n, amin = ground(ob)
        if n:
            log(f"  {ob.name}: {n} sole vertices lifted onto the floor (smallest triangle touched {amin * 1e4:.2f} cm^2)")
        bones = skin(ob, ao)
        me = ob.data
        report["meshparts"][ob.name] = dict(triangles=len(me.polygons), vertices=len(me.vertices),
                                            pieces=[p["name"] for p in json.loads(ob["pieces"])], bones=bones, uv=uv_stats(me),
                                            weights=weight_stats(ob))
        log(f"  skin {ob.name}: {bones} {report['meshparts'][ob.name]['weights']}")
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
    ao["note"] = (f"Green Stalker V3 game rig. Units: studs (1 stud = {STUD} m). Rest pose: standing, hunched, head "
                  f"thrust forward, arms hanging, mouth open {H.JAW_OPEN:.0f} degrees.")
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


def reskin(path=OUT):
    """Redo the build's last stage on the saved game model - soles onto the floor, skin from the
    current gs3_rig weights - keeping meshes, maps and clips:
        bvenv/bin/python green_stalker_v3/src/gs3_game.py reskin"""
    bpy.ops.wm.open_mainfile(filepath=path)
    ao = bpy.data.objects[ARMATURE]
    jpath = os.path.join(ROOT, "analysis", "game_model.json")
    report = json.load(open(jpath))
    for key in GROUPS:
        ob = bpy.data.objects[RIG.MESHES[key]]
        n, amin = ground(ob)
        if n:
            log(f"  {ob.name}: {n} sole vertices lifted onto the floor (smallest triangle touched {amin * STUD * STUD * 1e4:.2f} cm^2)")
        bones = skin(ob, ao, to_m=STUD)
        r = report["meshparts"][ob.name]
        r["bones"], r["weights"] = bones, weight_stats(ob)
        log(f"  skin {ob.name}: {bones} {r['weights']}")
    zs = np.concatenate([np.array([v.co.z for v in bpy.data.objects[RIG.MESHES[k]].data.vertices]) for k in GROUPS])
    report["height_studs"] = round(float(zs.max() - zs.min()), 3)
    report["height_m"] = round(float(zs.max() - zs.min()) * STUD, 3)
    json.dump(report, open(jpath, "w"), indent=1)
    bpy.ops.wm.save_as_mainfile(filepath=path, compress=True, relative_remap=True)
    log(f"re-skinned {path}")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    if args[:1] == ["reskin"]:
        reskin(*args[1:2])
    else:
        main(*args[:1])
