"""Green Stalker - the game-ready model: meshes, UV maps, baked textures, skeleton and skin.

    bvenv/bin/python green_stalker/src/gs_game.py
        env: BAKE_RES (2048); SKIP_BAKE=1 or BAKE_ONLY=Body / Head (reuse the other mesh's raw passes)

Starts from the low-poly pieces kept in the high-detail file (collection GreenStalker_Base), so the
game model is the high-detail model's own blocks, lightly bevelled:

  1. meshes   GreenStalker_Body (torso, arms, hands, legs), GreenStalker_Head (skull, jaw, gums,
              teeth), GreenStalker_Eyes (the two pupils); one UV map each, islands packed in 0..1;
  2. textures colour, tangent-space normal (OpenGL), roughness and metalness baked from the
              high-detail model at 2048 px (textures/source/) and reduced to 1024 px for Roblox
              (textures/).  Each piece is baked alone against its own high-detail piece (the pieces
              are moved apart for the bake), so neighbours never bleed into each other and the
              knuckles hidden at rest are textured like the rest of their piece;
  3. skeleton 40 bones (gs_parts.skeleton); every vertex follows the one bone of its piece;
  4. units    studs (1 stud = 0.28 m) in the data, every object transform at identity, scene unit
              system None - Roblox's Blender settings.

Writes model/green_stalker_game.blend (textures linked relative to it) and analysis/game_model.json.
gs_anim.py then adds the clips; gs_export.py writes and checks the FBX files.
"""
import os, sys, json, math, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import numpy as np
import bpy
import bmesh
from mathutils import Matrix, Vector
from PIL import Image

import gs_parts as GP

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
HD = os.path.join(ROOT, "model", "green_stalker_highdetail.blend")
OUT = os.path.join(ROOT, "model", "green_stalker_game.blend")
TEX = os.path.join(ROOT, "textures")
SRC = os.path.join(TEX, "source")
RAW = os.path.join(ROOT, "model", "work", "bake")
RES = int(os.environ.get("BAKE_RES", "2048"))
GAME_RES = 1024
AO_MIX = 0.5
STUD = 0.28
ARMATURE = "GreenStalker"
MESHES = {"Body": "GreenStalker_Body", "Head": "GreenStalker_Head", "Eyes": "GreenStalker_Eyes"}
EXPLODE = 3.0                          # metres between pieces during the bake


def log(*a):
    print("[gs_game]", *a, flush=True)


def activate(ob):
    bpy.context.view_layer.update()
    for o in bpy.context.view_layer.objects:
        o.select_set(False)
    ob.select_set(True)
    bpy.context.view_layer.objects.active = ob


def evaluate(ob):
    dg = bpy.context.evaluated_depsgraph_get()
    me = bpy.data.meshes.new_from_object(ob.evaluated_get(dg))
    for m in list(ob.modifiers):
        ob.modifiers.remove(m)
    old = ob.data
    ob.data = me
    if old.users == 0:
        bpy.data.meshes.remove(old)


def unit(v):
    v = np.asarray(v, float)
    return v / np.linalg.norm(v)


# ------------------------------------------------------------------------------- 1. meshes

def game_piece(base, coll):
    """A base piece with a light bevel on its hard edges (catches the light like the high-detail
    model's rounded edges; the dents and chips come from the normal map)."""
    small = base.name.startswith(("Tooth", "Rib", "Gum")) or any(k in base.name for k in ("Index", "Middle", "Ring", "Thumb", "Pupil"))
    ob = base.copy()
    ob.data = base.data.copy()
    ob.name = base.name + "_game"
    coll.objects.link(ob)
    if not base.name.endswith("Pupil"):
        mod = ob.modifiers.new("bev", "BEVEL")
        mod.width = 0.0025 if small else 0.005
        mod.segments = 1
        mod.limit_method = "ANGLE"
        mod.angle_limit = math.radians(35)
        evaluate(ob)
    return ob


