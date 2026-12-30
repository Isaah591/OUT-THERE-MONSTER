# Purple Monster V5 R3: scarred hide, borrowed teeth

The corrected Purple Monster with the two choices from `../purple_monster_v5_study/`: hide 3 **Scarred** and the mouth **Borrowed teeth**.

**State: ready for an import test.** It has no skeleton yet. Rigging starts once this look has been confirmed in Roblox Studio.

- The corrected version (R2) is untouched and stays the backup: `../purple_monster_v5_face/`
- All older versions are untouched as well.

**Download:** [`download/PurpleMonsterV5_R3_Roblox_ImportTest.zip`](https://github.com/Isaah591/OUT-THERE-MONSTER/raw/claude/stoic-cori-ek3skf/purple_monster_v5_r3/download/PurpleMonsterV5_R3_Roblox_ImportTest.zip). Start with `docs/ROBLOX_IMPORT.md` inside it.

![The whole body, before and after](renders/r3_1_body.png)
![At night, before and after](renders/r3_2_night.png)
![The face at night, before and after](renders/r3_3_face_night.png)
![The hide close up, before and after](renders/r3_4_hide.png)
![The mouth in daylight, before and after](renders/r3_5_mouth_day.png)

The pictures show the exported Roblox files, drawn the way Roblox draws them (the first sheet: the game models they were exported from). They are brightened, both sides equally, so the game will look darker.

## What changed and what did not

| | |
|---|---|
| Body surface | new: clean anatomy with leathery hide, creases along limbs and joints, claw marks, healed gashes, torn patches |
| Teeth | new: 24 flat, crowded, stained teeth on bare roots |
| Gum | new only right round the teeth |
| Skull, eye sockets, jaw, pincers | unchanged: in the full sculpt every remaining point is in exactly the same place |
| Width of the body | on average within 0.5 % of R2, seen from four directions; at single heights up to 34 mm more or less |
| Height | 8.60 studs (R2: 8.61). The soles are smoother and end 4 mm higher |

## Measured on the exported file

| | R2 | R3 |
|---|---:|---:|
| Triangles, all seven parts | 118,368 | 117,560 |
| Holes round the mouth, average per view | 1.0 mm² | 0.6 mm² |
| Holes round the eyes, average per view | 0.4 mm² | 0.2 mm² |
| Holes on the whole body, average per view | 20 mm² | 8 mm² |
| Close up, 60 directions at each of nine places, worst single view | 22 mm² | 12 mm² |
| Closing pieces at the cuts seen in their dark colour, worst view | 30 mm² | 6 mm² |

A "hole" is a place where Roblox leaves out a surface seen from behind and the player looks more than 5 mm deeper. On the body these are specks at torn edges, 8 mm² out of about 1.8 million.

The file also passes the earlier checks: 19 on the file itself, 2 on scale, 15 on the Studio kit. Names, materials, scale and import settings are the same as before. **Roblox Studio itself cannot run here**, so how it looks there still has to be confirmed.

| MeshPart | Triangles |
|---|---:|
| Head | 18,386 |
| Jaw | 9,960 |
| Torso | 19,762 |
| LeftArm | 17,716 |
| RightArm | 17,698 |
| LeftLeg | 17,014 |
| RightLeg | 17,024 |

The new teeth have 1.7 times as many texture pixels along every edge as the hide around them, because players see them close up.

## Folders

| Folder | Contents |
|---|---|
| `backup/` | the full sculpt, lossless, stored as its difference from the corrected one; `src/r3_backup.py restore` puts it together again |
| `model/` | the game model for Blender, in studs |
| `export/` | `PurpleMonsterV5_R3_Static.fbx`, no skeleton yet |
| `textures/` | the 28 maps, also inside the FBX |
| `studio/` | the check for Studio, its source and its tests |
| `renders/` | before and after |
| `analysis/` | results of the checks |
| `docs/` | the import guide |
| `src/` | the scripts. Order: `r3_join.py`, `r3_game.py mesh`, `caps` (or `caps PART` side by side, then `join_caps`), `uv PART`, `bake PART`, `build`, `r3_seen.py mark`, `r3_game.py build`, `r3_export.py`, then the checks: `r3_check.py file`, `r3_check.py scale`, `r3_seen.py`, `r3_holes.py`, `r3_around.py`, `r3_studio.py` |
| `download/` | everything needed in Studio, as one ZIP |
