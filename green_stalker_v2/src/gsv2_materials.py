"""Green Stalker v2 - procedural Cycles materials (high-detail renders; the game maps are baked from them).

Palette (sRGB), green-dominant as the brief asks; the concept sheet's own crust measures as olive
khaki (hue about 40 degrees), so it is moved toward green:
    almost-black green  #0B1209   crevices, pits
    dark forest green   #1B2912   the main crust tone
    olive green         #3A3D19   blotches
    deep moss green     #2E4615   blotches, upward faces
    moss                #56701F   moss on upward faces and edges (small areas)
    torn-edge olive     #59573A   the exposed thickness of the crust at tears
    tendon              #3C1611 / highlights #63291D / gaps #0E0403   (dark reddish-brown, secondary)
    gum                 #2B0B08     mouth and sockets  #0E0605
    teeth               #BFAE82 yellowed bone, #6A5233 toward the gum, #3B2A18 cracks
    pupils              #FF1A0A emission

Material slots on every mesh are KEYS, in this order; the "mat" vertex attribute (gsv2_crust tags)
picks the slot per face.
"""
import bpy
from gsv2_scene import NT

KEYS = ["crust", "tendon", "gum", "dark", "tooth", "eye"]


def lin(hexstr):
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


BLACKGREEN = lin("#080C06")
FOREST = lin("#141D0D")
OLIVE = lin("#2A2C14")
DEEPMOSS = lin("#1C2E0F")
MOSS = lin("#646C29")
MOSS_DEEP = lin("#38421A")
EDGE = lin("#4C4A32")
EDGE_DEEP = lin("#202116")
TENDON = lin("#22100A")
TENDON_HI = lin("#3B1B12")
TENDON_GAP = lin("#080302")
GUM = lin("#140504")
DARK = lin("#0E0605")
TOOTH = lin("#7F6F4D")
TOOTH_ROOT = lin("#45331D")
TOOTH_CRACK = lin("#33240F")
EYE = (1.0, 0.010, 0.004)


def _ao(m, dist=0.04, only_local=False):
    n = m.node("ShaderNodeAmbientOcclusion")
    n.samples = 12
    n.only_local = only_local
    n.inputs["Distance"].default_value = dist
    return n.outputs["AO"]


def crust(name="GS2_crust", scale=1.0):
    """The green plating.  Uses the vertex attribute 'depth' (metres below the form surface: 0 on the
    plating's face, more on the torn walls) and the normal (moss on upward faces)."""
    m = NT(name)
    p = m.coords((scale, scale, scale))
    depth = m.attr("depth")
    geo = m.node("ShaderNodeNewGeometry")
    sep = m.node("ShaderNodeSeparateXYZ")
    m.link(geo.outputs["Normal"], sep.inputs[0])
    up = sep.outputs["Z"]
    n1 = m.noise(p, 3.2, 4.0, 0.55)
    n2 = m.noise(p, 9.0, 5.0, 0.6)
    n3 = m.noise(p, 22.0, 3.0, 0.6)
    col = m.mix(m.sstep(0.36, 0.68, n1), FOREST, OLIVE)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.45, 0.70, n2), 0.85), col, DEEPMOSS)
    blot = m.noise(p, 6.0, 4.0, 0.62)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.58, 0.72, blot), 0.75), col, BLACKGREEN)
    # moss: upward faces, patchy, plus flecks
    mpatch = m.noise(p, 4.5, 5.0, 0.62)
    moss = m.math("MULTIPLY", m.sstep(0.05, 0.70, up), m.sstep(0.46, 0.60, mpatch))
    moss = m.math("MAXIMUM", moss, m.math("MULTIPLY", m.sstep(0.58, 0.66, mpatch), 0.55))
    fleck = m.math("MULTIPLY", m.sstep(0.60, 0.68, n3), 0.45)
    moss = m.math("MAXIMUM", moss, m.math("MULTIPLY", fleck, m.sstep(-0.2, 0.5, up)))
    col = m.mix(m.math("MULTIPLY", moss, 0.6), col, MOSS_DEEP)
    col = m.mix(m.math("MULTIPLY", m.math("MULTIPLY", moss, m.sstep(0.40, 0.65, n3)), 0.9), col, MOSS)
    # the torn thickness and flaked terraces: paler olive at the lip, darker going down
    wall = m.attr("wall")
    # floors of flaked-off layers and chips: a little darker, the deeper the darker
    col = m.mix(m.math("MULTIPLY", m.sstep(0.002, 0.020, depth), 0.55), col, BLACKGREEN)
    # the torn walls: paler olive at the lip, darker going down
    edge = m.math("MULTIPLY", m.sstep(0.35, 0.80, wall), 0.85)
    edgecol = m.mix(m.sstep(0.006, 0.030, depth), EDGE, EDGE_DEEP)
    col = m.mix(edge, col, edgecol)
    # pits (small round pocks) and crevices
    vor = m.voronoi(m.coords((scale, scale, scale)), 70.0, "F1", "Distance", 1.0)
    vor2 = m.voronoi(m.coords((scale, scale, scale)), 160.0, "F1", "Distance", 1.0)
    gate = m.sstep(0.35, 0.55, m.noise(p, 14.0, 2.0, 0.5))
    pit = m.math("MAXIMUM", m.math("MULTIPLY", m.sstep(0.17, 0.08, vor), gate), m.math("MULTIPLY", m.sstep(0.16, 0.07, vor2), 0.7))
    col = m.mix(m.math("MULTIPLY", pit, 0.85), col, BLACKGREEN)
    ao = _ao(m, 0.05)
    shade = m.math("POWER", ao, 1.6)
    col = m.mix(m.math("SUBTRACT", 1.0, shade, clamp=True), col, BLACKGREEN)
    rough = m.mixf(moss, 0.80, 0.92)
    rough = m.mixf(pit, rough, 0.95)
    h = m.math("ADD", m.math("MULTIPLY", pit, -1.0), m.math("MULTIPLY", m.noise(p, 140.0, 2.0, 0.5), 0.35))
    bump = m.bump(h, strength=0.45, dist=0.0018)
    m.principled(**{"Base Color": col, "Roughness": rough, "Normal": bump, "Specular IOR Level": 0.35})
    return m.mat


