# ASTRA R08 – feral rework, round 2 (for review, not final)

The feral direction with a leaner body and with the head of the monster in the game. Nothing here replaces anything: the original (`experimental_02/`) and all earlier versions, including the first feral round (`astra_r08_feral/`), are untouched. No Roblox version has been built.

## Was the head of the last round a placeholder?

No. Every part of it was finished geometry and meant as a proposal. That proposal is dropped. The new head has no placeholder parts either.

## The head

It is no longer a new design. It is built from the blocks of the original head itself: both brow slabs, the forehead and crown slabs, the square sockets, the nose wedge that dips over the lip, the cheek plates, the wavy lip line and the long jaw, in the size the head has in the game.

- **Eyes:** same place, same square black sockets. A flat, dull red iris with a small dark centre in each, his left one larger, as in the in-game screenshot. No glow around them.
- **Teeth:** all 67 stand where they stand in the game, so the rhythm is his: the big fang under the nose, the uneven gaps, the dark space in the middle, the lower row leaning in from the jaw. Each one now has a shape of its own: slightly bent, flattened, twisted or chipped, with stained roots. None is shorter than in the game, some are up to a fifth longer.
- **Gums:** one thin, dark line that closes round every root.
- **New on the head:** worn and eaten plate edges, cracks along the old seams, pitted rust, and a little more of the muscle in the open jaw hinge. Nothing that changes the face.

## The body

Big frame, lean build: wide shoulders, deep ribcage, drawn-in waist, long hard limbs.

| | In the game | Last version | New |
|---|---|---|---|
| Shoulders, width | 1.52 m | 1.88 m | **1.45 m** |
| Torso, thickness | 75 cm | 84 cm | **75 cm** |
| Upper arms (long / short) | 33 / 33 cm | 50 / 51 cm | **37 / 42 cm** |
| Lower arms (long / short) | 38 / 36 cm | 47 / 40 cm | **39 / 35 cm** |
| Thighs (right / left) | 27 / 28 cm | 44 / 45 cm | **34 / 34 cm** |
| Shins (right / left) | 31 / 31 cm | 39 / 36 cm | **31 / 30 cm** |
| Long arm, shoulder joint to farthest point | 2.44 m | 2.66 m | **2.54 m** |
| Short arm, the same | 1.40 m | 1.33 m | **1.34 m** |
| Room he needs, claws and rods included (wide / deep / high) | 2.38 / 2.39 / 2.79 m | 2.67 / 2.65 / 2.94 m | **2.37 / 2.38 / 2.81 m** |
| Head (wide / deep / high) | 0.50 / 0.63 / 0.83 m | 0.52 / 0.64 / 0.84 m | **0.48 / 0.61 / 0.81 m** |

Thickness is the diameter of a circle with the same area as a cut square to the part, middle of nine cuts (`analysis/thickness.json`).

- Hunch, forward lean, uneven shoulders, the long arm and the bent short arm have stayed.
- **He needs the same room as the monster now in the game**, to within 2 cm, claws and rods included. There are no measurements of the bungalow in this project, so that is the only thing it could be checked against.

## Damage

Fewer and clearer wounds: 17 instead of 27. Each large one shows something: ribs in the chest, spine in the back, the split along the long arm, the torn shoulder, the bare neck. Between them the iron is calmer, in larger plates, with less orange at the edges and with the brown and grey patches he has in the game.

## Checked (`analysis/`)

- Teeth: 67 in the game, 67 here. Middle length 220 mm (game 216), longest 320 mm (game 291). In order of length each is at least as long as its counterpart.
- Rods: all 15 are there and each sticks out at least as far as in the game. The three in the head stand exactly where they were. Those in the body moved with the surface: most by 2 to 7 cm, two in the flanks and one in the short arm by 9 to 11 cm, one at the end of the long arm by 15 cm. They point the way they do in the game to within 4 degrees, except the upper one on his right flank: it points 25 degrees further down and back, because the arm would cover it otherwise.
- Body and head are one closed surface each, without open edges. Teeth, rods, claws and sinews are all held, and all seven large neck muscles run into the head.
- Of what one sees of the body from twelve sides, 14 % is open flesh (last version 17.5 %), the bare neck included.
- Outline against the monster in the game, from the cameras of the sheet: the area is the same from the front (100 %), 92 % in three-quarter view, 108 % from the side and 98 % from the back. The last version had 132, 116, 127 and 129 %. The outlines overlap by 77 to 80 % (last version 67 to 76 %).
- All earlier versions are unchanged.

## Pictures

| Sheet | Shows |
|---|---|
| `renders/1_all_sides.jpg` | front, three-quarter, side, back: in the game, last version, new |
| `renders/2_head_original_and_new.jpg` | original head and new head, three views |
| `renders/3_head_by_torch.jpg` | the same by torch |
| `renders/4_mouth.jpg` | mouth and teeth, original and new |
| `renders/5_night.jpg` | all four sides by torch |
| `renders/6_silhouette.jpg` | black outlines |
| `renders/7_details.jpg` | chest, shoulder, back, flank, both arm ends, feet |
| `renders/8_ingame_camera.jpg` | with the camera of the in-game picture |

"In your game" is the exported game model with its head set to the size measured in the screenshot. The file itself has small orange points for eyes; in the front, three-quarter, head and in-game-camera pictures it wears the red irises of the screenshot, so that both heads can be compared fairly.

## Limits

- This is a high-detail sculpt for choosing the direction, not a model for Roblox. 1.9 million faces; the game version will lose the finest relief.
- The pictures come from Blender. The torch light only approximates the game.
- Not rigged, not animated. The short arm is bent and carried forward, so the skeleton has to be fitted again and the eleven clips tested.
- Head size and eye colour are taken from one screenshot.

## Rebuilding

`all.sh` (takes the original head apart, then forms, teeth, rods, claws, surface, Blender file in the git-ignored `work/`), `final.sh` (pictures), `src/g_outline.py game|new`, `src/g_sheets.py` (sheets), `check.sh` (measurements). `check.sh` also needs the `embreex` package (`EMBREE=folder bash check.sh`) and the working files of `astra_r08_r3/` and `astra_r08_feral/`. The Blender file is about 260 MB, above GitHub's limit, so it is rebuilt by these scripts and not stored here.
