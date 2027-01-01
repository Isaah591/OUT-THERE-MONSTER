# ASTRA R08 – feral rework, round 4: head C put in order, the short arm cut off (for review, not final)

A refinement of head C, the wrung skull, from round 3. The current C stays exactly as it was in `astra_r08_feral_r3/` and is the reference in every sheet here. Nothing in this folder replaces anything, and no Roblox version has been built.

## The head

Kept from C: the twist of skull against jaw, the rod through the right eye, the single bare staring eye on the left, the nose blade, the fan of teeth that leans out on his left, the giant tusk outside his right cheek, the size and the place on the neck.

What made it messy was that iron, flesh, bone and 75 teeth lay over each other everywhere. Now every part has its place:

- **His right half still wears the iron:** brow, lip guard, cheek guard, jaw plates. Few pieces with one clear outline each.
- **His left half is the bare skull:** eye socket, cheekbone, upper jaw, lower jaw with its rear branch. One can follow it from the temple to the chin.
- **Between them the flesh:** a raw strip between cheekbone and teeth, the temple muscle as one fan, the chewing muscle with its front bundle torn in two, torn flesh along the lower jaw and across the broken chin.
- **The bone is old, not clean:** stained by rust, cracked, pitted, dark in the hollows, and duller than the teeth so that the two no longer run together.

## The teeth

- **One row in each jaw, every tooth in its own place:** a socket of bone on the bare side, gum under the iron on the other. In the current C short teeth, an inner row and teeth breaking through the cheek stood in front of and behind each other.
- **23 instead of 75**, and the long ones are still there: five are longer than 30 cm, as in the current C, and the longest grew from 36 to 40 cm.
- **Fewer long ones in number, not in reach:** the middle length is 20 cm (before 19), and 12 are longer than 20 cm instead of 32.
- **No two alike:** sabres, hooks, blades, twisted, chipped and snapped-off ones, one with a second point. Giants stand next to stumps, so it is not a neat row.
- **Space between them:** in the current C 66 of 75 teeth touched another one or came closer than 4 mm. Now it is 2 of 23.
- **Black behind them:** the throat is a dark wall close behind the teeth, so each one stands out against it.

## The short arm

- The hand and its claws are gone. The forearm has been hacked through, and the cut faces forwards, so it is visible from the front and from three-quarter.
- **In the cut:** two forearm bones, splintered and sticking out at different lengths, with the marrow open; the muscles around them, each torn off at its own length; a few sinews hanging down.
- **Around it:** the iron sleeve has burst in tongues and notches, with dried blood that thins out up the forearm.
- **Length:** measured from the shoulder joint the arm is 1.19 m long. Before it was 1.21 m without its claws and 1.34 m with them. The long arm is unchanged at 2.54 m with its claws, so the difference between the two is a little greater than before, by the length of the claws that are gone.

## What did not change

- **Body:** every point that moved by more than a tenth of a millimetre lies in the end of the short forearm. Proportions, hump, neck, posture, long arm with its claws, legs, the twelve rods in the body: identical to the current C.
- **Head size:** 0.45 x 0.57 x 0.77 m (current C 0.46 x 0.58 x 0.78, in the game 0.50 x 0.63 x 0.83). Still slightly smaller than in the game.
- **Room he needs** with claws and rods: 2.37 x 2.38 x 2.81 m, as before.
- **Rods:** 15, as in the game, three of them in the head.
- **Open flesh:** 13.5 % of what one sees of the body (current C 13.0 %); the difference is the stump.
- **Outline:** from the cameras of the sheet his area is within 2 % of the current C in all four views.
- **Whole:** body and head are each one closed surface without open edges. Every tooth, rod, claw and strand is held. All earlier versions are unchanged.

## Pictures

| Sheet | Shows |
|---|---|
| `renders/1_all_sides.jpg` | front, three-quarter, side, back: in the game, current C, refined C |
| `renders/2_head.jpg` | the head from four directions, current C and refined |
| `renders/3_teeth.jpg` | mouth and teeth from close up |
| `renders/4_short_arm.jpg` | the severed arm from close up, and how it was |
| `renders/5_both_arms.jpg` | both arms from the front |
| `renders/6_head_neck_upper_body.jpg` | the transition from head over neck to the upper body |
| `renders/7_by_torch.jpg` | face, whole figure and stump by torchlight |
| `renders/8_silhouette.jpg` | black outlines |

"In your game" is the exported game model with its head set to the size measured in the screenshot.

## Limits

- This is a high-detail sculpt for choosing the direction, not a model for Roblox. The game version will lose the finest relief.
- The pictures come from Blender. The torch light only approximates the game.
- Not rigged, not animated. How far the jaw can close with these teeth has not been tested.
- The game's animations were made for a short arm with a hand. Whether any of them uses that hand still has to be checked before the game version.

## Rebuilding

`all.sh` (body, head, surface, one Blender file in the git-ignored `work/`), `body.sh` and `heads.sh` (only one of them), `cur.sh` and `final.sh` (pictures), `src/g_outline.py cur|new`, `src/g_sheets.py` (sheets), `check.sh` (measurements; needs the `embreex` package: `EMBREE=folder bash check.sh`), `src/g_fit.py` (gaps between the teeth). The head is plain numbers in `src/heads.py`, the stump is at the end of `src/g_plan.py`. The scripts read the working files of `astra_r08_feral_r3/`, `astra_r08_feral_r2/` and `astra_r08_r3/`. The Blender file is above GitHub's limit, so it is rebuilt by these scripts and not stored here.
