# ASTRA R08 – feral rework (new design, for review, not final)

A new interpretation of the monster, built from nothing on the proportions he has in the game. Nothing here replaces anything: the original (`experimental_02/`), the second round (`astra_r08_refined/`) and the third round (`astra_r08_r3/`) are untouched.

## The idea

**He has outgrown his iron.** The rusted shell was once his size. The body under it kept growing, unevenly and in rage, and has burst it. Every tear follows the muscle that caused it, the iron lifts and curls away from the swelling, and bone comes through where the pressure was greatest. So the damage has a cause and a direction instead of being scattered over him.

## The head: the correction

The remark was right. I fitted a camera to the in-game screenshot and measured him: **in the game the head has only 75 % of the size it has in the files I had been working from**, and it sits a little lower and closer to the chest. All my earlier versions carried the larger head.

Against the head in the game the new one measures 1.03 across, 1.03 front to back, 1.01 high. The teeth were not scaled down with it, so they are larger for his face than before.

## What is new

- **Face:** the nose has collapsed into a raw hole, torn brows press down on both eyes, the eyes are of different size and burn deep in black sockets. The jaw hangs crooked; on his left the iron is torn off and the jawbone lies bare.
- **Mouth:** two uneven rows above and below, teeth crossing each other, some through the lip and chin.
- **Neck and shoulders:** bare muscles run from the chest and back into the jaw and skull. A hump of two unequal halves; both shoulders have split their shell; a snapped collarbone stands out on his left.
- **Chest and back:** the breastplate has burst diagonally, broken ribs stand in the opening; the spine shows through a rift down the back.
- **Long arm:** swollen forearm, split along its whole inner side, a broken forearm bone through the outside.
- **Ends of the arms:** no hands. Splintered bone, torn strips of his own iron and a bent bar have come out of the stumps. The long arm strikes with them, the short one has only stubs.
- **Legs and feet:** heavy thighs, bent knees, torn calves, broad feet; no two toes alike.
- **Iron:** overlapping, torn sheets that differ in age: black scale, old brown rust, fresh orange, ochre dust, pits, runs, and old blood below the wounds.

## What stayed (measured, `analysis/`)

| | In the game | New |
|---|---|---|
| Head, across / front to back / high | 0.50 / 0.63 / 0.83 m | 0.52 / 0.64 / 0.84 m |
| Teeth | 67 | 69 |
| Middle tooth length / longest | 216 / 291 mm | 245 / 408 mm |
| Rods | 15 | 15 |
| Long arm, shoulder joint to farthest point | 2.44 m | 2.66 m (2.34 m without the claws) |
| Short arm, the same | 1.40 m | 1.33 m (1.23 m without the claws) |
| Long against short | 1.74 | 2.00 |

- Put in order of length, every tooth is at least 4 % longer than its counterpart in the game.
- Every rod sticks out at least as far as in the game. Most stand in the same place; the one in the short arm moved by 6.5 cm with the larger shoulder, one at the end of the long arm by 12 cm, and the upper one on his right flank points about 25 degrees further down and back, because the arm muscle would cover it otherwise.
- The new outline covers 93 to 95 % of the in-game outline in front, three-quarter, side and back view, and is 16 to 32 % larger in area. Most of the difference is added bulk.
- Body and head are one closed surface each, without open edges. Teeth, rods, claws and sinews are all held; the seven neck muscles reach 15 to 39 mm into the head.

**Deliberately different:** he is heavier than in the game. Shoulders 1.88 m wide instead of 1.52 m, torso about 1.2 times as wide and 1.4 times as deep, upper arms about 1.6 times and thighs about 1.5 times as thick. The lower arms, cut square to the arm, are as thick as in the game (long 38 x 46 cm against 34 x 48, short 32 x 37 against 31 x 39). Height to the shoulders is within 3 %. The short arm is bent and carried forward instead of hanging straight. Without the claws both arms end a little earlier than in the game: the long one 10 cm, the short one 17 cm.

## Pictures

| Sheet | Shows |
|---|---|
| `renders/1_all_sides.jpg` | front, three-quarter, side, back: in the game and new |
| `renders/2_night.jpg` | the same by torch |
| `renders/3_silhouette.jpg` | the same as black outlines |
| `renders/4_head_size.jpg` | size of the head: in the game, my last version, new |
| `renders/5_face.jpg` | face, mouth, side of the head |
| `renders/6_details.jpg` | chest, shoulder, back, both arm ends, flank, feet |
| `renders/7_ingame_camera.jpg` | with the camera of the in-game picture |

"In the game" is the exported game model with its head set to the size measured in the screenshot.

## Limits

- This is a high-detail sculpt for choosing the direction, not a model for Roblox yet. 2.8 million faces; the game version will lose the finest relief.
- The pictures come from Blender. The torch light only approximates the game.
- Not rigged, not animated. The joints are close to the original's, but the short arm is bent and both arms are thicker, so the skeleton has to be fitted again and the eleven clips tested.
- The head size is measured from one screenshot; two separate fits gave 0.75 and 0.77.

## Rebuilding

`all.sh .0062 .0036` (forms, teeth, rods, claws, surface, Blender file in the git-ignored `work/`), `final.sh` (pictures), `src/g_outline.py game|new`, `src/g_sheets.py` (sheets), `check.sh` (measurements). `check.sh` also needs the `embreex` package (`EMBREE=folder bash check.sh` if it is not in `bvenv`) and the working files of the third round (`astra_r08_r3/work/`). The Blender file is about 390 MB, above GitHub's limit, so it is rebuilt by these scripts and not stored here.
