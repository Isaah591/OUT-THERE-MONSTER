# Purple Monster V5 R5: skeleton, for approval

A copy of R5 (`../purple_monster_v5_r5/`, the final model and colour) with a skeleton inside. **R5's shape, teeth, textures and colour are untouched**: every point, face, texture coordinate and normal in this file is the same as in R5, bit for bit.

Nothing is exported for Roblox yet, and there are no animations yet. Both follow once the skeleton is approved.

## Look at these

| Picture | What it shows |
|---|---|
| `renders/k1_skeleton.png` | the 20 bones and their names |
| `renders/k2_whole_body.png` | whole-body poses: lunging, crouching, a stalking step |
| `renders/k3_night.png` | the same by torchlight, nothing brightened |
| `renders/k4_head_waist_legs.png`, `k5_arms.png` | one joint at a time |
| `renders/k6_close.png` | the joints up close |

The pictures in bright light are only for judging the bending. The colour looks lighter there than it is.

## The skeleton

The Green Stalker's bones, names and axes, so scripts and habits carry over. Two differences:

- **No eye bones.** This creature's sockets are empty.
- **One extra bone in each hand** (`LeftClaw`, `RightClaw`): the small claw, so that the pincers can open and snap shut. If an animation doesn't use it, it simply stays where it is.

`docs/RIG_HIERARCHY.md` lists every bone; `docs/bones.csv` has the numbers.

**The skin.** The Green Stalker and ASTRA have armoured limbs cut into stiff segments. This creature has one continuous hide, so its joints bend smoothly instead, and no geometry had to be cut or added. The skull, the teeth and the big claws stay stiff.

## What was checked

48 poses (the rest pose, 43 with a single part or pair moved, 4 whole-body poses) and every joint swept on its own. Limits, the same as the Green Stalker's: skin between 0.45 and 1.6 times its length (all but the outermost thousandth of the edges), at most 4 cm² of skin turned over, parts sinking at most 3 cm into each other.

| Check | Result |
|---|---|
| Poses inside every limit | 48 of 48 |
| Gap between MeshParts | none: shared points have identical weights |
| Openings into the body, seen from 42 directions | none that aren't there at rest |
| Bones per point | at most 4, weights add up to 1, nothing on `Root` |
| Teeth | 16, each stiff on the skull or the jaw |
| Blender against the separate calculation | the same to 0.002 mm |

`analysis/` holds every number; `src/k_check.py` repeats the checks on the Blender file.

## How far each joint goes

Within the limits above, each joint on its own, in degrees from the standing pose:

| Joint | Range | What stops it |
|---|---|---|
| Neck | turns 25 each way, nods 20 each way | the skin of the throat |
| Head | turns 30 to its left, 35 to its right; 20 down, 25 up; tilts 30 to 35 | the throat; downwards the jaw meets the chest |
| Jaw | opens 20 further than now | the cheeks |
| Waist | bends 55, turns 70, leans 30 to its right, 55 to its left | skin; leaning, a hand meets the thigh |
| Shoulders | forward 70 (left), 80 (right); back 80; out 55 (left), 70 (right); in 35 (left), 15 (right); twist 55 | the armpit; inwards the arm meets the body |
| Elbows | bend 110 (left), 90 (right); straighten 50 | skin; straightened, the hand meets the leg |
| Wrists | 65 each way (left); 55 in, 45 out (right) | skin |
| Small claws | close 25 (left), 35 (right) until they touch the big claw; open 70 | the big claw |
| Hips | forward 60 (left), 55 (right); back 55; out 40; in 20 | skin; inwards the legs meet |
| Knees | bend 95 (left), 70 (right) | skin |
| Ankles | 60 each way | skin |

That is more than walking, attacking and idling need. Angles add up over several bones: neck and head together turn the head by about 55 to 60.

## Known limits

- **Arms straight up are out of reach.** Past the angles above, the skin of the armpit stretches visibly. For a high strike, use shoulder, waist and elbow together, as in "rearing up" on `k3_night.png`.
- **In some poses the seams show single dark specks**, about a pixel in a full-body picture. They are the hidden closing pieces of R5's seams, and they are as dark as a skin fold.
- **I can't run Roblox Studio here.** The bending uses the same sums as Roblox (linear skinning, up to 4 bones per point), but it has not been seen in Studio.

## Files

- `model/purple_monster_v5_r5_rig.blend`: the rigged model, in studs. Reads its textures from `../purple_monster_v5_r5/textures/`.
- `src/`: `k_mesh.py` (reads R5), `k_rig.py` (skeleton and weights), `k_pose.py` (test poses), `k_test.py`, `k_audit.py` (measurements), `k_build.py` (Blender file), `k_check.py` (checks), `k_shots.py`, `k_sheets.py` (pictures), `k_view.py` (quick clay views).

Run them in this order from `src/`, with Blender 5.0's Python module: `k_mesh`, `k_rig`, `k_build`, `k_audit poses`, `k_audit ranges`, `k_check`, `k_shots` for each sheet, `k_sheets`.
