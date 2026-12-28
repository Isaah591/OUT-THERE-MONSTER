"""Shutter close calls: sizes of the reference scene.  Everything here is in IN-GAME studs (1 Blender unit = 1 stud).

The rig faces -y and its Root is at the origin, so "ahead" = -y.  The V17 FBX is NOT scaled: shoulder joints 6.321, eyes 7.672 studs.
In the game the model is 1.238 x that: 7.826 and 9.498 (asked for: 7.8 and 9.5).  SCALE is therefore applied once, on the
armature OBJECT of the reference scene only; bones, mesh and poses keep the FBX's own size.
"""
SCALE = 1.238
SHUTTER_W, SHUTTER_H, SHUTTER_T = 9.25, 10.3, 1.1
SHUTTER_AHEAD = 3.0                                              # Root to the shutter's centre
OUTER, INNER = SHUTTER_AHEAD - SHUTTER_T / 2, SHUTTER_AHEAD + SHUTTER_T / 2      # the monster's face of it, the player's
OPENING = 8.1
WALL_T = 2.0                                                     # NOT CONFIRMED: a rough guide, centred on the shutter
CAM_AHEAD, CAM_Z = SHUTTER_AHEAD + 5.0, 4.5                      # the player: 5 studs from the shutter, eyes at 4.5
CAM_FOV = 70.0                                                   # vertical, Roblox's default
CLOSED = 0.1                                                     # the brief's height of the shutter when it is shut
JUMP_BACK = 1.5                                                  # for the jumpscare, monster and camera stand this much further from the door: he is then clear of the wall, and the picture is the approved one
