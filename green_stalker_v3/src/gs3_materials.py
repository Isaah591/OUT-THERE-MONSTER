"""Green Stalker V3 - procedural Cycles materials.

The concept's weathered, moss-covered bark plating: warm olive-khaki brown (hue 33-36 degrees, the lit
pixels about 0.45 saturated - measured on the concept's close-up panels), soft mottling, a stretched
fibrous grain, pores and pits all over, the crests catching the light and the hollows dark; yellow-green
moss (hue 48-65 degrees; about a tenth of the concept's pixels) in patches over the plates - thickest on
the upward faces, spreading down the sides, never down in the openings; the plates' edges and torn
thickness paler;
darker with depth; under the plating, dark burgundy-brown fibrous ropes with moist highlights.

Palette (sRGB, sampled from the concept's close-up panels):
    plating      #2B1E0F dark, #46341A khaki-brown, #6E5631 light, #A08455 crests; crevices #0C0907, pores #150F09
    moss         #3A3714 deep olive, #6E7428 yellow-green, #8E9636 flecks
    edges        #A3845A pale at the lip, #3E2D18 deeper in
    fibres       #4A2A22 burgundy-brown, #5E352B, #2A1813 / highlights #8A4F40 / gaps #120706
    gum          #1E0E09     mouth and holes  #0D0806
    teeth        #B4A07C aged bone, #7C6A49 stains, #4E3C25 toward the gum
    pupils       #FF1A0A emission (small and dim)

Material slots on every mesh are KEYS, in this order; the "mat" vertex attribute (gs3_crust tags)
picks the slot per face.
"""
import bpy
from gs3_scene import NT

KEYS = ["crust", "tendon", "gum", "dark", "tooth", "eye"]


def lin(hexstr):
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


PLATE_DARK = lin("#2B1E0F")
PLATE = lin("#46341A")
PLATE_LIGHT = lin("#6E5631")
PLATE_CREST = lin("#A08455")
CREVICE = lin("#0C0907")
PORE = lin("#150F09")
MOSS_DEEP = lin("#3A3714")
MOSS = lin("#6E7428")
MOSS_FLECK = lin("#8E9636")
RIM = lin("#A3845A")
RIM_DEEP = lin("#3E2D18")
FIBRE = lin("#4A2A22")
FIBRE_MID = lin("#5E352B")
FIBRE_DARK = lin("#2A1813")
FIBRE_HI = lin("#8A4F40")
FIBRE_GAP = lin("#120706")
GUM = lin("#1E0E09")
DARK = lin("#0D0806")
TOOTH = lin("#B4A07C")
TOOTH_STAIN = lin("#7C6A49")
TOOTH_ROOT = lin("#4E3C25")
TOOTH_CRACK = lin("#3A2B15")
EYE = (1.0, 0.010, 0.004)


def _ao(m, dist=0.04, only_local=False):
    n = m.node("ShaderNodeAmbientOcclusion")
    n.samples = 12
    n.only_local = only_local
    n.inputs["Distance"].default_value = dist
    return n.outputs["AO"]


