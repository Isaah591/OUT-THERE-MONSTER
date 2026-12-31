# Purple Monster V5 R5: the skeleton

20 bones. "Left" and "Right" are the creature's own sides. Positions in studs in the Blender file: x to its left, y backwards, z up; the Root is on the floor at 0, 0, 0.

```
Root
  LowerTorso
    UpperTorso
      Neck
        Head
          Jaw
      LeftUpperArm
        LeftLowerArm
          LeftHand
            LeftClaw
      RightUpperArm
        RightLowerArm
          RightHand
            RightClaw
    LeftUpperLeg
      LeftLowerLeg
        LeftFoot
    RightUpperLeg
      RightLowerLeg
        RightFoot
```

| Bone | Parent | Joint (studs) | Points it moves | What it is |
|---|---|---|---|---|
| Root | - | 0.00, 0.00, 0.00 | 0 | on the floor; moves the whole creature, carries no skin |
| LowerTorso | Root | -0.02, 0.39, 4.54 | 5,875 | pelvis |
| UpperTorso | LowerTorso | -0.04, 0.25, 5.36 | 10,441 | chest, from the waist |
| Neck | UpperTorso | -0.04, -0.11, 7.25 | 4,420 | base of the neck |
| Head | Neck | 0.04, -0.61, 7.54 | 14,778 | skull, 9 upper teeth |
| Jaw | Head | 0.11, -0.77, 7.09 | 7,305 | lower jaw, 7 lower teeth; throat and cheeks follow part of the way |
| LeftUpperArm | UpperTorso | 1.21, -0.05, 7.32 | 6,684 | shoulder |
| LeftLowerArm | LeftUpperArm | 1.79, -0.84, 5.29 | 2,903 | elbow |
| LeftHand | LeftLowerArm | 2.10, -1.73, 4.16 | 3,348 | wrist; the pincer with its big claw |
| LeftClaw | LeftHand | 1.79, -2.32, 3.57 | 990 | knuckle of the small claw |
| RightUpperArm | UpperTorso | -1.48, -0.02, 7.29 | 6,004 | shoulder |
| RightLowerArm | RightUpperArm | -2.11, -0.18, 5.21 | 2,644 | elbow |
| RightHand | RightLowerArm | -2.34, -1.11, 4.32 | 4,031 | wrist; the pincer with its big claw |
| RightClaw | RightHand | -1.89, -2.14, 3.89 | 709 | knuckle of the small claw |
| LeftUpperLeg | LowerTorso | 0.70, 0.41, 4.54 | 5,320 | hip |
| LeftLowerLeg | LeftUpperLeg | 0.86, 0.18, 2.50 | 3,512 | knee |
| LeftFoot | LeftLowerLeg | 1.04, 0.45, 1.07 | 3,614 | ankle |
| RightUpperLeg | LowerTorso | -0.80, 0.41, 4.50 | 5,945 | hip |
| RightLowerLeg | RightUpperLeg | -1.02, -0.05, 2.50 | 3,869 | knee |
| RightFoot | RightLowerLeg | -1.36, -0.25, 1.07 | 3,330 | ankle |

## Which way they turn

The axes are the Green Stalker's: Y runs along the bone, X points to the creature's left.

- Arms and legs swing forward with -X. Elbows and wrists bend with -X, knees with +X.
- Arms and legs go outwards with -Z on the left, +Z on the right.
- Torso, neck and head bend forward with +X, turn to its left with +Y, tilt to its right with +Z.
- The jaw opens with +X; the toes go down with +X.
- The small claw closes with -Z on the left, +Z on the right.
