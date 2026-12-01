"""Green Stalker - materials.

Colours are the ones measured on the old game's screenshot (src/reference.py), converted to linear:
olive-black corroded metal #222114 with brown #392D1A and rust-brown #482C1B blotches; planks
#846630; teeth #8B6E39; gums #300E0D; eye glow #FF1007.

KEYS (material slot names on every piece):
    metal   corroded plates (head, torso, limbs)
    joint   the knuckles: darker, oilier metal
    groove  tear streaks and seams: darker metal
    dark    insides: mouth, sockets, chest cavity, the cut faces between skull and jaw
    wood    the rib planks
    tooth   the teeth
    gum     the gum ledges
    eye     the pupils (emissive)
"""
import bpy
from gs_scene import NT

KEYS = ["metal", "joint", "groove", "dark", "wood", "tooth", "gum", "eye"]


def lin(hexstr):
    """sRGB hex -> linear RGB tuple."""
    h = hexstr.lstrip("#")
    out = []
    for i in (0, 2, 4):
        c = int(h[i:i + 2], 16) / 255.0
        out.append(c / 12.92 if c <= 0.04045 else ((c + 0.055) / 1.055) ** 2.4)
    return tuple(out)


OLIVE = lin("#222114")
BROWN = lin("#392D1A")
RUST = lin("#482C1B")
DEEP = lin("#110D08")
WEAR = lin("#6E4A28")
PLANK = lin("#846630")
PLANK_LIGHT = lin("#A48546")
PLANK_DARK = lin("#654B20")
TOOTH = lin("#8B6E39")
TOOTH_DARK = lin("#836633")
TOOTH_LIGHT = lin("#997A41")
GUM = lin("#300E0D")
EYE = lin("#FF1007")


def simple():
    """Flat colours, for quick geometry previews."""
    cols = {"metal": (0.040, 0.034, 0.018), "joint": (0.020, 0.018, 0.012), "groove": (0.010, 0.008, 0.005),
            "dark": (0.003, 0.002, 0.002), "wood": PLANK, "tooth": TOOTH, "gum": GUM, "eye": EYE}
    out = {}
    for k in KEYS:
        m = NT("GS_" + k)
        if k == "eye":
            n = m.node("ShaderNodeEmission")
            n.inputs["Color"].default_value = (*EYE, 1.0)
            n.inputs["Strength"].default_value = 8.0
            m.link(n.outputs[0], m.out.inputs["Surface"])
        else:
            m.principled(**{"Base Color": (*cols[k], 1.0), "Roughness": 0.75})
        out[k] = m.mat
    return out


