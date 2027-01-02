# ASTRA R08, round 6: the skeleton, for approval

A copy of the Roblox model of the approved sixth round (`../astra_r08_r6_game/`) with a skeleton inside. **The model itself is untouched**: every point, face, texture coordinate and normal is the same as in that file, bit for bit. Body, head, teeth, eye, long arm and torn stump are exactly the approved ones.

Nothing is exported for Roblox yet, and there are no animations yet. Both follow once the skeleton is approved.

## Look at these

| Picture | What it shows |
|---|---|
| `renders/2_whole_body.jpg` | whole-body poses: stalking, striking, crouching, rearing up |
| `renders/3_night.jpg` | the same by torch at night, nothing brightened |
| `renders/4_jaw.jpg` | the jaw from shut to wide open, with the head still, turned, and crouching |
| `renders/1_skeleton.jpg` | the 30 bones and their names |
| `renders/5_head_and_waist.jpg`, `6_arms.jpg`, `7_legs.jpg` | one movement at a time |
| `renders/8_joints_close.jpg` | the joints up close |

The bright studio light is only for judging how he bends. It is not the light of the game. In a few pictures of a single movement the elbow or knee bends as well, so that the hand or foot stays clear of the floor.

## The skeleton

The same bone names, parents and axes as the ASTRA in the game, so his script finds `Neck`, `Head` and `Jaw` as before. Two differences, both because his body changed:

- **The short arm ends after the elbow.** It is a torn stump now, so `LeftWrist` and `LeftHand` are gone.
- **Each of the five long claws has its own bone** (`RightClaw1` to `RightClaw5`), so that the hand can spread and close. An animation that doesn't use them leaves them where they are.

The joints sit where the new body needs them, so the clips of the old ASTRA can't simply be reused. `docs/RIG_HIERARCHY.md` lists every bone, `docs/bones.csv` the numbers.

**How he bends.** His hide is torn iron lying over muscle. Iron and the flesh under it follow the same bones in the same measure, so they don't drift through one another. Skull, jaw, teeth, eye, claws and stump stay stiff; each rod moves as one piece with the flesh it sticks in.

**The jaw** turns about the hinge of the approved jaw test and moves exactly as tested there.

## What was checked

53 poses (one of them the standing pose, 48 that test one movement each, 4 whole-body poses), every joint swept on its own, and the jaw test once more.

| Check | Result |
|---|---|
| Model the same as the approved Roblox model | yes, all ten parts bit for bit |
| Poses inside every limit | 53 of 53 |
| Gap between parts | none: shared points have identical weights |
| Openings into the body, seen from 42 directions | none that matter: at most 0.07 in a thousand of the visible surface more than as he stands |
| Body parts sinking into each other in the poses | none by more than 3 mm beyond how he stands |
| Jaw, all 44 angles, moved by the full skeleton | no teeth, gums, skull, eye or rods touch |
| Jaw with head, neck and body moving, 88 tests | nothing touches, arms, chest and shoulders included |
| Teeth | 19 upper stiff on the skull, 18 lower stiff on the jaw |
| Bones per point | at most 4, weights add up to 1, nothing on `Root` |
| Blender against the separate calculation | the same to 0.001 mm |

Limits: skin between 0.45 and 1.6 times its length (all but the outermost thousandth of the edges), at most 10 cm² turned over out of about 20 m² of torn sheet, parts sinking at most 3 cm into each other. The jaw alone has its own limits, because its motion is the one you approved: with the mouth shut the throat stretches to 1.8 times its length and 11 cm² of it turn over.

`analysis/` holds every number; `src/s_check.py` repeats the checks on the Blender file.

## How far each joint goes

Within those limits, each joint on its own, in degrees from the way he stands:

| Joint | Range |
|---|---|
| Neck | turns 15 to his left, 25 to his right; 25 down, 30 up; tilts 20 to 25 |
| Head | turns 30 to his left, 25 to his right; 25 down, 30 up; tilts 25 to 35 |
| Jaw | from shut (34 less than now) to wide open (9 more than now), as approved |
| Spine and chest | together bend 70 forward, 65 back; turn 80 to 85; lean 60 |
| Long arm | forward 90, back 55; outwards 85, inwards 65; twists 70 to 80; the elbow bends 70 more than now |
| Wrist and hand of the long arm | 40 and 50 in, 65 and 50 out |
| Long claws | spread 18, close 14 without running into one another; the longest, number 3, closes 6 |
| Short arm | forward 70, back 60; outwards 75, inwards 35; the elbow bends 50 more than now |
| Right leg | forward 40 (that thigh already points forward), back 60; outwards 80; knee 55 more than now |
| Left leg | forward 60, back 75; outwards 90; knee 55 more than now |
| Ankles and toes | 45 and more each way |

That is more than walking, chasing, lunging and attacking need. Angles of neighbouring bones add up.

## Good to know

- **A sinew between the short arm and the chest shows when that arm is raised.** It belongs to the approved shape; as he stands it lies hidden behind the arm.
- **Rods can stick into the floor or a limb in poses I haven't tested.** The animations will be checked for that one by one.
- **I can't run Roblox Studio here.** The bending uses the same sums as Roblox (linear skinning, at most 4 bones per point), but it has not been seen in Studio.

## Making it again

```
python src/s_mesh.py      # reads the game model
python src/s_rig.py       # joints and weights
python src/s_build.py     # model/astra_r08_r6_rig.blend
python src/s_audit.py poses
python src/s_audit.py ranges
python src/s_jaw.py
python src/s_check.py     # checks and bone list
python src/s_shots.py whole      # and rig, night, jaw, trunk, arms, legs, close
python src/s_sheets.py
```
