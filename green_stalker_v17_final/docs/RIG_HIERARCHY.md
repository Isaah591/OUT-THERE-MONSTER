# Green Stalker V17 final - skeleton

Written by `src/gs17f_docs.py` from `analysis/game_model.json` (the numbers the build measured on the rig itself).

20 bones.  Units: studs (1 stud = 0.28 m); the creature is 8.406 studs (2.354 m) tall.  Coordinates below are Blender's (x = the creature's left, y = toward its back, z = up); in the FBX they are converted to Roblox's frame (Y up, the creature facing -Z).

"Left" and "Right" in bone names are the creature's own sides, as in Roblox's own rigs: `LeftEye` is the eye on the creature's left, which is **the right eye in a front view** of its face; `RightEye` is the left one in a front view.

```
Root
└─ LowerTorso
   ├─ UpperTorso
   │  ├─ Neck
   │  │  └─ Head
   │  │     ├─ Jaw
   │  │     ├─ LeftEye
   │  │     └─ RightEye
   │  ├─ LeftUpperArm
   │  │  └─ LeftLowerArm
   │  │     └─ LeftHand
   │  └─ RightUpperArm
   │     └─ RightLowerArm
   │        └─ RightHand
   ├─ LeftUpperLeg
   │  └─ LeftLowerLeg
   │     └─ LeftFoot
   └─ RightUpperLeg
      └─ RightLowerLeg
         └─ RightFoot
```

## Bones

| # | Bone | Parent | Joint position (studs) | Length (studs) | Carries | Turns (about the bone's own axes, degrees) |
|---|---|---|---|---|---|---|
| 1 | `Root` | - | (0.000, 0.000, 0.000) | 1.071 | nothing (no skin weight, as Roblox requires); the top of the hierarchy, on the floor at the origin | moves the whole creature (keep it still in clips) |
| 2 | `LowerTorso` | `Root` | (0.000, 0.089, 4.036) | 0.714 | the pelvis and the belly; blended into UpperTorso across the waist; the legs hang from it | X: bend forward (+) / back (-); Y: turn the hips; location: lower the body (crouch) |
| 3 | `UpperTorso` | `LowerTorso` | (0.000, 0.089, 4.750) | 2.035 | the chest, the hunched back and the shoulders; the arms and the neck hang from it | X: bend forward (+); Y: turn toward the creature's left (+); Z: lean toward its right (+) |
| 4 | `Neck` | `UpperTorso` | (0.000, -0.286, 6.750) | 0.706 | the neck (the torso skin blends UpperTorso > Neck > Head along it) | X: nod forward (+); Y: turn left (+); Z: tilt right (+) |
| 5 | `Head` | `Neck` | (0.000, -0.615, 7.374) | 1.122 | the skull with its plates and eye sockets, the upper gum and teeth, the top of the cheek walls, the top of the neck | X: nod forward (+); Y: turn left (+); Z: tilt right (+) |
| 6 | `Jaw` | `Head` | (0.000, -0.988, 7.334) | 1.179 | the lower jaw, its gum and teeth, the tongue, the bottom of the cheek walls and part of the throat | X: open (+); V17 C's own positions are +18 (partly open) and +40 (fully open) |
| 7 | `LeftEye` | `Head` | (0.197, -1.733, 7.690) | 0.179 | the creature's own left eyeball and pupil (the image's right eye in a front view), turning on the eyeball's centre | Z: look toward the creature's left (-) / right (+); X: look down (+) / up (-) |
| 8 | `RightEye` | `Head` | (-0.259, -1.728, 7.655) | 0.179 | the creature's own right eyeball and pupil (the image's left eye in a front view), turning on the eyeball's centre | Z: look toward the creature's left (-) / right (+); X: look down (+) / up (-) |
| 9 | `LeftUpperArm` | `UpperTorso` | (1.500, 0.214, 6.321) | 1.662 | the upper arm with its shoulder dome (rigid; the dome turns inside the torso like a ball joint) and a rounded elbow knuckle reaching into the forearm | X: swing forward (-) / back (+); Z: raise out to the side (- for the left arm, + for the right); Y: twist |
| 10 | `LeftLowerArm` | `LeftUpperArm` | (1.893, 0.054, 4.714) | 1.284 | the forearm, with a rounded knuckle at each end (the elbow's reaches into the upper arm, the wrist's into the hand) | X: bend the elbow (-) |
| 11 | `LeftHand` | `LeftLowerArm` | (2.021, -0.286, 3.482) | 1.016 | the blunt stump at the end of the arm, with a rounded wrist knuckle reaching into the forearm | X: bend the stump forward (-) / back (+) |
| 12 | `RightUpperArm` | `UpperTorso` | (-1.500, 0.214, 6.321) | 1.662 | the upper arm with its shoulder dome (rigid; the dome turns inside the torso like a ball joint) and a rounded elbow knuckle reaching into the forearm | X: swing forward (-) / back (+); Z: raise out to the side (- for the left arm, + for the right); Y: twist |
| 13 | `RightLowerArm` | `RightUpperArm` | (-1.893, 0.054, 4.714) | 1.284 | the forearm, with a rounded knuckle at each end (the elbow's reaches into the upper arm, the wrist's into the hand) | X: bend the elbow (-) |
| 14 | `RightHand` | `RightLowerArm` | (-2.021, -0.286, 3.482) | 1.016 | the blunt stump at the end of the arm, with a rounded wrist knuckle reaching into the forearm | X: bend the stump forward (-) / back (+) |
| 15 | `LeftUpperLeg` | `LowerTorso` | (0.607, 0.107, 3.857) | 1.660 | the thigh with its hip dome (rigid) and a rounded knee knuckle reaching into the shin | X: swing forward (-) / back (+); Z: swing out to the side (- for the left leg, + for the right) |
| 16 | `LeftLowerLeg` | `LeftUpperLeg` | (0.839, 0.043, 2.214) | 1.365 | the shin, with a rounded knuckle at each end (the knee's reaches into the thigh, the ankle's into the foot) | X: bend the knee (+) |
| 17 | `LeftFoot` | `LeftLowerLeg` | (0.952, 0.133, 0.857) | 1.201 | the plinth foot, with a rounded ankle knuckle reaching into the shin | X: tip the toe down (+) / up (-) |
| 18 | `RightUpperLeg` | `LowerTorso` | (-0.607, 0.107, 3.857) | 1.660 | the thigh with its hip dome (rigid) and a rounded knee knuckle reaching into the shin | X: swing forward (-) / back (+); Z: swing out to the side (- for the left leg, + for the right) |
| 19 | `RightLowerLeg` | `RightUpperLeg` | (-0.839, 0.043, 2.214) | 1.365 | the shin, with a rounded knuckle at each end (the knee's reaches into the thigh, the ankle's into the foot) | X: bend the knee (+) |
| 20 | `RightFoot` | `RightLowerLeg` | (-0.952, 0.133, 0.857) | 1.201 | the plinth foot, with a rounded ankle knuckle reaching into the shin | X: tip the toe down (+) / up (-) |