def metal(name="GS_metal", dark=0.0):
    """Corroded plates: olive-black base, brown mottling, rust-brown blooms; pitting; vertical grime
    streaks; worn edges (pointiness) a little lighter; matte with dull metal where it is cleanest."""
    m = NT(name)
    co = m.coords()
    big = m.noise(co, 3.2, 4.0, 0.62)
    mid = m.noise(co, 11.0, 5.0, 0.62)
    sml = m.noise(co, 42.0, 4.0, 0.66)
    fine = m.noise(co, 180.0, 3.0, 0.7)
    t = m.math("ADD", m.math("MULTIPLY", big, 0.55), m.math("MULTIPLY", mid, 0.35))
    t = m.math("ADD", t, m.math("MULTIPLY", m.math("SUBTRACT", sml, 0.5), 0.30))
    base = m.ramp(t, [(0.30, DEEP), (0.44, OLIVE), (0.55, BROWN), (0.66, RUST), (0.80, WEAR)])
    # rust blooms (the screenshot's brown blotches), broken up
    bloom = m.sstep(0.53, 0.64, m.noise(m.coords((1.0, 1.0, 0.8)), 5.5, 4.0, 0.65))
    base = m.mix(m.math("MULTIPLY", bloom, 0.80), base, RUST)
    hot = m.math("MULTIPLY", bloom, m.sstep(0.55, 0.75, m.noise(co, 16.0, 3.0, 0.6)))
    base = m.mix(m.math("MULTIPLY", hot, 0.55), base, WEAR)
    # vertical grime streaks
    streak = m.noise(m.coords((14.0, 14.0, 1.2)), 2.4, 3.0, 0.55)
    base = m.mix(m.math("MULTIPLY", m.sstep(0.52, 0.70, streak), 0.45), base, DEEP)
    # pits
    pit = m.sstep(0.16, 0.06, m.voronoi(co, 70.0))
    base = m.mix(m.math("MULTIPLY", pit, 0.75), base, DEEP)
    # worn edges: pointiness (the high-detail mesh is dense) -> lighter rust
    geo = m.node("ShaderNodeNewGeometry")
    edge = m.math("MULTIPLY", m.sstep(0.52, 0.60, geo.outputs["Pointiness"]), m.sstep(0.35, 0.65, sml))
    base = m.mix(m.math("MULTIPLY", edge, 0.6), base, WEAR)
    if dark:
        base = m.mix(dark, base, DEEP)
    h = m.math("ADD", m.math("MULTIPLY", fine, 0.6), m.math("MULTIPLY", sml, 0.8))
    h = m.math("SUBTRACT", h, m.math("MULTIPLY", pit, 0.9))
    h = m.math("ADD", h, m.math("MULTIPLY", bloom, 0.25))
    nrm = m.bump(h, 0.6, 0.006)
    rough = m.math("ADD", 0.70, m.math("MULTIPLY", m.math("ADD", bloom, fine), 0.12))
    metallic = m.math("MULTIPLY", m.sstep(0.48, 0.30, t), 0.45)
    p = m.principled(**{"Base Color": base, "Roughness": rough, "Metallic": metallic, "Normal": nrm})
    p.inputs["Specular IOR Level"].default_value = 0.3
    return m.mat


def joint(name="GS_joint"):
    m = NT(name)
    co = m.coords()
    n1 = m.noise(co, 9.0, 4.0, 0.6)
    n2 = m.noise(co, 60.0, 3.0, 0.65)
    base = m.ramp(m.math("ADD", m.math("MULTIPLY", n1, 0.7), m.math("MULTIPLY", n2, 0.3)), [(0.3, DEEP), (0.6, OLIVE), (0.85, BROWN)])
    base = m.mix(m.math("MULTIPLY", m.sstep(0.60, 0.72, m.noise(co, 4.0, 3.0, 0.6)), 0.5), base, RUST)
    nrm = m.bump(m.math("ADD", n1, n2), 0.3, 0.005)
    p = m.principled(**{"Base Color": base, "Roughness": 0.55, "Metallic": 0.55, "Normal": nrm})
    p.inputs["Specular IOR Level"].default_value = 0.4
    return m.mat


def dark(name="GS_dark"):
    m = NT(name)
    co = m.coords()
    n1 = m.noise(co, 14.0, 3.0, 0.6)
    base = m.mix(n1, (0.0018, 0.0009, 0.0007), (0.0075, 0.0022, 0.0016))
    p = m.principled(**{"Base Color": base, "Roughness": 0.9, "Normal": m.bump(n1, 0.3, 0.008)})
    p.inputs["Specular IOR Level"].default_value = 0.15
    return m.mat


