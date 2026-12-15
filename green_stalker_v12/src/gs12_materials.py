"""Green Stalker V12 - materials: V10's (V9's), unchanged.  V12 adds none and changes none: the rebuilt
eyeballs and pupils keep V5's GS5_eyeball and GS5_pupil (the pupils' red and strength as they were), and
every material is V10's own, carried over in its file (gs12_build checks they are identical to V10's).
V10's notes follow.

Green Stalker V10 - materials: V9's, unchanged.  V10 adds none and changes none: the rebuilt skull's
slots are set up as V9's were (V7's GS7_skull_crust and GS7_socket, V9's GS9_mouth), the rebuilt eyes
keep V5's GS5_eyeball and GS5_pupil (the pupils' colour and strength as they were), and every material
is V9's own, carried over in its file (gs10_build checked they were identical to V9's).  The openings'
new darkness is the skull's 'shade' attribute (gs12_head.SHADE), which GS7_skull_crust already reads.
V9's notes follow.

Green Stalker V9 - materials.  The body and the eyes keep theirs, carried over from V7's file
unchanged: the shared GS3_* materials, V5's two eye materials (GS5_eyeball, GS5_pupil) and V7's two
skull materials, GS7_socket and GS7_skull_crust (their code is here as V7 wrote it, so the rebuilt
skull's slots are set up as V7's were; in V9's file they are V7's own, not made again).  On the mouth
only are V8's four (the body never uses them, and the shared GS3_gum, GS3_dark and GS3_tooth it does
use are unchanged), named for V9 - GS9_sinew darker, browner and duller than V8's, so the cheek
walls' strands support the anatomy rather than lead it:

* GS9_gum: the gums, the tongue and the cheek walls' membranes - dark burgundy, going to almost black
  in their folds, round the teeth and where they meet the bone; stringy along the teeth; matte (V3's
  GS3_gum, a lighter, even brown with a sheen, read as clean flesh round neat teeth, and any sheen
  on the walls lit them as grey slats seen edge-on);
* GS9_mouth: inside the mouth - the palate, the lower jaw's pits, the throat's curtain - black and
  matte, so the open mouth reads as a deep, dark hole and nothing pale shows at its back;
* GS9_sinew: the cheek walls' ropes - dark brown-burgundy fibre running along them, near black in the
  hollows, matte (V9: darker and duller than V8's dark red; V7's walls had the body's GS3_tendon,
  whose moist sheen caught the light);
* GS9_tooth: old teeth, each its own colour (the teeth's 'age' vertex attribute, one value per tooth:
  yellowed bone to brown), darker toward the gum and almost black where they go into it, stained in
  streaks ('stain'), dirt in the cracks ('crack') and the hollows; duller than V3's GS3_tooth.

The mouth pieces' slots stay gs3_materials.KEYS (crust, tendon, gum, dark, tooth, eye) with the
four in the tendon, gum, dark and tooth slots (mouth_slots); the lower jaw's crust slot is
GS7_skull_crust, so its inside goes to black by its own 'shade' (gs12_head.mandible_tags).  The
skull's are V7's - KEYS, GS7_skull_crust in the crust slot, GS7_socket as the seventh - plus
GS9_mouth as an eighth, for its palate (gs12_head.MOUTH_MAT); its dark slot stays GS3_dark, which the
eye region uses.

V7's notes on its two:

* GS7_socket (V7, new): the sockets' walls and whatever is seen through the openings, matte black -
  no sheen, no highlight - as V6's GS6_socket, but blacker (BLACK, about a quarter of V6's colour):
  V6's black, where light fell on it - the openings' lower sides, the floors seen through them - lit
  up dark grey, so from the front the black did not reach the openings' outlines there.  Now the
  openings read black to their edges, lit or not, as the concept's do.
* GS7_skull_crust (V7, new): the skull's plating - the crust the skull had in V6, node for node, with
  one step added at the end: the skull's 'shade' attribute (0..1 per vertex, gs12_head.SHADE) takes
  its colour to GS7_socket's black, its roughness to 1 and its specular to 0.  Where shade is 0 - all
  of the skull away from the eyes, the nose and the two forehead holes - it is V6's crust exactly.
  Being per vertex, the dark comes on smoothly across the faces, so each opening's edge fades into
  the black instead of stopping at a line of black faces (a face is one material or the other).
  In V7 only the skull used it (V8: the lower jaw too); the cheeks and the body keep the shared crust.
"""
import bpy
import numpy as np
from gs3_scene import NT
import gs3_materials as M
from gs3_materials import lin

