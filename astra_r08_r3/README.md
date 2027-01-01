# ASTRA R08 – full refinement of the whole creature (third round, for review, not final)

The same monster, worked over from head to toe. Nothing here replaces anything: the original (`experimental_02/`) and the previous version (`astra_r08_refined/`) are untouched and stay the backups. This is the high-detail sculpt for approval, not yet a model for the game.

## What I found when I inspected the previous version from front, side, three-quarter and back

1. Every surface had the same small torn sheets, so nothing stood out; he looked covered in torn paper.
2. The torso was a plain box, the back a flat wall.
3. Both arms hung beside the chest on loose ropes instead of growing out of it.
4. The arms were straight pipes with no elbow.
5. The legs were upright posts under a skirt-like hem: too ordinary for his weight and lean.
6. The flesh looked like shiny red wire laid into slots.
7. Bolts, rivets, cables and triangular spikes looked mechanical or stuck on.
8. One orange-brown covered everything.

## What changed

- **One idea for the whole body:** a thick rusted iron shell over a body of dead muscle. Wherever the shell is open (old wounds, joints, round the rods), shell, torn rim, hollow and flesh are one closed surface. Nothing is laid on top.
- **Back and shoulders:** two shoulder blades of different size, each with its bony ridge, flanks that widen upwards, a raised shoulder on both sides, a long rent over the spine with eight half-sunk vertebrae.
- **Arms:** wide sheets of muscle now carry both arms from chest and back. Shoulder cap, elbow and a forearm that grows heavier towards its torn, hollow end. Both keep their length.
- **Torso and waist:** rib relief on the flanks, a heavier waist, a broken plate over the lower back instead of a straight hem.
- **Legs and feet:** haunches that carry the trunk, blunt jutting knees, calves, tendons behind knee and heel, open seams where he bends, broad feet with four worn toes, no two alike, with split iron nails.
- **Head:** the same blocks, sockets and mouth line; large plates instead of many small ones, the old wounds opened down to the cheek muscle, torn iron round the rods. Gums are one worn, receding ridge instead of beads.
- **Teeth:** shape unchanged. Only the colour is new: old ivory streaked along its length instead of spotted, rotten brown at the root.
- **Rust:** large plates with their own flat face, age and seams; rust that lifts off in layers near wounds, rods and seams, with quiet iron between; black, rusted and bleached stretches; old blood soaked into the iron round each wound; pits and eaten-through holes; no polished metal.
- **Removed:** bolts, rivets, cables and the triangular spikes of the previous version. They were my additions, not part of the original design.

## What stayed (measured, `analysis/`)

| | |
|---|---|
| Teeth | all 67; every tip in the same place, length unchanged |
| Rods | all 15; same places, directions and thickness (95–107 % of the original). Each sticks out at least as far as before: 101–118 % for ten of them, 125–128 % for three, 141 % for one on the skull, 149 % for the one low on the back, because the plate round them has burst open. To keep that, the tips moved outwards along their own line by about 1 cm, on three bars by 2–5 cm |
| Arms | same joints as the original: 2.34 m from shoulder joint to end on the long arm, 1.27 m on the short one |
| Outline | 91–95 % shared with the original in six views. The differences are mostly the muscle under the arms, the shoulder blades and the kneecaps |
| Loose parts | none |
| Surface | no open edges; body and head are one closed piece each |

Size of each part against the model in the game (across / front to back, middle value of seven stations, `analysis/limbs_final.json`):

| Part | Share |
|---|---|
| torso | 1.00 / 1.03 |
| long arm, upper | 1.14 / 1.04 |
| long arm, lower | 1.00 / 1.01 |
| short arm, upper | 0.95 / 1.13 |
| short arm, lower | 1.05 / 1.05 |
| right thigh | 1.12 / 1.06 |
| right shin | 0.99 / 1.14 |
| left thigh | 1.07 / 1.11 |
| left shin | 1.05 / 1.05 |
| right foot | 0.99 / 0.94 |
| left foot | 0.97 / 0.99 |

So no part is more than 6 % slimmer than in the game. The long upper arm, the depth of the short one, the thighs and the right calf are deliberately heavier. Single stations inside an open wound measure less.

## Pictures

| Sheet | Shows |
|---|---|
| `renders/1_all_sides.jpg` | front, three-quarter, side, back: in the game, previous version, new |
| `renders/2_night.jpg` | the same by torch |
| `renders/3_head_mouth.jpg` | face, mouth, side of the head |
| `renders/4_back_shoulders.jpg` | back, both shoulders, waist |
| `renders/5_legs_feet.jpg` | legs and feet |
| `renders/6_arms.jpg` | both arms |
| `renders/7_ingame_camera.jpg` | with the camera of the in-game picture |

## Limits

- The pictures come from Blender, not from Roblox Studio; the torch light only approximates the game.
- 3.6 million faces: far too heavy for the game as it is. The game version will lose the finest relief.
- Not animated yet. Joints and pose are the original's, so his skeleton should fit; the heavier shoulders and the muscle under the arms have to be tested with his eleven clips.
- No new reference picture came with this request. I worked from the in-game picture of the previous round and the reference sheets in `references/`.

## Rebuilding

`build1.sh` (forms and surface), `build2.sh` (parts, colour, Blender file in the git-ignored `work/`), `build3.sh` (surface, parts and colour again on the same forms), `final.sh` (pictures), `src/a_sheets.py`, `src/a_check.py`, `src/a_rods.py`, `src/a_limbs.py`. `build2.sh` and `a_rods.py` need the `embreex` package (`EMBREE=folder bash build2.sh` if it is not in `bvenv`). The Blender file is about 360 MB, above GitHub's limit, so it is rebuilt by these scripts and not stored here.
