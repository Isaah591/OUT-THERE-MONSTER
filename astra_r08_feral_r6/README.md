# ASTRA R08 – feral rework, round 6: the original red eye, a mouth that works (for review, not final)

Two changes to round 5 and nothing else. Round 5 stays as it was in `astra_r08_feral_r5/`, round 4 in `astra_r08_feral_r4/`. Nothing in this folder replaces anything, and no Roblox version has been built.

## The eye

"The original eye" is taken to be the small glowing red one of round 4.

- **The eyeball is round 4's,** point for point, with the same iris, the same pupil, the same direction and the same material. Nothing about it was designed anew.
- **The socket is round 4's shape again:** the skull within 7 cm of the eye lies 1.8 mm from round 4's in the middle value, 19 of 20 points within 5.1 mm. The remaining difference is surface grain.
- **Gone:** the pale film, the dried strings, the torn lid, the dark eye with the crack.

## How the mouth is built now

Until round 5 the head was one closed lump, modelled with its mouth open. It could not have closed. Now it consists of parts that belong to one side or the other:

| Part | Moves | Holds |
|---|---|---|
| skull | never | the 19 upper teeth, eye, iron, rods of the head |
| lower jaw | turns as one piece about the line through its two joints | the 17 lower teeth and the tusk |
| chewing muscles and throat wall | the upper end stays with the skull, the lower end goes with the jaw | nothing; the only soft parts of the head |
| front of the neck | goes along under the chin, less and less towards the chest | – |

- **The joint:** a ball at the back end of each side of the jaw in a socket of the skull, at the corner of the mouth, like a reptile's. Both sockets were cut out along the real path of the ball.
- **The path of every tooth was cut free:** whatever stood in the way of a tooth anywhere between shut and wide open was taken out of the opposite jaw and the muscles.
- **In the Blender file:** two bones, `Head` and `Jaw`. Turning `Jaw` about its own X axis opens the mouth. 0 on the bone is the pose he is modelled in.

## Opening angles

| | angle |
|---|---|
| fully closed | 0° |
| partly open (pictures) | 17° |
| the pose he stands in, as in all rounds before | 34° |
| fully open | 43° |

**What "closed" looks like:** the long teeth slide past one another like the bars of a cage until the longest ones reach down over the edge of the lower jaw. The two jaw bones themselves do not touch, because teeth this long stand between them.

## The test

`src/g_jaw.py` opens the finished Blender file, turns the jaw bone and measures the surfaces as Blender moves them: at **44 angles, every whole degree from 0° to 43°**.

- **Cutting through one another: none, at any angle.** 16 pairs of parts were searched triangle by triangle: upper against lower teeth, teeth against their neighbours in the same jaw, upper teeth against lower jaw, muscles, rods, eye and neck, lower teeth against skull, muscles, rods, eye and neck, jaw against skull, rods and eye.
- **Counter-check, so that "none" means something:** forced 12° past shut, the same test reports nine pairs of teeth cutting one another and teeth in the opposite jaw; forced to 60°, it reports the joints running into the skull (`analysis/counter_check.json`). So it does find contact where there is some.
- **The jaw stays in its joints:** the play between ball and socket is 2.7 to 3.9 mm on his right and 4.3 to 4.9 mm on his left over the whole movement.
- **Teeth stay put and keep their shape:** every tooth is bound 100 % to one bone. No edge of skull, jaw or teeth changes its length by more than 0.001 mm, and the upper teeth do not move at all.
- **Nothing tears:** skull, jaw and muscles are closed surfaces without open edges.

| opening | cuts | closest upper to lower tooth | closest upper tooth to the jaw | closest lower tooth to the skull | play in the joint, right / left | muscles: length of 98 of 100 edges | folded triangles of the muscles (of 95,704) | neck: length of 98 of 100 edges |
|---|---|---|---|---|---|---|---|---|
| 0° | 0 | 8.1 mm | 1.8 mm | 1.9 mm | 2.7 / 4.4 mm | 0.81 to 1.22 | 106 | 0.97 to 1.45 |
| 5° | 0 | 10.8 mm | 12.8 mm | 3.2 mm | 3.0 / 4.6 mm | 0.84 to 1.18 | 66 | 0.97 to 1.37 |
| 10° | 0 | 11.5 mm | 17.3 mm | 3.4 mm | 3.5 / 4.7 mm | 0.86 to 1.15 | 33 | 0.98 to 1.30 |
| 17° | 0 | 11.7 mm | 20.5 mm | 3.1 mm | 3.9 / 4.6 mm | 0.90 to 1.10 | 4 | 0.98 to 1.21 |
| 25° | 0 | 10.3 mm | 22.8 mm | 3.5 mm | 3.8 / 4.7 mm | 0.95 to 1.05 | 0 | 0.99 to 1.11 |
| 34° | 0 | 13.6 mm | 23.2 mm | 8.8 mm | 3.7 / 4.7 mm | 1.00 to 1.00 | 0 | 1.00 to 1.00 |
| 43° | 0 | 13.2 mm | 23.5 mm | 18.5 mm | 3.0 / 4.3 mm | 0.95 to 1.06 | 0 | 0.91 to 1.02 |