SOCKET = (0.0030, 0.0022, 0.0019)          # V6's GS6_socket
BLACK = (0.0008, 0.0006, 0.0005)           # V7's GS7_socket
MAT_INDEX = 6           # the slot after gs3_materials.KEYS; gs12_head tags these vertices mat = 6
CRUST_INDEX = 0         # gs3_crust.CRUST: the crust's slot
SOCKET_NAME = "GS7_socket"
SKULL_CRUST = "GS7_skull_crust"


def socket(name=SOCKET_NAME):
    m = NT(name)
    m.principled(**{"Base Color": (*BLACK, 1.0), "Roughness": 1.0, "Specular IOR Level": 0.0})
    return m.mat


def get():
    return bpy.data.materials.get(SOCKET_NAME) or socket()


def add_slot(ob):
    """Append GS7_socket as the skull's seventh slot (gs3_materials.assign has set the faces tagged
    mat = 6 to it)."""
    me = ob.data
    assert len(me.materials) == MAT_INDEX
    me.materials.append(get())
    mi = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mi)
    return int((mi == MAT_INDEX).sum())


def _shade_into(nt, fac, sock, value):
    """Feed sock (a Principled input) through a mix toward value by fac."""
    kind = "RGBA" if sock.type == "RGBA" else "FLOAT"
    n = nt.nodes.new("ShaderNodeMix")
    n.data_type = kind
    n.location = (sock.node.location[0] - 220, sock.node.location[1] - 260)
    ins = {s.identifier: s for s in n.inputs}
    outs = {s.identifier: s for s in n.outputs}
    suf = "Color" if kind == "RGBA" else "Float"
    nt.links.new(fac, ins["Factor_Float"])
    if sock.is_linked:
        nt.links.new(sock.links[0].from_socket, ins["A_" + suf])
    else:
        ins["A_" + suf].default_value = sock.default_value
    ins["B_" + suf].default_value = value
    nt.links.new(outs["Result_" + suf], sock)


def skull_crust(base):
    """GS7_skull_crust: a copy of base (the skull's crust) whose colour, roughness and specular go to
    GS7_socket's by the 'shade' attribute (see the module's notes).  Made once; the same one after."""
    m = bpy.data.materials.get(SKULL_CRUST)
    if m is not None:
        return m
    m = base.copy()
    m.name = SKULL_CRUST
    nt = m.node_tree
    bsdf = next(n for n in nt.nodes if n.type == "BSDF_PRINCIPLED")
    at = nt.nodes.new("ShaderNodeAttribute")
    at.attribute_name = "shade"
    at.location = (bsdf.location[0] - 440, bsdf.location[1] - 420)
    fac = at.outputs["Fac"]
    _shade_into(nt, fac, bsdf.inputs["Base Color"], (*BLACK, 1.0))
    _shade_into(nt, fac, bsdf.inputs["Roughness"], 1.0)
    _shade_into(nt, fac, bsdf.inputs["Specular IOR Level"], 0.0)
    return m


def use_skull_crust(ob):
    """Put GS7_skull_crust in the skull's crust slot (in place of the shared crust)."""
    me = ob.data
    me.materials[CRUST_INDEX] = skull_crust(me.materials[CRUST_INDEX])
    return me.materials[CRUST_INDEX].name


# ----------------------------------------------------------------------------- V8: the mouth

GUM_NAME, MOUTH_NAME, TOOTH_NAME, SINEW_NAME = "GS9_gum", "GS9_mouth", "GS9_tooth", "GS9_sinew"
MOUTH_INDEX = 7         # the skull's eighth slot; gs12_head tags the palate's vertices mat = 7
GUM_RED, GUM_DEEP, GUM_BLACK = lin("#3B0E14"), lin("#1A0508"), lin("#060102")
MOUTH_BLACK, MOUTH_DEEP = lin("#040102"), lin("#0B0305")
TOOTH_A, TOOTH_B, TOOTH_OLD = lin("#B3A07A"), lin("#9E8B63"), lin("#735C3A")
SINEW_RED, SINEW_DEEP = lin("#3E1016"), lin("#1C0507")      # V9: darker, browner (V8: #55131A, #25060A)


def gum(name=GUM_NAME):
    m = NT(name)
    p = m.coords()
    n1 = m.noise(p, 45.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.35, 0.75, n1), GUM_DEEP, GUM_RED)
    streak = m.noise(m.coords((1.0, 1.0, 0.25)), 70.0, 2.0, 0.5)              # stringy, up and down
    col = m.mix(m.math("MULTIPLY", m.sstep(0.45, 0.70, streak), 0.6), col, GUM_BLACK)
    ao = M._ao(m, 0.02)
    col = m.mix(m.math("SUBTRACT", 1.0, ao, clamp=True), col, GUM_BLACK)
    h = m.math("ADD", m.math("MULTIPLY", m.noise(p, 180.0, 3.0, 0.6), 0.5), m.math("MULTIPLY", streak, 0.5))
    m.principled(**{"Base Color": col, "Roughness": 0.62, "Normal": m.bump(h, strength=0.25, dist=0.0008),
                    "Specular IOR Level": 0.28})
    return m.mat


