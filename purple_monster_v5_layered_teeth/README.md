# Purple Monster V5: layers of teeth (experiment, not approved yet)

Four ways to put more teeth **behind** the outer row, each on its own **copy** of the same creature. Only the tooth arrangement differs. Nothing here has been applied: there is no new Roblox file, no new texture and no new download.

**Your backups, all unchanged.** The mouth with the outer row only is `purple_monster_v5_predator_teeth/` (commit 343cc04). The current Roblox model is `purple_monster_v5_r3/` (commit 351a0cf).

**What the experiment starts from.** Two things had not been settled, so these were used:

- the outer row is set 3, "Starved wolf", from `purple_monster_v5_predator_teeth/`. Every tooth of it stands exactly where it stood. The scripts can put any of the other three sets in front instead
- the body is body A, "Healed over", from `purple_monster_v5_r4_study/`

## The four arrangements

| | Idea | Teeth behind the outer row | Their length |
|---|---|---|---|
| **1: Second row** | one uneven row in the gaps of the first, 2 to 3 cm behind it | 11 | 43 to 66 mm |
| **2: Shark rows** | row behind row: three more in the palate, two more on the floor. Each stands in the gaps of the one before, and the deepest reach furthest into the opening | 24 | 36 to 88 mm |
| **3: Mouth within a mouth** | a second, narrower jaw 4 to 6 cm behind the first, with four big canines, small front teeth and tearing teeth of its own | 12 | 38 to 88 mm |
| **4: Crowded** | no rows: crooked clumps at any depth, leaning across each other, big beside stunted, with dark gaps between the clumps | 23 | 31 to 87 mm |

The new teeth are of the same kind as the outer ones: old canines, small worn teeth and tearing teeth, each with its own size, curve, lean, chips, cracks and stains. The deeper a tooth stands, the greyer and duller it is.

## How full the mouth looks

Share of the open mouth in the close-up from the front, by torchlight:

| | Outer row only | 1 | 2 | 3 | 4 |
|---|---|---|---|---|---|
| **Teeth** | 31 % | 45 % | 54 % | 48 % | 54 % |
| **Flesh lit by the torch** | 47 % | 38 % | 35 % | 36 % | 35 % |
| **Black** | 22 % | 17 % | 11 % | 16 % | 12 % |

From its left the teeth cover 34 % now and 46 to 55 % with the extra rows; from its right 32 % now and 40 to 47 %.

## What stayed the same

- Body, head, eye sockets, jaw and pincers: compared point for point, nothing has moved. The only colour change is 8 points on the gum where a tooth stood in R3.
- The outer row: every tooth is in its old place.
- The outline of the head without its teeth is the same from the front and from the side.
- The one side effect: the new teeth need gum round their roots, so the palate and the floor of the mouth rise a little there. 95 % of that gum lies within 2 to 3.5 mm of the present one, the furthest spot 7 to 12 mm.
- No open edges. Every tooth is rooted at least 5 mm deep in the gum, no piece is loose, and the new gum has no hole. In arrangement 3 the gum of one inner tooth leaves a narrow gap beside a fold of the cheek; it is open to the front, and the surface behind it is closed.
- Surfaces seen from behind (the cause of the first holes in Studio): in the mouth 3 mm² a view, the same as with the outer row alone.

## Pictures (`renders/`)

- `1_close_front_night`, `2_close_sides_night`: the four arrangements close up, from the front and from both sides
- `3_full_face_night`: the whole face, and head and shoulders, beside the outer row on its own
- `4_before_after_night`: close-ups beside the outer row on its own
- `5_close_day`: the same close-ups in daylight, to judge shape, wear and depth
- `6_distance_night`: the whole creature by torch

They show the detailed sculpts with the colours and shine of the Roblox version, not a Roblox file. The light and the torch are those of the earlier studies. Every picture on a sheet has the same light, and each view the same camera. Teeth deep in the mouth partly stand in the shadow of the ones in front, so by torch some show only their points. In daylight the whole tooth can be seen.

## After approval

The chosen teeth and the body become the next game model (R4) in a folder of its own, with a new file name, new textures and all of R3's import checks repeated. Then the rig. More teeth also mean more triangles in the mouth, which will be weighed up when the game model is made.

## Files

- `build.sh WORKFOLDER` builds everything again; what the work folder must hold is written at its top.
- `src/layers.py`: the four arrangements, one line per tooth. `src/hold.py`: keeps the outer row in its place. `src/cover.py`: measures how much of the open mouth is covered.
- `sheets.py`: the comparison sheets.
- The scripts use the tools of `purple_monster_v5_predator_teeth/`, `purple_monster_v5_study/`, `purple_monster_v5_teeth_grotesque/`, `purple_monster_v5_teeth/`, `purple_monster_v5_face/` and `purple_monster_v5_r4_study/` and only read them.
