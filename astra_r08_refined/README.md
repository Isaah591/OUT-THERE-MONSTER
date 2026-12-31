# ASTRA R08 – refined exploration (for review, not final)

A more frightening, better finished version of the same monster. The original in `experimental_02/` is untouched and stays the backup. Nothing here is a game model yet: this is the high-detail sculpt for approval; the Roblox model (parts, textures, his existing skeleton and clips) would be rebuilt from it afterwards.

## Pictures

| Sheet | Shows |
|---|---|
| `renders/r1_front_threequarter.png` | front and three-quarter, original above, refined below, same camera and light |
| `renders/r2_side_back.png` | side and back |
| `renders/r3_night.png` | by torch at night: the model in the game today, its high-detail original, the refined version |
| `renders/r4_head_mouth.png` | face, mouth, head by torch |
| `renders/r5_details.png` | shoulder, back, arm end, waist |

## What held the original back

1. The plates were small, even, grid-aligned bricks: he read as masonry, not as rusted sheet metal.
2. Limbs were plain box beams; the long arm stood beside the chest with a gap, the waist ended in a straight hem.
3. The rods looked like smooth wooden dowels with no sign of having been driven in.
4. The exposed flesh was a set of equal, worm-like ropes; dark slabs hung like curtains in the throat.
5. The colour was one orange-brown camouflage: no bare metal, no streaks, no dirt.
6. The large back had no focus at all.
7. In the game most of the rest is lost: 24,484 triangles and about 55 texture pixels per stud on his body, against 158–192 on the Purple Monster's body and limbs (`analysis/density.json`).

## What stayed (measured, `analysis/checks.json`)

| | |
|---|---|
| Teeth | all 67, every tip in the same place, the same length and direction; only the surface is new |
| Rods | all 15, same places, directions and thickness (95–107 %); each sticks out as far as before (101–109 %; the one in the middle of the back 142 %, because the plate round it has split open), `analysis/rods.json` |
| Outline | 93–96 % shared with the original in six views |
| Mouth, eye sockets, pupils, pose, joints, the very long arm | built from the original's own numbers |
| Loose parts | none: every sinew, cable, sheet and rivet is held by the body or by a sinew that is; the skin has no open edges; no wound on the body or arms breaks through its wall (`analysis/wounds.json`) |

## What changed

- **Skin:** torn sheets of three sizes laid over one another, stiff, buckled, riveted, eaten through in places, with edges that have come away.
- **Joints between sections:** the chest and both arms are now joined by a buckled yoke; overstretched sinews and corroded cables hold the long arm, the neck and the waist; the waist is a torn edge.
- **Rods:** corroded reinforcing bar (two are pieces of pipe) with ribs, eaten necks and torn ends, lighter than the plates so that they stand out; the plate is split and rucked up where each goes in, and rust runs down below it.
- **Wounds:** burst open outwards, with taut, partly snapped sinews inside instead of ropes.
- **Back (new idea):** the plate has split along the spine and eight iron vertebrae show through.
- **Mouth:** older, grooved, stained ivory; raw, uneven gums; a dark, ringed gullet instead of the hanging slabs.
- **Arm ends:** the long arm is a torn, hollow sleeve with sinews and frayed cable inside; the short one is stove in.
- **Colour:** dark iron under rust; fresh orange only where sheets are breaking up; streaks below rods, wounds and eyes; worn steel on rubbed corners; old blood round the openings.

## Limits

- The pictures come from Blender, not from Roblox Studio. The night light is the one calibrated for the Purple Monster and is only an approximation of the game.
- 2.9 million faces: far too heavy for the game as it is. A game version will lose some of the finest relief, though much less than the present one does.
- Not animated yet. Pose and joints are the original's, so his skeleton should fit; that has to be tested after approval.

## Rebuilding

`src/r_form.py`, `src/r_headform.py`, `all.sh` (skin, parts, colour, Blender file in the git-ignored `work/`), `final.sh game|high|new`, `src/a_sheets.py`, `src/a_check.py`, `src/a_rods.py`, `src/a_wounds.py`. `all.sh`, `src/a_rods.py` and `src/a_wounds.py` need the `embreex` package (`EMBREE=folder bash all.sh` if it is not installed in `bvenv`). The Blender file is about 290 MB, above GitHub's limit, so it is rebuilt by these scripts and not stored here.