def mouth(name=MOUTH_NAME):
    m = NT(name)
    n1 = m.noise(m.coords(), 30.0, 3.0, 0.55)
    col = m.mix(m.sstep(0.40, 0.70, n1), MOUTH_BLACK, MOUTH_DEEP)
    m.principled(**{"Base Color": col, "Roughness": 0.85, "Specular IOR Level": 0.06})
    return m.mat


def sinew(name=SINEW_NAME):
    m = NT(name)
    p = m.coords()
    fib = m.noise(m.coords((1.0, 1.0, 0.15)), 90.0, 3.0, 0.55)                # fibres, up and down
    col = m.mix(m.sstep(0.35, 0.70, fib), SINEW_DEEP, SINEW_RED)
    blot = m.noise(p, 20.0, 2.0, 0.5)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.45, 0.70, blot), 0.5), col, GUM_BLACK)
    ao = M._ao(m, 0.02)
    col = m.mix(m.math("SUBTRACT", 1.0, ao, clamp=True), col, GUM_BLACK)
    m.principled(**{"Base Color": col, "Roughness": 0.68, "Normal": m.bump(fib, strength=0.30, dist=0.0008),
                    "Specular IOR Level": 0.22})          # (V9: duller - V8: 0.58, 0.30)
    return m.mat


def tooth(name=TOOTH_NAME):
    m = NT(name)
    p = m.coords()
    tt, stain, crack, age = m.attr("tt"), m.attr("stain"), m.attr("crack"), m.attr("age")
    n1 = m.noise(p, 90.0, 4.0, 0.6)
    col = m.mix(m.sstep(0.35, 0.75, n1), TOOTH_A, TOOTH_B)
    col = m.mix(m.math("MULTIPLY", age, 0.80), col, TOOTH_OLD)                 # each tooth its own age
    per = m.noise(m.coords((3.0, 3.0, 3.0)), 9.0, 1.0, 0.4)
    col = m.mix(m.math("MULTIPLY", m.sstep(0.45, 0.75, per), 0.55), col, lin("#6A5536"))
    col = m.mix(m.sstep(0.45, 0.05, tt), col, lin("#3A2915"))                 # darker toward the gum
    col = m.mix(m.sstep(0.12, 0.0, tt), col, lin("#100804"))                  # almost black where it goes in
    col = m.mix(m.math("MULTIPLY", stain, 0.85), col, lin("#55412A"))
    col = m.mix(crack, col, lin("#2A1C0E"))
    ao = M._ao(m, 0.02)
    col = m.mix(m.math("MULTIPLY", m.math("SUBTRACT", 1.0, ao, clamp=True), 0.85), col, lin("#1E150A"))
    h = m.math("ADD", m.math("MULTIPLY", m.noise(p, 220.0, 3.0, 0.6), 0.4), m.math("MULTIPLY", crack, -0.6))
    m.principled(**{"Base Color": col, "Roughness": 0.62, "Normal": m.bump(h, strength=0.3, dist=0.0008),
                    "Specular IOR Level": 0.32})
    return m.mat


def _get(name, make):
    return bpy.data.materials.get(name) or make()


def mouth_slots(ob):
    """A mouth piece (gums, teeth, mandible, tongue, cheek walls): V8's four in the tendon, gum, dark
    and tooth slots (gs3_materials.assign has set the KEYS slots and the faces' indices; of these
    pieces only the cheek walls' ropes are tagged tendon)."""
    me = ob.data
    keys = M.KEYS
    assert [s.name for s in me.materials] == ["GS3_" + k for k in keys]
    me.materials[keys.index("gum")] = _get(GUM_NAME, gum)
    me.materials[keys.index("dark")] = _get(MOUTH_NAME, mouth)
    me.materials[keys.index("tooth")] = _get(TOOTH_NAME, tooth)
    me.materials[keys.index("tendon")] = _get(SINEW_NAME, sinew)
    return [s.name for s in me.materials]


def add_mouth_slot(ob):
    """Append GS9_mouth as the skull's eighth slot, after GS7_socket (add_slot): its palate."""
    me = ob.data
    assert len(me.materials) == MOUTH_INDEX
    me.materials.append(_get(MOUTH_NAME, mouth))
    mi = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mi)
    return int((mi == MOUTH_INDEX).sum())