def join_group(name, pieces, coll):
    """Join the pieces of one mesh; vertex attribute 'piece' = index into the returned list."""
    bm = bmesh.new()
    order = []
    for i, ob in enumerate(pieces):
        tmp = ob.data.copy()
        tmp.materials.clear()
        a = tmp.attributes.new("piece", "INT", "POINT")
        a.data.foreach_set("value", np.full(len(tmp.vertices), i, np.int32))
        bm.from_mesh(tmp)
        bpy.data.meshes.remove(tmp)
        order.append(ob.name.replace("_game", ""))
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
    bpy.ops.uv.smart_project(angle_limit=math.radians(60), island_margin=0.0, area_weight=0.0, correct_aspect=True, scale_to_bounds=False)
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
    for p in ob.data.polygons:
        p.use_smooth = False
    ob.data.update()


def uv_stats(me):
    uv = np.zeros(len(me.loops) * 2)
    me.uv_layers[0].data.foreach_get("uv", uv)
    uv = uv.reshape(-1, 3, 2) if len(me.loops) % 3 == 0 else uv.reshape(-1, 2)
    if uv.ndim == 3:
        a = 0.5 * np.abs((uv[:, 1, 0] - uv[:, 0, 0]) * (uv[:, 2, 1] - uv[:, 0, 1]) - (uv[:, 2, 0] - uv[:, 0, 0]) * (uv[:, 1, 1] - uv[:, 0, 1]))
        area = float(a.sum())
    else:
        area = float("nan")
    flat = uv.reshape(-1, 2)
    return dict(coverage=round(area, 3), outside_0_1=int(((flat < 0) | (flat > 1)).any(1).sum()))


# ------------------------------------------------------------------------------- 2. textures

def metal_to_emission(mats):
    """Temporarily show each high-detail material's metallic value as emission (for the bake)."""
    saved = []
    for m in mats:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        surf = out.inputs["Surface"]
        old = surf.links[0].from_socket if surf.links else None
        em = nt.nodes.new("ShaderNodeEmission")
        bsdf = next((n for n in nt.nodes if n.type == "BSDF_PRINCIPLED"), None)
        if bsdf is not None and bsdf.inputs["Metallic"].links:
            nt.links.new(bsdf.inputs["Metallic"].links[0].from_socket, em.inputs["Color"])
        else:
            v = bsdf.inputs["Metallic"].default_value if bsdf is not None else 0.0
            em.inputs["Color"].default_value = (v, v, v, 1.0)
        nt.links.new(em.outputs[0], surf)
        saved.append((m, old, em))
    return saved


def restore(saved):
    for m, old, em in saved:
        nt = m.node_tree
        out = next(n for n in nt.nodes if n.type == "OUTPUT_MATERIAL")
        if old is not None:
            nt.links.new(old, out.inputs["Surface"])
        nt.nodes.remove(em)


