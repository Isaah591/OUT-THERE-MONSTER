# Purple Monster V5 R4: long teeth, one hide from head to claws

The Purple Monster as approved after R3: the healed body, the long teeth (**A: Long**) and the body's own hide on the head and both hands.

**State: ready for an import test.** It has no skeleton yet. Rigging starts once this look has been confirmed in Roblox Studio.

- The version before it (R3) is untouched and stays the backup: `../purple_monster_v5_r3/`
- All older versions are untouched as well.

**Download:** [`download/PurpleMonsterV5_R4_Roblox_ImportTest.zip`](https://github.com/Isaah591/OUT-THERE-MONSTER/raw/claude/stoic-cori-ek3skf/purple_monster_v5_r4/download/PurpleMonsterV5_R4_Roblox_ImportTest.zip). Start with `docs/ROBLOX_IMPORT.md` inside it.

![The whole body, before and after](renders/r4_1_body.png)
![At night, before and after](renders/r4_2_night.png)
![The face at night, before and after](renders/r4_3_face_night.png)
![Head and hands, before and after](renders/r4_4_head_hands.png)
![The mouth in daylight, before and after](renders/r4_5_mouth_day.png)
![The approved look and the file for Roblox](renders/r4_6_as_approved.png)

The pictures show the exported Roblox files, drawn the way Roblox draws them (last sheet, top row: the approved sculpt). They are brightened, both sides equally, so the game will look darker.

## What changed since R3

| | |
|---|---|
| Body | the healed hide with only a handful of open places (`../purple_monster_v5_r4_study/`, body A) |
| Teeth | one row of 16 long, crooked, chipped teeth (`../purple_monster_v5_long_teeth/`, A) |
| Head and hands | the body's surface detail, roughness and colour variation (`../purple_monster_v5_one_hide/`) |
| Skull, eye sockets, jaw, pincers, proportions | same shape; only the fine relief of the hide is new |

## Prepared for the jaw to move

The long upper and lower teeth pass each other, so five of them reach across the line where the jaw is cut from the head. Every tooth now belongs whole to the part its root sits in: nine to the head, seven to the jaw. The upper teeth also have a triangle share of their own, so the new creases of the head take nothing away from them.

## Measured on the exported file

| | R3 | R4 |
|---|---:|---:|
| Triangles, all seven parts | 117,560 | 119,332 |
| Holes round the mouth, average per view | 0.2 mm² | 0.2 mm² |
| Holes round the eyes, average per view | 0.2 mm² | 0.1 mm² |
| Holes on the whole body, average per view | 5.0 mm² | 3.8 mm² |
| Close up, 60 directions at each of nine places, worst single view | 0.2 mm² | 5.3 mm² |
| Closing pieces lying in front of the skin, same 540 views, worst single view | 183 mm² | 24 mm² |
| Closing pieces at the cuts seen in their dark colour, worst view | 6.0 mm² | 6.0 mm² |
| Height | 8.60 studs | 8.61 studs |

A "hole" is a place where Roblox leaves out a surface seen from behind and the player looks more than 5 mm deeper (3 mm in the close-up check). On the body these are single specks at torn edges, out of about 1.8 million mm². The check has become more exact since R3: it no longer counts the back of a hidden closing piece lying in front of the skin, because Roblox does not draw it and the skin behind it is what the player should see. Both columns were measured this way, so the R3 values differ from those in its own README.

A closing piece is a hidden surface that closes a MeshPart where it was cut. Where one lies in front of the skin, it can throw a dark shadow on it. The first draft of R4 had such a spot behind the left jaw hinge; the closing pieces were then sunk further into the body until it was gone.

The file also passes all the earlier checks and one new one: 20 on the file itself (the new one: every tooth is whole), 2 on scale, 15 on the Studio kit. Names, materials, scale and import settings are the same as before. **Roblox Studio itself cannot run here**, so how it looks there still has to be confirmed.

| MeshPart | Triangles |
|---|---:|
| Head | 19,824 |
| Jaw | 10,012 |
| Torso | 19,990 |
| LeftArm | 17,736 |
| RightArm | 17,716 |
| LeftLeg | 17,022 |
| RightLeg | 17,032 |

## Folders

| Folder | Contents |
|---|---|
| `backup/` | the full sculpt, lossless, stored as its difference from the corrected one; `src/r4_backup.py restore` puts it together again |
| `model/` | the game model for Blender, in studs |
| `export/` | `PurpleMonsterV5_R4_Static.fbx`, no skeleton yet |
| `textures/` | the 28 maps, also inside the FBX |
| `studio/` | the check for Studio, its source and its tests |
| `renders/` | before and after |
| `analysis/` | results of the checks |
| `docs/` | the import guide |
| `src/` | the scripts. Order: `r4_join.py`, `r4_game.py mesh`, `caps` (or `caps PART` side by side, then `join_caps`), `uv PART`, `bake PART`, `build`, `r4_seen.py mark`, `r4_game.py build`, `r4_export.py`, then the checks: `r4_check.py file`, `r4_check.py scale`, `r4_seen.py`, `r4_holes.py`, `r4_around.py`, `r4_studio.py` |
| `download/` | everything needed in Studio, as one ZIP |