def crust(name="GS3_crust", scale=1.0):
    """The organic plating.  Uses the vertex attributes 'depth' (metres below the form surface) and
    'wall' (1 on the torn thickness), and the normal (moss on upward faces)."""
    m = NT(name)
    p = m.coords((scale, scale, scale))
    depth = m.attr("depth")
    wall = m.attr("wall")
    geo = m.node("ShaderNodeNewGeometry")
    sep = m.node("ShaderNodeSeparateXYZ")
    m.link(geo.outputs["Normal"], sep.inputs[0])
    up = sep.outputs["Z"]
    # mottled olive-khaki hide
    n1 = m.noise(p, 2.6, 4.0, 0.55)
    n2 = m.noise(p, 8.0, 5.0, 0.60)
    col = m.mix(m.sstep(0.30, 0.70, n1), PLATE_DARK, PLATE)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.50, 0.72, n2), 0.70), col, PLATE_LIGHT)
    blot = m.noise(p, 5.0, 4.0, 0.62)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.60, 0.74, blot), 0.65), col, PLATE_DARK)
    # fibrous grain: streaks stretched vertically (bark, dried sinew)
    grain = m.noise(m.coords((38.0 * scale, 38.0 * scale, 3.5 * scale)), 1.0, 3.0, 0.6)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.52, 0.70, grain), 0.45), col, PLATE_DARK)
    # the hammered relief: crests catch the light, hollows darken
    point = geo.outputs["Pointiness"]
    col = m.mix(m.math("MULTIPLY", m.sstep(0.53, 0.62, point), 0.70), col, PLATE_CREST)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.48, 0.40, point), 0.55), col, PLATE_DARK)
    # moss: patches over the plates - thickest on upward faces, spreading down the sides - plus flecks;
    # none down in the openings or on the torn thickness
    mpatch = m.noise(p, 4.0, 5.0, 0.62)
    moss = m.math("MULTIPLY", m.sstep(-0.50, 0.60, up), m.sstep(0.445, 0.585, mpatch))
    moss = m.math("MAXIMUM", moss, m.math("MULTIPLY", m.sstep(0.57, 0.65, mpatch), 0.65))
    clump = m.sstep(0.36, 0.60, m.noise(p, 55.0, 3.0, 0.6))          # moss grows in clumps: break it up
    moss = m.math("MULTIPLY", moss, m.math("ADD", 0.62, m.math("MULTIPLY", clump, 0.38)))
    n3 = m.noise(p, 24.0, 3.0, 0.6)
    fleck = m.math("MULTIPLY", m.sstep(0.59, 0.67, n3), 0.45)
    moss = m.math("MAXIMUM", moss, m.math("MULTIPLY", fleck, m.sstep(-0.4, 0.5, up)))
    moss = m.math("MULTIPLY", moss, m.math("MULTIPLY", m.sstep(0.012, 0.003, depth), m.sstep(0.6, 0.2, wall)))
    col = m.mix(m.math("MULTIPLY", moss, 0.78), col, MOSS_DEEP)
    col = m.mix(m.math("MULTIPLY", m.math("MULTIPLY", moss, m.sstep(0.40, 0.64, n3)), 0.50), col, MOSS)
    col = m.mix(m.math("MULTIPLY", m.math("MULTIPLY", fleck, m.sstep(0.0, 0.6, up)), 0.55), col, MOSS_FLECK)
    # floors of flaked layers and chips: darker with depth
    col = m.mix(m.math("MULTIPLY", m.sstep(0.002, 0.022, depth), 0.65), col, CREVICE)
    # torn thickness: pale at the lip, darker going in
    edge = m.math("MULTIPLY", m.sstep(0.30, 0.80, wall), 0.90)
    edgecol = m.mix(m.sstep(0.005, 0.028, depth), RIM, RIM_DEEP)
    col = m.mix(edge, col, edgecol)
    # pores: small dark dots everywhere, a few larger
    vor = m.voronoi(m.coords((scale, scale, scale)), 75.0, "F1", "Distance", 1.0)
    vor2 = m.voronoi(m.coords((scale, scale, scale)), 150.0, "F1", "Distance", 1.0)
    pore = m.math("MAXIMUM", m.sstep(0.20, 0.10, vor), m.math("MULTIPLY", m.sstep(0.17, 0.08, vor2), 0.65))
    pore = m.math("MULTIPLY", pore, m.sstep(0.50, 0.66, m.noise(p, 6.0, 3.0, 0.6)))      # pitted patches only
    col = m.mix(m.math("MULTIPLY", pore, 0.70), col, PORE)
    ao = _ao(m, 0.06)
    shade = m.math("POWER", ao, 2.2)
    col = m.mix(m.math("SUBTRACT", 1.0, shade, clamp=True), col, CREVICE)
    rough = m.mixf(moss, 0.58, 0.88)
    rough = m.mixf(pore, rough, 0.95)
    h = m.math("ADD", m.math("MULTIPLY", pore, -1.0), m.math("MULTIPLY", m.noise(p, 120.0, 2.0, 0.5), 0.30))
    h = m.math("ADD", h, m.math("MULTIPLY", grain, 0.35))
    bump = m.bump(h, strength=0.50, dist=0.0020)
    m.principled(**{"Base Color": col, "Roughness": rough, "Normal": bump, "Specular IOR Level": 0.45})
    return m.mat


