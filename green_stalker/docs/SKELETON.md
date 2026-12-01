# Green Stalker - skeleton

40 bones in one hierarchy; every mesh (`GreenStalker_Body`, `GreenStalker_Head`,
`GreenStalker_Eyes`) is skinned to it.  "Left" and "Right" are the creature's own sides.
Source: `src/gs_parts.py` (`skeleton()`), `src/gs_game.py`; numbers: `analysis/game_model.json`.

![Rig](GreenStalker_rig_reference.png)

## Hierarchy

```
Root
    Pelvis
        Chest
            Neck
                Head
                    Jaw
                    RightEye
                    LeftEye
            LeftShoulder
                LeftUpperArm
                    LeftLowerArm
                        LeftHand
                            LeftIndex1
                                LeftIndex2
                            LeftMiddle1
                                LeftMiddle2
                            LeftRing1
                                LeftRing2
                            LeftThumb1
                                LeftThumb2
            RightShoulder
                RightUpperArm
                    RightLowerArm
                        RightHand
                            RightIndex1
                                RightIndex2
                            RightMiddle1
                                RightMiddle2
                            RightRing1
                                RightRing2
                            RightThumb1
                                RightThumb2
        LeftUpperLeg
            LeftLowerLeg
                LeftFoot
                    LeftToes
        RightUpperLeg
            RightLowerLeg
                RightFoot
                    RightToes
```

## Bones