All 44 angles are in `analysis/jaw.json`. Two things are grown together on purpose and are not counted as cutting: every tooth has its root in its own jaw, and the muscles run into the bone and into the neck at their ends.

**Found and repaired on the way:** two thin upper needles had no free path at any place, teeth of the two jaws crossed when the mouth shut, the chewing muscles crossed back teeth, two plates at the right joint rubbed, the front of the neck stood inside the mouth and showed as rust behind the teeth, a gap opened under the chin when the mouth shut, the neck would have slid along the bar that runs through it, and the tip of one needle came out below the shut jaw (it touched nothing, but looked as if it went through). The underside of the chin was painted in the black of the throat and looked like a hole when shut; now it is raw muscle.

## What that changed about the teeth

- **37 instead of 39 teeth:** the two thin needles without a free path are gone (30 and 21 cm, in the second row, one on each side of the middle). `analysis/teeth.json` counts 40 pieces, because three forked teeth are made of two each.
- **Three are shorter,** all at the back or in the second row: 32 to 28 cm, 32 to 27 cm and a needle from 26 to 20 cm. All others have exactly the length they had, the longest 41 cm.
- **Places and angles:** the roots moved by 2 cm in the middle value (at most 7), the teeth turned by 14° (at most 25). Shapes, thicknesses and the mix of giants, grown-wrong teeth and needles are the same.
- The tusk outside his right cheek is there as before and goes with the jaw.

## What did not change

- **Body:** body, severed arm, claws, rods and sinews are the very files of round 5. Only the end of the neck that was hidden inside the mouth is pushed back (9,932 of 1,438,833 points; 156 of them could be seen well before, from in front through the teeth).
- **Head:** same size (0.45 x 0.57 x 0.77 m), same skull, iron, rods and position.
- **Outline:** covers round 5's to 99.4 % or more in front, three-quarter, side and back view.
- **Room he needs:** 2.37 x 2.38 x 2.81 m, as before. All earlier versions are unchanged.

## Pictures

| File | Shows |
|---|---|
| `renders/1_face_red_eye.jpg` | the face by day and by torch: round 4, round 5, new |
| `renders/2_mouth_closed.jpg` | fully closed, from four directions |
| `renders/3_mouth_partly_open.jpg` | partly open |
| `renders/4_mouth_open_resting_pose.jpg` | the pose he is modelled in |
| `renders/5_mouth_fully_open.jpg` | fully open |
| `renders/6_side_opening.jpg` | teeth and jaw close up from the side, six steps of the opening |
| `renders/7_what_moves.jpg` | the same six steps with every part in one colour |
| `renders/8_by_torch.jpg` | the mouth by torchlight |
| `renders/9_whole_figure.jpg` | the whole figure beside round 5 |
| `renders/10_silhouette.jpg` | black outlines |
| `renders/11_jaw_test.jpg` | the measurements |
| `renders/jaw_movement.mp4`, `.gif` | the jaw from shut to wide open and back |

## Limits

- Still a high-detail sculpt, not a model for Roblox. The game version needs its own, simpler mesh, and this whole test has to be repeated on it: the narrowest gaps (1.8 and 1.9 mm, mouth shut) are small, and a simpler mesh can close them.
- The jaw only opens and shuts. It has no sideways movement, and the lips and cheeks have no muscles of their own.
- Only the jaw has a bone. The rest of the skeleton and the animations come after approval.
- When shut, 106 of the 95,704 triangles of the muscles fold over, deep at the back where strands are squeezed together. The sculpt is approved in the open pose, so the shut pose is the one with the most squeeze.
- When shut, the front of the neck is pulled taut under the chin: 99 of 100 edges there grow to at most 1.45 times their length, but one in a thousand passes 1.98 times and the single worst reaches 5.63 times. In the pictures no tear or smear can be seen there; on the game mesh this is the place to watch.
- The torch light only approximates the game.

## Rebuilding

`make.sh` (head, neck, Blender file in the git-ignored `work/`), `pictures.sh` (all pictures), `src/g_outline.py new`, `src/g_sheets.py` (sheets and film), `check.sh` (all measurements; needs the `embreex` package: `EMBREE=folder bash check.sh`). Teeth, eye, joints and angles are plain numbers in `src/heads.py`, the turning of the jaw is in `src/jaw.py`, cutting the paths free in `src/g_head.py`, the neck in `src/g_neck.py`, the test in `src/g_jaw.py`. The body is built by `astra_r08_feral_r5/body.sh`. The Blender file is above GitHub's limit, so it is rebuilt by these scripts and not stored here.