def wood(name="GS_wood"):
    """Weathered planks: grain along the plank, dark knots and specks, dirt toward the ends."""
    m = NT(name)
    grain = m.noise(m.coords((1.2, 30.0, 30.0)), 6.0, 5.0, 0.6)
    ring = m.noise(m.coords((2.0, 60.0, 60.0)), 3.0, 2.0, 0.5)
    co = m.coords()
    speck = m.math("GREATER_THAN", m.noise(co, 220.0, 2.0, 0.6), 0.70)
    blot = m.noise(co, 18.0, 3.0, 0.6)
    t = m.math("ADD", m.math("MULTIPLY", grain, 0.7), m.math("MULTIPLY", ring, 0.3))
    base = m.ramp(t, [(0.30, PLANK_DARK), (0.52, PLANK), (0.72, PLANK_LIGHT)])
    base = m.mix(m.math("MULTIPLY", m.sstep(0.55, 0.75, blot), 0.45), base, PLANK_DARK)
    base = m.mix(m.math("MULTIPLY", speck, 0.6), base, DEEP)
    nrm = m.bump(m.math("ADD", grain, m.math("MULTIPLY", ring, 0.5)), 0.6, 0.004)
    p = m.principled(**{"Base Color": base, "Roughness": 0.86, "Normal": nrm})
    p.inputs["Specular IOR Level"].default_value = 0.25
    return m.mat


def tooth(name="GS_tooth"):
    """Dirty sand-yellow teeth: blotchy, darker in cracks, dark specks."""
    m = NT(name)
    co = m.coords()
    n1 = m.noise(co, 35.0, 4.0, 0.6)
    n2 = m.noise(co, 140.0, 3.0, 0.65)
    base = m.ramp(m.math("ADD", m.math("MULTIPLY", n1, 0.7), m.math("MULTIPLY", n2, 0.3)), [(0.30, TOOTH_DARK), (0.52, TOOTH), (0.72, TOOTH_LIGHT)])
    crack = m.sstep(0.035, 0.0, m.voronoi(co, 28.0, feature="DISTANCE_TO_EDGE"))
    crack = m.math("MULTIPLY", crack, m.sstep(0.45, 0.65, m.noise(co, 6.0, 2.0, 0.5)))
    base = m.mix(m.math("MULTIPLY", crack, 0.55), base, PLANK_DARK)
    base = m.mix(m.math("MULTIPLY", m.math("GREATER_THAN", n2, 0.72), 0.5), base, DEEP)
    grime = m.sstep(0.55, 0.75, m.noise(co, 8.0, 2.0, 0.5))
    base = m.mix(m.math("MULTIPLY", grime, 0.35), base, (0.05, 0.03, 0.01))
    nrm = m.bump(m.math("SUBTRACT", m.math("ADD", n1, n2), m.math("MULTIPLY", crack, 0.8)), 0.45, 0.004)
    p = m.principled(**{"Base Color": base, "Roughness": 0.66, "Normal": nrm})
    p.inputs["Specular IOR Level"].default_value = 0.32
    return m.mat


def gum(name="GS_gum"):
    m = NT(name)
    co = m.coords()
    n1 = m.noise(co, 40.0, 3.0, 0.6)
    n2 = m.noise(co, 9.0, 2.0, 0.5)
    base = m.ramp(m.math("ADD", m.math("MULTIPLY", n1, 0.6), m.math("MULTIPLY", n2, 0.4)),
                  [(0.3, (0.012, 0.0015, 0.0015)), (0.55, GUM), (0.85, (0.075, 0.010, 0.009))])
    p = m.principled(**{"Base Color": base, "Roughness": 0.38, "Normal": m.bump(n1, 0.35, 0.004)})
    p.inputs["Specular IOR Level"].default_value = 0.45
    p.inputs["Coat Weight"].default_value = 0.2
    p.inputs["Coat Roughness"].default_value = 0.25
    return m.mat


def eye(name="GS_eye", strength=9.0):
    m = NT(name)
    n = m.node("ShaderNodeEmission")
    n.inputs["Color"].default_value = (*EYE, 1.0)
    n.inputs["Strength"].default_value = strength
    m.link(n.outputs[0], m.out.inputs["Surface"])
    return m.mat


def procedural():
    return {"metal": metal(), "joint": joint(), "groove": metal("GS_groove", dark=0.6), "dark": dark(),
            "wood": wood(), "tooth": tooth(), "gum": gum(), "eye": eye()}