Every bone's local Y runs from its joint to its tail; local X points to the creature's left, square to the bone (bones that themselves run sideways keep local Z up).  So every joint bends about X: an arm or leg hanging down swings forward with -X; elbows bend with -X, knees with +X.  The bones are not connected: each has its own transform, as Roblox reads them.

## Which bones move each MeshPart

| MeshPart | Triangles | Pieces | Bones | Most bones on one vertex |
|---|---|---|---|---|
| `GreenStalkerV17_Head` | 18,892 | Skull, GumUpper, TeethUpper, LeftEyeball, RightEyeball | Head, LeftEye, RightEye | 1 |
| `GreenStalkerV17_Jaw` | 15,896 | Mandible, GumLower, TeethLower, Tongue, CheekWalls | Head, Jaw | 2 |
| `GreenStalkerV17_Eyes` | 192 | LeftPupil, RightPupil | LeftEye, RightEye | 1 |
| `GreenStalkerV17_Torso` | 9,598 | Torso | Head, Jaw, LowerTorso, Neck, UpperTorso | 4 |
| `GreenStalkerV17_LeftArm` | 16,864 | LeftUpperArm, LeftLowerArm, LeftHand | LeftHand, LeftLowerArm, LeftUpperArm | 1 |
| `GreenStalkerV17_RightArm` | 14,792 | RightUpperArm, RightLowerArm, RightHand | RightHand, RightLowerArm, RightUpperArm | 1 |
| `GreenStalkerV17_LeftLeg` | 17,270 | LeftUpperLeg, LeftLowerLeg, LeftFoot | LeftFoot, LeftLowerLeg, LeftUpperLeg | 1 |
| `GreenStalkerV17_RightLeg` | 16,632 | RightUpperLeg, RightLowerLeg, RightFoot | RightFoot, RightLowerLeg, RightUpperLeg | 1 |

How the skin works:

* **Rigid** (weight 1 on one bone, so they never stretch): the skull, the upper and lower gums and teeth, the lower jaw, the tongue, the eyeballs and pupils, and every limb segment.  Each arm is cut at the elbow and the wrist, each leg at the knee and the ankle; at every cut both segments end in a rounded knuckle, covered in the crust texture, which sits hidden inside the other segment at rest; as the joint bends, the two knuckles fill the outside of the bend - no gap, no flat cut face, no stretching (the approach of ASTRA R08 v2's armoured joints).
* **Smooth**: the torso and neck are one skin - LowerTorso blended into UpperTorso across the waist, then UpperTorso > Neck > Head up the neck - and the throat under the lower jaw follows the Jaw part of the way, so the opening jaw does not sink into it.  The cheek walls keep V17 C's own blend from the Head (top) to the Jaw (bottom).
* At most 4 bones on any vertex, every vertex weighted, weights summing to 1, nothing on Root.

## Checks made by the build

The game's Jaw bone turned as V17 C's own `Jaw_Positions` action turns V17 C's, against V17 C's rig posing the high-detail lower jaw (distance from each game vertex to the high-detail surface):

| Position | Degrees | Median | 95th percentile | Median with the opposite sign |
|---|---|---|---|---|
| Neutral | 0.0 | 0.14 mm | 0.66 mm | 0.14 mm |
| PartlyOpen | 18.0 | 0.14 mm | 0.66 mm | 87.93 mm |
| FullyOpen | 40.0 | 0.14 mm | 0.66 mm | 169.42 mm |

The fully opened jaw against the torso: without the throat following the jaw, 8 lower-jaw vertices sink up to 0.3 cm into the throat; with it, 2 vertices, up to 0.13 cm.

