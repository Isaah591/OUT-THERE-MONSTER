"""Green Stalker V7 - the skull's two eye-region materials.  Everything else is carried over from V6's
file unchanged: the shared GS3_* materials, V5's two eye materials (GS5_eyeball, GS5_pupil) and V6's
GS6_socket (which V7's skull no longer uses).

* GS7_socket (V7, new): the sockets' walls and whatever is seen through the openings, matte black -
  no sheen, no highlight - as V6's GS6_socket, but blacker (BLACK, about a quarter of V6's colour):
  V6's black, where light fell on it - the openings' lower sides, the floors seen through them - lit
  up dark grey, so from the front the black did not reach the openings' outlines there.  Now the
  openings read black to their edges, lit or not, as the concept's do.
* GS7_skull_crust (V7, new): the skull's plating - the crust the skull had in V6, node for node, with
  one step added at the end: the skull's 'shade' attribute (0..1 per vertex, gs7_head.SHADE) takes
  its colour to GS7_socket's black, its roughness to 1 and its specular to 0.  Where shade is 0 - all
  of the skull away from the eyes, the nose and the two forehead holes - it is V6's crust exactly.
  Being per vertex, the dark comes on smoothly across the faces, so each opening's edge fades into
  the black instead of stopping at a line of black faces (a face is one material or the other).
  Only the skull uses it: the jaw, the cheeks and the body keep the shared crust.
"""
import bpy
import numpy as np
from gs3_scene import NT

SOCKET = (0.0030, 0.0022, 0.0019)          # V6's GS6_socket
BLACK = (0.0008, 0.0006, 0.0005)           # V7's GS7_socket
MAT_INDEX = 6           # the slot after gs3_materials.KEYS; gs7_head tags these vertices mat = 6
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
