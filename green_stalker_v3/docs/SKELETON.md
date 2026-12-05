# Green Stalker V3 - skeleton

23 bones in one hierarchy; all eight meshes are skinned to it.  "Left" and "Right" are the
creature's own sides.  Source: `src/gs3_rig.py` (`bones()`), `src/gs3_game.py` (skin);
numbers: `analysis/game_model.json`.

![Rig](GreenStalkerV3_rig_reference.png)

## Hierarchy

```
Root
    Pelvis
        Spine
            Chest
                Neck
                    Head
                        Jaw
                        LeftEye
                        RightEye
                LeftShoulder
                    LeftUpperArm
                        LeftLowerArm
                            LeftHand
                RightShoulder
                    RightUpperArm
                        RightLowerArm
                            RightHand
        LeftUpperLeg
            LeftLowerLeg
                LeftFoot
        RightUpperLeg
            RightLowerLeg
                RightFoot
```

## Bones

Head (joint) position and length in **studs**, in the frame of the FBX file and of Studio after import
(X = the creature's right, Y = up, Z = toward its back: the creature faces -Z).  In Blender the same
point is at (-X, Z, Y) (Z up, the creature faces -Y).  Also as CSV: `bones.csv`.

| # | Bone | Parent | Head position (studs) | Length (studs) | Carries (its own pieces; turning it also moves everything below it) |
|---|---|---|---|---|---|
| 1 | `Root` | - | (-0.00, 0.00, 0.00) | 1.07 | nothing (no skin weight, as Roblox requires); top of the hierarchy, on the floor at the origin |
| 2 | `Pelvis` | `Root` | (-0.00, 4.04, 0.09) | 0.71 | the hips and the lower torso; blended into Spine above |
| 3 | `Spine` | `Pelvis` | (-0.00, 4.75, 0.09) | 0.82 | the middle of the torso (blended with Pelvis below and Chest above) |
| 4 | `Chest` | `Spine` | (-0.00, 5.57, 0.04) | 1.22 | the chest with its V-shaped opening, the upper back and shoulders' mass; blended into the neck |
| 5 | `Neck` | `Chest` | (-0.00, 6.75, -0.29) | 0.71 | the neck (skinned along its length, Chest below, Head above) |
| 6 | `Head` | `Neck` | (-0.00, 7.37, -0.62) | 1.12 | the skull: cranium, sockets, upper jaw, gums, the upper teeth, the skull-base knuckle; the top of the neck; the top of the cheek fibres |
| 7 | `Jaw` | `Head` | (-0.00, 7.24, -0.86) | 1.25 | the mandible, the lower gums and teeth; the bottom of the cheek fibres (they stretch as it opens); part of the throat under the mandible |
| 8 | `LeftEye` | `Head` | (-0.27, 7.64, -1.74) | 0.18 | the left pupil (glowing); anchor for a red glow light |
| 9 | `RightEye` | `Head` | (0.27, 7.64, -1.74) | 0.18 | the right pupil (glowing); anchor for a red glow light |
| 10 | `LeftShoulder` | `Chest` | (-0.46, 6.50, 0.14) | 1.05 | the top of the left arm's shoulder dome (a share of it: shrugs) |
| 11 | `LeftUpperArm` | `LeftShoulder` | (-1.50, 6.32, 0.21) | 1.66 | the left upper arm (blended into the shoulder above and the forearm across the elbow) |
| 12 | `LeftLowerArm` | `LeftUpperArm` | (-1.89, 4.71, 0.05) | 1.28 | the left forearm (blended across the elbow and the wrist) |
| 13 | `LeftHand` | `LeftLowerArm` | (-2.02, 3.48, -0.29) | 1.02 | the left arm's blunt end, the stump below the wrist (no fingers) |
| 14 | `RightShoulder` | `Chest` | (0.46, 6.50, 0.14) | 1.05 | the top of the right arm's shoulder dome (a share of it: shrugs) |
| 15 | `RightUpperArm` | `RightShoulder` | (1.50, 6.32, 0.21) | 1.66 | the right upper arm (blended into the shoulder above and the forearm across the elbow) |
| 16 | `RightLowerArm` | `RightUpperArm` | (1.89, 4.71, 0.05) | 1.28 | the right forearm (blended across the elbow and the wrist) |
| 17 | `RightHand` | `RightLowerArm` | (2.02, 3.48, -0.29) | 1.02 | the right arm's blunt end, the stump below the wrist (no fingers) |
| 18 | `LeftUpperLeg` | `Pelvis` | (-0.61, 3.86, 0.11) | 1.66 | the left thigh and the hip's ball under the torso (blended across the knee) |
| 19 | `LeftLowerLeg` | `LeftUpperLeg` | (-0.84, 2.21, 0.04) | 1.51 | the left shin (blended across the knee and the ankle) |
| 20 | `LeftFoot` | `LeftLowerLeg` | (-0.96, 0.71, 0.14) | 1.13 | the left plinth foot and the ankle above it |
| 21 | `RightUpperLeg` | `Pelvis` | (0.61, 3.86, 0.11) | 1.66 | the right thigh and the hip's ball under the torso (blended across the knee) |
| 22 | `RightLowerLeg` | `RightUpperLeg` | (0.84, 2.21, 0.04) | 1.51 | the right shin (blended across the knee and the ankle) |
| 23 | `RightFoot` | `RightLowerLeg` | (0.96, 0.71, 0.14) | 1.13 | the right plinth foot and the ankle above it |

## Meshes and their bones

| MeshPart | Triangles | Pieces | Bones |
|---|---|---|---|
| `GreenStalkerV3_Head` | 8,440 | Skull, TeethUpper | Head |
| `GreenStalkerV3_Jaw` | 6,606 | Mandible, CheekFibres, TeethLower | Head, Jaw |
| `GreenStalkerV3_Eyes` | 160 | LeftPupil, RightPupil | LeftEye, RightEye |
| `GreenStalkerV3_Torso` | 9,598 | Torso | Chest, Head, Jaw, Neck, Pelvis, Spine |
| `GreenStalkerV3_LeftArm` | 7,400 | LeftArm | LeftHand, LeftLowerArm, LeftShoulder, LeftUpperArm |
| `GreenStalkerV3_RightArm` | 7,400 | RightArm | RightHand, RightLowerArm, RightShoulder, RightUpperArm |
| `GreenStalkerV3_LeftLeg` | 6,996 | LeftLeg | LeftFoot, LeftLowerLeg, LeftUpperLeg |
| `GreenStalkerV3_RightLeg` | 7,000 | RightLeg | RightFoot, RightLowerLeg, RightUpperLeg |

## How the skin works

- **Continuous limbs, smooth skin.**  Each arm and each leg is one closed MeshPart.  Its weights pass
  from bone to bone along the limb in bands centred on the joints, about as long as the limb is thick
  (0.42 m across the elbow and the knee, 0.28 m across the wrist; the foot takes the plinth, blending
  into the shin over 0.23 m above it), so a bend folds the plating smoothly with no seam or gap; the
  shoulder bone takes a share of the dome over the shoulder joint, for shrugs.  The position along the
  limb is measured between planes that bisect each joint's angle, so it stays continuous on the inside
  of a bend.  Weights come from each vertex's position along the limb's bones in the
  bind pose (`src/gs3_rig.py`).
- **Torso.**  One piece skinned across `Pelvis`, `Spine` and `Chest` in wide, overlapping bands by
  height, and up the neck from `Chest` to `Neck` to `Head` along the neck's axis, so the neck bends
  and turns as one surface into the skull.  The throat under the mandible follows `Jaw` part of the
  way (70 % at the mandible, fading out 36 cm away), so an opening jaw stretches the throat instead
  of sinking into it.  More than that would drag the upper chest whenever the head turns, since the
  jaw hangs in front of it.  Behind the hinge that share passes from `Jaw` to `Head` over 18 cm, so
  the sides of the neck and the nape do not lift and pinch as the mouth opens; a turning head moves
  them exactly as before, because the head carries the jaw.
- **Head and jaw.**  The skull and the upper teeth follow `Head` rigidly; the mandible and the lower
  teeth follow `Jaw`, hinged under the cheekbones.  The **cheek fibres** - the walls of plating and
  fibre that close the sides of the open mouth - are skinned from `Head` (top) to `Jaw` (bottom), so
  they stretch as the mouth opens and gather as it closes.
- **Eyes.**  Each pupil is on its own bone (`LeftEye`, `RightEye`): turn it to let the glow drift, or
  parent a red PointLight to it for the glow in the socket.
- Nothing is skinned to `Root`; at most 4 bones influence any vertex (Roblox allows four).

## Conventions

- **Units**: studs (1 stud = 0.28 m).  Height 8.314 studs (2.328 m) to the top of the skull;
  the soles rest on Y = 0 and Root sits at the origin.
- **Rest pose** (the bind pose): standing, hunched - the head low and thrust forward, its face turned
  a little down toward a standing player's eyes - arms hanging a little away from the body, the mouth
  open 36 degrees.  Clips are stored as rotations from it.
- **Bone axes** (FBX primary axis Y, secondary X): every bone's local Y runs from its head to its tail;
  on every bone that is not itself sideways its local X points to the creature's left.  So: for a limb
  hanging down, +X swings it **back** (-X forward; elbows and knees: -X / +X bend them); for the spine,
  chest, neck and head +X bends them **forward**, +Y turns them toward the creature's **left**, +Z tilts
  them toward its **right**; for the jaw +X **opens** it.  The two Shoulder bones run sideways and keep
  local Z up.
- **No leaf bones**, no IK or helper bones: the skeleton Roblox reads is exactly this one.

## Measured joint ranges

Each joint bent on its own (`src/gs3_audit.py`, `analysis/joint_audit.json`), measured on every
MeshPart that moves: the range of edge-length ratios (posed over rest, edges of 1 cm or more), the
triangles whose normal turned over against their own bone's rotation (and the largest one's area), and the enclosed volume of the
closed limbs and torso against the rest pose (a collapsing joint loses volume).  *Clean* = squash at
least 0.45, stretch at most 1.6, no turned-over triangle larger than
4.0 cm2 and the volume within 8 % of rest.  Turning any bone on its own moves only
the MeshParts weighted to it or to the bones below it: yes, for all 22 bones.