Head (joint) position and length in **studs**, in the frame of the FBX file and of Studio after import
(X = the creature's right, Y = up, Z = toward its back: the creature faces -Z).  In Blender the same
point is at (-X, Z, Y) (Z up, the creature faces -Y).  Also as CSV: `bones.csv`.

| # | Bone | Parent | Head position (studs) | Length (studs) | Carries (its own pieces; turning it also moves everything below it) |
|---|---|---|---|---|---|
| 1 | `Root` | - | (-0.00, 0.00, 0.00) | 1.07 | nothing (no skin weight, as Roblox requires); top of the hierarchy, on the floor at the origin |
| 2 | `Pelvis` | `Root` | (-0.00, 3.32, 0.01) | 0.32 | the pelvis block; the legs hang from it |
| 3 | `Chest` | `Pelvis` | (-0.00, 3.64, 0.00) | 2.21 | the chest block with its dark cavity and the six rib planks; its rounded waist knuckle turns inside the pelvis block |
| 4 | `Neck` | `Chest` | (-0.00, 5.93, -0.07) | 0.21 | the neck post (hidden at rest; shows when the head nods) |
| 5 | `Head` | `Neck` | (-0.00, 6.14, -0.07) | 1.93 | the drum skull: staves, rim, brow plates, eye sockets, upper lip, upper gum and the 16 upper teeth |
| 6 | `Jaw` | `Head` | (-0.00, 7.00, 0.71) | 1.87 | the lower drum: chin band, lower gum and the 19 lower teeth; hinged near the back of the head |
| 7 | `RightEye` | `Head` | (0.33, 7.32, -0.62) | 0.21 | the right pupil (glowing) |
| 8 | `LeftEye` | `Head` | (-0.35, 7.36, -0.62) | 0.21 | the left pupil (glowing) |
| 9 | `LeftShoulder` | `Chest` | (-1.07, 5.79, 0.00) | 0.80 | the left shoulder cap |
| 10 | `LeftUpperArm` | `LeftShoulder` | (-1.88, 5.68, 0.00) | 1.32 | the left upper arm and its shoulder ball (turns inside the shoulder cap) |
| 11 | `LeftLowerArm` | `LeftUpperArm` | (-1.88, 4.36, 0.00) | 1.00 | the left forearm and its elbow hinge |
| 12 | `LeftHand` | `LeftLowerArm` | (-1.88, 3.36, 0.00) | 0.50 | the left palm and its wrist hinge |
| 13 | `LeftIndex1` | `LeftHand` | (-1.88, 2.86, -0.27) | 0.30 | left front finger, first segment |
| 14 | `LeftIndex2` | `LeftIndex1` | (-1.88, 2.55, -0.27) | 0.30 | left front finger, claw |
| 15 | `LeftMiddle1` | `LeftHand` | (-1.88, 2.86, 0.00) | 0.30 | left middle finger, first segment |
| 16 | `LeftMiddle2` | `LeftMiddle1` | (-1.88, 2.55, 0.00) | 0.30 | left middle finger, claw |
| 17 | `LeftRing1` | `LeftHand` | (-1.88, 2.86, 0.27) | 0.30 | left back finger, first segment |
| 18 | `LeftRing2` | `LeftRing1` | (-1.88, 2.55, 0.27) | 0.30 | left back finger, claw |
| 19 | `LeftThumb1` | `LeftHand` | (-1.88, 3.09, -0.45) | 0.30 | left thumb, first segment |
| 20 | `LeftThumb2` | `LeftThumb1` | (-1.88, 2.82, -0.58) | 0.25 | left thumb, tip |
| 21 | `RightShoulder` | `Chest` | (1.07, 5.79, 0.00) | 0.80 | the right shoulder cap |
| 22 | `RightUpperArm` | `RightShoulder` | (1.88, 5.68, 0.00) | 1.32 | the right upper arm and its shoulder ball (turns inside the shoulder cap) |
| 23 | `RightLowerArm` | `RightUpperArm` | (1.88, 4.36, 0.00) | 1.00 | the right forearm and its elbow hinge |
| 24 | `RightHand` | `RightLowerArm` | (1.88, 3.36, 0.00) | 0.50 | the right palm and its wrist hinge |
| 25 | `RightIndex1` | `RightHand` | (1.88, 2.86, -0.27) | 0.30 | right front finger, first segment |
| 26 | `RightIndex2` | `RightIndex1` | (1.88, 2.55, -0.27) | 0.30 | right front finger, claw |
| 27 | `RightMiddle1` | `RightHand` | (1.88, 2.86, 0.00) | 0.30 | right middle finger, first segment |
| 28 | `RightMiddle2` | `RightMiddle1` | (1.88, 2.55, 0.00) | 0.30 | right middle finger, claw |
| 29 | `RightRing1` | `RightHand` | (1.88, 2.86, 0.27) | 0.30 | right back finger, first segment |
| 30 | `RightRing2` | `RightRing1` | (1.88, 2.55, 0.27) | 0.30 | right back finger, claw |
| 31 | `RightThumb1` | `RightHand` | (1.88, 3.09, -0.45) | 0.30 | right thumb, first segment |
| 32 | `RightThumb2` | `RightThumb1` | (1.88, 2.82, -0.58) | 0.25 | right thumb, tip |
| 33 | `LeftUpperLeg` | `Pelvis` | (-0.68, 3.21, 0.00) | 1.43 | the left thigh and its hip ball (turns inside the pelvis block) |
| 34 | `LeftLowerLeg` | `LeftUpperLeg` | (-0.68, 1.79, 0.00) | 1.21 | the left shin and its knee hinge |
| 35 | `LeftFoot` | `LeftLowerLeg` | (-0.68, 0.57, 0.00) | 1.14 | the left foot block and its ankle ball |
| 36 | `LeftToes` | `LeftFoot` | (-0.68, 0.20, -1.07) | 0.46 | the three left toe blocks and their hinge |
| 37 | `RightUpperLeg` | `Pelvis` | (0.68, 3.21, 0.00) | 1.43 | the right thigh and its hip ball (turns inside the pelvis block) |
| 38 | `RightLowerLeg` | `RightUpperLeg` | (0.68, 1.79, 0.00) | 1.21 | the right shin and its knee hinge |
| 39 | `RightFoot` | `RightLowerLeg` | (0.68, 0.57, 0.00) | 1.14 | the right foot block and its ankle ball |
| 40 | `RightToes` | `RightFoot` | (0.68, 0.20, -1.07) | 0.46 | the three right toe blocks and their hinge |

## How the skin works

- The creature is built as an iron puppet: every piece (a block with its knuckle) follows **one bone,
  with weight 1** - so at most one bone influences any vertex (Roblox allows four), nothing is on Root,
  and nothing can stretch or fold.
- Where a piece meets its parent it ends in a **knuckle** centred on the joint and buried in the parent
  at rest: a ball at the shoulders, hips, wrists, ankles and waist, a hinge cylinder at the elbows,
  knees, fingers and toes.  A bent joint shows the knuckle turning inside the next piece instead of
  opening a gap.
- The **jaw** is the whole lower part of the drum, split along the grin's lower edge and a level line
  round the sides and back, hinged near the back of the head: opening it drops the chin and lower
  teeth while the skull stays still.
- Each **pupil** has its own bone (`LeftEye`, `RightEye`) a few centimetres behind it, so turning the
  bone moves the glow inside its socket - for a stare that follows its target.

## Conventions

- **Units**: studs (1 stud = 0.28 m).  Height 8.114 studs (2.272 m) to the top of the head's rim;
  the soles rest on Y = 0 and Root sits at the origin.
- **Rest pose**: standing straight, arms hanging at the sides, palms toward the body, the jaw closed
  (the grin as on the old model), eyes ahead.  Clips are stored as rotations from it.
- **Bone axes** (FBX primary axis Y, secondary X): every bone's local Y runs from its head to its tail;
  on every bone that is not itself sideways its local X points to the creature's left.  So:
  for a limb hanging down, +X swings it **back** (-X forward); for the chest, neck and head +X bends them
  **forward**, +Y turns them toward the creature's **left**, +Z tilts them toward its **right**; for the
  jaw +X **opens** it; for the fingers +Z curls the left hand's fingers and -Z the right hand's.  The
  two Shoulder bones run sideways and keep local Z up.
- **No leaf bones**, no IK or helper bones: the skeleton Roblox reads is exactly this one.

## Measured joint ranges

Each joint bent on its own (`src/gs_audit.py`, `analysis/joint_audit.json`).  *Clean* = no edge
stretched, no triangle distorted, and every pair of pieces that interlock at rest still interlocked
(33 joints: a pair that came apart would be a gap you could see through).
Turning any bone on its own moves only its own pieces and those below it:
yes, for all 39 bones.

| Joint | Bone | Axis | Tested (degrees) | Largest edge stretch | Result |
|---|---|---|---|---|---|
| R shoulder - swing fore/aft | `RightUpperArm` | X | -150 to +60 | 1.00 | clean |
| R shoulder - swing out/in | `RightUpperArm` | Z | -90 to +30 | 1.00 | clean |
| R elbow | `RightLowerArm` | X | -150 to +10 | 1.00 | clean |
| R wrist - flex | `RightHand` | Z | -60 to +60 | 1.00 | clean |
| R wrist - fore/aft | `RightHand` | X | -45 to +45 | 1.00 | clean |
| R index finger | `RightIndex1` | Z | -90 to +15 | 1.00 | clean |
| R fingertip | `RightMiddle2` | Z | -90 to -30 | 1.00 | clean |
| R thumb | `RightThumb1` | X | -30 to +60 | 1.00 | clean |
| R hip - swing fore/aft | `RightUpperLeg` | X | -110 to +45 | 1.00 | clean |
| R hip - swing out/in | `RightUpperLeg` | Z | -45 to +45 | 1.00 | clean |
| R knee | `RightLowerLeg` | X | +30 to +140 | 1.00 | clean |
| R ankle | `RightFoot` | X | -40 to +40 | 1.00 | clean |
| R toes | `RightToes` | X | -40 to +40 | 1.00 | clean |
| L shoulder - swing fore/aft | `LeftUpperArm` | X | -150 to +60 | 1.00 | clean |
| L shoulder - swing out/in | `LeftUpperArm` | Z | -90 to +30 | 1.00 | clean |
| L elbow | `LeftLowerArm` | X | -150 to +10 | 1.00 | clean |
| L wrist - flex | `LeftHand` | Z | -60 to +60 | 1.00 | clean |
| L wrist - fore/aft | `LeftHand` | X | -45 to +45 | 1.00 | clean |
| L index finger | `LeftIndex1` | Z | -15 to +90 | 1.00 | clean |
| L fingertip | `LeftMiddle2` | Z | +30 to +90 | 1.00 | clean |
| L thumb | `LeftThumb1` | X | -30 to +60 | 1.00 | clean |
| L hip - swing fore/aft | `LeftUpperLeg` | X | -110 to +45 | 1.00 | clean |
| L hip - swing out/in | `LeftUpperLeg` | Z | -45 to +45 | 1.00 | clean |
| L knee | `LeftLowerLeg` | X | +30 to +140 | 1.00 | clean |
| L ankle | `LeftFoot` | X | -40 to +40 | 1.00 | clean |
| L toes | `LeftToes` | X | -40 to +40 | 1.00 | clean |
| Waist bend | `Chest` | X | -30 to +45 | 1.00 | clean |
| Waist twist | `Chest` | Y | -45 to +45 | 1.00 | clean |
| Waist side | `Chest` | Z | -25 to +25 | 1.00 | clean |
| Neck nod | `Neck` | X | -30 to +30 | 1.00 | clean |
| Neck turn | `Neck` | Y | -60 to +60 | 1.00 | clean |
| Head nod | `Head` | X | -30 to +30 | 1.00 | clean |
| Head turn | `Head` | Y | -90 to +90 | 1.00 | clean |
| Head tilt | `Head` | Z | -30 to +30 | 1.00 | clean |
| Jaw open | `Jaw` | X | +10 to +40 | 1.00 | clean |
| Eyes | `LeftEye` | Z | -15 to +15 | 1.00 | clean |

The ranges are what the geometry allows without a gap; at the extremes pieces pass through each
other as real armour plates would collide (an elbow folded to 150 degrees, a thigh swung 110 forward),
so keep poses to what the creature could physically do.

## Prepared for animation

Test clips in the game file (`src/gs_anim.py`), each exported to its own FBX:

| Clip | Frames at 30 fps | Loop | Bones keyed | Ground speed (studs/s) |
|---|---|---|---|---|
| Idle | 121 (4.0 s) | yes | all | - |
| SlowWalk | 73 (2.4 s) | yes | all | 1.20 |
| HeadTrack | 181 (6.0 s) | no | Neck, Head, LeftEye, RightEye | - |
| Stare | 181 (6.0 s) | yes | all | - |
| PsychAttack | 301 (10.0 s) | no | all | - |
| JawOpen | 76 (2.5 s) | no | Jaw | - |

- **Idle** is near-total stillness: a slow breath, and the head holds its stare against it.
- **SlowWalk** is heavy and deliberate, in place; the feet stay planted (two-bone solver) and the head
  cancels the body's sway so the stare never moves.  Play it at `speed / ground speed`.
- **HeadTrack** (Neck, Head, eyes only) and **JawOpen** (Jaw only) carry curves for their own bones,
  so in Roblox they layer over any full-body clip.
- **Stare** and **PsychAttack** are starting points for the observation and psychological-attack
  animations: the slow tilt and lean, the jaw opening, the tremor, the snap back to straight.
  No gameplay logic is included.
