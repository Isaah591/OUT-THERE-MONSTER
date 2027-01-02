# ASTRA R08, round 6: the skeleton

30 bones. "Right" and "Left" are his own sides; the long arm is his right. Positions in studs in the Blender file: x to his left, y backwards, z up; the Root is on the floor at 0, 0, 0.

```
Root
  Pelvis
    Spine
      Chest
        Neck
          Head
            Jaw
        RightShoulder
          RightUpperArm
            RightLowerArm
              RightWrist
                RightHand
                  RightClaw1
                  RightClaw2
                  RightClaw3
                  RightClaw4
                  RightClaw5
        LeftShoulder
          LeftUpperArm
            LeftLowerArm
    RightHip
      RightUpperLeg
        RightLowerLeg
          RightFoot
            RightToes
    LeftHip
      LeftUpperLeg
        LeftLowerLeg
          LeftFoot
            LeftToes
```

| Bone | Parent | Joint (studs) | Points it moves | What it is |
|---|---|---|---|---|
| Root | - | 0.00, 0.00, 0.00 | 0 | on the floor; moves all of him, carries no skin |
| Pelvis | Root | 0.11, -0.07, 5.07 | 4,101 | pelvis |
| Spine | Pelvis | 0.04, -0.50, 5.79 | 5,707 | waist |
| Chest | Spine | 0.00, -1.21, 6.71 | 12,804 | rib cage and hump |
| Neck | Chest | -0.04, -2.21, 8.14 | 9,393 | base of the neck |
| Head | Neck | -0.11, -3.79, 8.50 | 17,331 | skull, upper teeth, eye |
| Jaw | Head | -0.20, -3.97, 7.89 | 9,298 | lower jaw and lower teeth; throat and chewing muscles follow part of the way |
| RightShoulder | Chest | -0.68, -1.96, 7.75 | 1,842 | carries the whole arm up or forwards |
| RightUpperArm | RightShoulder | -1.89, -2.46, 7.39 | 5,440 | shoulder joint |
| RightLowerArm | RightUpperArm | -3.37, -2.77, 5.36 | 3,965 | elbow |
| RightWrist | RightLowerArm | -3.70, -3.93, 3.00 | 1,740 | start of the heavy hand |
| RightHand | RightWrist | -3.74, -4.57, 2.11 | 2,002 | knuckles |
| RightClaw1 | RightHand | -3.51, -4.63, 1.34 | 203 | long claw 1, counted from his thumb side round the front |
| RightClaw2 | RightHand | -3.48, -4.73, 1.65 | 134 | long claw 2, counted from his thumb side round the front |
| RightClaw3 | RightHand | -3.81, -4.90, 1.69 | 258 | long claw 3, counted from his thumb side round the front |
| RightClaw4 | RightHand | -4.09, -4.75, 1.58 | 191 | long claw 4, counted from his thumb side round the front |
| RightClaw5 | RightHand | -3.96, -4.61, 1.15 | 74 | long claw 5, counted from his thumb side round the front |
| LeftShoulder | Chest | 0.71, -1.96, 7.93 | 2,090 | carries the whole arm up or forwards |
| LeftUpperArm | LeftShoulder | 1.93, -2.46, 7.54 | 4,772 | shoulder joint |
| LeftLowerArm | LeftUpperArm | 2.46, -1.96, 6.11 | 7,406 | elbow; ends in the torn stump |
| RightHip | Pelvis | 0.11, -0.07, 5.07 | 643 | takes a small share of the hip |
| RightUpperLeg | RightHip | -0.64, -0.11, 4.75 | 3,647 | hip joint |
| RightLowerLeg | RightUpperLeg | -0.84, -1.61, 3.18 | 4,158 | knee |
| RightFoot | RightLowerLeg | -0.89, -0.36, 1.00 | 2,263 | ankle |
| RightToes | RightFoot | -0.89, -1.21, 0.29 | 1,338 | front of the foot |
| LeftHip | Pelvis | 0.11, -0.07, 5.07 | 1,037 | takes a small share of the hip |
| LeftUpperLeg | LeftHip | 0.93, 0.21, 4.75 | 3,613 | hip joint |
| LeftLowerLeg | LeftUpperLeg | 1.30, 0.21, 3.18 | 4,682 | knee |
| LeftFoot | LeftLowerLeg | 1.66, 1.54, 1.00 | 2,158 | ankle |
| LeftToes | LeftFoot | 1.66, 0.64, 0.29 | 1,282 | front of the foot |

## Compared with the ASTRA in the game

Same names, same parents, same axes, so his script finds Neck, Head and Jaw as before. Gone: LeftWrist and LeftHand, because the short arm now ends in the stump. New: RightClaw1 to RightClaw5. The joints sit where the new body needs them, so the old clips cannot be used unchanged; new ones follow after approval.

## Which way they turn

Y runs along the bone, X points to his left.

- Arms and legs swing forward with -X. Elbows, wrist and hand bend with -X, knees with +X.
- Arms and legs go outwards with -Z on the left, +Z on the right.
- Pelvis, spine, chest, neck and head bend forward with +X. Spine and chest turn to his left with +Y. Neck and head lie almost level, so they turn to his left with -Z and tilt to his right with +Y.
- The jaw opens with +X, about the hinge of the approved jaw test. He stands 34 degrees open: -34 shuts the mouth, +9 opens it as wide as tested.
- Each long claw closes towards the middle of the hand with +X. From -18 (spread) to +14 (closed; the longest, number 3, less than half of that) they do not run into one another.
- Shoulder bones lift the arm with +X on both sides; they carry it forwards with +Z on the right, -Z on the left.
