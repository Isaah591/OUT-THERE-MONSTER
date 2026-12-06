"""Green Stalker V5 - the two materials new in V5, for the eyes only.  The shared GS3_* materials (the
plating, fibre, gum, dark, tooth and eye materials on the body and the rest of the head) are V3's and
stay unchanged.

* GS5_eyeball: the eyeball, matte black - no sheen, no highlight - so it does not read as a sphere in
  the dark of the socket (V4's eyeballs used GS3_dark, whose sheen caught the light).
* GS5_pupil: the pupil, the same red as GS3_eye but less than half as bright (V4: 4.0), so it is a
  small red point in the dark rather than a light.
"""
import bpy
from gs3_scene import NT
import gs3_materials as M

PUPIL_STRENGTH = 1.8
EYEBALL = (0.0030, 0.0022, 0.0019)


def eyeball(name="GS5_eyeball"):
    m = NT(name)
    m.principled(**{"Base Color": (*EYEBALL, 1.0), "Roughness": 1.0, "Specular IOR Level": 0.0})
    return m.mat


def pupil(name="GS5_pupil", strength=PUPIL_STRENGTH):
    return M.eye(name, strength)


def get():
    """The V5 eye materials, made once per file."""
    out = {}
    for key, make in (("eyeball", eyeball), ("pupil", pupil)):
        nm = "GS5_" + key
        out[key] = bpy.data.materials.get(nm) or make()
    return out


def use(ob, mat):
    """Give the object this one material on every face."""
    me = ob.data
    me.materials.clear()
    me.materials.append(mat)
    import numpy as np
    me.polygons.foreach_set("material_index", np.zeros(len(me.polygons), np.int32))
