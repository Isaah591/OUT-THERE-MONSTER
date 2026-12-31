# Purple Monster V5 R5: the final colour

R4 with the colours chosen in the colour tests (**test C**, the darker one). Nothing else is different.

**State: model and colour final, no skeleton yet.** R4 (`../purple_monster_v5_r4/`) is untouched and stays the backup, as are all older versions and the tests (`../purple_monster_v5_r4_colour/`, with the full investigation).

**Download:** [`download/PurpleMonsterV5_R5_Roblox.zip`](https://github.com/Isaah591/OUT-THERE-MONSTER/raw/claude/stoic-cori-ek3skf/purple_monster_v5_r5/download/PurpleMonsterV5_R5_Roblox.zip). Start with `docs/ROBLOX_IMPORT.md` inside it.

![By torchlight, before and after](renders/r5_1_torch.png)
![With less light, before and after](renders/r5_2_darker.png)

The pictures are not brightened. They come from my own night scene, calibrated with a grey card, not from Roblox.

## What changed since R4

| | R4 | R5 |
|---|---|---|
| Light the torso's hide reflects | 0.3 % | 1.5 % |
| Average hide colour on screen, torch | (24, 19, 32) | (46, 37, 57) |
| the same, weak torch | (11, 8, 18) | (25, 21, 37) |
| the same, moonlight only | (5, 4, 11) | (13, 12, 26) |
| Steps of brightness that carry the surface detail, torch | 13 | 21 |
| Metalness | about 0.6 everywhere on the hide | almost none; only in the eye sockets, open wounds and darkest creases, which keeps them dark |
| Shape, normal maps, roughness maps | | identical |

By moonlight alone the hide still leans towards blue, because the light itself is blue.

## Checks

| Check | Result |
|---|---|
| `r5_check.py same`: every value of the file against R4 | 7 passed, 0 failed |
| `r5_check.py file`: R4's checks of the file | 20 passed, 0 failed |
| `r5_check.py scale`: beside the other two monsters | 2 passed, 0 failed |
| `studio/tests/run_tests.luau`: the Studio check, run with Lune | 16 passed, 0 failed |

R4's checks for holes and gaps were not repeated: they depend only on the shape, and the shape is identical to the last bit. **Roblox Studio cannot run here**, so R5 has not been seen in it by me.

## Folders

| Folder | Contents |
|---|---|
| `export/` | `PurpleMonsterV5_R5_Static.fbx`, byte for byte the test C file |
| `textures/` | the 28 maps, also inside the FBX |
| `model/` | the game model for Blender with these maps, the starting point for the skeleton |
| `studio/` | the check for Studio, its source and its tests |
| `renders/`, `analysis/`, `docs/` | before and after, results of the checks, the import guide |
| `src/` | the scripts: `r5_make.py`, `r5_check.py same`, `file`, `scale`, `r5_studio.py`, `r5_sheets.py`, `r5_zip.py` |
| `download/` | everything needed in Studio, as one ZIP |