def tendon(name="GS2_tendon"):
    m = NT(name)
    p = m.coords()
    geo = m.node("ShaderNodeNewGeometry")
    point = geo.outputs["Pointiness"]
    n1 = m.noise(p, 30.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.35, 0.70, n1), TENDON, lin("#33170F"))
    col = m.mix(m.math("MULTIPLY", m.sstep(0.45, 0.75, m.noise(p, 9.0, 3.0, 0.5)), 0.6), col, lin("#1E0D08"))
    col = m.mix(m.sstep(0.50, 0.58, point), col, TENDON_HI)
    ao = _ao(m, 0.03)
    col = m.mix(m.math("SUBTRACT", 1.0, m.math("POWER", ao, 1.3), clamp=True), col, TENDON_GAP)
    h = m.noise(p, 260.0, 2.0, 0.5)
    bump = m.bump(h, strength=0.25, dist=0.001)
    m.principled(**{"Base Color": col, "Roughness": 0.52, "Normal": bump, "Specular IOR Level": 0.40,
                    "Coat Weight": 0.06, "Coat Roughness": 0.40})
    return m.mat


def gum(name="GS2_gum"):
    m = NT(name)
    p = m.coords()
    n1 = m.noise(p, 40.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.4, 0.7, n1), GUM, lin("#3E120D"))
    ao = _ao(m, 0.03)
    col = m.mix(m.math("SUBTRACT", 1.0, ao, clamp=True), col, DARK)
    m.principled(**{"Base Color": col, "Roughness": 0.55, "Specular IOR Level": 0.3})
    return m.mat


def dark(name="GS2_dark"):
    m = NT(name)
    p = m.coords()
    n1 = m.noise(p, 25.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.4, 0.7, n1), DARK, lin("#1A0907"))
    m.principled(**{"Base Color": col, "Roughness": 0.5, "Specular IOR Level": 0.4})
    return m.mat


def tooth(name="GS2_tooth"):
    """Uses vertex attributes 'tt' (0 at the gum, 1 at the tip), 'stain' and 'crack' (0..1)."""
    m = NT(name)
    p = m.coords()
    tt = m.attr("tt")
    stain = m.attr("stain")
    crack = m.attr("crack")
    n1 = m.noise(p, 90.0, 4.0, 0.6)
    col = m.mix(m.sstep(0.35, 0.75, n1), TOOTH, lin("#7E6D48"))
    per = m.noise(m.coords((3.0, 3.0, 3.0)), 9.0, 1.0, 0.4)          # tooth-to-tooth variation
    col = m.mix(m.math("MULTIPLY", m.sstep(0.45, 0.75, per), 0.55), col, lin("#6B5634"))
    col = m.mix(m.sstep(0.40, 0.03, tt), col, TOOTH_ROOT)
    col = m.mix(m.math("MULTIPLY", stain, 0.9), col, lin("#54401F"))
    col = m.mix(crack, col, TOOTH_CRACK)
    ao = _ao(m, 0.02)
    col = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", 1.0, ao, clamp=True), 0.8), col, lin("#2A1E10"))
    h = m.math("ADD", m.math("MULTIPLY", m.noise(p, 220.0, 3.0, 0.6), 0.4), m.math("MULTIPLY", crack, -0.6))
    bump = m.bump(h, strength=0.3, dist=0.0008)
    m.principled(**{"Base Color": col, "Roughness": 0.58, "Normal": bump, "Specular IOR Level": 0.35})
    return m.mat


def eye(name="GS2_eye", strength=7.0):
    m = NT(name)
    n = m.node("ShaderNodeEmission")
    n.inputs["Color"].default_value = (*EYE, 1.0)
    n.inputs["Strength"].default_value = strength
    m.link(n.outputs[0], m.out.inputs["Surface"])
    return m.mat


def procedural():
    return {"crust": crust(), "tendon": tendon(), "gum": gum(), "dark": dark(), "tooth": tooth(), "eye": eye()}


def assign(ob, mats, keys=KEYS):
    """Give ob the KEYS slots and set face materials from the 'mat' point attribute (majority of the
    face's corners)."""
    import numpy as np
    me = ob.data
    me.materials.clear()
    for k in keys:
        me.materials.append(mats[k])
    if "mat" in me.attributes:
        a = np.zeros(len(me.vertices), np.float32)
        me.attributes["mat"].data.foreach_get("value", a)
        lt = np.zeros(len(me.loops), np.int32)
        me.loops.foreach_get("vertex_index", lt)
        ls = np.zeros(len(me.polygons), np.int32)
        me.polygons.foreach_get("loop_start", ls)
        n = np.zeros(len(me.polygons), np.int32)
        me.polygons.foreach_get("loop_total", n)
        v = np.rint(a[lt]).astype(int)
        # triangles only (marching cubes): majority of 3
        if (n == 3).all():
            t = v.reshape(-1, 3)
            maj = np.where(t[:, 0] == t[:, 1], t[:, 0], np.where(t[:, 1] == t[:, 2], t[:, 1], np.where(t[:, 0] == t[:, 2], t[:, 0], t.min(1))))
        else:
            maj = v[ls]
        me.polygons.foreach_set("material_index", maj.astype(np.int32))
