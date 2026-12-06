"""Green Stalker V6 - the one material new in V6, for the inside of the eye sockets.  The shared GS3_*
materials and V5's two eye materials (GS5_eyeball, GS5_pupil) are carried over from V5's file
unchanged.

* GS6_socket: the sockets' walls from a few millimetres below the rim inwards, matte black - no
  sheen, no highlight - so the inside of each socket is lost in the dark and catches no light (V5's
  were GS3_dark, whose slight sheen showed the walls under the cool fill light).  Same colour as
  GS5_eyeball, so the eyeball does not show against the walls round it.
"""
import bpy
import numpy as np
from gs3_scene import NT

SOCKET = (0.0030, 0.0022, 0.0019)
MAT_INDEX = 6           # the slot after gs3_materials.KEYS; gs6_head tags these vertices mat = 6


def socket(name="GS6_socket"):
    m = NT(name)
    m.principled(**{"Base Color": (*SOCKET, 1.0), "Roughness": 1.0, "Specular IOR Level": 0.0})
    return m.mat


def get():
    return bpy.data.materials.get("GS6_socket") or socket()


def add_slot(ob):
    """Append GS6_socket as the skull's seventh slot (gs3_materials.assign has set the faces tagged
    mat = 6 to it)."""
    me = ob.data
    assert len(me.materials) == MAT_INDEX
    me.materials.append(get())
    mi = np.zeros(len(me.polygons), np.int32)
    me.polygons.foreach_get("material_index", mi)
    return int((mi == MAT_INDEX).sum())