| Joint | Bone | Axis | Tested (degrees) | Clean through (degrees) | Squash - stretch (whole test) | Turned-over triangles | Volume (posed / rest) | Result |
|---|---|---|---|---|---|---|---|---|
| R shoulder - shrug | `RightShoulder` | Z | -10 to +10 | -10 to +10 | 1.00 - 1.00 | 0 | 1.000 - 1.000 | clean |
| R shoulder - swing fore/aft | `RightUpperArm` | X | -90 to +45 | -30 to +30 | 0.09 - 1.73 | 36 (largest 8.4 cm2) | 0.955 - 0.995 | over a limit beyond |
| R shoulder - swing out/in | `RightUpperArm` | Z | -10 to +45 | -10 to +45 | 0.51 - 1.40 | 0 | 0.985 - 1.000 | clean |
| R elbow | `RightLowerArm` | X | -110 to +5 | -30 to +5 | 0.04 - 1.76 | 85 (largest 15.9 cm2) | 0.925 - 0.999 | over a limit beyond |
| R wrist - fore/aft | `RightHand` | X | -40 to +40 | -20 to +20 | 0.25 - 1.67 | 0 | 0.988 - 0.999 | over a limit beyond |
| R wrist - side | `RightHand` | Z | -25 to +25 | -25 to +25 | 0.59 - 1.36 | 0 | 0.995 - 0.998 | clean |
| R hip - swing fore/aft | `RightUpperLeg` | X | -90 to +35 | -90 to +35 | 1.00 - 1.00 | 0 | 1.000 - 1.000 | clean |
| R hip - swing out/in | `RightUpperLeg` | Z | -10 to +30 | -10 to +30 | 1.00 - 1.00 | 0 | 1.000 - 1.000 | clean |
| R knee | `RightLowerLeg` | X | +30 to +110 | 0 to +30 | 0.06 - 1.86 | 155 (largest 13.9 cm2) | 0.935 - 0.993 | over a limit beyond |
| R ankle | `RightFoot` | X | -30 to +30 | -15 to +15 | 0.31 - 1.69 | 0 | 0.984 - 1.008 | over a limit beyond |
| L shoulder - shrug | `LeftShoulder` | Z | -10 to +10 | -10 to +10 | 1.00 - 1.00 | 0 | 1.000 - 1.000 | clean |
| L shoulder - swing fore/aft | `LeftUpperArm` | X | -90 to +45 | -30 to +30 | 0.09 - 1.64 | 33 (largest 6.0 cm2) | 0.948 - 0.993 | over a limit beyond |
| L shoulder - swing out/in | `LeftUpperArm` | Z | -45 to +10 | -45 to +10 | 0.50 - 1.33 | 0 | 0.984 - 0.999 | clean |
| L elbow | `LeftLowerArm` | X | -110 to +5 | -30 to +5 | 0.11 - 1.65 | 95 (largest 11.0 cm2) | 0.929 - 1.000 | over a limit beyond |
| L wrist - fore/aft | `LeftHand` | X | -40 to +40 | -20 to +20 | 0.28 - 1.64 | 0 | 0.991 - 0.998 | over a limit beyond |
| L wrist - side | `LeftHand` | Z | -25 to +25 | -25 to +25 | 0.59 - 1.38 | 0 | 0.995 - 0.999 | clean |
| L hip - swing fore/aft | `LeftUpperLeg` | X | -90 to +35 | -90 to +35 | 1.00 - 1.00 | 0 | 1.000 - 1.000 | clean |
| L hip - swing out/in | `LeftUpperLeg` | Z | -30 to +10 | -30 to +10 | 1.00 - 1.00 | 0 | 1.000 - 1.000 | clean |
| L knee | `LeftLowerLeg` | X | +30 to +110 | 0 to +30 | 0.07 - 1.83 | 164 (largest 11.5 cm2) | 0.944 - 0.996 | over a limit beyond |
| L ankle | `LeftFoot` | X | -30 to +30 | -15 to +15 | 0.20 - 1.77 | 1 (largest 0.2 cm2) | 0.992 - 1.001 | over a limit beyond |
| Waist bend (spine) | `Spine` | X | -12 to +20 | -12 to +12 | 0.42 - 1.62 | 1 (largest 0.2 cm2) | 0.996 - 1.004 | over a limit beyond |
| Chest bend | `Chest` | X | -12 to +20 | -12 to +12 | 0.41 - 1.65 | 1 (largest 0.8 cm2) | 0.994 - 1.007 | over a limit beyond |
| Chest twist | `Chest` | Y | -10 to +10 | -10 to +10 | 0.80 - 1.24 | 0 | 0.999 - 1.000 | clean |
| Chest side | `Chest` | Z | -12 to +12 | -12 to +12 | 0.64 - 1.35 | 1 (largest 0.8 cm2) | 0.997 - 1.001 | clean |
| Neck nod | `Neck` | X | -25 to +25 | -25 to +25 | 0.59 - 1.43 | 0 | 0.989 - 1.000 | clean |
| Neck turn | `Neck` | Y | -45 to +45 | -20 to +20 | 0.46 - 1.77 | 1 (largest 1.5 cm2) | 0.959 - 0.992 | over a limit beyond |
| Neck tilt | `Neck` | Z | -15 to +15 | -15 to +15 | 0.73 - 1.29 | 0 | 0.997 - 0.998 | clean |
| Head nod | `Head` | X | -25 to +25 | -25 to +25 | 0.49 - 1.53 | 1 (largest 1.5 cm2) | 0.959 - 1.036 | clean |
| Head turn | `Head` | Y | -60 to +60 | -30 to +30 | 0.09 - 1.85 | 11 (largest 11.7 cm2) | 0.936 - 0.984 | over a limit beyond |
| Head tilt | `Head` | Z | -25 to +25 | -25 to +25 | 0.58 - 1.45 | 3 (largest 1.1 cm2) | 0.997 - 1.000 | clean |
| Jaw | `Jaw` | X | -20 to +20 | -20 to +20 | 0.63 - 1.38 | 2 (largest 0.4 cm2) | 0.960 - 1.040 | clean |
| Eyes | `LeftEye` | Z | -15 to +15 | -15 to +15 | 1.00 - 1.00 | 0 | - | clean |

