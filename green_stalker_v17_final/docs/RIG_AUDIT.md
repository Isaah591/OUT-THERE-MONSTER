# Green Stalker V17 final - rig audit

Measured by `src/gs17f_audit.py` on `model/green_stalker_v17_final_game.blend` (every number: `analysis/rig_audit.json`).

## What is measured

* **Rigid pieces** - the skull, jaw, teeth, eyes and every limb segment - follow one bone each and must not stretch at all.
* **Torso skin** (with the neck and throat): no edge longer than 1.6 x or shorter than 0.45 x its rest length, and at most 4.0 cm2 of triangles turned over (V3's limits).
* **Cheek walls** - the soft wall between the jaws, which V17 C itself stretches as the mouth opens: their 99th-percentile stretch may reach 1.15 x V17 C's own + 0.1, V17 C's cheek walls being posed by V17 C's own rig at the same jaw angle.
* **Limb joints**: no flat cut face may show - at most 2.0 cm2, weighted by how open each face is to view (rays cast from every hidden triangle against the whole posed model).  The rounded knuckles may show in a bend - that is what they are for - but not at rest (at most 2.0 cm2 per joint).
* **Inside of a bend** (information): how deep one segment's surface sinks into its neighbour, as a share of the joint's section radius - rigid segments overlap in the crease, as Roblox's own R15 characters do.
* **Attachment**: each arm and leg keeps part of its shoulder / hip surface inside the torso.
* **Contact**: how much deeper than at rest a limb's surface, away from its shoulder / hip, reaches into the body (the torso, the head, the jaw) or another limb - at most 3 cm in the test poses (every contact) and in a suggested range (contact with the body).  In a sweep only the swept joint moves (on both sides at once, for the limbs), so where a limb meets another limb is listed apart: the hands hang close beside the thighs, so a leg swung out, or an arm swung in, meets the other within a few degrees unless that one moves too (as in the LeftLegOut and RightLegOut poses).

## At rest

Largest change of any rigid edge length over every pose and sweep: **0.0010 mm**.

| Joint | Section radius | Knuckle showing | Flat face showing |
|---|---|---|---|
| left elbow | 16.8 cm | 2.13 cm2 | 0.00 cm2 |
| left wrist | 17.3 cm | 0.00 cm2 | 0.00 cm2 |
| right elbow | 18.3 cm | 0.00 cm2 | 0.00 cm2 |
| right wrist | 17.8 cm | 0.00 cm2 | 0.00 cm2 |
| left knee | 18.7 cm | 0.00 cm2 | 0.00 cm2 |
| left ankle | 21.1 cm | 0.00 cm2 | 0.00 cm2 |
| right knee | 19.4 cm | 0.00 cm2 | 0.00 cm2 |
| right ankle | 18.7 cm | 0.00 cm2 | 0.00 cm2 |

Limb surface round the shoulder / hip inside the torso: LeftArm 439 cm2, RightArm 720 cm2, LeftLeg 1547 cm2, RightLeg 1430 cm2.  At rest: knuckle showing (left elbow).

## Test poses

| Pose | Shows | Torso stretch / squash | Cheek walls p99 (V17 C) | Knuckles showing cm2 | Flat face showing cm2 | Deepest overlap | Contact cm | Jaw in torso cm | Result |
|---|---|---|---|---|---|---|---|---|---|
| HeadTurnLeft | head and neck turned to the creature's left | 1.42 / 0.69 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| HeadTurnRight | head and neck turned to the creature's right | 1.43 / 0.68 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| HeadNodDown | head bowed | 1.41 / 0.77 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| HeadRaise | head raised | 1.26 / 0.71 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| HeadTilt | head tilted toward the creature's right | 1.44 / 0.56 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| JawPartlyOpen | jaw at V17 C's partly-open position (18 degrees) | 1.05 / 0.78 | 1.69 (1.59) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| JawFullyOpen | jaw at V17 C's fully-open position (40 degrees) | 1.11 / 0.57 | 2.51 (2.30) | 2 | 0.0 | 2% | +0.0 | 0.1 | clean |
| EyesLook | both eyes turned to the creature's left and down | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LeftArmForward | left arm swung forward 60 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LeftArmBack | left arm swung back 35 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LeftArmOut | left arm raised out to the side 50 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LeftElbowBend | left elbow bent 90 degrees | 1.00 / 1.00 | 1.00 (1.00) | 824 | 0.0 | 69% | +0.0 | 0.0 | clean |
| LeftWristBend | left hand (the stump) bent 40 degrees at the wrist | 1.00 / 1.00 | 1.00 (1.00) | 444 | 0.0 | 28% | +0.0 | 0.0 | clean |
| RightArmForward | right arm swung forward 60 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +2.4 | 0.0 | clean |
| RightArmBack | right arm swung back 35 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| RightArmOut | right arm raised out to the side 50 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| RightElbowBend | right elbow bent 90 degrees | 1.00 / 1.00 | 1.00 (1.00) | 922 | 0.0 | 59% | +0.0 | 0.0 | clean |
| RightWristBend | right hand (the stump) bent 40 degrees at the wrist | 1.00 / 1.00 | 1.00 (1.00) | 519 | 0.0 | 21% | +0.0 | 0.0 | clean |
| LeftLegForward | left leg swung forward 45 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LeftLegBack | left leg swung back 30 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LeftLegOut | left leg swung out to the side 25 degrees (the left arm lifted 15 degrees to clear the thigh) | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LeftKneeBend | left knee bent 80 degrees | 1.00 / 1.00 | 1.00 (1.00) | 1006 | 0.0 | 75% | +0.0 | 0.0 | clean |
| LeftAnkleBend | left foot (the plinth) tipped toe-down 25 degrees | 1.00 / 1.00 | 1.00 (1.00) | 402 | 0.0 | 25% | +0.0 | 0.0 | clean |
| RightLegForward | right leg swung forward 45 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| RightLegBack | right leg swung back 30 degrees | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| RightLegOut | right leg swung out to the side 25 degrees (the right arm lifted 15 degrees to clear the thigh) | 1.00 / 1.00 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| RightKneeBend | right knee bent 80 degrees | 1.00 / 1.00 | 1.00 (1.00) | 1016 | 0.0 | 59% | +0.0 | 0.0 | clean |
| RightAnkleBend | right foot (the plinth) tipped toe-down 25 degrees | 1.00 / 1.00 | 1.00 (1.00) | 404 | 0.0 | 20% | +0.0 | 0.0 | clean |
| TorsoBend | upper and lower torso bent forward | 1.43 / 0.62 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| TorsoTwist | upper torso turned to the creature's left at the waist | 1.46 / 0.69 | 1.00 (1.00) | 2 | 0.0 | 2% | +0.0 | 0.0 | clean |
| LungeReach | combined: lunge, reach, head turn, jaw opening | 1.33 / 0.66 | 1.99 (1.85) | 3088 | 0.0 | 61% | +0.0 | 0.0 | clean |
| CrouchMenace | combined: deep crouch, arms raised and bent, head tilted, jaw fully open | 1.46 / 0.53 | 2.51 (2.30) | 5692 | 0.0 | 77% | +0.0 | 0.0 | clean |
| StalkingStride | combined: mid-stride, arms swinging, shoulders turning | 1.24 / 0.82 | 1.23 (1.19) | 2733 | 0.0 | 57% | +0.0 | 0.0 | clean |

## Range of each joint

Each joint swept on its own (both sides together for the limbs).  **Clean**: the widest angles each way with the mesh itself sound - no flat face showing, the torso and the cheek walls within their limits, every limb attached.  **Suggested**: within the clean range, also a natural-looking angle (the natural range below, for the limbs) with no limb sinking more than 3 cm deeper than at rest into the body or another limb.  Signs as in `docs/RIG_HIERARCHY.md`: for the limbs negative x swings forward and "out" raises the limb sideways; the elbow bends with negative x, the knee with positive x, the foot tips toe-down with positive x.

| Joint | Bone(s) | Axis | Tested | Clean range | Limited by | Natural range | Suggested range | Limited by | Clear of the other limbs (at rest) |
|---|---|---|---|---|---|---|---|---|---|
| Neck turn | Neck | y | -45 .. +45 | **-40 .. +40** | -45: torso stretch; +45: torso stretch | - | **-40 .. +40** | -45: torso stretch; +45: torso stretch | -45 .. +45 |
| Neck nod | Neck | x | -40 .. +40 | **-25 .. +25** | -30: torso squash; +30: torso stretch, torso squash | - | **-25 .. +25** | -30: torso squash; +30: torso stretch, torso squash | -40 .. +40 |
| Head turn | Head | y | -45 .. +45 | **-35 .. +35** | -40: torso stretch; +40: torso stretch | - | **-35 .. +35** | -40: torso stretch; +40: torso stretch | -45 .. +45 |
| Head nod | Head | x | -40 .. +40 | **-40 .. +25** | +30: torso stretch | - | **-40 .. +25** | +30: torso stretch | -40 .. +40 |
| Head tilt | Head | z | -40 .. +40 | **-20 .. +25** | -25: torso squash; +30: torso stretch, torso squash | - | **-20 .. +25** | -25: torso squash; +30: torso stretch, torso squash | -40 .. +40 |
| Jaw open | Jaw | x | -5 .. +60 | **-5 .. +60** | - | - | **-5 .. +60** | - | -5 .. +60 |
| Waist bend | UpperTorso | x | -30 .. +45 | **-25 .. +25** | -30: torso squash; +30: torso stretch, torso squash | - | **-25 .. +25** | -30: torso squash; +30: torso stretch, torso squash | -30 .. +45 |
| Waist turn | UpperTorso | y | -45 .. +45 | **-30 .. +30** | -35: torso stretch; +35: torso stretch | - | **-30 .. +30** | -35: torso stretch; +35: torso stretch | -45 .. +45 |
| Waist side | UpperTorso | z | -30 .. +30 | **-20 .. +20** | -25: torso squash; +25: torso squash | - | **-20 .. +20** | -25: torso squash; +25: torso squash | -5 .. +5 (beyond: -10: LeftLeg into LeftArm (6.3 cm); +10: RightLeg into RightArm (5.6 cm)) |
| Pelvis bend | LowerTorso | x | -20 .. +30 | **-20 .. +30** | - | - | **-20 .. +30** | - | -20 .. +30 |
| Shoulder fore/aft | LeftUpperArm, RightUpperArm | x | -150 .. +90 | **-150 .. +90** | - | -150 .. +60 | **-120 .. +60** | -130: LeftArm into Head (3.3 cm), RightArm into Head (3.9 cm); +70: beyond a natural range | -130 .. +90 (beyond: -140: LeftArm into RightArm (4.9 cm), RightArm into LeftArm (4.6 cm)) |
| Shoulder out/in | LeftUpperArm, RightUpperArm | z | -40 .. +120 | **-40 .. +120** | - | -30 .. +120 | **-10 .. +120** | -20: LeftArm into Torso (7.2 cm), RightArm into Torso (7.5 cm) | +0 .. +120 (beyond: -10: LeftArm into LeftLeg (5.9 cm), RightArm into RightLeg (7.2 cm)) |
| Shoulder twist | LeftUpperArm, RightUpperArm | y | -90 .. +90 | **-90 .. +90** | - | -90 .. +90 | **-90 .. +90** | - | -30 .. +90 (beyond: -40: RightArm into RightLeg (3.8 cm)) |
| Elbow | LeftLowerArm, RightLowerArm | x | -160 .. +30 | **-160 .. +30** | - | -140 .. +10 | **-140 .. +10** | -150: beyond a natural range; +20: beyond a natural range | -160 .. +30 |
| Wrist | LeftHand, RightHand | x | -90 .. +90 | **-90 .. +90** | - | -70 .. +70 | **-70 .. +70** | -80: beyond a natural range; +80: beyond a natural range | -90 .. +90 |
| Hip fore/aft | LeftUpperLeg, RightUpperLeg | x | -120 .. +60 | **-120 .. +60** | - | -120 .. +30 | **-110 .. +30** | -120: LeftLeg into Torso (4.6 cm), RightLeg into Torso (4.6 cm); +40: beyond a natural range | -60 .. +60 (beyond: -70: RightLeg into LeftLeg (3.5 cm)) |
| Hip out/in | LeftUpperLeg, RightUpperLeg | z | -30 .. +80 | **-30 .. +80** | - | -20 .. +60 | **-20 .. +60** | -30: beyond a natural range; +70: beyond a natural range | +0 .. +0 (beyond: -10: LeftLeg into RightLeg (5.5 cm), RightLeg into LeftLeg (6.2 cm); +10: LeftLeg into LeftArm (3.5 cm)) |
| Knee | LeftLowerLeg, RightLowerLeg | x | -30 .. +160 | **-30 .. +160** | - | -10 .. +140 | **-10 .. +120** | -20: beyond a natural range; +130: LeftLeg into Torso (7.1 cm), RightLeg into Torso (3.7 cm) | -30 .. +160 |
| Ankle | LeftFoot, RightFoot | x | -60 .. +60 | **-60 .. +60** | - | -30 .. +50 | **-30 .. +50** | -40: beyond a natural range; +60: beyond a natural range | -60 .. +60 |
