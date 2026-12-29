# Purple Monster V5: grotesque teeth, four variations (proposal, not approved yet)

Four sets of malformed teeth, each on its own **copy** of the corrected face. Nothing here has been applied to the game model: there is no new Roblox file, no new texture and no new download.

**Your backup.** The corrected version you accepted is `purple_monster_v5_face/` (commit cdd3860). It has not been touched, and its Roblox file, textures and ZIP are still the current ones. The clean fang proposal you rejected (`purple_monster_v5_teeth/`) was not used for these.

## Starting point

Every tooth uses the shape of the original teeth: a thick, worn crown over a narrower root, uneven all round, broken off at a slant. In all four sets the main teeth still stand about where the originals stand. What is new is what went wrong with them: they grow along crooked paths, twist, press against each other, chip, crack, split, rot or fuse.

| | Idea | Teeth | Showing, shortest to longest | Thickness |
|---|---|---|---|---|
| Original | | 14 | 12 to 58 mm | 17 to 24 mm |
| **A: Overgrown** | The original teeth never stopped growing. Long ones bend and wander off in different directions, small ones are pushed in behind | 18 | 17 to 75 mm | 11 to 25 mm |
| **B: Crowded** | Too many teeth for the jaw, in two rows. Blunt, chipped slabs turned and pressed over each other | 27 | 17 to 64 mm | 12 to 21 mm |
| **C: Broken** | Snapped, split and rotten. Splintered stumps, with a few long survivors | 16 | 15 to 76 mm | 12 to 23 mm |
| **D: Malformed** | Teeth grown together, one lying sideways, others bent the wrong way | 17 | 18 to 66 mm | 13 to 23 mm |

The creature is 2.41 m tall. In every set only a few teeth are long; left and right never match.

Colour is the same dirty ivory in all four: yellowed and mottled, brown in the grooves and near the gum, almost black where a tooth is rotten, dull instead of polished. The flesh colour creeps up the roots unevenly, as on the original.

## What stayed the same

Checked against the corrected version, point for point, for each of the four:

- About 99.66 % of its points are in exactly the same place. The rest are the old teeth and the gum directly round them. The gum is drawn up a little round the new roots.
- Skull, brow and the three eye sockets: not one point exchanged.
- Outline from the front and back: identical. From the side it differs by at most 0.42 % of the head's outline, which is teeth showing in the open mouth.
- No open edges. With the teeth taken out, the new gum has no hole or pit. Surfaces seen from behind (the cause of the earlier holes): 2 to 3 mm² a view, like the corrected version.
- Every tooth is rooted in the gum. Teeth press against each other but do not run through each other: the deepest contact is 0.4 mm, at a handful of points.

## Pictures (`renders/`)

- `0_overview_night.png`: original and all four, close-up and full face by hand torch
- `0_overview_day.png`: the same close-up in daylight
- `A_overgrown.png`, `B_crowded.png`, `C_broken.png`, `D_malformed.png`: each one under the original, by hand torch, front, full face and from both sides

Every picture on a sheet uses the same light, and each column the same camera. They show the detailed sculpt with the colours and shine of the Roblox version, not a Roblox file.

## After approval

The chosen teeth go into the game model (head and jaw rebuilt with new textures, all import checks repeated) under a new file name. Then the rig. Single teeth can be mixed between variations, or changed one by one.

## Files

- `model/teeth_A.npz.xz` to `teeth_D.npz.xz`: each variation as a difference to the corrected sculpt. `python src/patch.py restore A OUT.npz` brings back the complete sculpt; checked identical.
- `src/run.sh`: builds everything again from the corrected sculpt; checked identical.
- `src/sets.py`: the four tables, one line per tooth (place, thickness, path, twist, chips, cracks, splits, decay). `src/grow.py` grows the teeth, `src/join.py` sets them in, `src/check_teeth.py` checks roots and overlaps.