def tendon(name="GS3_tendon"):
    """The fibrous ropes: reddish-brown, moist highlights on the crests, dark between the strands."""
    m = NT(name)
    p = m.coords()
    geo = m.node("ShaderNodeNewGeometry")
    point = geo.outputs["Pointiness"]
    n1 = m.noise(p, 30.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.35, 0.70, n1), FIBRE, FIBRE_MID)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.40, 0.72, m.noise(p, 7.0, 3.0, 0.5)), 0.75), col, FIBRE_DARK)
    # lengthwise striations (most ropes run up and down) and dark grooves between the strands
    streak = m.noise(m.coords((48.0, 48.0, 5.0)), 1.0, 3.0, 0.6)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.50, 0.68, streak), 0.50), col, FIBRE_DARK)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.52, 0.60, point), 0.55), col, FIBRE_HI)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.47, 0.41, point), 0.65), col, FIBRE_GAP)
    ao = _ao(m, 0.04)
    col = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", 1.0, ao, clamp=True), 0.75), col, FIBRE_GAP)
    h = m.noise(m.coords((1.0, 1.0, 1.0)), 240.0, 2.0, 0.5)
    bump = m.bump(h, strength=0.22, dist=0.001)
    m.principled(**{"Base Color": col, "Roughness": 0.52, "Normal": bump, "Specular IOR Level": 0.36,
                    "Coat Weight": 0.06, "Coat Roughness": 0.40})
    return m.mat


def gum(name="GS3_gum"):
    m = NT(name)
    p = m.coords()
    n1 = m.noise(p, 40.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.4, 0.7, n1), GUM, lin("#2E160E"))
    ao = _ao(m, 0.03)
    col = m.mix(m.math("SUBTRACT", 1.0, ao, clamp=True), col, DARK)
    m.principled(**{"Base Color": col, "Roughness": 0.50, "Specular IOR Level": 0.35})
    return m.mat


def dark(name="GS3_dark"):
    m = NT(name)
    p = m.coords()
    n1 = m.noise(p, 25.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.4, 0.7, n1), DARK, lin("#1A0E09"))
    m.principled(**{"Base Color": col, "Roughness": 0.88, "Specular IOR Level": 0.20})
    return m.mat


def tooth(name="GS3_tooth"):
    """Uses vertex attributes 'tt' (0 at the gum, 1 at the tip), 'stain' and 'crack' (0..1)."""
    m = NT(name)
    p = m.coords()
    tt = m.attr("tt")
    stain = m.attr("stain")
    crack = m.attr("crack")
    n1 = m.noise(p, 90.0, 4.0, 0.6)
    col = m.mix(m.sstep(0.35, 0.75, n1), TOOTH, lin("#A39169"))
    per = m.noise(m.coords((3.0, 3.0, 3.0)), 9.0, 1.0, 0.4)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.45, 0.75, per), 0.55), col, TOOTH_STAIN)
    col = m.mix(m.sstep(0.35, 0.02, tt), col, TOOTH_ROOT)
    col = m.mix(m.math("MULTIPLY", stain, 0.85), col, lin("#5E4A2A"))
    col = m.mix(crack, col, TOOTH_CRACK)
    ao = _ao(m, 0.02)
    col = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", 1.0, ao, clamp=True), 0.8), col, lin("#2A1E10"))
    h = m.math("ADD", m.math("MULTIPLY", m.noise(p, 220.0, 3.0, 0.6), 0.4), m.math("MULTIPLY", crack, -0.6))
    bump = m.bump(h, strength=0.3, dist=0.0008)
    m.principled(**{"Base Color": col, "Roughness": 0.55, "Normal": bump, "Specular IOR Level": 0.38})
    return m.mat


def eye(name="GS3_eye", strength=4.0):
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
        if (n == 3).all():
            t = v.reshape(-1, 3)
            maj = np.where(t[:, 0] == t[:, 1], t[:, 0], np.where(t[:, 1] == t[:, 2], t[:, 1], np.where(t[:, 0] == t[:, 2], t[:, 0], t.min(1))))
        else:
            maj = v[ls]
        me.polygons.foreach_set("material_index", maj.astype(np.int32))