A smoothly skinned joint creases on the inside of a deep bend: past the clean range the plating there
compresses and small triangles can fold into the crease (the elbow at -90 and the knee at +90, for
example).  Keep poses inside the clean ranges; the clips below do.

**The clips, frame by frame.**  Every second frame of every clip, all MeshParts measured against the
same limits, with all the joints moving together as the clips move them:

| Clip | Frames checked | Squash - stretch | Volume (posed / rest) | Jaw vertices inside the torso (deepest) | Result |
|---|---|---|---|---|---|
| Idle | 91 | 0.98 - 1.02 | 0.998 - 1.000 | 0 | clean on every frame |
| SlowWalk | 52 | 0.46 - 1.53 | 0.982 - 1.004 | 0 | clean on every frame |
| HeadTrack | 106 | 0.57 - 1.48 | 0.980 - 1.019 | 11 (1.1 cm) | clean on every frame |
| Stare | 91 | 0.93 - 1.10 | 0.997 - 1.000 | 0 | clean on every frame |
| HeadTilt | 76 | 0.73 - 1.30 | 0.996 - 1.000 | 2 (0.6 cm) | clean on every frame |
| PsychAttack | 151 | 0.60 - 1.38 | 0.982 - 1.002 | 9 (1.3 cm) | clean on every frame |
| JawOpen | 38 | 0.72 - 1.26 | 0.970 - 1.000 | 16 (0.9 cm) | clean on every frame |

