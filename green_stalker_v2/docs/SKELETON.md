# Green Stalker v2 - skeleton

23 bones in one hierarchy; all eight meshes are skinned to it.  "Left" and "Right" are the
creature's own sides.  Source: `src/gsv2_rig.py` (`bones()`), `src/gsv2_game.py` (skin);
numbers: `analysis/game_model.json`.

![Rig](GreenStalkerV2_rig_reference.png)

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
| 2 | `Pelvis` | `Root` | (-0.00, 4.11, 0.09) | 0.61 | the lower torso and the hip blocks (the thighs' domes turn inside them); blended into Spine above |
| 3 | `Spine` | `Pelvis` | (-0.00, 4.71, 0.09) | 0.72 | the middle of the torso (blended with Pelvis below and Chest above) |
| 4 | `Chest` | `Spine` | (-0.00, 5.43, 0.04) | 1.26 | the chest, the V-shaped opening, the upper back and the collar the neck rises from |
| 5 | `Neck` | `Chest` | (-0.00, 6.64, -0.30) | 0.68 | the neck column; its domed base turns inside the torso's collar |
| 6 | `Head` | `Neck` | (-0.00, 7.25, -0.62) | 1.12 | the skull: cranium, sockets, cheekbones, upper jaw, gums, the upper teeth, the skull-base knuckle; the top of the cheek tendons |
| 7 | `Jaw` | `Head` | (-0.00, 7.24, -0.82) | 1.10 | the mandible, the lower gums and teeth, the floor of the mouth; the bottom of the cheek tendons (they stretch as it opens) |
| 8 | `LeftEye` | `Head` | (-0.31, 7.33, -1.59) | 0.18 | the left pupil (glowing); anchor for a red glow light |
| 9 | `RightEye` | `Head` | (0.31, 7.33, -1.59) | 0.18 | the right pupil (glowing); anchor for a red glow light |
| 10 | `LeftShoulder` | `Chest` | (-0.46, 6.48, 0.11) | 1.25 | the left shoulder block (the upper arm's dome turns inside it) |
| 11 | `LeftUpperArm` | `LeftShoulder` | (-1.71, 6.45, 0.12) | 1.60 | the left upper arm, its domed top and the elbow cuff |
| 12 | `LeftLowerArm` | `LeftUpperArm` | (-2.11, 4.89, 0.11) | 1.49 | the left forearm, its rounded elbow end and the wrist cuff |
| 13 | `LeftHand` | `LeftLowerArm` | (-2.21, 3.43, -0.14) | 0.97 | the left hand (a blocky mitten: fused digits, a stubby thumb) and its domed wrist |
| 14 | `RightShoulder` | `Chest` | (0.46, 6.48, 0.11) | 1.25 | the right shoulder block (the upper arm's dome turns inside it) |
| 15 | `RightUpperArm` | `RightShoulder` | (1.71, 6.45, 0.12) | 1.60 | the right upper arm, its domed top and the elbow cuff |
| 16 | `RightLowerArm` | `RightUpperArm` | (2.11, 4.89, 0.11) | 1.49 | the right forearm, its rounded elbow end and the wrist cuff |
| 17 | `RightHand` | `RightLowerArm` | (2.21, 3.43, -0.14) | 0.97 | the right hand (a blocky mitten: fused digits, a stubby thumb) and its domed wrist |
| 18 | `LeftUpperLeg` | `Pelvis` | (-0.73, 3.93, 0.11) | 1.53 | the left thigh, its domed top (inside the hip block) and the knee cuff |
| 19 | `LeftLowerLeg` | `LeftUpperLeg` | (-0.77, 2.40, 0.00) | 1.33 | the left shin, its rounded knee end and the ankle cuff |
| 20 | `LeftFoot` | `LeftLowerLeg` | (-0.77, 1.07, 0.11) | 1.18 | the left plinth foot and its domed ankle column |
| 21 | `RightUpperLeg` | `Pelvis` | (0.73, 3.93, 0.11) | 1.53 | the right thigh, its domed top (inside the hip block) and the knee cuff |
| 22 | `RightLowerLeg` | `RightUpperLeg` | (0.77, 2.40, 0.00) | 1.33 | the right shin, its rounded knee end and the ankle cuff |
| 23 | `RightFoot` | `RightLowerLeg` | (0.77, 1.07, 0.11) | 1.18 | the right plinth foot and its domed ankle column |

## Meshes and their bones

| MeshPart | Triangles | Pieces | Bones |
|---|---|---|---|
| `GreenStalker_Head` | 8,860 | Skull, TeethUpper | Head |
| `GreenStalker_Jaw` | 6,916 | Mandible, CheekTendons, TeethLower | Head, Jaw |
| `GreenStalker_Eyes` | 160 | LeftPupil, RightPupil | LeftEye, RightEye |
| `GreenStalker_Torso` | 9,494 | Torso, Neck | Chest, Neck, Pelvis, Spine |
| `GreenStalker_LeftArm` | 6,994 | LeftShoulder, LeftUpperArm, LeftLowerArm, LeftHand | LeftHand, LeftLowerArm, LeftShoulder, LeftUpperArm |
| `GreenStalker_RightArm` | 6,998 | RightShoulder, RightUpperArm, RightLowerArm, RightHand | RightHand, RightLowerArm, RightShoulder, RightUpperArm |
| `GreenStalker_LeftLeg` | 6,398 | LeftUpperLeg, LeftLowerLeg, LeftFoot | LeftFoot, LeftLowerLeg, LeftUpperLeg |
| `GreenStalker_RightLeg` | 6,400 | RightUpperLeg, RightLowerLeg, RightFoot | RightFoot, RightLowerLeg, RightUpperLeg |

## How the skin works

- **Plated limbs, rigid pieces.**  Every limb piece (shoulder block, upper arm, forearm, hand, thigh,
  shin, foot), the neck, the skull and the mandible follows **one bone with weight 1** - the plating
  never stretches or folds, and at most one bone moves any of those vertices.
- **Joints that cannot open.**  The top of each limb piece is a dome centred on its joint - a sphere
  at the shoulders, wrists, hips, ankles and neck base, a cylinder on the hinge axis at the elbows and
  knees - and it sits inside a **cuff** at the end of the piece above (the shoulder blocks, the hip
  blocks, the torso's collar, the flared ends of the upper arms, forearms, thighs and shins).  The
  dome keeps its outline whichever way the joint turns, so no gap ever opens; the cuff's lip marks the
  joint (the "structured" elbows, wrists, knees and ankles).
- **Torso: blended.**  The torso's plating is one piece skinned across `Pelvis`, `Spine` and `Chest`
  in wide, overlapping bands (pelvis below about 1.2 m, chest above about 1.6 m, spine between), so
  the spine bends as one surface with no seams; its bends are small (the stretch is measured below).
- **Jaw.**  The mandible is separate geometry on `Jaw`, hinged under the cheekbones.  The **cheek
  tendons** that close the sides of the mouth run from the skull to the jaw and are skinned from
  `Head` (top) to `Jaw` (bottom), so they stretch as the mouth opens.
- **Eyes.**  Each pupil is on its own bone (`LeftEye`, `RightEye`): turn it to let the glow drift, or
  parent a red PointLight to it for the glow in the socket.
- Nothing is skinned to `Root`; at most 2 bones influence any vertex (Roblox allows four).

## Conventions

- **Units**: studs (1 stud = 0.28 m).  Height 8.327 studs (2.332 m) to the top of the skull;
  the soles rest on Y = 0 and Root sits at the origin.
- **Rest pose** (the bind pose): standing, hunched - the head low and forward, its face turned down
  about 14 degrees toward a standing player's eyes - arms hanging a little away from the body, the
  mouth open 25 degrees.  Clips are stored as rotations from it.
- **Bone axes** (FBX primary axis Y, secondary X): every bone's local Y runs from its head to its tail;
  on every bone that is not itself sideways its local X points to the creature's left.  So: for a limb
  hanging down, +X swings it **back** (-X forward; elbows and knees: -X / +X bend them); for the spine,
  chest, neck and head +X bends them **forward**, +Y turns them toward the creature's **left**, +Z tilts
  them toward its **right**; for the jaw +X **opens** it.  The two Shoulder bones run sideways and keep
  local Z up.
- **No leaf bones**, no IK or helper bones: the skeleton Roblox reads is exactly this one.

## Measured joint ranges

Each joint bent on its own (`src/gsv2_audit.py`, `analysis/joint_audit.json`).  *Clean* = no rigid
edge stretched, no triangle folded, and every pair of pieces that interlock at rest still interlocked
(16 joints: a pair that came apart would be a gap you could see through).
The skinned torso and cheek tendons are meant to stretch: for them the table gives the range of
edge-length ratios (squash - stretch) and any triangle that turned over.  The only ones are in the
cheek tendons when the jaw opens well past its rest gape: one to three small triangles in the creases
where the cords meet the membrane behind them, inside the mouth's side walls, not visible from outside.  Turning any bone on its own moves only its own pieces and those below it:
yes, for all 22 bones.

| Joint | Bone | Axis | Tested (degrees) | Largest rigid edge stretch | Skinned squash - stretch | Result |
|---|---|---|---|---|---|---|
| R shoulder - shrug | `RightShoulder` | Z | -10 to +10 | 1.000 | - | clean |
| R shoulder - swing fore/aft | `RightUpperArm` | X | -90 to +45 | 1.000 | - | clean |
| R shoulder - swing out/in | `RightUpperArm` | Z | -10 to +45 | 1.000 | - | clean |
| R elbow | `RightLowerArm` | X | -120 to +5 | 1.000 | - | clean |
| R wrist - fore/aft | `RightHand` | X | -40 to +40 | 1.000 | - | clean |
| R wrist - side | `RightHand` | Z | -25 to +25 | 1.000 | - | clean |
| R hip - swing fore/aft | `RightUpperLeg` | X | -90 to +35 | 1.000 | - | clean |
| R hip - swing out/in | `RightUpperLeg` | Z | -10 to +30 | 1.000 | - | clean |
| R knee | `RightLowerLeg` | X | +30 to +120 | 1.000 | - | clean |
| R ankle | `RightFoot` | X | -30 to +30 | 1.000 | - | clean |
| L shoulder - shrug | `LeftShoulder` | Z | -10 to +10 | 1.000 | - | clean |
| L shoulder - swing fore/aft | `LeftUpperArm` | X | -90 to +45 | 1.000 | - | clean |
| L shoulder - swing out/in | `LeftUpperArm` | Z | -45 to +10 | 1.000 | - | clean |
| L elbow | `LeftLowerArm` | X | -120 to +5 | 1.000 | - | clean |
| L wrist - fore/aft | `LeftHand` | X | -40 to +40 | 1.000 | - | clean |
| L wrist - side | `LeftHand` | Z | -25 to +25 | 1.000 | - | clean |
| L hip - swing fore/aft | `LeftUpperLeg` | X | -90 to +35 | 1.000 | - | clean |
| L hip - swing out/in | `LeftUpperLeg` | Z | -30 to +10 | 1.000 | - | clean |
| L knee | `LeftLowerLeg` | X | +30 to +120 | 1.000 | - | clean |
| L ankle | `LeftFoot` | X | -30 to +30 | 1.000 | - | clean |
| Waist bend (spine) | `Spine` | X | -12 to +20 | 1.000 | 0.46 - 1.48 | clean |
| Chest bend | `Chest` | X | -12 to +20 | 1.000 | 0.49 - 1.47 | clean |
| Chest twist | `Chest` | Y | -10 to +10 | 1.000 | 0.75 - 1.29 | clean |
| Chest side | `Chest` | Z | -12 to +12 | 1.000 | 0.55 - 1.45 | clean |
| Neck nod | `Neck` | X | -25 to +25 | 1.000 | - | clean |
| Neck turn | `Neck` | Y | -45 to +45 | 1.000 | - | clean |
| Neck tilt | `Neck` | Z | -15 to +15 | 1.000 | - | clean |
| Head nod | `Head` | X | -25 to +25 | 1.000 | - | clean |
| Head turn | `Head` | Y | -60 to +60 | 1.000 | - | clean |
| Head tilt | `Head` | Z | -25 to +25 | 1.000 | - | clean |
| Jaw | `Jaw` | X | -10 to +28 | 1.000 | 0.83 - 1.55; 3 triangles up to 1.4 cm2 turned over | clean |
| Eyes | `LeftEye` | Z | -15 to +15 | 1.000 | - | clean |

At the extremes, plates pass through each other on the inside of the bend, as real armour plates
would collide (an elbow folded past 100 degrees, a thigh swung 90 forward).  Keep poses to what the
creature could physically do.

## Prepared for animation

Test clips in the game file (`src/gsv2_anim.py`), each exported to its own FBX:

| Clip | Frames at 30 fps | Loop | Bones keyed | Ground speed (studs/s) |
|---|---|---|---|---|
| Idle | 181 (6.0 s) | yes | all | - |
| SlowWalk | 103 (3.4 s) | yes | all | 0.73 |
| HeadTrack | 211 (7.0 s) | no | Neck, Head, LeftEye, RightEye | - |
| Stare | 181 (6.0 s) | yes | all | - |
| HeadTilt | 151 (5.0 s) | no | Neck, Head | - |
| PsychAttack | 301 (10.0 s) | no | all | - |
| JawOpen | 76 (2.5 s) | no | Jaw | - |

- **Idle**: almost complete stillness - a long, shallow breath; the head holds its stare against it.
- **SlowWalk**: unusually slow and heavy, in place.  The plinth feet stay planted (two-bone solver), the
  arms barely swing, and the head cancels the body's sway so the stare never moves.  Play it at
  `speed / ground speed`.
- **HeadTrack** (Neck, Head, eyes only), **HeadTilt** (Neck, Head only) and **JawOpen** (Jaw only)
  carry curves for their own bones, so in Roblox they layer over any full-body clip; for live tracking,
  set the Neck and Head bones' rotation from a script toward the player.
- **Stare** and **PsychAttack** are starting points for holding eye contact and for the psychological
  attack: the lean, the tilt, the jaw falling open, the tremor, the snap upright, the gape.
  No gameplay logic is included.
