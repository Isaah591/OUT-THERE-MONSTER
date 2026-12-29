# Purple Monster V5: refined teeth (proposal, not approved yet)

A preview of new teeth on a **copy** of the corrected face. Nothing here has been applied to the game model: there is no new Roblox file, no new texture and no new download.

**Your backup.** The corrected version you accepted is `purple_monster_v5_face/` (commit cdd3860). It has not been touched, and its Roblox file, textures and ZIP are still the current ones.

## What changed

| | Before | Now |
|---|---|---|
| Points | worn off, rounded | every tooth tapers to a point; one is broken to a sharp stump |
| Teeth | 14 of similar thickness | 17: four canines, two crooked front teeth, thin needles, small ones just through the gum |
| Upper canines (its right, its left) | 46 and 50 mm | 65 and 71 mm, curved, hooked back into the mouth |
| Lower canines (its right, its left) | 32 and 42 mm | 50 and 60 mm, curved |
| Other teeth | 12 to 58 mm | 14 to 48 mm: the longest front tooth became shorter, so that the canines lead |
| Thickness at the gum | 17 to 24 mm | 8 to 23 mm |
| Colour | bone, stain, rot | the same three colours: dark at the gum, worn towards the points, so a little paler overall |

Lengths are measured from the gum line to the point, on the 2.41 m tall creature. Left and right differ on purpose, as do spacing, lean and twist. Edges are chipped here and there.

## What stayed the same

Checked against the baseline, point for point (`src/check_same.py`, `src/check_shape.py`):

- 99.66 % of the baseline's points are in exactly the same place. The rest are the old teeth and the gum directly round them.
- Skull, brow and the three eye sockets: not one point exchanged. Palate, tongue, throat and cheeks are the baseline's own, except for the strip of gum right beside the teeth.
- Outline seen from front and back: identical. From the side it differs by 0.35 % of the head's outline, which is the canines showing in the open mouth.
- No open edges. With the teeth taken out, the new gum has no hole or pit anywhere in the exchanged area (`src/check_gum.py`).
- Surfaces seen from behind (the cause of the earlier holes): mouth 1 mm² a view, before 3 mm². Eyes 2 mm², before 3 mm².

## Pictures (`renders/`)

1. `teeth_1_closeup_and_face.png`: close-up and full face, before and after
2. `teeth_2_from_the_sides.png`
3. `teeth_3_rows.png`: upper row, lower row, from below
4. `teeth_4_night.png`: by hand torch
5. `teeth_5_shape.png`: plain grey, form only

Both sides of every sheet use the same camera and the same light. They show the detailed sculpt with the colours and shine of the Roblox version, not a Roblox file.

## After approval

The teeth go into the game model (head and jaw rebuilt with new textures, all import checks repeated) under a new file name. Then the rig.

## Files

- `model/teeth_patch.npz.xz`: the new teeth as a difference to the baseline sculpt. `python src/patch.py restore OUT.npz` brings back the complete sculpt; checked identical.
- `src/run.sh`: builds everything again from the baseline; checked identical.
- `src/teeth.py`: one line per tooth (place, length, width, lean, hook, twist), so single teeth can be changed on request.