**The jaw against the throat.**  The throat follows the jaw part of the way, so the opening jaw
stretches it rather than sinking into it.  Jaw vertices that were outside the torso at rest and end
up more than 5 mm inside it: jaw -20 degrees (16 open) - 0 of 3,347; jaw +10 degrees (46 open) - 4 of 3,347, the deepest 0.6 cm; jaw +16 degrees (52 open) - 20 of 3,347, the deepest 1.0 cm; jaw +20 degrees (56 open) - 33 of 3,347, the deepest 1.3 cm.

## Prepared for animation

Test clips in the game file (`src/gs3_anim.py`), each exported to its own FBX:

| Clip | Frames at 30 fps | Loop | Bones keyed | Ground speed (studs/s) |
|---|---|---|---|---|
| Idle | 181 (6.0 s) | yes | all | - |
| SlowWalk | 103 (3.4 s) | yes | all | 0.48 |
| HeadTrack | 211 (7.0 s) | no | Neck, Head, LeftEye, RightEye | - |
| Stare | 181 (6.0 s) | yes | all | - |
| HeadTilt | 151 (5.0 s) | no | Neck, Head | - |
| PsychAttack | 301 (10.0 s) | no | all | - |
| JawOpen | 76 (2.5 s) | no | Jaw | - |

- **Idle**: almost complete stillness - a long, shallow breath; the head holds its stare against it.
- **SlowWalk**: unusually slow and heavy, in place: short, low, flat-footed steps.  The plinth feet stay
  planted (two-bone solver), the arms barely swing, and the head cancels the body's sway so the stare
  never moves.  Play it at
  `speed / ground speed`.
- **HeadTrack** (Neck, Head, eyes only), **HeadTilt** (Neck, Head only) and **JawOpen** (Jaw only)
  carry curves for their own bones, so in Roblox they layer over any full-body clip; for live tracking,
  set the Neck and Head bones' rotation from a script toward the player.
- **Stare** and **PsychAttack** are starting points for holding eye contact and for the psychological
  attack: the lean, the tilt, the jaw falling open, the tremor, the snap upright, the gape.
  No gameplay logic is included.