def bake_group(key, low, hd_by_piece, coll):
    """Bake every pass of one mesh from its high-detail pieces, exploded apart."""
    sc = bpy.context.scene
    sc.render.engine = "CYCLES"
    sc.cycles.device = "CPU"
    sc.cycles.use_denoising = False
    order = json.loads(low["pieces"])
    # exploded copies: the low mesh's pieces moved in the data, the high-detail pieces by their location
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
    for i, name in enumerate(order):
        src = hd_by_piece[name]
        h = src.copy()
        h.name = f"bakehd_{name}"
        h.location = (i * EXPLODE, 0, 0)
        h.hide_render = False
        coll.objects.link(h)
        highs.append(h)
    mats = {s.material for h in highs for s in h.material_slots if s.material}
    mat = bpy.data.materials.new(f"bake_{key}")
    mat.use_nodes = True
    nt = mat.node_tree
    tex = nt.nodes.new("ShaderNodeTexImage")
    nt.nodes.active = tex
    me.materials.clear()
    me.materials.append(mat)
    out = {}
    for ps in ("albedo", "roughness", "normal", "ao", "metal"):
        t = time.time()
        img = bpy.data.images.new(f"{key}_{ps}", RES, RES, alpha=False, is_data=(ps != "albedo"))
        tex.image = img
        for o in bpy.context.view_layer.objects:
            o.select_set(False)
        for h in highs:
            h.select_set(True)
        tgt.select_set(True)
        bpy.context.view_layer.objects.active = tgt
        kw = dict(use_selected_to_active=True, cage_extrusion=0.015, max_ray_distance=0.045, margin=max(4, RES // 128),
                  margin_type="EXTEND", use_clear=True, target="IMAGE_TEXTURES")
        saved = None
        if ps == "albedo":
            sc.cycles.samples = 6
            bpy.ops.object.bake(type="DIFFUSE", pass_filter={"COLOR"}, **kw)
        elif ps == "roughness":
            sc.cycles.samples = 2
            bpy.ops.object.bake(type="ROUGHNESS", **kw)
        elif ps == "normal":
            sc.cycles.samples = 6
            bpy.ops.object.bake(type="NORMAL", normal_space="TANGENT", normal_r="POS_X", normal_g="POS_Y", normal_b="POS_Z", **kw)
        elif ps == "ao":
            sc.cycles.samples = 32
            if sc.world is None:
                sc.world = bpy.data.worlds.new("BakeWorld")
            sc.world.light_settings.distance = 0.08
            bpy.ops.object.bake(type="AO", **kw)
        elif ps == "metal":
            sc.cycles.samples = 1
            saved = metal_to_emission(mats)
            bpy.ops.object.bake(type="EMIT", **kw)
            restore(saved)
        path = os.path.join(RAW, f"GreenStalker_{key}_{ps}_{RES}.png")
        img.filepath_raw = path
        img.file_format = "PNG"
        img.save()
        out[ps] = path
        log(f"   {key} {ps}: {time.time() - t:.1f} s")
    for h in highs:
        bpy.data.objects.remove(h)
    bpy.data.objects.remove(tgt)
    return out


def compose(key):
    """Raw passes -> the Roblox maps (1024) and the 2048 masters."""
    def load(ps, mode):
        return Image.open(os.path.join(RAW, f"GreenStalker_{key}_{ps}_{RES}.png")).convert(mode)
    alb = np.asarray(load("albedo", "RGB"), np.float32) / 255.0
    ao = np.asarray(load("ao", "L"), np.float32) / 255.0
    col = alb * (1.0 - AO_MIX + AO_MIX * ao)[..., None]
    sets = {"Color": Image.fromarray((np.clip(col, 0, 1) * 255 + 0.5).astype(np.uint8), "RGB"),
            "Normal": load("normal", "RGB"), "Roughness": load("roughness", "L"), "Metalness": load("metal", "L")}
    Image.fromarray((alb * 255 + 0.5).astype(np.uint8), "RGB").save(os.path.join(SRC, f"GreenStalker_{key}_Albedo_{RES}.png"))
    Image.fromarray((ao * 255 + 0.5).astype(np.uint8), "L").save(os.path.join(SRC, f"GreenStalker_{key}_AO_{RES}.png"))
    files = {}
    for name, im in sets.items():
        im.save(os.path.join(SRC, f"GreenStalker_{key}_{name}_{RES}.png"))
        small = im.resize((GAME_RES, GAME_RES), Image.LANCZOS)
        if name == "Normal":
            a = np.asarray(small, np.float32) / 127.5 - 1.0
            a /= np.maximum(np.linalg.norm(a, axis=2, keepdims=True), 1e-6)
            small = Image.fromarray(((a + 1.0) * 127.5 + 0.5).clip(0, 255).astype(np.uint8), "RGB")
        p = os.path.join(TEX, f"GreenStalker_{key}_{name}.png")
        small.save(p, optimize=True)
        files[name] = p
    return files


def game_material(key, files):
    mat = bpy.data.materials.new(f"GreenStalker_{key}")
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
    b.inputs["Specular IOR Level"].default_value = 0.3
    return mat


def eyes_material():
    mat = bpy.data.materials.new("GreenStalker_Eyes")
    mat.use_nodes = True
    b = mat.node_tree.nodes["Principled BSDF"]
    red = (1.0, 0.0052, 0.0021, 1.0)
    b.inputs["Base Color"].default_value = red
    b.inputs["Emission Color"].default_value = red
    b.inputs["Emission Strength"].default_value = 6.0
    mat.diffuse_color = red
    return mat


# ------------------------------------------------------------------------------- 3. skeleton

def build_armature(B):
    arm = bpy.data.armatures.new(ARMATURE + "_Skeleton")
    ao = bpy.data.objects.new(ARMATURE, arm)
    bpy.context.scene.collection.objects.link(ao)
    activate(ao)
    bpy.ops.object.mode_set(mode="EDIT")
    X, Z = np.array([1.0, 0, 0]), np.array([0, 0, 1.0])
    for (name, parent, head, tail) in B:
        eb = arm.edit_bones.new(name)
        eb.head, eb.tail = Vector(head), Vector(tail)
        y = unit(np.array(tail) - np.array(head))
        if abs(y @ X) < 0.80:
            x = unit(X - (X @ y) * y)                 # local X = the creature's left, square to the bone
            z = np.cross(x, y)
        else:                                         # bones that run sideways keep local Z up
            z = unit(Z - (Z @ y) * y)
        eb.align_roll(Vector(z))
        if parent:
            eb.parent = arm.edit_bones[parent]
            eb.use_connect = False
    bpy.ops.object.mode_set(mode="OBJECT")
    arm.display_type = "OCTAHEDRAL"
    ao.show_in_front = True
    return ao


def skin(ob, ao, bones_of_piece):
    """Every vertex on the one bone of its piece (weight 1)."""
    me = ob.data
    pc = np.zeros(len(me.vertices), np.int32)
    me.attributes["piece"].data.foreach_get("value", pc)
    order = json.loads(ob["pieces"])
    for vg in list(ob.vertex_groups):
        ob.vertex_groups.remove(vg)
    groups = {}
    for i, name in enumerate(order):
        b = bones_of_piece[name]
        idx = np.nonzero(pc == i)[0].tolist()
        if b not in groups:
            groups[b] = ob.vertex_groups.new(name=b)
        groups[b].add(idx, 1.0, "REPLACE")
    md = ob.modifiers.new("Armature", "ARMATURE")
    md.object = ao
    ob.parent = ao
    ob.matrix_parent_inverse = Matrix.Identity(4)
    return {b: int(sum(1 for i, n in enumerate(order) if bones_of_piece[n] == b and True)) for b in groups}


# ------------------------------------------------------------------------------- main

def main(out=OUT):
    t0 = time.time()
    for d in (TEX, SRC, RAW):
        os.makedirs(d, exist_ok=True)
    bpy.ops.wm.open_mainfile(filepath=HD)
    sc = bpy.context.scene
    base = list(bpy.data.collections["GreenStalker_Base"].objects)
    hd = {o.name[:-3]: o for o in bpy.data.collections["GreenStalker_HighDetail"].objects if o.name.endswith("_HD")}
    bpy.context.view_layer.layer_collection.children["GreenStalker_Base"].exclude = False
    for o in base:
        o.hide_set(False)
    work = bpy.data.collections.new("GameWork")
    sc.collection.children.link(work)
    bones_of_piece = {o.name: o["bone"] for o in base}
    groups = {"Body": [], "Head": [], "Eyes": []}
    for o in sorted(base, key=lambda o: o.name):
        groups[o["group"]].append(game_piece(o, work))
    low = {}
    for key, pieces in groups.items():
        ob = join_group(MESHES[key], pieces, work)
        for p in pieces:
            bpy.data.objects.remove(p)
        unwrap(ob, margin=0.004 if key != "Eyes" else 0.02)
        triangulate(ob)
        low[key] = ob
    log(f"game meshes: " + ", ".join(f"{k} {len(o.data.polygons):,} triangles" for k, o in low.items()) + f" ({time.time() - t0:.1f} s)")
    # ---- textures
    files = {}
    for key in ("Body", "Head"):
        if not os.environ.get("SKIP_BAKE") and os.environ.get("BAKE_ONLY", key) == key:
            bake_group(key, low[key], hd, work)
        files[key] = compose(key)
    log(f"textures ({time.time() - t0:.1f} s)")
    # ---- drop the high-detail and base objects from this file: it holds the game model only
    for o in list(bpy.data.objects):
        if o.name not in [ob.name for ob in low.values()]:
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
    model = bpy.data.collections.new("GreenStalker")
    sc.collection.children.link(model)
    for ob in low.values():
        work.objects.unlink(ob)
        model.objects.link(ob)
    bpy.data.collections.remove(work)
    for key in ("Body", "Head"):
        low[key].data.materials.append(game_material(key, files[key]))
        for p in low[key].data.polygons:
            p.use_smooth = False
    low["Eyes"].data.materials.append(eyes_material())
    for p in low["Eyes"].data.polygons:
        p.use_smooth = True
    # ---- skeleton and skin
    B = GP.skeleton()
    ao = build_armature(B)
    model.objects.link(ao)
    sc.collection.objects.unlink(ao)
    report = {}
    for key, ob in low.items():
        skin(ob, ao, bones_of_piece)
        me = ob.data
        report[ob.name] = dict(triangles=len(me.polygons), vertices=len(me.vertices), pieces=len(json.loads(ob["pieces"])),
                               bones=sorted({bones_of_piece[n] for n in json.loads(ob["pieces"])}), uv=uv_stats(me))
    # ---- metres -> studs in the data; transforms at identity
    S = Matrix.Scale(1.0 / STUD, 4)
    for ob in low.values():
        ob.data.transform(S)
        ob.data.update()
    ao.data.transform(S)
    sc.unit_settings.system = "NONE"
    sc.unit_settings.scale_length = 1.0
    sc.render.fps = 30
    ao["stud_m"] = STUD
    ao["note"] = "Green Stalker game rig. Units: studs (1 stud = 0.28 m). Rest pose: standing, arms hanging."
    zs = np.concatenate([[v.co.z for v in ob.data.vertices] for ob in low.values()])
    report["height_studs"] = round(float(zs.max() - zs.min()), 3)
    report["height_m"] = round(float(zs.max() - zs.min()) * STUD, 3)
    report["bones"] = [dict(name=b.name, parent=b.parent.name if b.parent else None, head_studs=[round(v, 4) for v in b.head_local],
                            tail_studs=[round(v, 4) for v in b.tail_local], length_studs=round(b.length, 4),
                            x_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[0]],
                            y_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[1]],
                            z_axis=[round(v, 4) for v in b.matrix_local.to_3x3().col[2]]) for b in ao.data.bones]
    report["textures"] = {k: {n: os.path.relpath(p, ROOT) for n, p in v.items()} for k, v in files.items()}
    report["bake"] = dict(master_px=RES, game_px=GAME_RES, ao_mix=AO_MIX)
    json.dump(report, open(os.path.join(ROOT, "analysis", "game_model.json"), "w"), indent=1)
    for im in bpy.data.images:
        if im.filepath:
            im.filepath = bpy.path.relpath(bpy.path.abspath(im.filepath))
    bpy.ops.wm.save_as_mainfile(filepath=out, compress=True, relative_remap=True)
    log(f"saved {out}: height {report['height_studs']} studs ({report['height_m']} m), {len(B)} bones ({time.time() - t0:.1f} s)")


if __name__ == "__main__":
    args = [a for a in sys.argv[1:] if not a.startswith("--")]
    main(*args[:1])
