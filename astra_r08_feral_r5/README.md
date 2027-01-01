# ASTRA R08 – feral rework, round 5: teeth, eye, severed arm (for review, not final)

Three changes to the version from round 4, and nothing else. That version stays exactly as it was in `astra_r08_feral_r4/` and is the reference ("Current") in every sheet here. Nothing in this folder replaces anything, and no Roblox version has been built.

## The teeth: between the crowded mouth and the ordered one

- **The order that stays:** a few giants with room around them, one row in each jaw, the bare jaw on his left, the black throat behind everything. That is what one follows to read the mouth.
- **The abnormality that is back:** 39 teeth instead of 23 (75 two rounds ago). Between the giants stand teeth that have grown wrong: broken once and grown on at an angle, screwed round themselves, split into two points, two grown together, swollen in rings, snapped off, short ragged slabs.
- **Needles behind them:** 15 long, thin, darker ones in the gaps behind the row. They fill the mouth without covering the big ones.
- **One grows where no tooth belongs:** out of the raw cheek, down across the others.
- **Not animal teeth:** hardly any is a round, smooth cone. They have flat sides and worn edges like splinters of bone.
- **Numbers:**

| | two rounds ago | current | new |
|---|---|---|---|
| teeth | 75 | 23 | 39 |
| longest | 36 cm | 40 cm | 41 cm |
| middle length | 19 cm | 20 cm | 23 cm |
| longer than 30 cm | 5 | 5 | 7 |
| thickness at the gum | 1.7 to 5.8 cm | 3.2 to 6.6 cm | 1.9 to 6.8 cm |
| lean, middle / most | 17° / 41° | 10° / 39° | 19° / 50° |
| closer than 4 mm to another (without the lowest fifth in the gum) | 45 | 0 | 8 |

## The eye: part of the skull

- **Gone:** the red disc, the clean round pupil, the smooth round ball and the ring of flesh around it.
- **New:** an eye that has gone bad in its socket. What was left of the face has dried onto it and torn open. The opening is a ragged tear, and only through it one sees the eye: a milky, stained film with a ragged black pupil that looks straight ahead.
- **Held by the skull:** strands of dried muscle run from the edges of the tear into the bone all round, some of them grown across the eye itself, in the colours of old leather, rust and bone instead of red. Every strand ends inside the bone. The edge of the socket is uneven, cracks run from it into the bone, old blood has run down over the cheekbone, and the gap behind the cheekbone is black.
- **No light effect:** only as much light of its own as it needs to be made out in the dark.
- **A second eye to compare** (`renders/3_eye.jpg`, right column): the same socket with a narrower tear, the eye black and wet with one dull, glowing crack. Everything else about the head is the same. The pale one is used in all other pictures, because it can be made out better by torchlight and is further away from the usual glowing monster eye.
- **The price:** from a distance the pale eye catches the attention less than the red one did. Seen as a whole figure by torchlight it is a small pale spot, and the teeth take over the face.
- The other eye socket, with the rod through it, is as it was.

## The severed arm

- **Nothing sticks out any more.** The two bones that looked like fingers are gone. Both are now crushed and broken off level with the meat: hollow, with splintered edges, a side missing and dark marrow inside.
- **Meat:** the muscles fill the sleeve and are torn off bundle by bundle at different heights, with severed vessels between them, splinters of bone driven into them, and a few short rags at the lower edge.
- **Iron:** the sleeve has burst open round it in tongues and notches, lies closer to the meat than before, and has pressed scraps of rust into it.
- **Length:** 1.19 m from the shoulder joint, as before.

## What did not change

- **Body:** every point that moved by more than a tenth of a millimetre lies in the end of the short forearm. Proportions, hump, neck, posture, long arm with its claws, legs, the twelve rods in the body: identical.
- **Head:** the same skull, iron, jaw, tusk and rods, the same size (0.45 x 0.57 x 0.77 m).
- **Room he needs** with claws and rods: 2.37 x 2.38 x 2.81 m, as before.
- **Outline:** from the cameras of the sheet the black shape differs from the current one by 0.1 to 0.6 % of its area, in all four views.
- **Whole:** body, head and the piece in the cut of the arm are each one closed surface without open edges. Every tooth, rod, claw and strand is held. All earlier versions are unchanged.

## Pictures

| Sheet | Shows |
|---|---|
| `renders/1_all_sides.jpg` | front, three-quarter, side, back: in the game, current, new |
| `renders/2_teeth.jpg` | mouth and teeth from close up: two rounds ago, current, new |
| `renders/3_eye.jpg` | the eye from close up and by torchlight: current, new, the second eye |
| `renders/4_short_arm.jpg` | the severed arm from close up |
| `renders/5_head.jpg` | the head from four directions |
| `renders/6_head_neck_upper_body.jpg` | the transition from head over neck to the upper body |
| `renders/7_by_torch.jpg` | face, whole figure and stump by torchlight |
| `renders/8_silhouette.jpg` | black outlines |

"In your game" is the exported game model with its head set to the size measured in the screenshot.

## Limits

- This is a high-detail sculpt for choosing the direction, not a model for Roblox. The game version will lose the finest relief, above all in the cut of the arm and in the dried strings round the eye.
- The pictures come from Blender. The torch light only approximates the game.
- Not rigged, not animated. How far the jaw can close with these teeth has not been tested.
- The game's animations were made for a short arm with a hand. Whether any of them uses that hand still has to be checked before the game version.

## Rebuilding

`all.sh` (body, both heads, surface, one Blender file in the git-ignored `work/`), `body.sh` and `heads.sh` (only one of them), `final.sh` (pictures), `src/g_outline.py new`, `src/g_sheets.py` (sheets), `check.sh` (measurements; needs the `embreex` package: `EMBREE=folder bash check.sh`), `src/g_fit.py` (gaps between the teeth). Teeth and eye are plain numbers in `src/heads.py`, the shapes of the teeth in `src/g_teeth.py`, the stump at the end of `src/g_plan.py` and in `src/g_stump.py`. In the Blender file the head ending in `_C` has the pale eye, the one ending in `_B` the second eye. The scripts read the working files of `astra_r08_feral_r4/`, `astra_r08_feral_r3/`, `astra_r08_feral_r2/` and `astra_r08_r3/`. The Blender file is above GitHub's limit, so it is rebuilt by these scripts and not stored here.
